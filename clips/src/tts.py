# Synthesize Vietnamese narration per scene (edge-tts) and write timings.json
import asyncio, ssl, os, json, subprocess, sys, certifi, edge_tts
certifi.where=lambda:"/root/.ccr/ca-bundle.crt"   # trust the environment's proxy CA
import importlib.util
spec=importlib.util.spec_from_file_location("r","render.py"); r=importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
OUT=sys.argv[1]; VOICE="vi-VN-NamMinhNeural"
async def synth(text,path):
    com=edge_tts.Communicate(text,VOICE,rate="-4%",proxy=os.environ.get("HTTPS_PROXY"))
    wb=[]
    with open(path,"wb") as f:
        async for m in com.stream():
            if m["type"]=="audio": f.write(m["data"])
            elif m["type"]=="WordBoundary": wb.append((m["offset"]/1e7,(m["offset"]+m["duration"])/1e7,m["text"]))
    return wb
def dur(p): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p]))
async def main():
    t=0.6; scenes=[]; files=[]
    for si,(kind,lab,card,chs,_,_) in enumerate(r.SCENES):
        clean=[c.replace("*","") for c in chs]
        text=" ".join(clean)
        raw=f"{OUT}/raw{si}.mp3"; wb=await synth(text,raw)
        p=f"{OUT}/s{si}.wav"
        subprocess.check_call(["ffmpeg","-y","-loglevel","error","-i",raw,"-af","silenceremove=start_periods=1:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_threshold=-40dB,areverse",p])
        d=dur(p)
        nw=[len(c.split()) for c in clean]; tot=sum(nw)
        if len(wb)==tot: starts=[w[0] for w in wb]; ends=[w[1] for w in wb]
        else:
            print("scene",si,"boundaries",len(wb),"words",tot,"-> proportional")
            cl=[len(w) for c in clean for w in c.split()]; cs=sum(cl); acc=0; starts=[];ends=[]
            for l in cl: starts.append(d*acc/cs); acc+=l; ends.append(d*acc/cs)
        chunks=[];k=0
        for i,n in enumerate(nw):
            a=starts[k]; b=ends[k+n-1]; k+=n
            chunks.append([a,b])
        # chunk i displays from its start until next chunk start (last: until end of audio)
        disp=[]
        for i,(a,b) in enumerate(chunks):
            e=chunks[i+1][0] if i+1<len(chunks) else d+0.2
            disp.append([t+max(0,a-0.05),t+e])
        scenes.append({"start":t,"end":t+d+0.3,"chunks":disp,"audio":p,"at":t})
        t+=d+0.7
    json.dump({"total":t+0.6,"scenes":scenes},open(f"{OUT}/timings.json","w"),indent=1)
    # mix narration
    cmd=["ffmpeg","-y","-loglevel","error"]
    for s in scenes: cmd+=["-i",s["audio"]]
    fl="".join(f"[{i}]adelay={int(s['at']*1000)}|{int(s['at']*1000)},volume=1.6[a{i}];" for i,s in enumerate(scenes))
    fl+="".join(f"[a{i}]" for i in range(len(scenes)))+f"amix=inputs={len(scenes)}:normalize=0[o]"
    cmd+=["-filter_complex",fl,"-map","[o]","-t",str(t+0.6),f"{OUT}/voice.wav"]
    subprocess.check_call(cmd)
asyncio.run(main())
