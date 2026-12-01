import os, sys, math, subprocess, random
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 hidden iPhone features to turn ON. Light "paper" theme, teal ink + tangerine, stepper path.
B="/home/claude/tts"; O=f"{B}/top5_hidden"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
AB="/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
DM="/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf"
_fc={}
def ab(s): return ImageFont.truetype(AB,s)
def dm(s,w=500):
    k=(s,w)
    if k not in _fc:
        f=ImageFont.truetype(DM,s)
        try: f.set_variation_by_axes([min(max(s,9),40),w])
        except Exception: pass
        _fc[k]=f
    return _fc[k]
PAPER=(245,239,228); PAPER2=(236,226,208); INK=(14,59,67); TANG=(255,107,44); MINT=(48,199,120); SOFT=(200,188,168)
WHITE=(255,255,255); GRAY=(170,170,178); SCR=(246,246,249)

ITEMS=[
 dict(n=5,title="Music Haptics",path=["Settings","Accessibility","Music Haptics"],kind="toggle",row="Music Haptics",rowpos=0,
  say="Five. Music Haptics, right in Accessibility. Feel your songs as taps and vibrations."),
 dict(n=4,title="Background Sounds",path=["Settings","Accessibility","Audio & Visual","Background Sounds"],kind="toggle",row="Background Sounds",rowpos=0,
  say="Four. Background Sounds, under Audio and Visual. Rain or ocean noise, no extra app."),
 dict(n=3,title="Vehicle Motion Cues",path=["Settings","Accessibility","Motion","Vehicle Motion Cues"],kind="chev",row="Vehicle Motion Cues",rowpos=3,
  say="Three. Vehicle Motion Cues, under Motion. Moving dots help cut car sickness while you scroll."),
 dict(n=2,title="Sound Recognition",path=["Settings","Accessibility","Sound & Name Recognition","Sound Recognition"],kind="toggle",row="Sound Recognition",rowpos=0,
  say="Two. Sound Recognition. Your iPhone can alert you to a doorbell, a siren, or a crying baby."),
 dict(n=1,title="Back Tap",path=["Settings","Accessibility","Touch","Back Tap"],kind="chev",row="Double Tap",value="Screenshot",rowpos=0,
  say="And number one. Back Tap, under Touch. Double tap the back of your phone to grab a screenshot, or run any shortcut."),
]
HOOK_SAY="Five hidden iPhone features to turn on today. Number one feels like magic."
OUT_SAY="Which one did you not know? Comment below."

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="am_michael",speed=1.28,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.2)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.12,0.28))
segs.append(("outro",None,say(OUT_SAY),0.1,1.8))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
# music: bright pluck arpeggio in D major, 112 bpm eighths, soft kick on beats
BPM=112; step=60/BPM/2
prog=[(293.66,369.99,440,587.33),(246.94,293.66,369.99,493.88),(196,246.94,293.66,392),(220,277.18,329.63,440)]
mus=np.zeros_like(v); n=int(step*SR); x=np.arange(n)/SR
for i in range(int(TOT/step)+1):
    ch=prog[(i//8)%4]; f=ch[[0,1,2,3,2,1,2,3][i%8]]
    note=(np.sin(2*np.pi*f*x)+0.3*np.sin(2*np.pi*2*f*x))*np.exp(-x*9)
    a0=int(i*step*SR); a1=min(len(v),a0+n); mus[a0:a1]+=note[:a1-a0]*0.5
    if i%2==0:
        k=np.sin(2*np.pi*(60+80*np.exp(-x*30))*x)*np.exp(-x*18); mus[a0:a1]+=k[:a1-a0]*0.6
mus*=10**(-30/20)
FLIP=[]
for (st,en),(kind,it,_,_,_) in zip(bounds,segs):
    if kind=="item": FLIP.append(st+(en-st)*0.6)
clk=np.zeros_like(v)
for f in FLIP:
    i0=int(f*SR); m=int(0.06*SR); xx=np.arange(m)/SR
    clk[i0:i0+m]+=(np.sin(2*np.pi*1320*xx)+np.sin(2*np.pi*1980*xx))*np.exp(-xx*70)*0.13
for st,_ in bounds[1:]:  # whoosh at each wipe
    i0=int(st*SR); m=int(0.3*SR); xx=np.arange(m)/SR
    noise=np.random.default_rng(int(st*100)).normal(0,1,m)
    clk[i0:i0+m]+=noise*np.sin(np.pi*xx/0.3)*0.035
env=np.minimum(1,np.minimum(tt/0.6,(tt[-1]-tt)/1.2))
mx=v*0.95+mus*env+clk; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- visuals ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def eio(x): x=max(0,min(1,x)); return x*x*(3-2*x)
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

base=Image.new("RGB",(W,H),PAPER); bd=ImageDraw.Draw(base)
for y in range(H): bd.line([(0,y),(W,y)],fill=lerp(PAPER,PAPER2,(y/H)**1.6))
base=base.convert("RGBA")
random.seed(27)
SHAPES=[(random.choice(["ring","dot","plus"]),random.uniform(0,W),random.uniform(0,H),random.uniform(14,46),random.uniform(0,6.28),random.choice([TANG,INK,MINT])) for _ in range(16)]
def background(t):
    im=base.copy(); lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    # slow diagonal grid drift
    off=int(t*18)%90
    for gx in range(-H,W+H,90):
        d.line([(gx+off,0),(gx+off+H*0.35,H)],fill=INK+(10,),width=2)
    for kind,x,y,r,ph,col in SHAPES:
        px=x+30*math.sin(t*0.5+ph); py=(y-t*22)%(H+200)-100
        if kind=="ring": d.ellipse((px-r,py-r,px+r,py+r),outline=col+(50,),width=5)
        elif kind=="dot": d.ellipse((px-r/3,py-r/3,px+r/3,py+r/3),fill=col+(55,))
        else:
            d.line([(px-r/2,py),(px+r/2,py)],fill=col+(55,),width=6); d.line([(px,py-r/2),(px,py+r/2)],fill=col+(55,),width=6)
    im.alpha_composite(lay); return im

PW,PH=620,980
def phone(it):
    im=Image.new("RGBA",(PW+80,PH+80),(0,0,0,0)); d=ImageDraw.Draw(im)
    sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((40,58,PW+40,PH+58),84,fill=(60,40,20,90)); sh=sh.filter(ImageFilter.GaussianBlur(20)); im.alpha_composite(sh)
    d.rounded_rectangle((40,40,PW+40,PH+40),84,fill=INK); d.rounded_rectangle((54,54,PW+26,PH+26),72,fill=SCR)
    d.rounded_rectangle((40+PW//2-80,72,40+PW//2+80,114),21,fill=(10,30,36))
    d.text((100,154),"9:41",font=dm(27,700),fill=(20,20,30),anchor="lm")
    back=it["path"][-2]
    d.text((92,222),"‹ "+back,font=fit("‹ "+back,lambda s:dm(s,500),30,520),fill=(10,122,255),anchor="lm")
    scr=it["path"][-1]
    f,lines=wrap(scr,lambda s:dm(s,800),54,540,2); y=296
    for ln in lines: d.text((92,y),ln,font=f,fill=(20,20,30),anchor="lm"); y+=f.size+8
    y+=36; nrows=5; RH=104
    d.rounded_rectangle((78,y,PW+2,y+nrows*RH),26,fill=WHITE)
    hit=None
    for r in range(nrows):
        ry=y+r*RH; cy=ry+RH//2
        if r: d.line([(106,ry),(PW+2,ry)],fill=(228,228,234),width=2)
        if r==it["rowpos"]: hit=cy
        else:
            ww=[280,200,250,320,190][r]; d.rounded_rectangle((110,cy-10,110+ww,cy+10),10,fill=(218,218,226))
            if it["kind"]=="toggle" and r!=it["rowpos"] and r>2: d.rounded_rectangle((PW-80,cy-9,PW-40,cy+9),9,fill=(226,226,232))
    f2=fit(it["row"],lambda s:dm(s,600),32,PW-300)
    d.text((110,hit),it["row"],font=f2,fill=(20,20,30),anchor="lm")
    if it["kind"]=="chev":
        val=it.get("value","")
        d.text((PW-28,hit),"›",font=dm(44,500),fill=(190,190,198),anchor="rm")
        if val: d.text((PW-62,hit),val,font=dm(28,500),fill=(140,140,150),anchor="rm")
    d.text((92,y+nrows*RH+40),"Illustration, not a real screenshot",font=dm(21,500),fill=(160,160,170),anchor="lm")
    return im,hit
PHONES=[phone(it) for it in ITEMS]

def toggle(d,x,cy,on):
    w,h=100,60; d.rounded_rectangle((x,cy-h//2,x+w,cy+h//2),h//2,fill=lerp((210,210,216),MINT,on))
    kx=x+4+int((w-h)*on); d.ellipse((kx,cy-h//2+4,kx+h-8,cy+h//2-4),fill=WHITE)

def stepper(im,path,prog,x0,y0):
    d=ImageDraw.Draw(im); RH=82; n=len(path)
    for i,p in enumerate(path):
        a=max(0,min(1,prog*n-i))
        if a<=0: break
        y=y0+i*RH; last=i==n-1
        if i>0: d.line([(x0+22,y-RH+34),(x0+22,y-RH+34+int((RH-12)*ease(a*2)))],fill=INK,width=5)
        r=int(18*ease(a*1.5)) if not last else int(22*ease(a*1.5))
        d.ellipse((x0+22-r,y+22-r,x0+22+r,y+22+r),fill=TANG if last else INK)
        # typewriter text
        k=int(len(p)*ease(a*1.4)); txt=p[:k]
        f=dm(44,800) if last else dm(40,600)
        f=fit(p,(lambda s:dm(s,800)) if last else (lambda s:dm(s,600)),44 if last else 40,W-x0-120)
        if last and k:
            bw=tw(txt,f)+36; d.rounded_rectangle((x0+60,y-8,x0+60+bw,y+52),16,fill=TANG); d.text((x0+78,y+22),txt,font=f,fill=WHITE,anchor="lm")
        else: d.text((x0+66,y+22),txt,font=f,fill=INK,anchor="lm")

def wipe(im,lt):
    if lt>0.32: return im
    p=eio(lt/0.32); lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    x=int(-400+(W+800)*p); d.polygon([(x-260,0),(x+140,0),(x-40,H),(x-440,H)],fill=TANG+(255,))
    d.polygon([(x+140,0),(x+200,0),(x+20,H),(x-40,H)],fill=INK+(255,))
    im.alpha_composite(lay); return im

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; im=background(t); d=ImageDraw.Draw(im)
    a=ease(lt/0.45)
    # number badge (rotated tile) top-right
    tile=Image.new("RGBA",(250,250),(0,0,0,0)); td=ImageDraw.Draw(tile)
    td.rounded_rectangle((15,15,235,235),48,fill=TANG); td.text((125,132),str(it["n"]),font=ab(170),fill=WHITE,anchor="mm")
    tile=tile.rotate(8*math.sin(t*1.6)+(1-a)*40,expand=True,resample=Image.BICUBIC)
    sc=0.4+0.6*a; tile=tile.resize((max(1,int(tile.width*sc)),max(1,int(tile.height*sc))))
    im.alpha_composite(tile,(W-60-tile.width//2-125,250-tile.height//2)); d=ImageDraw.Draw(im)
    d.text((70,150),"HIDDEN FEATURE",font=dm(30,700),fill=TANG,anchor="lm")
    f,ls=wrap(it["title"],ab,80,W-400,2); y=200
    for ln in ls: d.text((70-int((1-a)*60),y),ln,font=f,fill=INK,anchor="lt"); y+=f.size+14
    d.text((70,y+18),"TURN IT ON",font=dm(30,800),fill=MINT if lt>dur*0.6 else SOFT,anchor="lt")
    # phone slides in from the right with a slight tilt, gentle float
    ph,hy=PHONES[i]; s_in=ease((lt-0.1)/0.55)
    rot=(1-s_in)*-9+1.2*math.sin(t*1.3)
    phr=ph.rotate(rot,expand=True,resample=Image.BICUBIC)
    px=(W-phr.width)//2+int((1-s_in)*900); py=400+int(6*math.sin(t*2))-(phr.height-ph.height)//2
    # zoom toward highlighted row near the flip
    flip=dur*0.6
    im.alpha_composite(phr,(px,py)); d=ImageDraw.Draw(im)
    gy=py+(phr.height-ph.height)//2+hy; tx=px+(phr.width-ph.width)//2+PW-120
    on=ease((lt-flip)/0.25)
    if lt>flip*0.5:
        pu=(math.sin((lt-flip*0.5)*7)+1)/2
        lay=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
        x0=px+(phr.width-ph.width)//2+80; ld.rounded_rectangle((x0-10,gy-62-int(pu*6),x0+PW-50,gy+62+int(pu*6)),30,outline=TANG+(int(140+pu*115),),width=7)
        im.alpha_composite(lay); d=ImageDraw.Draw(im)
    if it["kind"]=="toggle": toggle(d,tx,gy,on)
    if lt>flip:  # tap ripple
        r=ease((lt-flip)/0.5); rr=int(30+90*r)
        lay=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(lay).ellipse((tx+50-rr,gy-rr,tx+50+rr,gy+rr),outline=INK+(int(200*(1-r)),),width=6)
        im.alpha_composite(lay); d=ImageDraw.Draw(im)
    # path stepper card
    cy0=1380; d.rounded_rectangle((50,cy0,W-50,cy0+390),36,fill=WHITE+(235,))
    d.text((90,cy0+44),"TAP PATH",font=dm(26,800),fill=SOFT,anchor="lm")
    stepper(im,it["path"],min(1,max(0,(lt-0.25)/(dur*0.5))),90,cy0+82)
    # progress bar on the left edge
    d=ImageDraw.Draw(im)
    for k in range(5):
        y=560+k*90; d.rounded_rectangle((18,y,30,y+64),6,fill=TANG if k==i else (INK if k<i else SOFT))
    return wipe(im,lt)

def hook_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    a=ease(lt/0.3)
    # giant 5 in tangerine tile, everything visible from frame 0
    tile=Image.new("RGBA",(520,520),(0,0,0,0)); td=ImageDraw.Draw(tile)
    td.rounded_rectangle((20,20,500,500),110,fill=TANG); td.text((260,272),"5",font=ab(380),fill=WHITE,anchor="mm")
    tile=tile.rotate(-6+4*math.sin(t*1.5),expand=True,resample=Image.BICUBIC)
    sc=0.85+0.15*a; tile=tile.resize((int(tile.width*sc),int(tile.height*sc)))
    im.alpha_composite(tile,(W//2-tile.width//2,520-tile.height//2)); d=ImageDraw.Draw(im)
    d.text((W//2,900),"HIDDEN iPHONE",font=fit("HIDDEN iPHONE",ab,112,W-110),fill=INK,anchor="ms")
    d.text((W//2,1030),"FEATURES",font=fit("FEATURES",ab,112,W-110),fill=INK,anchor="ms")
    bw=640; bx=W//2-bw//2; d.rounded_rectangle((bx,1080,bx+bw,1180),50,fill=MINT)
    d.text((W//2,1130),"turn these ON today",font=dm(50,800),fill=WHITE,anchor="mm")
    # three toggles flicking on
    for k in range(3):
        x=W//2-230+k*170; on=ease((lt-0.5-k*0.3)/0.2); toggle(d,x,1320,on)
    d.text((W//2,1460),"#1 feels like magic",font=dm(44,700),fill=TANG,anchor="mm")
    return im

def outro_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    d.text((70,200),"YOUR",font=ab(90),fill=INK,anchor="ls"); d.text((70,300),"TURN-ON LIST",font=ab(90),fill=TANG,anchor="ls")
    for k,it in enumerate(ITEMS):
        y=380+k*136; a=ease((lt-k*0.14)/0.35); xo=int((1-a)*-1100)
        d.rounded_rectangle((60+xo,y,W-60+xo,y+112),28,fill=WHITE)
        d.text((100+xo,y+56),str(it["n"]),font=ab(60),fill=TANG,anchor="lm")
        d.text((180+xo,y+56),it["title"],font=fit(it["title"],lambda s:dm(s,700),44,W-420),fill=INK,anchor="lm")
        toggle(d,W-200+xo,y+56,ease((lt-0.3-k*0.14)/0.2))
    b=ease((lt-0.8)/0.4); y0=1130+int((1-b)*120)
    if b>0:
        d.rounded_rectangle((60,y0,W-60,y0+360),44,fill=INK)
        d.text((W//2,y0+110),"Which one did you",font=ab(64),fill=WHITE,anchor="mm")
        d.text((W//2,y0+200),"not know?",font=ab(64),fill=TANG,anchor="mm")
        d.text((W//2,y0+290),"Comment below",font=dm(46,700),fill=(200,230,225),anchor="mm")
    return im

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st; kind=segs[k][0]
    if kind=="hook": im=hook_frame(lt,dur,t)
    elif kind=="outro": im=wipe(outro_frame(lt,dur,t),lt)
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
hook_frame(3.0,4,1.0).convert("RGB").save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
