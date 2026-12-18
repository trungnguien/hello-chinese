import json,re,asyncio,subprocess,os,edge_tts
px=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
s=json.load(open('script.json'))
async def go():
    for i,x in enumerate(s):
        await edge_tts.Communicate(re.sub(r'\*','',x['text']),'vi-VN-HoaiMyNeural',rate='-14%',pitch='-18Hz',proxy=px).save(f'v{i}.mp3')
asyncio.run(go())
ds=[float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'v{i}.mp3'])) for i in range(len(s))]
gap=.25;t=0;st=[]
for d in ds: st.append(t); t+=d+gap
dur=round(t+.8,2)
subs=[{'start':round(st[i],2),'end':round(st[i]+ds[i]+gap,2),'text':s[i]['text']} for i in range(len(s))]
keys='ABCDEFGH'
sc={keys[i]:[round(st[i],2),round(st[i+1] if i+1<len(s) else dur+.1,2)] for i in range(len(s))}
json.dump({'subs':subs,'SC':sc,'dur':dur},open('timings.json','w'),ensure_ascii=False)
cmd=['ffmpeg','-v','error','-y']
for i in range(len(s)): cmd+=['-i',f'v{i}.mp3']
fl=''.join(f'[{i}]adelay={int(st[i]*1000)}|{int(st[i]*1000)}[a{i}];' for i in range(len(s)))
fl+=''.join(f'[a{i}]' for i in range(len(s)))+f'amix=inputs={len(s)}:normalize=0,apad=whole_dur={dur}[o]'
subprocess.check_call(cmd+['-filter_complex',fl,'-map','[o]','-t',str(dur),'voice.wav'])
print(sc,dur)
