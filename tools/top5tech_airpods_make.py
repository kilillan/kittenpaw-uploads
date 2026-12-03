import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 AirPods settings most people never touch. Lilac-to-sky gradient, navy ink + coral + mint,
# Montserrat headlines / Source Sans 3 body, centered phone with a pop-out magnifier on the key row,
# typewriter path pill at the bottom, iris (circle) transitions, floating sound-wave rings.
B="/home/claude/tts"; O=f"{B}/top5_airpods"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
MON="/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
SS3="/usr/share/fonts/truetype/google-fonts/ofl/sourcesans3/SourceSans3[wght].ttf"
_fc={}
def _f(path,s,wg):
    k=(path,s,wg)
    if k not in _fc:
        f=ImageFont.truetype(path,s)
        try: f.set_variation_by_axes([wg])
        except Exception: pass
        _fc[k]=f
    return _fc[k]
def mb(s): return _f(MON,s,900)
def me(s): return _f(MON,s,800)
def sb(s): return _f(SS3,s,700)
def sm(s): return _f(SS3,s,500)
TOP=(196,176,255); BOT=(150,214,255); INK=(22,28,66); CORAL=(255,96,92); MINT=(70,220,170); WHITE=(255,255,255)
SCR=(244,244,248); TXT=(24,24,32); SUBT=(128,128,140); BLUE=(10,122,255); GREEN=(52,199,89)

ITEMS=[
 dict(n=5,title="Personalized Volume",path=["Settings","Your AirPods","Personalized Volume"],screen="Your AirPods",
  rows=["Noise Control","Personalized Volume","Conversation Awareness","Automatic Ear Detection"],hit=1,kind="toggle",
  why="Volume that adapts to your surroundings",
  say="Five. Personalized Volume. Tap your AirPods name in Settings and switch it on. It tunes the volume to your surroundings over time."),
 dict(n=4,title="Conversation Awareness",path=["Settings","Your AirPods","Conversation Awareness"],screen="Your AirPods",
  rows=["Personalized Volume","Conversation Awareness","Automatic Ear Detection","Microphone"],hit=1,kind="toggle",
  why="Music dips when you start talking",
  say="Four. Conversation Awareness. Start talking to someone and your music drops, so you actually hear them."),
 dict(n=3,title="Press and Hold",path=["Settings","Your AirPods","Press and Hold AirPods"],screen="Press and Hold",
  rows=[("Left","Siri"),("Right","Noise Control")],hit=0,kind="value",
  why="A different shortcut on each earbud",
  say="Three. Press and Hold. Give each earbud its own job, like Siri on the left and noise control on the right."),
 dict(n=2,title="Camera Remote",path=["Settings","Your AirPods","Camera Remote"],screen="Camera Remote",
  rows=["Off","Press Once","Press and Hold"],hit=1,kind="radio",
  why="Click the stem, take the photo",
  say="Two. Camera Remote. Pick Press Once, then click the stem and your iPhone snaps the shot. Great for group photos."),
 dict(n=1,title="Pause When Asleep",path=["Settings","Your AirPods","Pause Media When Falling Asleep"],screen="Your AirPods",
  rows=["Automatic Ear Detection","Pause Media When Falling Asleep","Enable Charging Case Sounds"],hit=1,kind="toggle",
  why="Doze off and playback stops",
  say="And number one. Pause Media When Falling Asleep. Drift off mid podcast and it stops right where you left it."),
]
HOOK_SAY="Five AirPods settings most people never touch. The last one is perfect for bedtime."
OUT_SAY="Which one did you not know? Tell me in the comments."

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="am_michael",speed=1.3,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.3)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.2,0.3))
segs.append(("outro",None,say(OUT_SAY),0.2,1.8))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
# music: lo-fi electric-piano chords + soft kick/rim, 84 bpm
BPM=84; bt=60/BPM; mus=np.zeros_like(v)
CH=[[261.63,329.63,392.0,493.88],[220.0,261.63,329.63,392.0],[174.61,220.0,261.63,329.63],[196.0,246.94,293.66,349.23]]
bar=int(4*bt*SR); xb=np.arange(bar)/SR
for i in range(int(TOT/(4*bt))+1):
    a0=i*bar; a1=min(len(v),a0+bar)
    if a0>=len(v): break
    ch=CH[i%4]; note=np.zeros(bar)
    for f in ch: note+=np.sin(2*np.pi*f*xb)*(1+0.3*np.sin(2*np.pi*f*2*xb))*np.exp(-xb*0.9)
    note*=0.12*(1+0.15*np.sin(2*np.pi*4.5*xb)); mus[a0:a1]+=note[:a1-a0]
nb=int(bt*SR); x=np.arange(nb)/SR
for i in range(int(TOT/bt)+1):
    a0=i*nb; a1=min(len(v),a0+nb)
    if a0>=len(v): break
    if i%4 in (0,2):
        k=np.sin(2*np.pi*(50+70*np.exp(-x*30))*x)*np.exp(-x*9); mus[a0:a1]+=k[:a1-a0]*0.5
    else:
        r=np.random.default_rng(i).normal(0,1,nb)*np.exp(-x*60); mus[a0:a1]+=r[:a1-a0]*0.1
mus*=10**(-27/20)
FLIP=[]
for (st,en),(kind,it,_,_,_) in zip(bounds,segs):
    if kind=="item": FLIP.append(st+(en-st)*0.5)
fx=np.zeros_like(v)
for f in FLIP:
    i0=int(f*SR); m=int(0.14*SR); xx=np.arange(m)/SR
    fx[i0:i0+m]+=(np.sin(2*np.pi*1320*xx)+0.5*np.sin(2*np.pi*1980*xx))*np.exp(-xx*30)*0.08
for st,_ in bounds[1:]:
    i0=int(st*SR); m=int(0.35*SR); xx=np.arange(m)/SR
    fx[i0:i0+m]+=np.random.default_rng(int(st*10)).normal(0,1,m)*np.sin(np.pi*xx/0.35)*0.05
env=np.minimum(1,np.minimum(tt/0.5,(tt[-1]-tt)/1.2))
mx=v*0.95+mus*env+fx; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- visuals ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def eio(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def back(x):
    x=max(0,min(1,x)); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def lerp(a,b,x): return tuple(int(a[i]+(b[i]-a[i])*x) for i in range(len(a)))
_dd=ImageDraw.Draw(Image.new("RGB",(1,1)))
def tw(s,f): return _dd.textlength(s,font=f)
def fit(s,ff,size,maxw):
    while size>18 and tw(s,ff(size))>maxw: size-=2
    return ff(size)
def wrap(s,ff,size,maxw,maxlines=2):
    while True:
        f=ff(size); lines=[""]
        for w_ in s.split():
            c=(lines[-1]+" "+w_).strip()
            if tw(c,f)<=maxw: lines[-1]=c
            else: lines.append(w_)
        if len(lines)<=maxlines or size<28: return f,lines
        size-=4

base=Image.new("RGB",(W,H)); bd=ImageDraw.Draw(base)
for y in range(H): bd.line([(0,y),(W,y)],fill=lerp(TOP,BOT,y/H))
base=base.convert("RGBA")
def background(t):
    im=base.copy(); lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    # sound-wave rings expanding from two drifting centers
    for cx,cy,ph in ((180+40*math.sin(t*0.4),1500,0.0),(930,380+50*math.cos(t*0.35),0.5)):
        for k in range(5):
            r=((t*0.35+ph+k/5)%1.0)*700
            al=int(70*(1-r/700))
            d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=WHITE+(al,),width=4)
    # soft floating dots
    for k in range(14):
        x=(k*173+t*18*(1+k%3))%W; y=(k*311-t*26*(1+k%2))%H
        d.ellipse((x-6,y-6,x+6,y+6),fill=WHITE+(90,))
    im.alpha_composite(lay); return im

PW,PH=700,860
def phone(it,on,pulse):
    im=Image.new("RGBA",(PW+60,PH+60),(0,0,0,0)); d=ImageDraw.Draw(im)
    sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((34,46,PW+34,PH+60),80,fill=(40,30,90,110)); sh=sh.filter(ImageFilter.GaussianBlur(18)); im.alpha_composite(sh)
    d.rounded_rectangle((30,30,PW+30,PH+80),80,fill=(30,30,38)); d.rounded_rectangle((44,44,PW+16,PH+80),68,fill=SCR)
    d.rounded_rectangle((30+PW//2-80,62,30+PW//2+80,104),21,fill=(16,16,20))
    d.text((96,84),"9:41",font=sb(30),fill=TXT,anchor="lm")
    d.rounded_rectangle((PW-60,72,PW-14,96),7,outline=TXT,width=3); d.rectangle((PW-56,76,PW-30,92),fill=TXT)
    d.text((80,170),"‹ Back",font=sm(32),fill=BLUE,anchor="lm")
    d.text((80,250),it["screen"],font=fit(it["screen"],me,54,PW-120),fill=TXT,anchor="lm")
    rows=it["rows"]; n=len(rows); RH=112; y=320
    d.rounded_rectangle((66,y,PW-6,y+n*RH),30,fill=WHITE)
    hy=None
    for r,row in enumerate(rows):
        ry=y+r*RH; cy=ry+RH//2; hit=r==it["hit"]
        if hit: hy=cy
        if r: d.line([(100,ry),(PW-6,ry)],fill=(228,228,234),width=2)
        if it["kind"]=="value":
            name,val=row
            d.text((100,cy),name,font=sb(36) if hit else sm(34),fill=TXT,anchor="lm")
            d.text((PW-60,cy),val+"  ›",font=sm(32),fill=SUBT,anchor="rm")
            continue
        name=row
        if it["kind"]=="radio":
            sel=(r==it["hit"]) if on>0.5 else (r==0)
            d.text((100,cy),name,font=sb(36) if hit else sm(34),fill=TXT,anchor="lm")
            if sel: d.text((PW-60,cy),"✓",font=sb(44),fill=BLUE,anchor="rm")
            continue
        fnt=fit(name,sb if hit else sm,36 if hit else 33,PW-280)
        d.text((100,cy),name,font=fnt,fill=TXT if hit else SUBT,anchor="lm")
        if name=="Noise Control" or name=="Microphone":
            d.text((PW-56,cy),"›",font=sm(40),fill=SUBT,anchor="rm"); continue
        s_on=on if hit else 0.0
        sx=PW-140
        d.rounded_rectangle((sx,cy-25,sx+90,cy+25),25,fill=lerp((214,214,222),GREEN,s_on))
        kx=sx+4+int(40*s_on); d.ellipse((kx,cy-21,kx+42,cy+21),fill=WHITE)
    d.text((84,y+n*RH+50),"Mockup for illustration",font=sm(24),fill=(150,150,162),anchor="lm")
    if pulse>0:
        lay=Image.new("RGBA",im.size,(0,0,0,0)); ld=ImageDraw.Draw(lay); g=int(5*math.sin(pulse*7))
        ld.rounded_rectangle((58-g,hy-RH//2-4-g,PW+2+g,hy+RH//2+4+g),32,outline=CORAL+(235,),width=8)
        im.alpha_composite(lay)
    return im,hy,RH

def iris(im,lt,prev=None):
    # circle grows from center revealing the new scene over a navy fill
    if lt>0.4: return im
    r=ease(lt/0.4)*1150
    mask=Image.new("L",(W,H),0); ImageDraw.Draw(mask).ellipse((W/2-r,H/2-r,W/2+r,H/2+r),fill=255)
    bgc=Image.new("RGBA",(W,H),INK+(255,))
    bgc.paste(im,(0,0),mask); return bgc

def path_pill(im,path,prog,y0):
    s=" › ".join(path); n=max(1,int(len(s)*prog))
    shown=s[:n]
    f,lines=wrap(s,sb,46,W-200,2)
    # typewriter over the wrapped lines
    d=ImageDraw.Draw(im); h=len(lines)*(f.size+14)+50
    d.rounded_rectangle((60,y0,W-60,y0+h),34,fill=WHITE)
    d.rounded_rectangle((60,y0,82,y0+h),11,fill=CORAL)
    y=y0+25; used=0
    for ln in lines:
        seg=shown[used:used+len(ln)]; used+=len(ln)+1
        if seg:
            # last crumb in coral
            last=path[-1]
            d.text((110,y),seg,font=f,fill=INK,anchor="lt")
        y+=f.size+14
    if prog<1 and int(prog*40)%2==0:
        pass
    return y0+h

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; im=background(t); d=ImageDraw.Draw(im)
    flip=dur*0.5; a=ease(lt/0.45)
    # number badge + title
    cx,cy=150,210; r=int(88*back(lt/0.5))
    if r>0:
        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=INK); d.text((cx,cy+4),str(it["n"]),font=mb(max(10,int(r*1.3))),fill=MINT,anchor="mm")
    f,ls=wrap(it["title"],mb,72,W-320,2); y=210-(len(ls)*(f.size+8))//2
    for ln in ls: d.text((270+int((1-a)*120),y),ln,font=f,fill=INK,anchor="lt"); y+=f.size+8
    # phone, bobbing, slides up from bottom
    on=ease((lt-flip)/0.25); pulse=(lt-flip*0.7) if lt>flip*0.7 else 0
    ph,hy,RH=phone(it,on,pulse)
    s_in=ease((lt-0.1)/0.55); z=0.92+0.03*(lt/dur)
    phs=ph.resize((int(ph.width*z),int(ph.height*z)),Image.LANCZOS)
    px=(W-phs.width)//2; py=380+int((1-s_in)*900)+int(8*math.sin(t*1.6))
    im.alpha_composite(phs,(px,py))
    # magnifier pop-out of the key row after flip
    m=back((lt-flip-0.15)/0.45)
    if m>0.02:
        rx0=int(56*z); rx1=int((PW+6)*z); ry0=int((hy-RH//2-6)*z); ry1=int((hy+RH//2+6)*z)
        crop=phs.crop((rx0,ry0,rx1,ry1)); sc=1.0+0.25*m
        crop=crop.resize((max(1,int(crop.width*sc)),max(1,int(crop.height*sc))),Image.LANCZOS)
        cxm=px+(rx0+rx1)//2; cym=py+(ry0+ry1)//2+int(14*m)
        lay=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
        bx0=cxm-crop.width//2-10; by0=cym-crop.height//2-10
        ld.rounded_rectangle((bx0+6,by0+16,bx0+crop.width+26,by0+crop.height+36),40,fill=(30,20,80,90))
        lay=lay.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(lay)
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((bx0,by0,bx0+crop.width+20,by0+crop.height+20),40,fill=WHITE,outline=CORAL,width=6)
        im.alpha_composite(crop,(bx0+10,by0+10))
    d=ImageDraw.Draw(im)
    # path pill, typewriter
    yb=path_pill(im,it["path"],min(1,max(0,(lt-0.3)/(dur*0.4))),1340)
    # why line
    b=ease((lt-flip)/0.4)
    if b>0:
        f2=fit(it["why"],me,50,W-160)
        lay=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
        ld.rounded_rectangle((60,yb+30,W-60,yb+150),60,fill=INK+(int(255*b),))
        ld.text((W//2,yb+90),it["why"],font=f2,fill=MINT+(int(255*b),),anchor="mm")
        im.alpha_composite(lay,(0,int((1-b)*40)))
    # progress bars at very top
    d=ImageDraw.Draw(im)
    for k in range(5):
        x0=60+k*196; d.rounded_rectangle((x0,60,x0+180,72),6,fill=(255,255,255,0) if False else (255,255,255))
        fillw=180 if k<i else (int(180*min(1,lt/dur)) if k==i else 0)
        if fillw>0: d.rounded_rectangle((x0,60,x0+fillw,72),6,fill=CORAL)
    return iris(im,lt)

def earbud(d,cx,cy,s,flip=False):
    sg=-1 if flip else 1
    d.ellipse((cx-60*s,cy-60*s,cx+60*s,cy+60*s),fill=WHITE)
    d.rounded_rectangle((cx-22*s+sg*10*s,cy,cx+22*s+sg*10*s,cy+210*s),22*s,fill=WHITE)
    d.ellipse((cx-26*s-sg*30*s,cy-26*s,cx+26*s-sg*30*s,cy+26*s),fill=(70,70,84))

def hook_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    a=back(lt/0.4)
    f5=mb(int(560*max(0.3,a))); d.text((W//2,520),"5",font=f5,fill=INK,anchor="mm")
    # two generic earbuds orbiting the 5
    for k in range(2):
        ang=t*1.3+k*math.pi; ex=W//2+int(330*math.cos(ang)); ey=470+int(120*math.sin(ang))
        earbud(d,ex,ey,0.75,flip=k==1)
    d=ImageDraw.Draw(im)
    d.text((W//2,900),"AIRPODS SETTINGS",font=fit("AIRPODS SETTINGS",mb,96,W-100),fill=CORAL,anchor="mm")
    d.text((W//2,1040),"most people",font=me(84),fill=INK,anchor="mm")
    d.text((W//2,1150),"NEVER TOUCH",font=mb(118),fill=INK,anchor="mm")
    # toggles flicking on
    for k in range(3):
        x=W//2-250+k*180; on=ease((lt-0.5-k*0.25)/0.2); cy=1340
        d.rounded_rectangle((x,cy-42,x+140,cy+42),42,fill=lerp((255,255,255),GREEN,on))
        kx=x+6+int(56*on); d.ellipse((kx,cy-36,kx+72,cy+36),fill=WHITE if on>0.5 else (210,210,220))
    b=ease((lt-0.8)/0.4)
    if b>0:
        d.rounded_rectangle((W//2-340,1480+int((1-b)*60),W//2+340,1590+int((1-b)*60)),55,fill=INK)
        d.text((W//2,1535+int((1-b)*60)),"#1 is made for bedtime",font=me(50),fill=MINT,anchor="mm")
    d.text((W//2,1700),"AirPods 4, AirPods Pro 2 and newer",font=sm(38),fill=INK,anchor="mm")
    return im

def outro_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    d.text((W//2,170),"YOUR 5",font=mb(110),fill=INK,anchor="mm")
    d.text((W//2,290),"AirPods upgrades",font=me(68),fill=CORAL,anchor="mm")
    for k,it in enumerate(ITEMS):
        y=410+k*128; a=ease((lt-k*0.1)/0.35)
        if a<=0: continue
        w=int((W-120)*a)
        d.rounded_rectangle((60,y,60+w,y+108),54,fill=WHITE)
        if a>0.6:
            d.ellipse((76,y+12,160,y+96),fill=INK); d.text((118,y+56),str(it["n"]),font=mb(46),fill=MINT,anchor="mm")
            d.text((190,y+54),it["title"],font=fit(it["title"],sb,48,W-300),fill=INK,anchor="lm")
    b=back((lt-0.9)/0.5)
    if b>0.02:
        y0=1110; hgt=int(400*min(1.05,b))
        d.rounded_rectangle((60,y0+(400-hgt)//2,W-60,y0+(400+hgt)//2),60,fill=INK)
        if b>0.8:
            d.text((W//2,y0+120),"Which one did",font=mb(74),fill=WHITE,anchor="mm")
            d.text((W//2,y0+210),"you not know?",font=mb(74),fill=MINT,anchor="mm")
            d.text((W//2,y0+310),"Comment below",font=me(50),fill=CORAL,anchor="mm")
    return im

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st; kind=segs[k][0]
    if kind=="hook": im=hook_frame(lt,dur,t)
    elif kind=="outro": im=iris(outro_frame(lt,dur,t),lt)
    else: im=item_frame(k-1,lt,dur,t)
    return im.convert("RGB")

if len(sys.argv)>1 and sys.argv[1]=="preview":
    print("TOT",TOT,[round(b[0],2) for b in bounds])
    for x_ in sys.argv[2:]: frame(float(x_)).save(f"{O}/prev_{float(x_):.1f}.png")
    sys.exit()

N=int(TOT*FPS)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(N): p.stdin.write(frame(fi/FPS).tobytes())
p.stdin.close(); p.wait()
hook_frame(3.0,4,0.0).convert("RGB").save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
