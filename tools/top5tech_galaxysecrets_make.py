import os, sys, math, subprocess, random
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 secret Samsung Galaxy tricks. "Engineering blueprint" theme: cobalt drafting paper with a drifting
# grid and slowly turning compass rings, white line art + signal orange, Bitter slab headlines / Open Sans body /
# DejaVu Mono labels, drawing title block on top, zigzag "route" menu path, orange crosshair callout,
# top-to-bottom scan-line redraw transitions, plucked synth sequence in D. Count-down #5 -> #1. Voice am_michael.
B="/home/claude/tts"; O=f"{B}/top5_galaxysecrets"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
GF="/usr/share/fonts/truetype/google-fonts/ofl"
def _find(d,key):
    for f in sorted(os.listdir(f"{GF}/{d}")):
        if key.lower() in f.lower() and "italic" not in f.lower() and f.endswith(".ttf"): return f"{GF}/{d}/{f}"
    raise SystemExit("font "+d)
BIT=_find("bitter","Bitter"); OS_=_find("opensans","OpenSans")
MONO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
_fc={}
def _f(path,s,w=None):
    k=(path,s,w)
    if k not in _fc:
        f=ImageFont.truetype(path,s)
        if w:
            try:
                ax=f.get_variation_axes()
                f.set_variation_by_axes([w if a.get("name") in (b"Weight","Weight") else a["default"] for a in ax])
            except Exception: pass
        _fc[k]=f
    return _fc[k]
def bt(s): return _f(BIT,s,850)
def ob(s): return _f(OS_,s,750)
def om(s): return _f(OS_,s,600)
def orr(s): return _f(OS_,s,500)
def mo(s): return _f(MONO,s)

BLUE=(16,66,148); DEEP=(7,30,78); LINE=(178,214,255); WHITE=(255,255,255); ORG=(255,146,36); SKY=(140,222,255)
INK=(14,26,48); GREY=(110,122,140); PAPER=(240,244,250); SEP=(222,229,238); TOG=(40,120,240); GREEN=(46,180,110)

URL1="kilillan.github.io/kittenpaw-blog"; URL2="/en/galaxy-secret-settings"

ITEMS=[
 dict(n=5,title="Tap Tap, Lights Out",tag="Lock the screen without the side button",kind="tap",
  path=["Settings","Advanced features","Motions and gestures","Double tap to turn off screen"],
  note=["Double tap an empty spot on Home or Lock screen"],
  say="Five. Under Advanced features, Motions and gestures, turn on Double tap to turn off screen."),
 dict(n=4,title="Undo That Swipe",tag="Find a notification you cleared",kind="history",
  path=["Settings","Notifications","Advanced settings","Notification history"],
  note=["Switch it on now so there is a log later"],
  say="Four. Swiped away something important? Turn on Notification history, in Advanced settings."),
 dict(n=3,title="Split Your Sound",tag="One app on the speaker, the rest on your phone",kind="sound",
  path=["Settings","Sounds and vibration","Separate app sound","Turn on now"],
  note=["Needs a connected Bluetooth device"],
  say="Three. Separate app sound sends music to a Bluetooth speaker, while your game stays on the phone."),
 dict(n=2,title="Double Your Chats",tag="Two accounts of one messaging app",kind="dual",
  path=["Settings","Advanced features","Dual Messenger","Pick an app, then Install"],
  note=["Only supported messaging apps appear in the list"],
  say="Two. Need a second chat account? Dual Messenger installs a copy of a supported app."),
 dict(n=1,title="Repair Shop Shield",tag="Hide your photos and messages during a repair",kind="maint",
  path=["Settings","Device care","Maintenance mode","Turn on"],
  note=["Some phones say Battery and device care","One UI 5 or higher, screen lock required"],
  say="Number one. Before a repair, open Device care and turn on Maintenance mode. Your photos and messages stay hidden."),
]
HOOK_SAY="Five secret Samsung Galaxy tricks. Save number one for repairs."
OUT_SAY="Which one did you not know? Comment below. The full guide is at the link on screen."

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t,sp=1.25):
    a,_=K.create(t,voice="am_michael",speed=sp,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.2)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.25,0.25))
segs.append(("outro",None,say(OUT_SAY,1.2),0.2,1.7))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
mus=np.zeros_like(v); beat=60/108/2
SEQ=[[146.83,220,293.66,370,440,370,293.66,220],[123.47,185,246.94,293.66,370,293.66,246.94,185],
     [98,196,246.94,293.66,392,293.66,246.94,196],[110,164.81,220,277.18,329.63,277.18,220,164.81]]
def add(t0,sig):
    i0=int(t0*SR); n=min(len(sig),len(mus)-i0)
    if n>0: mus[i0:i0+n]+=sig[:n]
i=0
while i*beat<TOT:
    f=SEQ[(i//16)%4][i%8]; x=np.arange(int(0.45*SR))/SR
    s=(np.sin(2*np.pi*f*2*x)+0.35*np.sin(2*np.pi*f*4*x)*np.exp(-x*18)+0.15*np.sin(2*np.pi*f*6*x)*np.exp(-x*30))*np.exp(-x*9)*np.minimum(1,x/0.003)
    add(i*beat,s*0.11)
    if i%8==0:
        x=np.arange(int(1.9*SR))/SR
        add(i*beat,np.sin(2*np.pi*SEQ[(i//16)%4][0]*x)*np.minimum(1,x/0.05)*np.exp(-x*1.4)*0.13)
    if i%4==2:
        x=np.arange(int(0.05*SR))/SR; add(i*beat,np.random.RandomState(i).randn(len(x))*np.exp(-x*110)*0.025)
    i+=1
mus*=10**(-5/20)
fx=np.zeros_like(v); rs=np.random.RandomState(3)
for st,_ in bounds[1:]:
    n=int(0.34*SR); x=np.arange(n)/SR; i0=int(st*SR)
    s=np.sin(2*np.pi*np.cumsum(1500-2600*x)/SR)*np.sin(np.pi*x/0.34)*0.05+rs.randn(n)*np.sin(np.pi*x/0.34)**2*0.02
    n=min(n,len(fx)-i0); fx[i0:i0+n]+=s[:n]
env=np.minimum(1,np.minimum(tt/0.2,(tt[-1]-tt)/1.0))
mx=v*0.95+mus*env*0.75+fx; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- helpers ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x):
    x=max(0,min(1,x)); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def lerp(a,b,x): x=max(0,min(1,x)); return tuple(int(a[i]+(b[i]-a[i])*x) for i in range(len(a)))
_dd=ImageDraw.Draw(Image.new("RGB",(1,1)))
def tw(s,f): return _dd.textlength(s,font=f)
def fit(s,ff,size,maxw):
    while size>16 and tw(s,ff(size))>maxw: size-=2
    return ff(size)

yy,xx=np.mgrid[0:H,0:W]
r=np.sqrt(((xx-W/2)/W)**2+((yy-H*0.42)/H)**2)
k=np.clip(r*1.7,0,1)[...,None]
base=np.array(BLUE)[None,None,:]*(1-k)+np.array(DEEP)[None,None,:]*k
base+=np.random.RandomState(1).randn(H,W,1)*2.2
base=Image.fromarray(np.clip(base,0,255).astype(np.uint8)).convert("RGBA")
grid=Image.new("RGBA",(W+240,H+240),(0,0,0,0)); g=ImageDraw.Draw(grid)
for x in range(0,W+240,48): g.line([(x,0),(x,H+240)],fill=LINE+(52 if x%240==0 else 22,),width=2 if x%240==0 else 1)
for y in range(0,H+240,48): g.line([(0,y),(W+240,y)],fill=LINE+(52 if y%240==0 else 22,),width=2 if y%240==0 else 1)
def ring(d,cx,cy,R,ang,al):
    d.ellipse((cx-R,cy-R,cx+R,cy+R),outline=LINE+(al,),width=3)
    for k in range(48):
        a=ang+k*math.pi/24; l=26 if k%4==0 else 12
        d.line((cx+(R-l)*math.cos(a),cy+(R-l)*math.sin(a),cx+R*math.cos(a),cy+R*math.sin(a)),fill=LINE+(al,),width=3)
    d.line((cx,cy,cx+R*math.cos(ang*3),cy+R*math.sin(ang*3)),fill=ORG+(al+25,),width=3)
def background(t):
    im=base.copy(); ox=int((t*16)%240); oy=int((t*10)%240)
    im.alpha_composite(grid,(0,0),(240-ox,240-oy,240-ox+W,240-oy+H))
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    ring(d,1040,560,250,t*0.22,55); ring(d,20,1400,300,-t*0.17,48)
    im.alpha_composite(lay)
    d=ImageDraw.Draw(im,"RGBA")
    d.rectangle((22,22,W-23,H-23),outline=LINE+(120,),width=3)
    return im

PW,PH=720,820
def toggle(d,x,y,s):
    d.rounded_rectangle((x,y-27,x+100,y+27),27,fill=lerp((190,198,210),TOG,s))
    kx=x+5+int(46*s); d.ellipse((kx,y-22,kx+44,y+22),fill=WHITE)
def tap(d,x,y,lt,t0):
    p=(lt-t0)/0.5
    if 0<p<1:
        R=18+70*p; d.ellipse((x-R,y-R,x+R,y+R),outline=ORG+(int(255*(1-p)),),width=9)
    if -0.2<p<0.45: d.ellipse((x-22,y-22,x+22,y+22),fill=ORG+(185,))
def cross(d,box,pulse):
    x0,y0,x1,y1=box; g=5+4*math.sin(pulse*8); L=34
    x0-=g;y0-=g;x1+=g;y1+=g
    d.rounded_rectangle((x0+6,y0+6,x1-6,y1-6),24,outline=ORG+(150,),width=3)
    for px,py,sx,sy in ((x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)):
        d.line((px,py,px+sx*L,py),fill=ORG,width=8); d.line((px,py,px,py+sy*L),fill=ORG,width=8)
def wraptext(s,f,maxw):
    out=[""]
    for w_ in s.split():
        c=(out[-1]+" "+w_).strip()
        if tw(c,f)<=maxw: out[-1]=c
        else: out.append(w_)
    return out
def rows(d,y,items,hit,on,pulse):
    RH=108
    d.rounded_rectangle((34,y,PW-34,y+RH*len(items)),34,fill=WHITE)
    for r_,(name,typ) in enumerate(items):
        cy=y+r_*RH+RH//2; h=r_==hit
        if r_: d.line((70,cy-RH//2,PW-70,cy-RH//2),fill=SEP,width=2)
        if h: d.rounded_rectangle((40,cy-48,PW-40,cy+48),28,fill=(255,240,220))
        maxw=PW-270 if typ=="toggle" else PW-190
        f=om(36); L=wraptext(name,f,maxw)
        for j,l in enumerate(L): d.text((68,cy+(j-(len(L)-1)/2)*40),l,font=f,fill=INK,anchor="lm")
        if typ=="toggle": toggle(d,PW-176,cy,on if h else 0)
        elif typ=="nav": d.text((PW-70,cy-3),"›",font=om(46),fill=GREY,anchor="rm")
        if h: cross(d,(40,cy-48,PW-40,cy+48),pulse)
def header(d,title,sub=None):
    d.ellipse((PW//2-13,16,PW//2+13,42),fill=(20,26,38))
    d.text((44,106),"‹",font=om(54),fill=INK,anchor="lm")
    d.text((90,110),title,font=fit(title,ob,42,PW-130),fill=INK,anchor="lm")

def screen(kind,lt,dur,t):
    im=Image.new("RGBA",(PW,PH),PAPER+(255,)); d=ImageDraw.Draw(im,"RGBA")
    on=ease((lt-dur*0.58)/0.35); pulse=lt
    if kind=="tap":
        header(d,"Motions and gestures")
        rows(d,165,[("Lift to wake","nav"),("Double tap to turn off screen","toggle")],1,ease((lt-dur*0.48)/0.3),pulse)
        tap(d,PW-126,327,lt,dur*0.46)
        # mini home screen that goes dark
        off=ease((lt-dur*0.8)/0.18)
        d.rounded_rectangle((150,420,PW-150,780),40,fill=(70,110,190))
        cols=[ORG,SKY,GREEN,(240,100,130),(170,130,240),(250,200,70)]
        for k in range(6):
            x=195+(k%3)*125; y=640+(k//3)*68
            d.rounded_rectangle((x,y,x+80,y+54),18,fill=cols[k])
        d.text((PW//2,495),"9:41",font=bt(78),fill=WHITE,anchor="mm")
        tap(d,PW//2,575,lt,dur*0.67); tap(d,PW//2,575,lt,dur*0.73)
        if off>0:
            d.rounded_rectangle((150,420,PW-150,780),40,fill=(6,8,14,int(255*off)))
            d.text((PW//2,600),"Screen off",font=ob(44),fill=(255,255,255,int(255*off)),anchor="mm")
    elif kind=="history":
        header(d,"Advanced settings")
        rows(d,165,[("Notification history","toggle")],0,ease((lt-dur*0.45)/0.3),pulse)
        tap(d,PW-126,219,lt,dur*0.43)
        d.text((60,325),"Earlier today",font=ob(28),fill=GREY,anchor="lm")
        data=[(GREEN,"Delivery","Your parcel arrives at 3 pm"),(ORG,"Alex","Table is booked for 7!"),((150,110,235),"Calendar","Dentist moved to Friday")]
        for k,(c,a_,b_) in enumerate(data):
            a=ease((lt-dur*0.56-k*0.28)/0.35)
            y=360+k*145; x=34+int((1-a)*760)
            if a>0:
                d.rounded_rectangle((x,y,x+PW-68,y+126),32,fill=WHITE)
                d.ellipse((x+24,y+32,x+86,y+94),fill=c)
                d.text((x+112,y+42),a_,font=ob(32),fill=INK,anchor="lm")
                d.text((x+112,y+88),b_,font=orr(29),fill=GREY,anchor="lm")
        if lt<dur*0.56:
            p=ease((lt-0.5)/0.8); x=34+int(p*800)
            d.rounded_rectangle((x,360,x+PW-68,486),32,fill=WHITE)
            d.text((x+36,402),"Alex",font=ob(32),fill=INK,anchor="lm")
            d.text((x+36,448),"Oops, swiped away...",font=orr(29),fill=GREY,anchor="lm")
    elif kind=="sound":
        header(d,"Separate app sound")
        on2=ease((lt-dur*0.6)/0.3)
        rows(d,165,[("Turn on now","toggle")],0,on2,pulse)
        tap(d,PW-126,219,lt,dur*0.58)
        d.rounded_rectangle((34,300,PW-34,480),34,fill=WHITE)
        d.text((68,345),"App",font=om(31),fill=GREY,anchor="lm"); d.text((PW-68,345),"Music player",font=ob(31),fill=TOG,anchor="rm")
        d.line((68,390,PW-68,390),fill=SEP,width=2)
        d.text((68,435),"Audio device",font=om(31),fill=GREY,anchor="lm"); d.text((PW-68,435),"BT speaker",font=ob(31),fill=TOG,anchor="rm")
        # two sound routes
        for y,lab,src,col in ((580,"Speaker","Music",ORG),(730,"Phone","Game",TOG)):
            d.rounded_rectangle((44,y-55,220,y+55),30,fill=col); d.text((132,y),src,font=ob(36),fill=WHITE,anchor="mm")
            d.rounded_rectangle((PW-230,y-55,PW-44,y+55),30,outline=col,width=6); d.text((PW-137,y),lab,font=ob(34),fill=INK,anchor="mm")
            for k in range(17):
                x=244+k*14; amp=6+38*abs(math.sin(t*6+k*0.8+y))*(0.15+0.85*on2)
                d.rounded_rectangle((x,y-amp,x+7,y+amp),3,fill=col)
    elif kind=="dual":
        header(d,"Dual Messenger")
        s=ease((lt-dur*0.5)/0.3)
        rows(d,165,[("Chat app","toggle")],0,s,pulse)
        tap(d,PW-126,219,lt,dur*0.48)
        a=ease((lt-dur*0.62)/0.25)
        if a>0 and lt<dur*0.82:
            d.rounded_rectangle((70,330,PW-70,440),55,fill=TOG+(int(255*a),)); d.text((PW//2,385),"Install",font=ob(44),fill=WHITE,anchor="mm")
            tap(d,PW//2+120,385,lt,dur*0.71)
        def icon(cx,cy,sc,dual,lab):
            if sc<=0: return
            R=int(95*sc)
            d.rounded_rectangle((cx-R,cy-R,cx+R,cy+R),int(52*sc),fill=GREEN)
            d.ellipse((cx-R*0.58,cy-R*0.5,cx+R*0.58,cy+R*0.36),fill=WHITE)
            d.polygon([(cx-R*0.35,cy+R*0.2),(cx-R*0.48,cy+R*0.62),(cx-R*0.02,cy+R*0.32)],fill=WHITE)
            if dual: d.ellipse((cx+R*0.45,cy+R*0.45,cx+R*1.12,cy+R*1.12),fill=ORG,outline=WHITE,width=7)
            d.text((cx,cy+150),lab,font=ob(38),fill=INK,anchor="mm")
        b=back((lt-dur*0.8)/0.4)
        cx=PW//2-int(155*ease((lt-dur*0.8)/0.4))
        icon(cx,590+int(5*math.sin(t*3)),1,False,"Personal")
        icon(PW//2+155,590-int(5*math.sin(t*3)),b,True,"Work") if b>0 else None
    elif kind=="maint":
        header(d,"Device care")
        rows(d,165,[("Diagnostics","nav"),("Maintenance mode","nav")],1,0,pulse)
        tap(d,PW-110,327,lt,dur*0.3)
        locked=ease((lt-dur*0.6)/0.4)
        rnd=random.Random(5)
        for k in range(6):
            x=60+(k%3)*205; y=420+(k//3)*140
            c=[(250,170,80),(100,190,230),(130,200,130),(230,120,150),(170,140,230),(240,205,90)][k]
            d.rounded_rectangle((x,y,x+190,y+126),22,fill=lerp(c,(196,204,216),locked))
            if locked<0.5:
                d.ellipse((x+125,y+18,x+165,y+58),fill=(255,255,255,220)); d.polygon([(x+10,y+116),(x+75,y+50),(x+140,y+116)],fill=(255,255,255,170))
        if locked>0:
            cx,cy=PW//2,545; sc=back(locked)
            d.ellipse((cx-105*sc,cy-105*sc,cx+105*sc,cy+105*sc),fill=DEEP)
            d.arc((cx-38*sc,cy-68*sc,cx+38*sc,cy+14*sc),180,360,fill=WHITE,width=15)
            d.line((cx-31*sc,cy-28*sc,cx-31*sc,cy),fill=WHITE,width=14); d.line((cx+31*sc,cy-28*sc,cx+31*sc,cy),fill=WHITE,width=14)
            d.rounded_rectangle((cx-56*sc,cy-8*sc,cx+56*sc,cy+66*sc),14,fill=ORG)
        a=ease((lt-dur*0.4)/0.25)
        if a>0:
            lab="Turn on" if lt<dur*0.6 else "Personal data hidden"
            d.rounded_rectangle((90,712,PW-90,800),44,fill=(TOG if lt<dur*0.6 else GREEN)+(int(255*a),))
            d.text((PW//2,756),lab,font=ob(40),fill=WHITE,anchor="mm")
            tap(d,PW//2+110,756,lt,dur*0.55)
    return im

def phone(kind,lt,dur,t):
    im=Image.new("RGBA",(PW+36,PH+36),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,PW+35,PH+35),66,fill=(8,22,52),outline=WHITE,width=5)
    scr=screen(kind,lt,dur,t)
    m=Image.new("L",(PW,PH),0); ImageDraw.Draw(m).rounded_rectangle((0,0,PW-1,PH-1),50,fill=255)
    im.paste(scr,(18,18),m); return im

def route(im,path,lt,dur,y0):
    d=ImageDraw.Draw(im,"RGBA"); n=len(path); gap=98
    step=dur*0.55/n; cur=min(n-1,int(max(0,lt-0.35)/step))
    xs_=[60,115,170,225]
    for k,s in enumerate(path):
        x=xs_[k]; cy=y0+k*gap+38; lit=k<=cur; act=k==cur
        maxw=W-x-60-62
        f=fit(s,ob,40,maxw); w_=tw(s,f)+62
        if k:
            px=xs_[k-1]+28; col=ORG if lit else LINE+(110,)
            d.line((px,cy-gap+38,px,cy),fill=col,width=6); d.line((px,cy,x,cy),fill=col,width=6)
            d.polygon([(x,cy),(x-15,cy-11),(x-15,cy+11)],fill=col)
        if lit:
            typed=s if not act else s[:max(1,int((lt-0.35-k*step)/(step*0.55)*len(s)))] if lt>0.35 else s[:1]
            d.rectangle((x,cy-38,x+w_,cy+38),fill=ORG if act else WHITE)
            d.text((x+30,cy),typed,font=f,fill=INK,anchor="lm")
        else:
            d.rectangle((x,cy-38,x+w_,cy+38),fill=DEEP+(225,),outline=LINE+(130,),width=3)
            d.text((x+30,cy),s,font=f,fill=LINE+(150,),anchor="lm")

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; im=background(t); d=ImageDraw.Draw(im,"RGBA")
    # drawing title block
    d.rectangle((50,56,W-50,282),fill=DEEP+(235,),outline=WHITE,width=4)
    d.line((250,56,250,282),fill=WHITE,width=4); d.line((250,196,W-50,196),fill=WHITE,width=3)
    d.rectangle((54,60,248,100),fill=ORG); d.text((151,80),"TRICK No.",font=mo(23),fill=INK,anchor="mm")
    d.text((151,192),str(it["n"]),font=bt(int(130*(0.6+0.4*back(lt/0.4)))),fill=WHITE,anchor="mm")
    a=ease((lt-0.1)/0.4)
    d.text((280+int((1-a)*80),126),it["title"],font=fit(it["title"],bt,70,W-360),fill=WHITE,anchor="lm")
    d.text((280,239),it["tag"],font=fit(it["tag"],om,34,W-360),fill=SKY,anchor="lm")
    ph=phone(it["kind"],lt,dur,t); z=0.985+0.025*(lt/dur)
    ph=ph.resize((int(ph.width*z),int(ph.height*z)),Image.LANCZOS)
    bob=int(5*math.sin(t*1.8))
    px=(W-ph.width)//2; py=316+bob
    im.alpha_composite(ph,(px,py))
    d=ImageDraw.Draw(im,"RGBA")
    # dimension line beside phone
    for sx in (px-50,px+ph.width+50):
        d.line((sx,py+20,sx,py+ph.height-20),fill=LINE+(170,),width=3)
        for yy_ in (py+20,py+ph.height-20): d.line((sx-18,yy_,sx+18,yy_),fill=LINE+(170,),width=3)
        m=py+20+((t*210+(0 if sx<500 else 400))%(ph.height-40)); d.ellipse((sx-9,m-9,sx+9,m+9),fill=ORG)
    d.text((60,1236),"MENU ROUTE",font=mo(30),fill=SKY,anchor="lm")
    d.line((285,1236,W-60,1236),fill=LINE+(120,),width=2)
    route(im,it["path"],lt,dur,1268)
    d=ImageDraw.Draw(im,"RGBA")
    for k,s in enumerate(it["note"]):
        d.text((W//2,1695+k*46),s,font=fit(s,om,32,W-110),fill=WHITE,anchor="mm")
    for k in range(5):
        x=W//2-220+k*90
        d.rectangle((x,1804,x+72,1816),fill=ORG if k<=i else LINE+(80,))
    d.text((W//2,1857),"Illustrative mockup. Menus vary by model and One UI version.",font=orr(24),fill=LINE,anchor="mm")
    return im

def hook_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im,"RGBA")
    d.text((W//2,190),"DRAWING 01  /  HIDDEN IN SETTINGS",font=mo(30),fill=SKY,anchor="mm")
    cx,cy=W//2,545
    ring(d,cx,cy,315,t*0.9,170)
    a=back(lt/0.35+0.45)
    d.text((cx,cy-10),"5",font=bt(max(40,int(430*a))),fill=ORG,anchor="mm")
    d.rectangle((50,900,W-50,1330),fill=DEEP+(235,),outline=WHITE,width=4)
    d.text((W//2,990),"Secret Samsung",font=fit("Secret Samsung",bt,118,W-160),fill=WHITE,anchor="mm")
    d.text((W//2,1125),"Galaxy Tricks",font=fit("Galaxy Tricks",bt,128,W-160),fill=WHITE,anchor="mm")
    d.text((W//2,1255),"already in your phone",font=om(50),fill=SKY,anchor="mm")
    b=ease((lt-0.9)/0.35)
    if b>0:
        x=int((1-b)*900)
        d.rectangle((90+x,1420,W-90+x,1540),fill=ORG)
        d.text((W//2+x,1480),"#1: before any repair",font=ob(54),fill=INK,anchor="mm")
    return im

def outro_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im,"RGBA")
    d.text((W//2,160),"Which one did",font=bt(90),fill=WHITE,anchor="mm")
    d.text((W//2,275),"you not know?",font=bt(90),fill=ORG,anchor="mm")
    names=["Double tap screen off","Notification history","Separate app sound","Dual Messenger","Maintenance mode"]
    for k,nm in enumerate(names):
        y=390+k*116; a=ease((lt-k*0.09)/0.3)
        if a<=0: continue
        x=80+int((1-a)*700)
        d.rectangle((x,y,x+W-160,y+96),fill=DEEP+(240,),outline=LINE,width=3)
        d.rectangle((x,y,x+100,y+96),fill=WHITE); d.text((x+50,y+47),str(5-k),font=bt(56),fill=BLUE,anchor="mm")
        d.text((x+136,y+49),nm,font=om(44),fill=WHITE,anchor="lm")
    d.text((W//2,1035),"Comment below",font=ob(52),fill=SKY,anchor="mm")
    b=ease((lt-0.25)/0.4)
    if b>0:
        y=1120+int((1-b)*70); g=int(3*math.sin(t*5))
        d.rectangle((44-g,y-g,W-44+g,y+390+g),fill=WHITE,outline=ORG,width=11)
        d.text((W//2,y+85),"Full guide:",font=bt(70),fill=BLUE,anchor="mm")
        f=fit(URL1,ob,54,W-160); f2=fit(URL2,ob,54,W-160)
        d.text((W//2,y+205),URL1,font=f,fill=INK,anchor="mm")
        d.text((W//2,y+295),URL2,font=f2,fill=INK,anchor="mm")
    d.text((W//2,1640),"Menus vary by model and One UI version",font=orr(30),fill=LINE,anchor="mm")
    return im

def render_seg(k,lt,t):
    st,en=bounds[k]; dur=en-st; kind=segs[k][0]
    if kind=="hook": return hook_frame(lt,dur,t)
    if kind=="outro": return outro_frame(lt,dur,t)
    return item_frame(k-1,lt,dur,t)

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; FL=0.34
    im=render_seg(k,lt,t)
    if k>0 and lt<FL:
        y=int(H*ease(lt/FL))
        old=render_seg(k-1,bounds[k-1][1]-bounds[k-1][0],t)
        old.paste(im.crop((0,0,W,max(1,y))),(0,0)); im=old
        d=ImageDraw.Draw(im,"RGBA")
        for j in range(8): d.rectangle((0,y-j*14-14,W,y-j*14),fill=SKY+(110-j*13,))
        d.rectangle((0,y-4,W,y+5),fill=WHITE)
    return im.convert("RGB")

def thumb():
    im=background(2.0); d=ImageDraw.Draw(im,"RGBA")
    ring(d,W//2,500,350,0.6,170)
    d.text((W//2,485),"5",font=bt(500),fill=ORG,anchor="mm")
    d.rectangle((50,900,W-50,1350),fill=DEEP+(240,),outline=WHITE,width=6)
    d.text((W//2,1020),"SECRET",font=bt(180),fill=WHITE,anchor="mm")
    d.text((W//2,1215),"Galaxy Tricks",font=fit("Galaxy Tricks",bt,150,W-170),fill=SKY,anchor="mm")
    d.rectangle((110,1430,W-110,1590),fill=ORG)
    d.text((W//2,1510),"hiding in Settings",font=fit("hiding in Settings",ob,74,W-280),fill=INK,anchor="mm")
    return im.convert("RGB")

if len(sys.argv)>1 and sys.argv[1]=="preview":
    print("TOT",TOT,[round(b[0],2) for b in bounds])
    ims=[]
    for k,(st,en) in enumerate(bounds):
        for fr in ((0.93,) if k in (0,6) else (0.4,0.93)): ims.append(frame(st+(en-st)*fr))
    ims.append(frame(bounds[3][0]+0.15)); ims.append(thumb())
    sheet=Image.new("RGB",(360*7,640*2),(0,0,0))
    for j,x in enumerate(ims[:14]): sheet.paste(x.resize((360,640),Image.LANCZOS),((j%7)*360,(j//7)*640))
    sheet.save(f"{O}/sheet.jpg",quality=90)
    thumb().save(f"{O}/thumb.jpg",quality=92); print(len(ims)); sys.exit()
N=int(TOT*FPS)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(N): p.stdin.write(frame(fi/FPS).tobytes())
p.stdin.close(); p.wait()
thumb().save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
