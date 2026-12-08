import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
# Top5tech: 5 iPhone call features. "Sticker poster" neo-brutalist theme: flat mustard / tomato / mint / lilac colour
# per item, thick black outlines with hard offset shadows, ringing arcs pulsing in the background, Fira Sans.
# Layout: number sticker + title on top, vertical stacked path bars (typed out) in the upper middle, large phone
# rising from the bottom edge. Transition: alternating horizontal slats. Music: swung electric-piano stabs with
# upright-style bass and brush ticks. Count-down #5 -> #1. Voice af_sarah.
B="/home/claude/tts"; O=f"{B}/top5_calls"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
FD="/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-"
_fc={}
def _f(p,s):
    if (p,s) not in _fc: _fc[(p,s)]=ImageFont.truetype(FD+p+".ttf",s)
    return _fc[(p,s)]
def bk(s): return _f("Black",s)
def bo(s): return _f("Bold",s)
def md(s): return _f("Medium",s)
INK=(20,18,22); CREAM=(255,248,232); WHITE=(255,255,255); MUSTARD=(255,196,46); TOMATO=(255,92,66)
MINT=(84,214,170); LILAC=(176,150,255); SKY=(92,190,255); GREY=(122,116,126); GREEN=(40,190,100); RED=(236,64,60)
BG=[MINT,LILAC,TOMATO,SKY,MUSTARD]

PHONE_ROWS=["Silence Messages","Live Voicemail","Call Filtering","Unknown Callers"]
ITEMS=[
 dict(n=5,title=["UNKNOWN","CALLERS LIST"],tag="Strangers get their own list",kind="filter",
  path=["Settings","Apps","Phone","Unknown Callers: ON"],
  say="Five. Give strangers their own list. Settings, Apps, Phone. Under Call Filtering, turn on Unknown Callers."),
 dict(n=4,title=["LIVE","VOICEMAIL"],tag="Read it while they talk",kind="voicemail",
  path=["Settings","Apps","Phone","Live Voicemail: ON"],
  say="Four. Live Voicemail. It's in the same Phone settings. Switch it on, and read the message while they're still talking."),
 dict(n=3,title=["RECORD","A CALL"],tag="Saved straight into Notes",kind="record",
  path=["During a call","More","Call Recording"],
  say="Three. Record a call. Tap More, then Call Recording. Everyone hears a notice, and it saves to Notes. Not offered in every country."),
 dict(n=2,title=["CALL","SCREENING"],tag="Ask why before it rings",kind="screen",
  path=["Settings","Apps","Phone","Screen Unknown Callers","Ask Reason for Calling"],
  say="Two. Make unknown callers explain themselves. In Screen Unknown Callers, pick Ask Reason for Calling."),
 dict(n=1,title=["HOLD","ASSIST"],tag="Your iPhone waits for you",kind="hold",
  path=["During a call","More","Hold Assist"],
  say="And one. Stuck on hold? Tap More, then Hold Assist. Your iPhone waits, and alerts you when an agent is ready. iPhone twelve or later, in supported regions."),
]
HOOK_SAY="Five iPhone call features worth knowing. Number one waits on hold, so you don't have to."
OUT_SAY="Which one did you not know? Comment below. Every step is in our full guide."
URL="kittenpawtutorials.com/en/iphone-call-features"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
VOICE="af_sarah"
def say(t):
    a,_=K.create(t,voice=VOICE,speed=1.29,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.2)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.2,0.3))
segs.append(("outro",None,say(OUT_SAY),0.2,2.4))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
mus=np.zeros_like(v); rng=np.random.default_rng(5); beat=60/104
def add(buf,at,sig):
    a0=int(at*SR)
    if a0>=len(buf): return
    a1=min(len(buf),a0+len(sig)); buf[a0:a1]+=sig[:a1-a0]
def ep(f,dur=0.55):
    x=np.arange(int(dur*SR))/SR
    return np.sin(2*np.pi*f*x+1.6*np.exp(-x*7)*np.sin(2*np.pi*f*2*x))*np.exp(-x*6)*np.minimum(1,x/0.006)
CH=[[293.66,349.23,440.0,523.25],[392.0,493.88,587.33,349.23],[261.63,329.63,392.0,493.88],[220.0,277.18,392.0,329.63]]
BASS=[[73.42,87.31,110.0,103.83],[98.0,123.47,146.83,138.59],[65.41,82.41,98.0,103.83],[110.0,98.0,82.41,69.3]]
for bar in range(int(TOT/(beat*4))+1):
    t0=bar*beat*4
    for off in (beat*0.66+beat*0, beat*2.0, beat*3.66):
        for f in CH[bar%4]: add(mus,t0+off,ep(f)*0.16)
    for q,f in enumerate(BASS[bar%4]):
        x=np.arange(int(beat*0.9*SR))/SR
        add(mus,t0+q*beat,(np.sin(2*np.pi*f*x)+0.3*np.sin(4*np.pi*f*x))*np.exp(-x*3.5)*np.minimum(1,x/0.01)*0.5)
        for off,g in ((0,0.07),(0.66,0.045)):
            n=int(0.07*SR); noise=np.diff(rng.standard_normal(n+1))
            add(mus,t0+q*beat+off*beat,noise*np.exp(-np.arange(n)/SR*55)*g)
mus*=10**(-20/20)
fx=np.zeros_like(v)
def ring(at,g=0.07):
    for k in range(2):
        x=np.arange(int(0.12*SR))/SR
        add(fx,at+k*0.14,(np.sin(2*np.pi*1318*x)+np.sin(2*np.pi*1760*x))*np.exp(-x*18)*g)
for st,_ in bounds[1:]: ring(max(0,st-0.02))
env=np.minimum(1,np.minimum(tt/0.5,(tt[-1]-tt)/1.5))
mx=v*0.95+mus*env+fx; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- helpers ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x):
    x=max(0,min(1,x)); c=1.9; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def lerp(a,b,x): x=max(0,min(1,x)); return tuple(int(a[i]+(b[i]-a[i])*x) for i in range(len(a)))
_dd=ImageDraw.Draw(Image.new("RGB",(1,1)))
def tw(s,f): return _dd.textlength(s,font=f)
def fit(s,ff,size,maxw):
    while size>16 and tw(s,ff(size))>maxw: size-=2
    return ff(size)
def box(d,xy,r,fill,sh=12,w=6):
    x0,y0,x1,y1=xy
    if sh: d.rounded_rectangle((x0+sh,y0+sh,x1+sh,y1+sh),r,fill=INK)
    d.rounded_rectangle(xy,r,fill=fill,outline=INK,width=w)

def bg(t,col):
    im=Image.new("RGB",(W,H),col); d=ImageDraw.Draw(im)
    dark=lerp(col,INK,0.09)
    for cx,cy,ph in ((1040,120,0.0),(30,1560,0.5)):
        for k in range(6):
            r=int(((t*0.35+ph+k/6)%1)*900)+40
            d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=dark,width=26)
    return im

def slats(im,lt,col):
    if lt>0.5: return im
    d=ImageDraw.Draw(im); n=8; h=H//n+1
    for k in range(n):
        p=ease((lt-k*0.022)/0.32); off=int(p*(W+20))
        if p>=1: continue
        x0=off if k%2 else -off
        d.rectangle((x0,k*h,x0+W,(k+1)*h),fill=col if k%2 else INK)
    return im

def handset(d,cx,cy,s,col,ang=0.0):
    # simple generic handset: arc with two round ends
    pts=[]
    for i in range(21):
        a=math.radians(200+140*i/20)
        x=math.cos(a)*s; y=math.sin(a)*s+s*0.75
        ca,sa=math.cos(ang),math.sin(ang)
        pts.append((cx+x*ca-y*sa,cy+x*sa+y*ca))
    d.line(pts,fill=col,width=int(s*0.34),joint="curve")
    for p in (pts[0],pts[-1]):
        r=s*0.27; d.ellipse((p[0]-r,p[1]-r,p[0]+r,p[1]+r),fill=col)

# ---------- phone ----------
PX,PY,PW,PH=130,850,820,1300
SX0,SX1=PX+26,PX+PW-26
def switch(d,x,y,on):
    d.rounded_rectangle((x-62,y-34,x+62,y+34),34,fill=lerp((196,190,200),GREEN,on),outline=INK,width=5)
    kx=x-30+int(60*on); d.ellipse((kx-26,y-26,kx+26,y+26),fill=WHITE,outline=INK,width=4)
def tapdot(d,x,y,p,col):
    r=36
    d.ellipse((x-r,y-r,x+r,y+r),outline=INK,width=8,fill=col)
    rr=int(r+14+60*(p%1)); d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=INK,width=max(2,int(8*(1-p%1))))
def row(d,y,label,hi=0.0,col=MUSTARD,sw=None,val=None,h=112):
    box(d,(SX0+20,y,SX1-20,y+h),30,lerp(WHITE,col,hi),sh=8 if hi>0.5 else 0,w=5 if hi>0.5 else 3)
    room=SX1-SX0-130-(150 if sw is not None else 0)-(130 if val else 0)
    d.text((SX0+52,y+h/2),label,font=fit(label,bo,40,room),fill=INK,anchor="lm")
    if sw is not None: switch(d,SX1-110,y+h/2,sw)
    elif val: d.text((SX1-50,y+h/2),val,font=md(32),fill=GREY,anchor="rm")
    else: d.text((SX1-55,y+h/2),"›",font=bk(48),fill=INK,anchor="mm")
def header(d,y,t):
    d.text(((SX0+SX1)//2,y),t,font=bk(48),fill=INK,anchor="mm")

def screen_settings(d,y0,it,p,t,col):
    kind=it["kind"]; on=ease((p-0.52)/0.1)
    header(d,y0+130,"Phone")
    if kind=="filter":
        row(d,y0+190,"Live Voicemail",sw=1)
        d.text((SX0+40,y0+350),"CALL FILTERING",font=bo(32),fill=GREY,anchor="lm")
        row(d,y0+385,"Unknown Callers",hi=ease((p-0.25)/0.15),col=col,sw=on)
        if 0.38<p<0.72: tapdot(d,SX1-110,y0+441,t*1.6,col)
        a=ease((p-0.66)/0.15)
        if a>0:
            yy=y0+540+int((1-a)*80)
            box(d,(SX0+40,yy,SX1-40,yy+250),36,CREAM)
            d.text((SX0+80,yy+50),"Unknown Callers list",font=bk(38),fill=INK,anchor="lm")
            for k,n_ in enumerate(["+1 (555) 010-4477","+1 (555) 010-9023"]):
                d.ellipse((SX0+80,yy+100+k*70,SX0+130,yy+150+k*70),fill=GREY)
                d.text((SX0+150,yy+125+k*70),n_,font=md(36),fill=INK,anchor="lm")
    elif kind=="voicemail":
        row(d,y0+190,"Live Voicemail",hi=ease((p-0.1)/0.15),col=col,sw=ease((p-0.28)/0.1))
        if 0.14<p<0.45: tapdot(d,SX1-110,y0+246,t*1.6,col)
        a=ease((p-0.42)/0.15)
        if a>0:
            yy=y0+350+int((1-a)*100)
            box(d,(SX0+30,yy,SX1-30,yy+480),44,INK,sh=0)
            d.text(((SX0+SX1)//2,yy+55),"Leaving a voicemail...",font=bo(36),fill=col,anchor="mm")
            msg=["Hi, it's the pharmacy.","Your order is ready","for pickup today.","Call us back anytime."]
            chars=int(max(0,p-0.5)*190)
            for k,m in enumerate(msg):
                d.text((SX0+80,yy+130+k*58),m[:max(0,chars)],font=md(40),fill=WHITE,anchor="lm"); chars-=len(m)
            for k in range(22):
                hh=8+int(26*abs(math.sin(t*7+k*0.9)))
                x=SX0+90+k*29; d.rounded_rectangle((x,yy+420-hh,x+14,yy+420+hh),7,fill=col)
    else:  # screening
        d.text((SX0+40,y0+200),"SCREEN UNKNOWN CALLERS",font=bo(32),fill=GREY,anchor="lm")
        sel=1 if p>0.4 else 0
        for k,lab in enumerate(["Never","Ask Reason for Calling","Silence"]):
            yy=y0+235+k*125
            row(d,yy,lab,hi=(ease((p-0.25)/0.15) if k==1 else 0),col=col,val=" ")
            if k==sel:
                d.line([(SX1-120,yy+56),(SX1-98,yy+78),(SX1-60,yy+34)],fill=INK,width=11,joint="curve")
        if 0.24<p<0.55: tapdot(d,SX1-250,y0+416,t*1.6,col)
        a=ease((p-0.6)/0.15)
        if a>0:
            yy=y0+630+int((1-a)*80)
            box(d,(SX0+40,yy,SX1-40,yy+170),40,CREAM)
            d.text((SX0+80,yy+55),"Unknown caller",font=bk(36),fill=INK,anchor="lm")
            d.text((SX0+80,yy+115),"\"Delivery for you, at the door.\"",font=fit("\"Delivery for you, at the door.\"",md,38,SX1-SX0-170),fill=INK,anchor="lm")

def screen_call(d,y0,it,p,t,col):
    kind=it["kind"]; cx=(SX0+SX1)//2
    d.rounded_rectangle((SX0,y0,SX1,PY+PH-26),90,fill=(44,38,60))
    who="Alex" if kind=="record" else "Airline support"
    secs=int(14+p*30) if kind=="record" else int(724+p*60)
    d.text((cx,y0+135),who,font=bk(60),fill=WHITE,anchor="mm")
    d.text((cx,y0+200),f"{secs//60:02d}:{secs%60:02d}",font=md(40),fill=(200,194,214),anchor="mm")
    label="Call Recording" if kind=="record" else "Hold Assist"
    opened=ease((p-0.3)/0.1); active=p>0.6
    # buttons
    for k,lab in enumerate(["Mute","Keypad","Speaker","More"]):
        x=SX0+105+k*188; y=y0+300
        hi=(k==3 and p>0.12)
        d.ellipse((x-62,y-62,x+62,y+62),fill=col if hi else (92,84,112),outline=INK,width=5)
        if k==3:
            for j in (-1,0,1): d.ellipse((x+j*30-9,y-9,x+j*30+9,y+9),fill=INK if hi else WHITE)
        d.text((x,y+95),lab,font=md(30),fill=WHITE,anchor="mm")
    if 0.1<p<0.3: tapdot(d,SX0+105+3*188,y0+300,t*1.6,col)
    if opened>0 and not active:
        yy=y0+440+int((1-opened)*60)
        box(d,(SX0+80,yy,SX1-80,yy+150),40,col)
        d.text((cx,yy+75),label,font=bk(52),fill=INK,anchor="mm")
        if p>0.42: tapdot(d,SX1-150,yy+90,t*1.6,CREAM)
    if active:
        a=back((p-0.6)/0.15); yy=y0+440+int((1-a)*60)
        box(d,(SX0+40,yy,SX1-40,yy+400),44,CREAM,sh=0)
        if kind=="record":
            if int(t*2.5)%2==0: d.ellipse((SX0+90,yy+45,SX0+130,yy+85),fill=RED)
            d.text((SX0+150,yy+65),"Recording",font=bk(46),fill=INK,anchor="lm")
            for k in range(24):
                hh=10+int(60*abs(math.sin(t*6+k*0.7)*math.sin(k*0.4+1)))
                x=SX0+85+k*26; d.rounded_rectangle((x,yy+185-hh,x+13,yy+185+hh),6,fill=RED)
            box(d,(SX0+90,yy+285,SX1-90,yy+370),30,col,sh=0,w=4)
            d.text((cx,yy+328),"Saved to Notes",font=bo(38),fill=INK,anchor="mm")
        else:
            if p<0.8:
                d.text((cx,yy+70),"Holding for you",font=bk(48),fill=INK,anchor="mm")
                for k in range(3):
                    r=20+int(10*max(0,math.sin(t*5-k*0.9)))
                    d.ellipse((cx-90+k*90-r,yy+190-r,cx-90+k*90+r,yy+190+r),fill=col,outline=INK,width=5)
                d.text((cx,yy+310),"Keep your ringer on",font=md(38),fill=GREY,anchor="mm")
            else:
                handset(d,cx,yy+122,68,GREEN,-2.356+math.sin(t*28)*0.18)
                d.text((cx,yy+210),"An agent is ready",font=bk(48),fill=INK,anchor="mm")
                box(d,(cx-200,yy+265,cx+200,yy+365),50,GREEN,sh=8)
                d.text((cx,yy+315),"Join call",font=bk(44),fill=WHITE,anchor="mm")

def phone(im,it,p,t,col,dy=0):
    d=ImageDraw.Draw(im); py=PY+dy
    d.rounded_rectangle((PX+22,py+22,PX+PW+22,py+PH+22),112,fill=INK)
    d.rounded_rectangle((PX,py,PX+PW,py+PH),112,fill=INK)
    d.rounded_rectangle((SX0,py+26,SX1,py+PH-26),90,fill=(244,240,246))
    if it["kind"] in ("record","hold"): screen_call(d,py+26,it,p,t,col)
    else: screen_settings(d,py+26,it,p,t,col)
    d.rounded_rectangle((W//2-105,py+46,W//2+105,py+98),26,fill=INK)

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; col=BG[i]
    im=bg(t,col); d=ImageDraw.Draw(im)
    p=lt/dur
    # number sticker
    a=back(lt/0.4)
    s=Image.new("RGBA",(300,300),(0,0,0,0)); sd=ImageDraw.Draw(s)
    sd.ellipse((22,22,282,282),fill=INK); sd.ellipse((10,10,270,270),fill=CREAM,outline=INK,width=8)
    sd.text((140,142),str(it["n"]),font=bk(190),fill=INK,anchor="mm")
    s=s.rotate(-8+5*math.sin(t*2),resample=Image.BICUBIC)
    sz=max(10,int(280*a)); s=s.resize((sz,sz),Image.LANCZOS)
    im.paste(s,(175-sz//2,195-sz//2),s)
    ox=int((1-ease((lt-0.08)/0.35))*800)
    l1,l2=it["title"]
    f=fit(max(it["title"],key=len),bk,112,W-370)
    d.text((335+ox,135),l1,font=f,fill=INK,anchor="lm")
    d.text((335+ox,248),l2,font=f,fill=CREAM,anchor="lm",stroke_width=7,stroke_fill=INK)
    d.text((W//2-ox,360),it["tag"],font=bo(42),fill=INK,anchor="mm")
    # stacked path bars, typed out
    path=it["path"]; n=len(path)
    step=min(100,int(430/n)); bh=step-18
    for k,txt in enumerate(path):
        st=0.25+k*(dur*0.5/n); q=(lt-st)/0.35
        if q<=0: continue
        y=415+k*step; x=60+k*34
        last=(k==n-1)
        box(d,(x,y,x+int((W-130-k*34)*ease(q*1.6)),y+bh),bh//2,INK if last else CREAM,sh=7,w=5)
        shown=txt[:int(len(txt)*min(1,q*1.1))]
        d.text((x+42,y+bh/2),shown,font=fit(txt,bk if last else bo,46 if bh>70 else 40,W-250-k*34),fill=col if last else INK,anchor="lm")
    dy=int((1-ease(lt/0.5))*500)+int(7*math.sin(t*1.7))
    phone(im,it,p,t,col,dy)
    d=ImageDraw.Draw(im)
    d.text((W//2,1892),"Illustration. Availability and menus vary.",font=md(26),fill=(170,164,180),anchor="mm")
    return slats(im,lt,BG[i])

def hook_frame(lt,dur,t):
    im=bg(t,MUSTARD); d=ImageDraw.Draw(im)
    a=1.0+0.25*(1-ease(lt/0.35))
    d.text((290,430),"5",font=bk(int(640*a)),fill=CREAM,anchor="mm",stroke_width=14,stroke_fill=INK)
    # ringing handset
    box(d,(600,250,990,640),90,TOMATO,sh=18,w=8)
    handset(d,795,445,125,CREAM,-2.356+(math.sin(t*30)*0.2 if (t%1.0)<0.6 else 0))
    d.text((W//2,860),"iPHONE",font=bk(236),fill=INK,anchor="mm")
    box(d,(70,990,W-70,1230),50,INK,sh=0)
    d.text((W//2,1108),"CALL TRICKS",font=fit("CALL TRICKS",bk,170,W-220),fill=MUSTARD,anchor="mm")
    b=back((lt-0.5)/0.4)
    if b>0.05:
        y=1330+int((1-b)*120)
        box(d,(120,y,W-120,y+230),46,CREAM)
        d.text((W//2,y+75),"#1 waits on hold",font=bk(64),fill=INK,anchor="mm")
        d.text((W//2,y+160),"so you don't have to",font=bo(52),fill=TOMATO,anchor="mm")
    return im

NAMES=[(5,"Unknown Callers list"),(4,"Live Voicemail"),(3,"Call Recording"),(2,"Call Screening"),(1,"Hold Assist")]
def outro_frame(lt,dur,t):
    im=bg(t,LILAC); d=ImageDraw.Draw(im)
    d.text((W//2,150),"5 CALL TRICKS",font=bk(120),fill=CREAM,anchor="mm",stroke_width=9,stroke_fill=INK)
    for k,(num,nm) in enumerate(NAMES):
        a=ease((lt-k*0.09)/0.3)
        if a<=0: continue
        y=260+k*112; x=90+int((1-a)*900)
        box(d,(x,y,x+W-190,y+88),44,CREAM,sh=8,w=5)
        d.ellipse((x+12,y+10,x+80,y+78),fill=BG[k],outline=INK,width=5)
        d.text((x+46,y+44),str(num),font=bk(40),fill=INK,anchor="mm")
        d.text((x+110,y+44),nm,font=bo(46),fill=INK,anchor="lm")
    b=back((lt-0.4)/0.4)
    if b>0.05:
        y=860+int((1-b)*90)
        box(d,(70,y,W-90,y+250),50,TOMATO)
        d.text((W//2-10,y+80),"Which one did you not know?",font=fit("Which one did you not know?",bk,66,W-230),fill=INK,anchor="mm")
        d.text((W//2-10,y+175),"COMMENT BELOW",font=bk(76),fill=CREAM,anchor="mm",stroke_width=5,stroke_fill=INK)
    u=ease((lt-0.7)/0.4)
    if u>0:
        y=1180+int((1-u)*90)
        box(d,(40,y,W-60,y+320),46,INK,sh=0)
        d.text((W//2-10,y+90),"Full guide:",font=bk(96),fill=MUSTARD,anchor="mm")
        d.text((W//2-10,y+220),URL,font=fit(URL,bo,56,W-170),fill=WHITE,anchor="mm")
    return slats(im,lt,TOMATO)

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st; kind=segs[k][0]
    if kind=="hook": return hook_frame(lt,dur,t)
    if kind=="outro": return outro_frame(lt,dur,t)
    return item_frame(k-1,lt,dur,t)

def thumb():
    im=bg(0.4,TOMATO); d=ImageDraw.Draw(im)
    d.text((300,400),"5",font=bk(660),fill=CREAM,anchor="mm",stroke_width=16,stroke_fill=INK)
    box(d,(610,220,1000,610),90,MUSTARD,sh=18,w=8); handset(d,805,415,125,INK,-2.356)
    d.text((W//2,850),"iPHONE",font=bk(236),fill=INK,anchor="mm")
    box(d,(60,990,W-60,1260),56,INK,sh=0)
    d.text((W//2,1122),"CALL TRICKS",font=fit("CALL TRICKS",bk,176,W-200),fill=MUSTARD,anchor="mm")
    box(d,(150,1360,W-150,1540),90,CREAM,sh=16,w=8)
    d.text((W//2,1450),"STUCK ON HOLD?",font=fit("STUCK ON HOLD?",bk,86,W-380),fill=INK,anchor="mm")
    return im

if len(sys.argv)>1 and sys.argv[1]=="preview":
    print("TOT",TOT,[round(b[0],2) for b in bounds])
    for k,(st,en) in enumerate(bounds):
        for j,fr in enumerate((0.35,0.9)):
            frame(st+(en-st)*fr).resize((360,640)).save(f"{O}/prev_{k}_{j}.png")
    frame(TOT-0.3).save(f"{O}/last.png")
    thumb().save(f"{O}/thumb.jpg",quality=92)
    sheet=Image.new("RGB",(360*7,1280),WHITE)
    for k in range(7):
        for j in range(2): sheet.paste(Image.open(f"{O}/prev_{k}_{j}.png"),(360*k,640*j))
    sheet.save(f"{O}/sheet.png"); sys.exit()

N=int(TOT*FPS)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(N): p.stdin.write(frame(fi/FPS).tobytes())
p.stdin.close(); p.wait()
thumb().save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
