# Render "Giới thiệu Chủ tịch Hồ Chí Minh" – 2D flat cartoon, 9:16, 720x1280
import math, sys, subprocess, random
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
W,H,K,FPS=720,1280,2,25
GY=720                      # ground line (feet)
FONT="/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
fonts={}
def F(sz):
    sz=int(sz*K)
    if sz not in fonts: fonts[sz]=ImageFont.truetype(FONT,sz)
    return fonts[sz]
s=lambda v:int(round(v*K))

# (scene, label, card, [chunks]) ; *word* = highlighted
SCENES=[
 ("dan","AI VẬY?",None,["Bạn có biết","vị lãnh tụ","được cả thế giới","*kính yêu*?"]),
 ("dan","CHỦ TỊCH",None,["Đó chính là","*Chủ tịch*","*Hồ Chí Minh*!"]),
 ("lang","19/5/1890","1890",["Người sinh ra","ở *làng Sen*,","Nam Đàn,","*Nghệ An*"]),
 ("bien","RA ĐI!","1911",["Năm *1911*,","từ bến *Nhà Rồng*,","Người ra đi","tìm *đường cứu nước*"]),
 ("dan","LẬP ĐẢNG","1930",["Năm *1930*,","Người thành lập","*Đảng Cộng sản*","*Việt Nam*"]),
 ("nui","PÁC BÓ","1941",["Năm *1941*,","Người trở về","*Pác Bó*, Cao Bằng","lãnh đạo *Việt Minh*"]),
 ("badinh","ĐỘC LẬP!","1945",["Ngày *2 tháng 9*,","năm *1945*,","tại *Ba Đình*,","Người đọc","*Tuyên ngôn Độc lập*"]),
 ("nui","CHIẾN THẮNG!","1954",["Người dẫn dắt","cuộc kháng chiến","đến *chiến thắng*","*Điện Biên Phủ*"]),
 ("hoanghon","THÁNG 9","1969",["Ngày *2/9/1969*,","Người đi xa,","thọ *79 tuổi*,","để lại *Di chúc*"]),
 ("dem","UNESCO","1987",["*UNESCO* tôn vinh","Người là","*Danh nhân*","*văn hóa thế giới*"]),
 ("badinh","BÀI HỌC","",["Không có gì","quý hơn","*độc lập*,","*tự do*!"]),
]
STICK=[(30,120,230),(230,60,40),(250,170,20),(40,160,80),(150,60,200),(230,60,40),(30,120,230),(40,160,80),(250,120,20),(30,120,230),(230,60,40)]
def words(c): return len(c.replace("*","").split())
CH=[]; t=0.4
for si,(sc,lab,card,chs) in enumerate(SCENES):
    st=t
    for c in chs:
        d=0.55+0.32*words(c); CH.append((t,t+d,si,c)); t+=d
    SCENES[si]=(sc,lab,card,chs,st,t)
TOTAL=t+1.2
import os, json
if os.environ.get("TIMINGS"):   # timings from tts.py (voice-synced)
    _T=json.load(open(os.environ["TIMINGS"])); CH=[]
    for si,sc in enumerate(_T["scenes"]):
        k,lab,card,chs,_,_=SCENES[si]
        SCENES[si]=(k,lab,card,chs,sc["start"],sc["end"] if si==len(SCENES)-1 else _T["scenes"][si+1]["start"])
        for (a,b),c in zip(sc["chunks"],chs): CH.append((a,b,si,c))
    TOTAL=_T["total"]
def scene_at(tt):
    for i,sc in enumerate(SCENES):
        if tt<sc[5]: return i
    return len(SCENES)-1

SKY={"dan":((120,190,240),(200,235,250)),"lang":((120,190,240),(205,235,245)),
 "bien":((90,170,235),(190,230,250)),"nui":((130,190,225),(215,235,240)),
 "badinh":((110,185,240),(210,238,250)),"hoanghon":((240,150,90),(255,215,140)),
 "dem":((25,35,95),(90,90,160))}
def lerp(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))

def sky(d,kind):
    a,b=SKY[kind]
    for y in range(0,s(GY),4):
        d.rectangle([0,y,s(W),y+4],fill=lerp(a,b,y/s(GY)))
def circle(d,x,y,r,fill,outline=None,w=0):
    d.ellipse([s(x-r),s(y-r),s(x+r),s(y+r)],fill=fill,outline=outline,width=s(w))
def hills(d,t,col,base,amp,per,speed,ph=0):
    pts=[(0,s(GY))]
    for x in range(0,W+8,8):
        y=base-amp*(0.6*math.sin((x+t*speed)/per+ph)+0.4*math.sin((x+t*speed)/(per*0.47)+ph*2))
        pts.append((s(x),s(y)))
    pts.append((s(W),s(GY))); d.polygon(pts,fill=col)
def cloud(d,x,y,sc=1,col=(255,255,255)):
    for dx,dy,r in((0,0,26),(28,-12,32),(60,0,26),(30,8,30)): circle(d,x+dx*sc,y+dy*sc,r*sc,col)
def palm(d,x,h,t,col=(150,150,105)):
    d.rectangle([s(x-5),s(GY-h),s(x+5),s(GY)],fill=col)
    for k in range(0,h,28): d.line([s(x-5),s(GY-k),s(x+5),s(GY-k)],fill=(120,120,85),width=s(2))
    top=GY-h
    for ang in(-150,-120,-90,-60,-30,-170,-10):
        a=math.radians(ang+4*math.sin(t*2+x))
        d.line([s(x),s(top),s(x+55*math.cos(a)),s(top+55*math.sin(a)+22)],fill=(70,140,60),width=s(7))
    circle(d,x,top+8,9,(210,130,40))
def hut(d,x,sc=1,roof=(205,150,70)):
    d.rectangle([s(x),s(GY-70*sc),s(x+110*sc),s(GY)],fill=(215,175,110))
    d.polygon([(s(x-18*sc),s(GY-65*sc)),(s(x+55*sc),s(GY-135*sc)),(s(x+128*sc),s(GY-65*sc))],fill=roof)
    d.rectangle([s(x+40*sc),s(GY-48*sc),s(x+72*sc),s(GY)],fill=(95,60,35))
def flag(d,x,y,t,w=110,h=72):
    d.rectangle([s(x-3),s(y),s(x+3),s(GY)],fill=(90,70,50))
    pts=[]
    for i in range(0,w+1,6): pts.append((s(x+3+i),s(y+4+4*math.sin(t*5-i/14))))
    pts2=[(px,py+s(h)) for px,py in reversed(pts)]
    d.polygon(pts+pts2,fill=(215,30,35))
    cx,cy=x+3+w/2,y+4+h/2+2*math.sin(t*5-w/28)
    star=[(s(cx+(22 if k%2==0 else 9)*math.sin(k*math.pi/5)),s(cy-(22 if k%2==0 else 9)*math.cos(k*math.pi/5))) for k in range(10)]
    d.polygon(star,fill=(255,220,40))
def mountain(d,x,w,h,col,snow=False):
    d.polygon([(s(x-w/2),s(GY)),(s(x),s(GY-h)),(s(x+w/2),s(GY))],fill=col)
    d.polygon([(s(x),s(GY-h)),(s(x+w*0.12),s(GY-h*0.55)),(s(x-w*0.05),s(GY-h*0.6)),(s(x-w*0.14),s(GY-h*0.45))],fill=lerp(col,(255,255,255),0.35))

def background(d,kind,t):
    sky(d,kind)
    if kind=="dem":
        random.seed(3)
        for _ in range(40): circle(d,random.randint(0,W),random.randint(0,480),random.choice([1.5,2,3]),(255,255,220))
        circle(d,560,150,42,(250,245,200))
    elif kind=="hoanghon": circle(d,520,GY-150,70,(255,240,150))
    else: circle(d,620,110,48,(255,205,60)); circle(d,620,110,60,(255,225,110)) if False else None
    for i in range(4):
        x=((i*310-t*18)%(W+260))-130
        cloud(d,x,110+i*55%140+60,1.0,(255,255,255) if kind not in("dem","hoanghon") else (255,235,215) if kind=="hoanghon" else (120,120,190))
    far=(150,190,140);mid=(120,175,110)
    if kind=="nui": far=(150,165,185);mid=(115,135,150)
    if kind=="hoanghon": far=(190,140,110);mid=(150,105,85)
    if kind=="dem": far=(55,60,120);mid=(40,50,100)
    if kind=="bien":
        d.rectangle([0,s(GY-150),s(W),s(GY)],fill=(55,135,200))
        for x in range(-40,W+40,60):
            xx=(x-t*40)%(W+60)-30
            d.arc([s(xx),s(GY-110),s(xx+40),s(GY-90)],200,340,fill=(170,215,245),width=s(3))
        sx=(W+200)-((t*25)%(W+500))
        d.polygon([(s(sx),s(GY-150)),(s(sx+260),s(GY-150)),(s(sx+230),s(GY-110)),(s(sx+25),s(GY-110))],fill=(60,60,70))
        d.rectangle([s(sx+70),s(GY-195),s(sx+190),s(GY-150)],fill=(245,245,240))
        for k in range(4): circle(d,sx+90+k*28,GY-172,6,(70,120,170))
        d.rectangle([s(sx+110),s(GY-240),s(sx+130),s(GY-195)],fill=(200,50,45))
        for k in range(3): circle(d,sx+130+k*20-((t*30)%20),GY-250-k*14,10+k*3,(235,235,235))
    else:
        hills(d,t,far,GY-90,60,90,10,1); hills(d,t,mid,GY-40,45,70,22,3)
    if kind=="nui":
        for i in range(5):
            x=((i*260-t*14)%(W+520))-130; mountain(d,x,340,300-i%2*60,(120,140,160),True)
    # parallax mid layer props
    if kind in("dan","lang","hoanghon","dem"):
        for i in range(4):
            x=((i*300-t*55)%(W+420))-140; palm(d,x,260+(i*57)%120,t)
        if kind=="lang":
            for i in range(2):
                x=((i*520-t*70)%(W+600))-200; hut(d,x,1.3)
        else:
            for i in range(2):
                x=((i*640+200-t*70)%(W+640))-220; hut(d,x,1.0)
    if kind=="nui":
        for i in range(3):
            x=((i*360-t*70)%(W+540))-170; hut(d,x,0.9,(150,120,80))
        x=((500-t*70)%(W+700))-200; flag(d,x,GY-210,t,70,46)
    if kind=="badinh":
        for i in range(3):
            x=((i*330-t*60)%(W+420))-120; flag(d,x,GY-260,t)
        x=((140-t*60)%(W+420))-120
        d.rectangle([s(x+200),s(GY-60),s(x+320),s(GY)],fill=(190,60,50))
        d.rectangle([s(x+190),s(GY-70),s(x+330),s(GY-60)],fill=(245,215,120))
    if kind=="bien":
        d.rectangle([0,s(GY-25),s(W),s(GY)],fill=(150,105,60))
    # ground
    gc=(196,110,45) if kind!="dem" else (110,70,50)
    d.rectangle([0,s(GY),s(W),s(H)],fill=gc)
    d.rectangle([0,s(GY),s(W),s(GY+10)],fill=lerp(gc,(0,0,0),0.18))
    random.seed(7)
    for i in range(34):
        x=(random.randint(0,W+200)-t*95)%(W+100)-50; y=random.randint(GY+30,H-30)
        circle(d,x,y,random.choice([2,3,4]),lerp(gc,(0,0,0),0.2))

def walker(d,t):
    cx=250; ph=t*7; bob=abs(math.sin(ph))*5; gy=GY-bob+2
    skin=(238,200,160); khaki=(205,170,95); dark=(55,45,45)
    def leg(sw):
        hx,hy=cx,gy-100; fx=cx+34*math.sin(sw); fy=gy-(6*max(0,math.cos(sw)))
        d.line([s(hx),s(hy),s(fx),s(fy-8)],fill=dark,width=s(22))
        d.rounded_rectangle([s(fx-12),s(fy-10),s(fx+24),s(fy+4)],radius=s(5),fill=(90,70,50))
    leg(ph+math.pi); 
    # back arm
    ax=30*math.sin(ph+math.pi)*0.7
    d.line([s(cx),s(gy-170),s(cx+ax),s(gy-110)],fill=lerp(khaki,(0,0,0),0.15),width=s(16)); circle(d,cx+ax,gy-106,8,skin)
    d.rounded_rectangle([s(cx-34),s(gy-195),s(cx+34),s(gy-92)],radius=s(18),fill=khaki)
    d.line([s(cx),s(gy-190),s(cx),s(gy-100)],fill=lerp(khaki,(0,0,0),0.25),width=s(3))
    for k in range(4): circle(d,cx+8,gy-175+k*22,3,(150,120,60))
    d.rectangle([s(cx-34),s(gy-130),s(cx+34),s(gy-122)],fill=lerp(khaki,(0,0,0),0.12))
    leg(ph)
    ax=30*math.sin(ph)*0.7
    d.line([s(cx),s(gy-170),s(cx+ax),s(gy-110)],fill=khaki,width=s(16)); circle(d,cx+ax,gy-106,8,skin)
    # head
    hx,hy=cx+4,gy-232
    d.rectangle([s(hx-7),s(hy+18),s(hx+7),s(hy+34)],fill=skin)
    # beard
    d.polygon([(s(hx-16),s(hy+10)),(s(hx+18),s(hy+8)),(s(hx+8+3*math.sin(t*4)),s(hy+62)),(s(hx-2),s(hy+40))],fill=(245,245,245),outline=(200,200,200))
    circle(d,hx,hy,31,skin)
    d.pieslice([s(hx-33),s(hy-33),s(hx+33),s(hy+33)],180,300,fill=(235,235,235))
    circle(d,hx+19,hy+4,3.2,(30,30,30)); d.line([s(hx+11),s(hy-6),s(hx+26),s(hy-8)],fill=(210,210,210),width=s(3))
    d.arc([s(hx+8),s(hy+12),s(hx+28),s(hy+28)],20,160,fill=(150,70,60),width=s(3))
    circle(d,hx-26,hy+4,6,skin)

def sticker(d,text,col,age,cx=360,cy=190):
    if age<0: return
    sc=1+0.25*math.exp(-age*6)*math.cos(age*18) if age<1 else 1
    f=F(40*sc)
    tw=d.textlength(text,font=f)
    w=tw+s(60*sc); h=s(78*sc)
    im=Image.new("RGBA",(int(w)+s(20),h+s(20)),(0,0,0,0)); di=ImageDraw.Draw(im)
    di.rounded_rectangle([s(10),s(14),int(w)+s(6),h+s(14)],radius=s(18),fill=(40,30,30))
    di.rounded_rectangle([s(6),s(8),int(w),h+s(4)],radius=s(18),fill=col,outline=(255,255,255),width=s(4))
    di.text((s(6)+(w-tw)/2,s(8)+(h-s(4)-f.size)/2-s(2)),text,font=f,fill=(255,255,255),stroke_width=s(2),stroke_fill=(30,30,40))
    im=im.rotate(-4+3*math.sin(age*3),expand=True,resample=Image.BICUBIC)
    d._image.paste(im,(s(cx)-im.width//2,s(cy)-im.height//2),im)
def card(d,year,age,cx=140,cy=345):
    if not year or age<0: return
    sc=min(1,age*5); sc=sc*(1+0.1*math.sin(min(age,0.5)*14)) if age<0.5 else 1
    w,h=s(190*sc),s(120*sc)
    if w<4: return
    x0,y0=s(cx)-w//2,s(cy)-h//2
    d.rounded_rectangle([x0+s(5),y0+s(7),x0+w+s(5),y0+h+s(7)],radius=s(14),fill=(40,30,30))
    d.rounded_rectangle([x0,y0,x0+w,y0+h],radius=s(14),fill=(250,240,215),outline=(120,70,30),width=s(5))
    f=F(60*sc); tw=d.textlength(year,font=f)
    d.text((x0+(w-tw)/2,y0+(h-f.size)/2-s(4)),year,font=f,fill=(190,40,35))

def subtitle(d,chunk,age):
    parts=chunk.split("*"); toks=[]
    for i,p in enumerate(parts):
        lead=p[:1]!=" " and bool(toks) and p!=""
        for j,w in enumerate(p.split(" ")):
            if w: toks.append([w,i%2==1,lead and j==0])
    sc=min(0.8+0.3*min(1,age*9),1.0+0.12*math.exp(-age*10))
    def run(f):
        xs=[];x=0
        for w,hi,g in toks:
            if not g and xs: x+=d.textlength(" ",font=f)
            xs.append(x); x+=d.textlength(w,font=f)
        return xs,x
    sz=58
    while run(F(sz))[1]>(W-70)*K and sz>30: sz-=2
    f=F(sz*sc); xs,tot=run(f)
    x0=(s(W)-tot)/2; y=s(905)-f.size/2
    for (w,hi,g),dx in zip(toks,xs):
        col=(255,215,40) if hi else (255,255,255)
        d.text((x0+dx,y+s(4)),w,font=f,fill=(70,35,10),stroke_width=s(7),stroke_fill=(70,35,10))
        d.text((x0+dx,y),w,font=f,fill=col,stroke_width=s(5),stroke_fill=(70,35,10))

def frame(n):
    t=n/FPS
    si=scene_at(t); kind,lab,cardtxt,_,st,en=SCENES[si]
    fade=1.0
    if t<0.35: fade=t/0.35
    if t>TOTAL-0.6: fade=max(0,(TOTAL-t)/0.6)
    if si<len(SCENES)-1 and en-t<0.18: pass
    img=Image.new("RGB",(s(W),s(H))); d=ImageDraw.Draw(img)
    background(d,kind,t); walker(d,t)
    age=t-st
    if cardtxt: card(d,cardtxt,age-0.1)
    sticker(d,lab,STICK[si],age-0.05, cx=470 if cardtxt else 360, cy=190 if not cardtxt else 345)
    for a,b,i,c in CH:
        if a<=t<b: subtitle(d,c,t-a); break
    # scene wipe flash
    if 0<age<0.12: 
        ov=Image.new("RGB",img.size,(255,255,255)); img=Image.blend(img,ov,0.5*(1-age/0.12))
    img=img.resize((W,H),Image.LANCZOS)
    if fade<1: img=Image.blend(Image.new("RGB",(W,H),(0,0,0)),img,fade)
    return img.tobytes()

if __name__=="__main__":
    out=sys.argv[1]; N=int(TOTAL*FPS)
    print("total",TOTAL,"frames",N,flush=True)
    if len(sys.argv)>2: # preview frames
        for n in map(int,sys.argv[2:]):
            Image.frombytes("RGB",(W,H),frame(n)).save(f"{out}_{n}.png")
        sys.exit()
    ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    with Pool(4) as p:
        for i,b in enumerate(p.imap(frame,range(N),chunksize=8)):
            ff.stdin.write(b)
            if i%100==0: print(i,flush=True)
    ff.stdin.close(); ff.wait()
