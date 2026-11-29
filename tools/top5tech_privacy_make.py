import os, sys, math, subprocess, json, random
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B="/home/claude/tts"; O=f"{B}/top5_privacy"; os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
ANTON="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
IN="/usr/share/fonts/opentype/inter/"
def anton(s): return ImageFont.truetype(ANTON,s)
def ib(s): return ImageFont.truetype(IN+"Inter-Black.otf",s)
def ibo(s): return ImageFont.truetype(IN+"Inter-Bold.otf",s)
def ism(s): return ImageFont.truetype(IN+"Inter-SemiBold.otf",s)
def imd(s): return ImageFont.truetype(IN+"Inter-Medium.otf",s)
BG0=(13,11,42); BG1=(58,20,72); LIME=(198,255,61); CORAL=(255,90,110); WHITE=(255,255,255); INK=(20,18,40)
GREEN=(52,199,89); GRAY=(120,120,135)

ITEMS=[
 dict(n=5,title="Share iPhone & Watch Analytics",path=["Settings","Privacy & Security","Analytics & Improvements"],screen="Analytics & Improvements",row="Share iPhone & Watch Analytics",rowpos=1,
  say="Five. Share iPhone and Watch Analytics, under Analytics and Improvements. Turn it off to stop sending usage data to Apple."),
 dict(n=4,title="Personalized Ads",path=["Settings","Privacy & Security","Apple Advertising"],screen="Apple Advertising",row="Personalized Ads",rowpos=0,
  say="Four. Personalized Ads, under Apple Advertising. Flip it off, and App Store ads stop using your info."),
 dict(n=3,title="Precise Location",path=["Settings","Privacy & Security","Location Services","Any app"],screen="Any app",row="Precise Location",rowpos=3,
  say="Three. Precise Location. In Location Services, pick an app and switch it off. Your rough area is plenty."),
 dict(n=2,title="Allow Apps to Request to Track",path=["Settings","Privacy & Security","Tracking"],screen="Tracking",row="Allow Apps to Request to Track",rowpos=0,
  say="Two. Allow Apps to Request to Track. Tap Tracking and turn it off, so apps cannot even ask."),
 dict(n=1,title="Significant Locations & Routes",path=["Settings","Privacy & Security","Location Services","System Services","Significant Locations & Routes"],screen="Significant Locations & Routes",row="Significant Locations & Routes",rowpos=0,
  say="And number one. Significant Locations and Routes, inside System Services. It quietly logs the places you visit most."),
]
HOOK_SAY="Five iPhone settings to switch off tonight. Number one is the creepiest."
OUT_SAY="Which one did you not know? Comment below."

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="am_michael",speed=1.24,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.25)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.1,0.3))
segs.append(("outro",None,say(OUT_SAY),0.1,1.6))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
# music: soft pulse in A minor, plus clicks at toggle flips
chords=[(110,164.81,220,261.63),(87.31,130.81,174.61,220),(98,146.83,196,246.94),(82.41,123.47,164.81,207.65)]
mus=np.zeros_like(v)
for i in range(len(v)//(SR*2)+1):
    c=chords[i%4]; a0=i*SR*2; a1=min(len(v),a0+SR*2); x=np.arange(a1-a0)/SR
    env=np.exp(-x*1.3)*0.7+0.3
    mus[a0:a1]=sum(np.sin(2*np.pi*f*x)*(0.5 if k else 1) for k,f in enumerate(c))/4*env
beat=(np.sin(2*np.pi*55*tt)*np.exp(-((tt%0.5)*14)))*0.5
mus=(mus+beat)*10**(-31/20)
FLIP=[]
for (st,en),(kind,it,_,_,_) in zip(bounds,segs):
    if kind=="item": FLIP.append(st+(en-st)*0.62)
clk=np.zeros_like(v)
for f in FLIP:
    i0=int(f*SR); n=int(0.04*SR); x=np.arange(n)/SR
    clk[i0:i0+n]+=np.sin(2*np.pi*1800*x)*np.exp(-x*120)*0.25
env=np.minimum(1,np.minimum(tt/0.8,(tt[-1]-tt)/1.0))
m=v*0.95+mus*env+clk; m=m/np.abs(m).max()*0.89
sf.write(f"{O}/mix.wav",m,SR)

# ---------- visuals ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def lerp(a,b,x): return tuple(int(a[i]+(b[i]-a[i])*x) for i in range(len(a)))
base=Image.new("RGB",(W,H)); bd=ImageDraw.Draw(base)
for y in range(H):
    u=y/H; bd.line([(0,y),(W,y)],fill=lerp(BG0,BG1,u**1.4))
for x in range(30,W,54):
    for y in range(30,H,54): bd.ellipse((x-2,y-2,x+2,y+2),fill=(40,34,82))
base=base.convert("RGBA")
random.seed(11)
def blob(r,col,a):
    im=Image.new("RGBA",(r*4,r*4),(0,0,0,0)); ImageDraw.Draw(im).ellipse((r,r,r*3,r*3),fill=col+(a,)); return im.filter(ImageFilter.GaussianBlur(r*0.45))
BLOBS=[(blob(random.randint(90,180),random.choice([LIME,CORAL,(120,90,255)]),random.randint(28,55)),random.uniform(0,W),random.uniform(0,H),random.uniform(-14,14),random.uniform(-20,20),random.uniform(0,6)) for _ in range(7)]
def background(t):
    im=base.copy()
    for spr,x,y,vx,vy,ph in BLOBS:
        px=int(x+vx*t+40*math.sin(t*0.4+ph))-spr.width//2; py=int(y+vy*t+40*math.cos(t*0.3+ph))-spr.height//2
        im.alpha_composite(spr,(px%(W+300)-150, py%(H+300)-150)) if True else None
    return im

def tw(d,s,f): return d.textlength(s,font=f)
def fit(s,ff,size,maxw):
    d=ImageDraw.Draw(Image.new("RGB",(1,1)))
    while size>20 and d.textlength(s,font=ff(size))>maxw: size-=2
    return ff(size)
def wrap(s,ff,size,maxw,maxlines=2):
    d=ImageDraw.Draw(Image.new("RGB",(1,1)))
    while True:
        f=ff(size); words=s.split(); lines=[""]
        for w_ in words:
            cand=(lines[-1]+" "+w_).strip()
            if d.textlength(cand,font=f)<=maxw: lines[-1]=cand
            else: lines.append(w_)
        if len(lines)<=maxlines or size<30: return f,lines
        size-=4

PW,PH=680,1080
def phone(it):
    im=Image.new("RGBA",(PW+60,PH+60),(0,0,0,0)); d=ImageDraw.Draw(im)
    sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((30,44,PW+30,PH+44),90,fill=(0,0,0,150)); sh=sh.filter(ImageFilter.GaussianBlur(18)); im.alpha_composite(sh)
    d.rounded_rectangle((30,30,PW+30,PH+30),90,fill=(28,28,34)); d.rounded_rectangle((44,44,PW+16,PH+16),78,fill=(242,242,247))
    d.rounded_rectangle((30+PW//2-90,62,30+PW//2+90,108),23,fill=(18,18,22))
    d.text((92,150),"9:41",font=ism(28),fill=INK,anchor="lm")
    back=it["path"][-2] if len(it["path"])>1 else ""
    d.text((84,222),"‹ "+back,font=fit("‹ "+back,imd,30,560),fill=(10,122,255),anchor="lm")
    f,lines=wrap(it["screen"],ib,58,580,2)
    y=300
    for ln in lines: d.text((84,y),ln,font=f,fill=INK,anchor="lm"); y+=f.size+10
    rows=[]; y+=40
    nrows=5
    d.rounded_rectangle((70,y,PW-10,y+nrows*112),28,fill=WHITE)
    for r in range(nrows):
        ry=y+r*112
        if r: d.line([(100,ry),(PW-10,ry)],fill=(226,226,232),width=2)
        cy=ry+56
        if r==it["rowpos"]:
            rows.append((ry,cy))
        else:
            ww=[300,220,260,340,200][r]; d.rounded_rectangle((104,cy-11,104+ww,cy+11),11,fill=(214,214,222)); d.rounded_rectangle((PW-86,cy-10,PW-46,cy+10),10,fill=(224,224,230))
    ry,cy=rows[0]
    f2=fit(it["row"],ism,32,PW-330) if len(it["row"])<26 else None
    if f2 is None:
        f2,ls=wrap(it["row"],ism,30,PW-300,2)
    else: ls=[it["row"]]
    lh=f2.size+6; yy=cy-(len(ls)-1)*lh/2
    for ln in ls: d.text((104,yy),ln,font=f2,fill=INK,anchor="lm"); yy+=lh
    d.text((84,y+nrows*112+44),"Mockup for illustration",font=imd(22),fill=(150,150,160),anchor="lm")
    return im,(PW-170+30,cy)  # toggle left x, center y (in phone coords)

def toggle(d,x,cy,on,sc=1.0):
    w,h=int(102*sc),int(62*sc); col=lerp(GRAY,GREEN,on)
    d.rounded_rectangle((x,cy-h//2,x+w,cy+h//2),h//2,fill=col)
    kx=x+4+int((w-h)*on); d.ellipse((kx,cy-h//2+4,kx+h-8,cy+h//2-4),fill=WHITE)

PHONES=[phone(it) for it in ITEMS]

def chips(im,path,prog,y0):
    d=ImageDraw.Draw(im); f=ism(34); x=70; y=y0; shown=prog*len(path)
    for i,p in enumerate(path):
        a=max(0,min(1,shown-i))
        if a<=0: break
        wdt=tw(d,p,f)+44
        if x+wdt>W-70: x=70; y+=78
        last=(i==len(path)-1)
        lay=Image.new("RGBA",im.size,(0,0,0,0)); ld=ImageDraw.Draw(lay)
        oy=int((1-ease(a))*24)
        ld.rounded_rectangle((x,y+oy,x+wdt,y+60+oy),30,fill=(LIME if last else (255,255,255))+(int(255*a) if last else int(40*a),),outline=(255,255,255,int(120*a)),width=2)
        ld.text((x+22,y+30+oy),p,font=f,fill=(INK if last else WHITE)+(int(255*a),),anchor="lm")
        im.alpha_composite(lay); x+=wdt
        if not last and a>=1:
            d=ImageDraw.Draw(im); d.text((x+8,y+30),"›",font=ibo(40),fill=LIME,anchor="lm"); x+=40
        elif not last: x+=40

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; im=background(t); d=ImageDraw.Draw(im)
    # number + title
    a=ease(lt/0.4)
    num=f"#{it['n']}"
    d.text((70-int((1-a)*120),250),num,font=anton(230),fill=LIME,anchor="ls")
    nx=70+tw(d,num,anton(230))+36
    f,ls=wrap(it["title"],ib,62,W-nx-60,3)
    lh=f.size+8; yy=250-lh*(len(ls)-1)-14
    for ln in ls: d.text((nx+int((1-a)*80),yy),ln,font=f,fill=WHITE,anchor="ls"); yy+=lh
    d.text((72,320),"TURN IT OFF",font=ibo(30),fill=CORAL,anchor="lm")
    # breadcrumb
    chips(im,it["path"],min(1,max(0,(lt-0.3)/(dur*0.45))),380)
    # phone
    ph,(tx,ty)=PHONES[i]; s_in=ease((lt-0.15)/0.6)
    px=(W-ph.width)//2; py=int(640+(1-s_in)*900+8*math.sin(t*2.1))
    im.alpha_composite(ph,(px,py)); d=ImageDraw.Draw(im)
    flip=dur*0.62; on=1-ease((lt-flip)/0.25)
    gx,gy=px+tx,py+ty
    if lt>flip*0.55:
        pu=(math.sin((lt-flip*0.55)*6)+1)/2
        rr=int(70+pu*16)
        lay=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(lay).rounded_rectangle((gx-rr+30,gy-rr+10,gx+51+rr-30,gy+rr-10),rr,outline=CORAL+(int(120+pu*120),),width=7)
        im.alpha_composite(lay); d=ImageDraw.Draw(im)
    toggle(d,gx,gy,on)
    if lt>flip+0.2:
        b=ease((lt-flip-0.2)/0.3)
        st=Image.new("RGBA",(250,96),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle((4,4,246,92),24,fill=CORAL); sd.text((125,48),"OFF",font=anton(66),fill=WHITE,anchor="mm")
        st=st.rotate(-8,expand=True,resample=Image.BICUBIC); sc=0.6+0.4*b
        st=st.resize((int(st.width*sc),int(st.height*sc)))
        im.alpha_composite(st,(W-st.width-40,py+180))
    # progress dots
    for k in range(5):
        cx=W//2-2*70+k*70; cur=(k==i); done=k<i
        d.ellipse((cx-14,1840-14,cx+14,1840+14),fill=LIME if cur else (LIME if done else (70,60,110)) ) if not done else d.ellipse((cx-10,1840-10,cx+10,1840+10),fill=(150,190,60))
    return im

def hook_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    a=ease(lt/0.3)
    d.text((W//2,520+int((1-a)*60)),"5",font=anton(420),fill=LIME,anchor="ms")
    d.text((W//2,640),"iPHONE SETTINGS",font=fit("iPHONE SETTINGS",ib,104,W-120),fill=WHITE,anchor="ms")
    d.text((W//2,770),"to turn OFF tonight",font=fit("to turn OFF tonight",ib,88,W-120),fill=CORAL,anchor="ms")
    d.rounded_rectangle((W//2-230,820,W//2+230,884),32,outline=(255,255,255),width=2)
    d.text((W//2,852),"Privacy edition · iOS 27",font=ism(32),fill=WHITE,anchor="mm")
    for k in range(5):
        y=980+k*150; sl=ease((lt-0.1-k*0.08)/0.4); x0=140+int((1-sl)*-900)
        d.rounded_rectangle((x0,y,x0+800,y+118),30,fill=(255,255,255,30) if False else (34,28,74))
        d.rounded_rectangle((x0+40,y+46,x0+40+[380,300,440,340,260][k],y+72),13,fill=(80,70,130))
        on=1-ease((lt-0.9-k*0.35)/0.2); toggle(d,x0+800-150,y+59,on)
    return im

def outro_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    d.text((W//2,240),"YOUR CHECKLIST",font=ib(76),fill=LIME,anchor="ms")
    for k,it in enumerate(ITEMS):
        y=360+k*150; a=ease((lt-k*0.15)/0.35)
        d.rounded_rectangle((70,y,W-70,y+120),30,fill=(34,28,74))
        d.text((110,y+60),f"#{it['n']}",font=anton(70),fill=LIME,anchor="lm")
        d.text((230,y+60),it["title"],font=fit(it["title"],ibo,42,W-430),fill=WHITE,anchor="lm")
        if a>0:
            cx,cy=W-140,y+60; d.ellipse((cx-34,cy-34,cx+34,cy+34),fill=CORAL)
            pts=[(cx-16,cy+2),(cx-4,cy+15),(cx+18,cy-14)]
            if a<0.5: pts=[pts[0],lerp(pts[0],pts[1],a*2)]
            else: pts=[pts[0],pts[1],lerp(pts[1],pts[2],(a-0.5)*2)]
            d.line(pts,fill=WHITE,width=9,joint="curve")
    b=ease((lt-0.9)/0.4); y0=1180+int((1-b)*80)
    if b>0:
        d.rounded_rectangle((70,y0,W-70,y0+330),40,fill=LIME)
        d.text((W//2,y0+110),"Which one did you",font=ib(70),fill=INK,anchor="mm")
        d.text((W//2,y0+200),"not know?",font=ib(70),fill=INK,anchor="mm")
        d.text((W//2,y0+280),"Comment below",font=ibo(44),fill=(120,20,50),anchor="mm")
    return im

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st; kind=segs[k][0]
    if kind=="hook": im=hook_frame(lt,dur,t)
    elif kind=="outro": im=outro_frame(lt,dur,t)
    else: im=item_frame(k-1,lt,dur,t)
    # quick crossfade in at segment start
    return im.convert("RGB")

if len(sys.argv)>1 and sys.argv[1]=="preview":
    for tt_ in [float(x) for x in sys.argv[2:]]: frame(tt_).save(f"{O}/prev_{tt_:.1f}.png")
    print("TOT",TOT,[round(b[0],2) for b in bounds]); sys.exit()

N=int(TOT*FPS)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
prev=None; prevk=0
for fi in range(N):
    t=fi/FPS; im=frame(t)
    k=next(i for i,(s,e) in enumerate(bounds) if t<e or i==len(bounds)-1)
    if k!=prevk and prev is not None: pass
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
# thumbnail
th=hook_frame(3.0,4,1.0).convert("RGB"); th.save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
