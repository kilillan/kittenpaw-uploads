import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
# Top5tech: 5 iPhone storage fixes. "Moving day" theme: kraft cardboard with drifting taped boxes, black marker ink,
# safety yellow + cobalt blue + tomato. Montserrat Black headlines, Open Sans body, Anonymous Pro on the labels.
# Layout: storage meter that frees up across the whole video on top, yellow number crate + title under it, phone in
# the middle, menu path as lines on a white shipping label at the bottom. Transition: packing-tape strips slap across.
# Music: walking synth bass + finger snaps + muted organ chops. Count-down #5 -> #1. Voice af_bella.
B="/home/claude/tts"; O=f"{B}/top5_storage"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
GF="/usr/share/fonts/truetype/google-fonts/ofl"
def _find(d):
    fs=sorted(f for f in os.listdir(f"{GF}/{d}") if f.endswith(".ttf") and "italic" not in f.lower())
    for f in fs:
        if "Bold" in f: return f"{GF}/{d}/{f}"
    return f"{GF}/{d}/{fs[0]}"
MON=_find("montserrat"); OPS=_find("opensans"); ANO=_find("anonymouspro")
_fc={}
def _f(p,s,w):
    k=(p,s,w)
    if k not in _fc:
        f=ImageFont.truetype(p,s)
        try:
            vals=[w if a.get("name") in (b"Weight","Weight") else a["default"] for a in f.get_variation_axes()]
            f.set_variation_by_axes(vals)
        except Exception: pass
        _fc[k]=f
    return _fc[k]
def hd(s): return _f(MON,s,900)
def bb(s): return _f(OPS,s,800)
def bm(s): return _f(OPS,s,600)
def mo(s): return _f(ANO,s,700)
KRAFT=(190,146,98); KRAFT2=(168,124,78); KRAFT3=(214,174,124); TAPE=(232,206,150); INK=(28,22,18); WHITE=(255,255,255)
YEL=(255,206,26); BLUE=(30,86,214); RED=(232,70,52); GREEN=(40,176,92); GREY=(122,122,128); BG=(242,242,247); LINE=(214,214,220)

ITEMS=[
 dict(n=5,title="Shoot smaller",sub="New photos take less room",
  path=["Settings","Camera","Formats","High Efficiency"],
  say="Five. Smaller new photos. Settings, Camera, Formats, High Efficiency."),
 dict(n=4,title="Old chats go",sub="Videos pile up in Messages",
  path=["Settings","Apps","Messages","Keep Messages"],
  say="Four. Old chats hoard videos. Settings, Apps, Messages, Keep Messages, one year. Careful, older ones are deleted."),
 dict(n=3,title="Park idle apps",sub="Your app data stays",
  path=["Settings","Apps","App Store","Offload Unused Apps"],
  say="Three. Settings, Apps, App Store, Offload Unused Apps. Idle apps leave, their data stays."),
 dict(n=2,title="Empty the bin",sub="Deleted is not gone yet",
  path=["Photos","Collections","Recently Deleted","Select, then delete"],
  say="Two. Deleted photos linger thirty days. Photos, Collections, Recently Deleted, and clear it out."),
 dict(n=1,title="Shrink the library",sub="Full size lives in iCloud",
  path=["Settings › your name","iCloud › Photos","iPhone Storage","Optimize iPhone Storage"],
  say="Number one. Settings, your name, i Cloud, Photos, iPhone Storage, Optimize. Full size photos stay in i Cloud, if you have room there."),
]
HOOK_SAY="Five iPhone storage fixes. Number one is for your giant photo library."
OUT_SAY="Which one did you not know? Comment below."
URL="kittenpawtutorials.com/en/iphone-storage-full"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="af_bella",speed=1.24,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.15)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.2,0.2))
segs.append(("outro",None,say(OUT_SAY),0.25,2.7))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
mus=np.zeros_like(v); fx=np.zeros_like(v)
def add(buf,at,sig):
    a0=int(at*SR)
    if a0>=len(buf) or a0<0: return
    a1=min(len(buf),a0+len(sig)); buf[a0:a1]+=sig[:a1-a0]
def tone(f,dur,decay,harm):
    x=np.arange(int(dur*SR))/SR
    s=sum(a*np.sin(2*np.pi*f*h*x) for h,a in harm)
    return s*np.exp(-x*decay)*np.minimum(1,x/0.006)
rng=np.random.default_rng(5)
def snap():
    x=np.arange(int(0.09*SR))/SR
    n=rng.standard_normal(len(x)); n=n-np.convolve(n,np.ones(6)/6,"same")
    return n*np.exp(-x*55)+0.4*np.sin(2*np.pi*1900*x)*np.exp(-x*90)
beat=60/108
WALK=[[98,123.47,146.83,164.81],[130.81,164.81,196,164.81],[110,130.81,164.81,185],[146.83,130.81,110,92.5]]
CHOP=[(392,493.88,587.33),(523.25,659.25,783.99),(440,523.25,659.25),(369.99,440,587.33)]
for bar in range(int(TOT/(beat*4))+1):
    t0=bar*beat*4
    for q,f in enumerate(WALK[bar%4]):
        add(mus,t0+q*beat,tone(f,beat,4,[(1,1),(2,0.45),(3,0.18)])*0.62)
        add(mus,t0+q*beat+beat*0.66,tone(CHOP[bar%4][q%3],0.16,22,[(1,1),(3,0.35),(5,0.15)])*0.22)
    for q in (1,3): add(mus,t0+q*beat,snap()*0.24)
mus*=10**(-19/20)
for k,(st,en) in enumerate(bounds[1:],1):
    n=int(0.2*SR); x=np.arange(n)/SR
    nz=rng.standard_normal(n); nz=nz-np.convolve(nz,np.ones(12)/12,"same")
    add(fx,max(0,st-0.04),nz*np.minimum(1,x/0.02)*np.exp(-x*13)*0.12)  # tape rip
    if segs[k][0]=="item":
        add(fx,st+(en-st)*0.7,tone(880,0.25,14,[(1,1),(2,0.3)])*0.1)
        add(fx,st+(en-st)*0.7+0.09,tone(1318.5,0.3,12,[(1,1)])*0.1)
env=np.minimum(1,np.minimum(tt/0.3,(tt[-1]-tt)/1.5))
mx=v*0.95+mus*env+fx; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- helpers ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x):
    x=max(0,min(1,x)); c=1.8; return 1+(c+1)*(x-1)**3+c*(x-1)**2
_dd=ImageDraw.Draw(Image.new("RGB",(1,1)))
def tw(s,f): return _dd.textlength(s,font=f)
def fit(s,ff,size,maxw):
    while size>16 and tw(s,ff(size))>maxw: size-=2
    return ff(size)

def make_bg():
    w,h=W,H+400
    r=np.random.default_rng(3)
    a=np.zeros((h,w,3),np.float32)+np.array(KRAFT,np.float32)
    a+=r.normal(0,5,(h,w,1))
    a+=(np.sin(np.arange(w)/9.0)*3.5)[None,:,None]  # corrugation
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
PAPER=make_bg()
def box_sprite(s):
    im=Image.new("RGBA",(s+40,s+40),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((20,20,20+s,20+s),14,fill=KRAFT3+(120,),outline=KRAFT2+(220,),width=7)
    d.rectangle((20+s*0.4,20,20+s*0.6,20+s),fill=TAPE+(130,))
    d.line((20,20+s*0.3,20+s,20+s*0.3),fill=KRAFT2+(170,),width=5)
    # up arrows
    for x in (20+s*0.12,20+s*0.24):
        d.line((x,20+s*0.8,x,20+s*0.58),fill=KRAFT2+(230,),width=6)
        d.polygon([(x-13,20+s*0.62),(x,20+s*0.5),(x+13,20+s*0.62)],fill=KRAFT2+(230,))
    return im
BOXES=[(box_sprite(s),x,y,sp,rot) for s,x,y,sp,rot in
       ((230,-60,200,38,-12),(190,880,560,52,10),(260,-90,1000,30,8),(210,860,1250,44,-9),(170,60,1700,60,14),(200,800,1900,36,-6))]
def bg(t):
    oy=int((t*18)%400); im=PAPER.crop((0,oy,W,oy+H))
    for sp,x,y,v_,rot in BOXES:
        s=sp.rotate(rot+5*math.sin(t*0.9+x),resample=Image.BICUBIC,expand=True)
        yy=int((y-t*v_+300)%(H+400))-300
        im.paste(s,(int(x+14*math.sin(t*0.7+y)),yy),s)
    return im

# storage meter: illustrative fill level that drops with every fix
def level(i,p):
    lv=[0.97,0.88,0.79,0.70,0.58,0.38]
    if i<0: return lv[0]
    return lv[i]+(lv[i+1]-lv[i])*ease((p-0.68)/0.18)
def meter(d,fill,t,y=46):
    d.rounded_rectangle((52,y+8,1028,y+158),30,fill=(110,78,46))
    d.rounded_rectangle((44,y,1020,y+150),30,fill=WHITE,outline=INK,width=7)
    d.text((76,y+42),"iPhone Storage",font=bb(38),fill=INK,anchor="lm")
    full=fill>0.9; mid=fill>0.65
    lab="Almost full" if full else ("Getting better" if mid else "Room again")
    col=RED if full else ((222,138,0) if mid else GREEN)
    if not full or int(t*3)%2==0: d.text((988,y+42),lab,font=hd(38),fill=col,anchor="rm")
    x0,x1=76,988; w=(x1-x0)*fill
    d.rounded_rectangle((x0,y+82,x1,y+122),20,fill=(228,228,232))
    parts=[(0.42,BLUE),(0.28,YEL),(0.30,col)]; x=x0
    mask_w=int(w)
    bar=Image.new("RGB",(x1-x0,40),(228,228,232)); bd=ImageDraw.Draw(bar); cx=0
    for frac,c in parts:
        bd.rectangle((cx,0,cx+frac*mask_w,40),fill=c); cx+=frac*mask_w
    return bar,(x0,y+82)
def draw_meter(im,fill,t,y=46):
    d=ImageDraw.Draw(im); bar,pos=meter(d,fill,t,y)
    m=Image.new("L",bar.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,bar.size[0]-1,39),20,fill=255)
    im.paste(bar,pos,m)

def crate(im,n,title,sub,lt,t):
    d=ImageDraw.Draw(im)
    b=back((lt-0.1)/0.4)
    ox=int((1-b)*-420)
    d.rounded_rectangle((56+ox,236,286+ox,466),26,fill=INK)
    d.rounded_rectangle((46+ox,226,276+ox,456),26,fill=YEL,outline=INK,width=8)
    d.text((161+ox,341),f"#{n}",font=hd(120),fill=INK,anchor="mm")
    x2=int((1-ease((lt-0.15)/0.35))*800)
    d.text((316+x2,305),title,font=fit(title,hd,84,720),fill=WHITE,anchor="lm",stroke_width=7,stroke_fill=INK)
    f=fit(sub,bb,44,690); wd=tw(sub,f)
    d.rounded_rectangle((316+x2,376,316+x2+wd+48,446),18,fill=INK)
    d.text((340+x2,411),sub,font=f,fill=WHITE,anchor="lm")

# ---------- phone ----------
PX0,PY0,PX1,PY1=216,500,864,1412
SX0,SY0,SX1,SY1=PX0+22,PY0+22,PX1-22,PY1-22
def tap(d,x,y,t):
    q=(t*1.5)%1; r=34; rr=int(r+6+40*q)
    d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=BLUE,width=max(2,int(9*(1-q))))
    d.ellipse((x-r,y-r,x+r,y+r),fill=(30,86,214,95),outline=BLUE,width=7)
def toggle(d,x,y,on):
    d.rounded_rectangle((x,y,x+100,y+58),29,fill=GREEN if on else (198,198,204))
    kx=x+71 if on else x+29
    d.ellipse((kx-24,y+5,kx+24,y+53),fill=WHITE,outline=(210,210,214))
def head(d,title,backlab=None):
    if backlab:
        d.line([(SX0+46,SY0+70),(SX0+30,SY0+86),(SX0+46,SY0+102)],fill=BLUE,width=7,joint="curve")
        d.text((SX0+62,SY0+86),backlab,font=fit(backlab,bm,32,200),fill=BLUE,anchor="lm")
    d.text((SX0+32,SY0+168),title,font=fit(title,hd,58,SX1-SX0-60),fill=INK,anchor="lm")
def row(d,y,label,hi=False,tog=None,chev=True,check=False,t=0,h=104):
    d.rounded_rectangle((SX0+18,y,SX1-18,y+h),24,fill=(255,243,190) if hi else WHITE,outline=BLUE if hi else None,width=int(6+2*math.sin(t*7)) if hi else 0)
    room=SX1-SX0-90-(120 if tog is not None else 40)
    d.text((SX0+44,y+h/2),label,font=fit(label,bb if hi else bm,40,room),fill=INK,anchor="lm")
    if tog is not None: toggle(d,SX1-138,y+h//2-29,tog)
    elif check: d.line([(SX1-92,y+h/2),(SX1-74,y+h/2+18),(SX1-44,y+h/2-20)],fill=BLUE,width=9,joint="curve")
    elif chev: d.line([(SX1-64,y+h/2-15),(SX1-48,y+h/2),(SX1-64,y+h/2+15)],fill=GREY,width=6,joint="curve")
ROW0=SY0+232
def menu(d,title,rows,hi,t,q,backlab=None):
    head(d,title,backlab)
    off=int((1-ease(q/0.5))*160)
    for k,l in enumerate(rows):
        row(d,ROW0+k*120+off,l,hi=(l==hi),t=t)
    if q>0.45: tap(d,SX1-150,ROW0+rows.index(hi)*120+52+off,t)
def note(d,y,lines):
    for k,l in enumerate(lines):
        d.text(((SX0+SX1)//2,y+k*46),l,font=fit(l,bm,34,SX1-SX0-50),fill=GREY,anchor="mm")

# per item: menu pages, then the final screen
PAGES=[
 [("Settings",["General","Camera","Privacy & Security"],"Camera",None),
  ("Camera",["Formats","Record Video","Preserve Settings"],"Formats","Settings")],
 [("Settings",["General","Apps","Battery"],"Apps",None),
  ("Apps",["Mail","Messages","Safari"],"Messages","Settings"),
  ("Messages",["Message History","Keep Messages"],"Keep Messages","Apps")],
 [("Settings",["General","Apps","Battery"],"Apps",None),
  ("Apps",["App Store","Books","Calendar"],"App Store","Settings")],
 [("Photos",["Library","Collections"],"Collections",None),
  ("Collections",["Hidden","Recently Deleted"],"Recently Deleted","Photos")],
 [("Settings",["Your name","General","Camera"],"Your name",None),
  ("iCloud",["Photos","Passwords","Notes"],"Photos","Account"),
  ("Photos",["Sync this iPhone","iPhone Storage"],"iPhone Storage","iCloud")],
]
def final(d,i,q,t):
    cx=(SX0+SX1)//2
    if i==0:
        head(d,"Formats","Camera")
        on=q>0.4
        row(d,ROW0,"High Efficiency",hi=True,check=on,chev=False,t=t)
        row(d,ROW0+120,"Most Compatible",check=not on,chev=False)
        note(d,ROW0+290,["High Efficiency photos and videos","use less storage space"])
        if 0.2<q<0.62: tap(d,SX1-190,ROW0+52,t)
    elif i==1:
        head(d,"Keep Messages","Messages")
        on=q>0.4
        row(d,ROW0,"30 Days",chev=False)
        row(d,ROW0+120,"1 Year",hi=True,check=on,chev=False,t=t)
        row(d,ROW0+240,"Forever",check=not on,chev=False)
        d.rounded_rectangle((SX0+24,ROW0+390,SX1-24,ROW0+530),24,fill=(255,228,222))
        d.text((cx,ROW0+434),"Older messages are",font=bb(36),fill=RED,anchor="mm")
        d.text((cx,ROW0+486),"permanently removed",font=bb(36),fill=RED,anchor="mm")
        if 0.2<q<0.62: tap(d,SX1-190,ROW0+172,t)
    elif i==2:
        head(d,"App Store","Apps")
        on=q>0.4
        row(d,ROW0,"Offload Unused Apps",hi=True,tog=on,t=t)
        note(d,ROW0+156,["Unused apps are removed,","documents and data are kept"])
        if 0.2<q<0.55: tap(d,SX1-88,ROW0+52,t)
        # app tiles: one fades into a cloud download
        for k,c in enumerate((BLUE,RED,GREEN)):
            x=cx-180+k*180; y=ROW0+360
            idle=k==1 and q>0.55
            d.rounded_rectangle((x-62,y-62,x+62,y+62),30,fill=(196,196,202) if idle else c)
            if idle:
                for ex,ey,r in ((-14,96,20),(8,86,26),(28,98,18)): d.ellipse((x+ex-r,y+ey-r,x+ex+r,y+ey+r),fill=BLUE)
                d.rounded_rectangle((x-36,y+96,x+46,y+118),11,fill=BLUE)
    elif i==3:
        head(d,"Recently Deleted","Collections")
        gone=ease((q-0.55)/0.3)
        cols=[(120,160,220),(236,160,120),(150,200,150),(200,160,220),(240,200,110),(120,200,200)]
        for k,c in enumerate(cols):
            x=SX0+32+(k%3)*190; y=ROW0+(k//3)*190
            s=int(88*(1-gone))
            if s>3:
                mx_,my=x+88,y+88
                d.rounded_rectangle((mx_-s,my-s,mx_+s,my+s),18,fill=c)
                d.polygon([(mx_-s*0.75,my+s*0.6),(mx_-s*0.2,my-s*0.15),(mx_+s*0.3,my+s*0.6)],fill=WHITE)
                if q>0.3: d.ellipse((mx_+s-44,my+s-44,mx_+s-10,my+s-10),fill=BLUE,outline=WHITE,width=5)
        if gone>=1: d.text((cx,ROW0+180),"Cleared",font=hd(56),fill=GREEN,anchor="mm")
        d.rounded_rectangle((SX0+60,SY1-128,SX1-60,SY1-34),47,fill=RED)
        d.text((cx,SY1-81),"Delete All",font=hd(46),fill=WHITE,anchor="mm")
        note(d,ROW0+398,["Select, tap More, then Delete All","This cannot be undone"])
        if 0.25<q<0.7: tap(d,cx+150,SY1-81,t)
    else:
        head(d,"iPhone Storage","Photos")
        on=q>0.4
        row(d,ROW0,"Optimize iPhone Storage",hi=True,check=on,chev=False,t=t)
        row(d,ROW0+120,"Download and Keep Originals",check=not on,chev=False)
        if 0.2<q<0.6: tap(d,SX1-70,ROW0+52,t)
        # photo flies to cloud, small copy stays
        y=ROW0+420; u=ease((q-0.5)/0.35)
        d.rounded_rectangle((SX0+60,y-90,SX0+240,y+90),22,fill=(222,222,228))
        d.text((SX0+150,y+130),"On iPhone",font=bm(32),fill=GREY,anchor="mm")
        s=int(80-46*u); d.rounded_rectangle((SX0+150-s,y-s,SX0+150+s,y+s),14,fill=(120,160,220))
        for ex,ey,r in ((-60,10,50),(0,-24,70),(62,12,48)):
            d.ellipse((SX1-150+ex-r,y+ey-r,SX1-150+ex+r,y+ey+r),fill=(214,228,255))
        d.rounded_rectangle((SX1-262,y,SX1-40,y+62),31,fill=(214,228,255))
        d.text((SX1-150,y+130),"In iCloud",font=bm(32),fill=GREY,anchor="mm")
        if u>0:
            x=SX0+150+(SX1-150-SX0-150)*u; yy=y-int(110*math.sin(u*math.pi))
            d.rounded_rectangle((x-52,yy-52,x+52,yy+52),14,fill=(120,160,220),outline=WHITE,width=5)

def screen(d,i,p,t):
    if i is None:
        head(d,"iPhone Storage","General")
        for k,l in enumerate(["Photos","Messages","Apps","System Data"]):
            row(d,ROW0+k*120,l,t=t)
        a=back((t-0.15)/0.35)
        if a>0.05:
            cx,cy=(SX0+SX1)//2,SY0+500; w=int(250*a); h=int(150*a)
            d.rounded_rectangle((cx-w,cy-h,cx+w,cy+h),40,fill=WHITE,outline=RED,width=9)
            if a>0.8:
                d.text((cx,cy-56),"Storage",font=hd(62),fill=INK,anchor="mm")
                d.text((cx,cy+20),"Almost Full",font=hd(62),fill=RED,anchor="mm")
                d.text((cx,cy+98),"again?",font=bm(40),fill=GREY,anchor="mm")
        return
    pages=PAGES[i]; split=0.55; n=len(pages)
    if p<split:
        k=min(n-1,int(p/split*n)); q=p/split*n-k
        title,rows,hi,bl=pages[k]
        menu(d,title,rows,hi,t,q,bl)
    else: final(d,i,(p-split)/(1-split),t)

def phone(im,i,p,t,dy):
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    d.rounded_rectangle((PX0+18,PY0+22,PX1+18,PY1+22),96,fill=(70,46,22,120))
    d.rounded_rectangle((PX0,PY0,PX1,PY1),96,fill=INK)
    scr=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(scr,"RGBA")
    sd.rectangle((SX0,SY0,SX1,SY1),fill=BG)
    screen(sd,i,p,t)
    sd.rounded_rectangle(((SX0+SX1)//2-80,SY0+16,(SX0+SX1)//2+80,SY0+56),20,fill=INK)
    mask=Image.new("L",(W,H),0); ImageDraw.Draw(mask).rounded_rectangle((SX0,SY0,SX1,SY1),76,fill=255)
    layer.paste(scr,(0,0),mask)
    im.paste(layer,(0,dy),layer)

def label(d,it,lt,dur):
    y0=1448
    d.rectangle((62,y0+12,1032,y0+412),fill=(110,78,46))
    d.rectangle((48,y0,1018,y0+400),fill=WHITE,outline=INK,width=6)
    d.rectangle((48,y0,1018,y0+66),fill=INK)
    d.text((76,y0+33),"WHERE TO TAP",font=mo(38),fill=WHITE,anchor="lm")
    for k in range(26):  # barcode
        x=760+k*9; d.rectangle((x,y0+14,x+(3 if k%3 else 6),y0+52),fill=WHITE)
    for k,step in enumerate(it["path"]):
        a=(lt-0.25-k*dur*0.11)/0.3
        if a<=0: continue
        y=y0+114+k*78; shown=step[:max(1,int(len(step)*min(1,a)))]
        last=k==len(it["path"])-1
        if last and a>=1:
            f=fit(step,bb,52,820)
            d.rounded_rectangle((146,y-34,146+tw(step,f)+36,y+36),12,fill=YEL)
        d.ellipse((80,y-24,128,y+24),fill=BLUE)
        d.text((104,y),str(k+1),font=hd(30),fill=WHITE,anchor="mm")
        d.text((164,y),shown,font=fit(step,bb,52,820),fill=INK,anchor="lm")

def tape(im,lt):
    if lt>=0.34: return im
    d=ImageDraw.Draw(im,"RGBA"); q=lt/0.34
    for k,(y,slope,left) in enumerate(((330,150,True),(900,-170,False),(1480,120,True))):
        a=ease(1-max(0,(q-0.35-k*0.07)/0.5))
        if a<=0.02: continue
        L=1300*a
        xa,xb=(-80,-80+L) if left else (1160-L,1160)
        ya=lambda x: y+slope*(x/1080)
        d.polygon([(xa,ya(xa)-190),(xb,ya(xb)-190),(xb-26,ya(xb)-60),(xb,ya(xb)+60),(xb-26,ya(xb)+190),(xa,ya(xa)+190)],fill=TAPE+(255,))
        d.line((xa,ya(xa)-120,xb-20,ya(xb)-120),fill=(246,226,180),width=16)
    return im

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; im=bg(t); p=lt/dur
    dy=int((1-ease((lt-0.05)/0.45))*220)+int(7*math.sin(t*1.6))
    phone(im,i,p,t,dy)
    draw_meter(im,level(i,p),t)
    crate(im,it["n"],it["title"],it["sub"],lt,t)
    label(ImageDraw.Draw(im),it,lt,dur)
    return tape(im,lt)

def title_block(d,lt):
    a=1+0.14*(1-ease(lt/0.3))
    d.text((200,360),"5",font=hd(int(340*a)),fill=YEL,anchor="mm",stroke_width=12,stroke_fill=INK)
    d.text((370,285),"iPhone",font=fit("iPhone",hd,150,660),fill=WHITE,anchor="lm",stroke_width=10,stroke_fill=INK)
    d.text((370,440),"storage",font=fit("storage",hd,140,660),fill=WHITE,anchor="lm",stroke_width=10,stroke_fill=INK)

def stamp(d,y,l1,l2):
    d.rounded_rectangle((70,y+12,1030,y+282),30,fill=(110,78,46))
    d.rounded_rectangle((58,y,1018,y+270),30,fill=YEL,outline=INK,width=9)
    d.text((538,y+82),l1,font=fit(l1,hd,92,900),fill=INK,anchor="mm")
    d.text((538,y+190),l2,font=fit(l2,hd,92,900),fill=BLUE,anchor="mm")

def hook_frame(lt,dur,t):
    im=bg(t)
    phone(im,None,0,t,110+int(8*math.sin(t*2)))
    draw_meter(im,level(-1,0),t)
    d=ImageDraw.Draw(im)
    title_block(d,lt)
    b=back((lt-0.5)/0.4)
    if b>0.05: stamp(d,1500+int((1-b)*160),"FIXES to try","when it fills up")
    return im

NAMES=["High Efficiency","Keep Messages","Offload Unused Apps","Empty Recently Deleted","Optimize iPhone Storage"]
def outro_frame(lt,dur,t):
    im=bg(t)
    draw_meter(im,0.38,t)
    d=ImageDraw.Draw(im)
    d.text((540,282),"All 5, packed",font=hd(88),fill=WHITE,anchor="mm",stroke_width=8,stroke_fill=INK)
    for k,nm in enumerate(NAMES):
        a=ease((lt-0.1-k*0.08)/0.3)
        if a<=0: continue
        y=366+k*108; x=int((1-a)*1000)
        d.rounded_rectangle((90+x,y,990+x,y+92),18,fill=WHITE,outline=INK,width=6)
        d.rounded_rectangle((102+x,y+11,176+x,y+81),14,fill=YEL)
        d.text((139+x,y+46),str(5-k),font=hd(44),fill=INK,anchor="mm")
        d.text((200+x,y+46),nm,font=fit(nm,bb,46,760),fill=INK,anchor="lm")
    b=back((lt-0.45)/0.4)
    if b>0.05:
        y=950+int((1-b)*80)
        d.text((540,y),"Which one did you not know?",font=fit("Which one did you not know?",hd,66,980),fill=WHITE,anchor="mm",stroke_width=7,stroke_fill=INK)
        d.text((540,y+96),"Comment below",font=hd(80),fill=YEL,anchor="mm",stroke_width=8,stroke_fill=INK)
    u=ease((lt-0.55)/0.35)
    if u>0:
        y=1150+int((1-u)*90)
        d.rounded_rectangle((52,y+14,1042,y+394),30,fill=(110,78,46))
        d.rounded_rectangle((38,y,1030,y+380),30,fill=WHITE,outline=INK,width=9)
        d.rectangle((420,y-30,660,y+30),fill=TAPE)
        d.text((534,y+112),"Full guide:",font=hd(104),fill=BLUE,anchor="mm")
        d.line((100,y+196,968,y+196),fill=YEL,width=10)
        host,path=URL.split("/",1)
        d.text((534,y+248),host,font=fit(host,bb,70,930),fill=INK,anchor="mm")
        d.text((534,y+320),"/"+path,font=fit("/"+path,bb,70,930),fill=INK,anchor="mm")
    return tape(im,lt)

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st; kind=segs[k][0]
    if kind=="hook": return hook_frame(lt,dur,t)
    if kind=="outro": return outro_frame(lt,dur,t)
    return item_frame(k-1,lt,dur,t)

def thumb():
    im=bg(0.6)
    phone(im,None,0,1.5,110)
    draw_meter(im,0.97,0.0)
    d=ImageDraw.Draw(im); title_block(d,1)
    stamp(d,1500,"FULL?","Do this first")
    return im

if len(sys.argv)>1 and sys.argv[1]=="preview":
    print("TOT",TOT,[round(b[0],2) for b in bounds])
    fr=[0.12,0.4,0.66,0.93]
    sheet=Image.new("RGB",(360*7,640*4),WHITE)
    for k,(st,en) in enumerate(bounds):
        for j,q in enumerate(fr): sheet.paste(frame(st+(en-st)*q).resize((360,640)),(360*k,640*j))
    sheet.save(f"{O}/sheet.png")
    frame(TOT-0.3).save(f"{O}/last.png")
    thumb().save(f"{O}/thumb.jpg",quality=92); sys.exit()

N=int(TOT*FPS)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(N): p.stdin.write(frame(fi/FPS).tobytes())
p.stdin.close(); p.wait()
thumb().save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
