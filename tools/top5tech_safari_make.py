import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
# Top5tech: 5 iPhone Safari tricks. Midnight indigo + aqua + sun yellow + coral. Anton headlines, DM Sans body,
# DejaVu mono for the step chips. Layout: giant countdown number + stacked step chips on the LEFT, phone on the RIGHT.
# Transition: aqua iris closing/opening. Music: warm synth pad + soft pulsing bass (no arpeggio). Voice am_adam.
B="/home/claude/tts"; O=f"{B}/top5_safari"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
GF="/usr/share/fonts/truetype/google-fonts/ofl"
ANT=f"{GF}/anton/Anton-Regular.ttf"; DMS=f"{GF}/dmsans/DMSans[opsz,wght].ttf"
MONO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
_fc={}
def _f(path,s,var=None):
    k=(path,s,var)
    if k not in _fc:
        f=ImageFont.truetype(path,s)
        if var:
            try: f.set_variation_by_name(var)
            except Exception: pass
        _fc[k]=f
    return _fc[k]
def an(s): return _f(ANT,s)
def db(s): return _f(DMS,s,"Bold")
def dm(s): return _f(DMS,s,"Medium")
def mo(s): return _f(MONO,s)
BG0=(12,14,44); BG1=(34,26,92); AQUA=(64,224,230); SUN=(255,205,60); CORAL=(255,98,112); PAPER=(246,247,252)
INK=(20,22,48); GREY=(132,136,160); LIGHT=(228,230,240); BLUE=(10,122,255)
CARDC=[(255,214,170),(186,230,255),(214,255,200),(255,196,214),(222,210,255),(255,240,170)]

ITEMS=[
 dict(n=5,title="PIN A TAB",tag="Keep it at the top of the group",kind="pin",
  path=["Touch & hold a tab","Tap Pin Tab"],
  say="Number five. Touch and hold a tab, then tap Pin Tab. It stays parked at the top of your group, ready when you need it."),
 dict(n=4,title="TAB GROUPS",tag="Sort tabs by topic",kind="groups",
  path=["Touch & hold a tab","Move Tab","New Tab Group"],
  say="Four. Touch and hold a tab, tap Move Tab, then New Tab Group. Name it, and work stuff finally stays away from trip planning."),
 dict(n=3,title="REOPEN CLOSED TABS",tag="Undo the oops",kind="recent",
  path=["Touch & hold New Tab","Pick a closed tab"],
  say="Three. Closed a page by accident? Touch and hold the New Tab button. Your recently closed tabs are right there."),
 dict(n=2,title="CLOSE ALL TABS",tag="One hold, clean slate",kind="closeall",
  path=["Touch & hold Done","Close All Tabs"],
  say="Two. Drowning in tabs? Touch and hold Done, then tap Close All Tabs. Fourteen gone in one move."),
 dict(n=1,title="HIDE DISTRACTIONS",tag="Zap pop-ups and banners",kind="hide",
  path=["Page Menu","Hide Distracting Items","Tap an item, then Hide"],
  say="And number one. Open the Page Menu and tap Hide Distracting Items. Tap the banner that annoys you, hit Hide, and it's gone."),
]
HOOK_SAY="Five Safari tricks on your iPhone that save you tons of time. Number one is my favorite."
OUT_SAY="Which one did you not know? Comment below, and grab the full guide on our blog."
URL="kittenpawtutorials.com/en/iphone-safari-tricks"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
VOICE="am_adam"
def say(t):
    a,_=K.create(t,voice=VOICE,speed=1.18,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.3)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.3,0.5))
segs.append(("outro",None,say(OUT_SAY),0.25,2.6))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
# music: pad (detuned saws, slow chord change) + bass pulse
mus=np.zeros_like(v)
CH=[(110.0,164.81,220.0,277.18),(98.0,146.83,196.0,246.94),(87.31,130.81,174.61,220.0),(98.0,146.83,196.0,293.66)]
spb=60/96
for i,f0 in enumerate(range(0,int(TOT/(spb*8))+1)):
    a0=int(i*spb*8*SR); a1=min(len(v),int((i+1)*spb*8*SR)+int(0.6*SR))
    if a0>=len(v): break
    n=a1-a0; x=np.arange(n)/SR; ch=CH[i%4]; seg=np.zeros(n)
    for f in ch:
        for dt in (-0.4,0.4):
            seg+=((2*((f*(1+dt/100)*x)%1)-1))*0.05
    en=np.minimum(1,x/0.5)*np.minimum(1,(x[-1]-x)/0.6+0.0)
    mus[a0:a1]+=seg*en
# lowpass the pad crudely
k=np.ones(18)/18; mus=np.convolve(mus,k,mode="same")
for i in range(int(TOT/spb)+1):
    a0=int(i*spb*SR); n=int(0.35*SR)
    if a0>=len(v): break
    x=np.arange(n)/SR; f=CH[(i//8)%4][0]/2
    b=np.sin(2*np.pi*f*x)*np.exp(-x*7)*0.5
    a1=min(len(v),a0+n); mus[a0:a1]+=b[:a1-a0]
mus*=10**(-24/20)
fx=np.zeros_like(v)
for st,_ in bounds[1:]:  # soft whoosh at each cut
    m=int(0.35*SR); xx=np.arange(m)/SR; i0=int(max(0,st-0.05)*SR)
    nz=np.random.default_rng(int(st*100)).normal(0,1,m)*np.sin(np.pi*np.minimum(1,xx/0.35))*0.10
    nz=np.convolve(nz,np.ones(6)/6,mode="same"); e=min(len(fx)-i0,m); fx[i0:i0+e]+=nz[:e]
env=np.minimum(1,np.minimum(tt/0.5,(tt[-1]-tt)/1.5))
mx=v*0.95+mus*env+fx; mx=mx/np.abs(mx).max()*0.89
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
def wrap2(s,ff,size,maxw):
    if tw(s,ff(size))<=maxw: return [s]
    w=s.split(" "); best=None
    for i in range(1,len(w)):
        a=" ".join(w[:i]); b=" ".join(w[i:]); m=max(tw(a,ff(size)),tw(b,ff(size)))
        if best is None or m<best[0]: best=(m,[a,b])
    return best[1] if best else [s]

base=Image.new("RGB",(W,H)); bd=ImageDraw.Draw(base)
for y in range(H): bd.line([(0,y),(W,y)],fill=lerp(BG0,BG1,y/H))
base=base.convert("RGBA")
def background(t):
    im=base.copy(); lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    # slowly drifting concentric rings (browser "radar") bottom-left + dotted grid
    for k in range(6):
        r=200+k*170+int(18*math.sin(t*0.9+k)); al=int(34-k*4)
        d.ellipse((120-r,1500-r,120+r,1500+r),outline=AQUA+(max(6,al),),width=3)
    ox=(t*14)%90
    for gx in range(-1,W//90+2):
        for gy in range(0,H//90+1):
            x=gx*90+ox; y=gy*90
            d.ellipse((x-2,y-2,x+2,y+2),fill=(255,255,255,26))
    im.alpha_composite(lay); return im

def iris(im,lt,cx=W//2,cy=H//2):
    # aqua disc closes in then opens (reveal) at the start of a segment
    if lt>0.45: return im
    p=ease(lt/0.45); r=int(1500*(1-p))
    if r<=2: return im
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.ellipse((cx-r-26,cy-r-26,cx+r+26,cy+r+26),fill=SUN+(255,))
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=AQUA+(255,))
    im.alpha_composite(lay); return im

# ---------- phone scenes ----------
PW,PH=660,1200; SW,SH=PW-32,PH-32
def finger(d,x,y,r=34,al=200,col=CORAL,ring=0.0):
    d.ellipse((x-r-12,y-r-12,x+r+12,y+r+12),fill=col+(60,)); d.ellipse((x-r,y-r,x+r,y+r),fill=col+(al,))
    if ring>0:
        rr=int(r+14+70*ring); d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=col+(int(200*(1-ring)),),width=6)

def toolbar(d,hl=None,done=False):
    y=SH-120; d.rectangle((0,y,SW,SH),fill=(250,250,254))
    d.line([(0,y),(SW,y)],fill=LIGHT,width=2)
    pos={}
    xs=[SW*0.12,SW*0.31,SW*0.5,SW*0.69,SW*0.88]
    for k,x in enumerate(xs):
        cy=y+58
        if k==2 and not done:  # plus button
            d.rounded_rectangle((x-30,cy-30,x+30,cy+30),16,outline=BLUE,width=5)
            d.line([(x-14,cy),(x+14,cy)],fill=BLUE,width=5); d.line([(x,cy-14),(x,cy+14)],fill=BLUE,width=5)
            pos["new"]=(x,cy)
        elif k==2 and done:
            d.rounded_rectangle((x-70,cy-30,x+70,cy+30),30,fill=(226,236,255)); d.text((x,cy),"Done",font=db(34),fill=BLUE,anchor="mm"); pos["done"]=(x,cy)
        elif k==0:
            d.rounded_rectangle((x-28,cy-24,x+28,cy+24),12,outline=(150,154,176),width=4)
            for j in range(3): d.ellipse((x-20+j*17,cy-4,x-14+j*17,cy+2),fill=(150,154,176))
            pos["menu"]=(x,cy)
        else:
            d.rounded_rectangle((x-24,cy-24,x+24,cy+24),10,outline=(190,194,210),width=4)
    return pos

def card(d,x,y,w,h,col,k,scale=1.0,pin=False,al=255):
    cx,cy=x+w/2,y+h/2; w2,h2=w*scale,h*scale; x0,y0=cx-w2/2,cy-h2/2
    d.rounded_rectangle((x0,y0,x0+w2,y0+h2),26,fill=PAPER,outline=(214,216,228),width=3)
    d.rounded_rectangle((x0+14,y0+14,x0+w2-14,y0+h2*0.38),16,fill=col)
    for j in range(3):
        ww=(w2-44)*(1-0.18*((k+j)%3)); yy=y0+h2*0.48+j*h2*0.13
        d.rounded_rectangle((x0+22,yy,x0+22+ww,yy+14*scale),7,fill=LIGHT)
    if pin:
        px,py=x0+w2-30,y0+30; d.ellipse((px-20,py-20,px+20,py+20),fill=SUN); d.ellipse((px-7,py-7,px+7,py+7),fill=INK)

GW,GH,GG=270,330,20; GX,GY=(SW-2*GW-GG)//2,140
def slot(i): return (GX+(i%2)*(GW+GG),GY+(i//2)*(GH+GG))

def popup(d,x,y,w,rows,hi=-1,hv=0.0,rh=92,title=None,coral=-1):
    x=max(14,min(x,SW-w-20))
    th=60 if title else 0; hgt=rh*len(rows)+th
    d.rounded_rectangle((x+6,y+10,x+w+6,y+hgt+10),30,fill=(0,0,30,70))
    d.rounded_rectangle((x,y,x+w,y+hgt),30,fill=(255,255,255),outline=(206,208,222),width=3)
    if title: d.text((x+28,y+30),title,font=dm(28),fill=GREY,anchor="lm")
    for r,txt in enumerate(rows):
        cy=y+th+r*rh+rh//2
        if r==hi and hv>0: d.rounded_rectangle((x+10,cy-rh//2+6,x+w-10,cy+rh//2-6),22,fill=lerp((255,255,255),(255,242,190),hv))
        elif r: d.line([(x+30,cy-rh//2),(x+w-30,cy-rh//2)],fill=LIGHT,width=2)
        col=CORAL if r==coral else INK
        d.text((x+30,cy),txt,font=fit(txt,db,34,w-70),fill=col,anchor="lm")
    return hgt

def phone(it,lt,dur,t):
    im=Image.new("RGBA",(PW,PH),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,PW-1,PH-1),84,fill=(8,8,26)); d.rounded_rectangle((16,16,PW-17,PH-17),70,fill=(240,241,248))
    scr=Image.new("RGBA",(SW,SH),(240,241,248,255)); sd=ImageDraw.Draw(scr); lay=Image.new("RGBA",(SW,SH),(0,0,0,0)); ld=ImageDraw.Draw(lay)
    d.rounded_rectangle((PW//2-80,36,PW//2+80,72),18,fill=(8,8,26))
    kind=it["kind"]; q=lambda a,b: ease((lt-dur*a)/(dur*(b-a)))
    if kind=="pin":
        sd.text((SW//2,70),"6 Tabs",font=db(38),fill=INK,anchor="mm")
        order=[3,0,1,2,4,5]; mv=q(0.62,0.82)
        for k in range(6):
            nk=order.index(k); a=slot(k); b=slot(nk)
            x=a[0]+(b[0]-a[0])*mv; y=a[1]+(b[1]-a[1])*mv
            pr=k==3; sc=1.0+(0.05*q(0.22,0.34)*(1-q(0.5,0.6)) if pr else 0)
            card(sd,x,y,GW,GH,CARDC[k],k,sc,pin=(pr and mv>0.85))
        toolbar(sd)
        cx,cy=slot(3); cx+=GW//2; cy+=GH//2
        if 0.12<lt/dur<0.7:
            fy=cy-20+(120 if lt/dur>0.5 else 0)*0
        mh=q(0.34,0.46)*(1-q(0.6,0.66))
        if mh>0:
            hi=1; hv=q(0.46,0.54)
            popup(sd,cx-GW//2-10,cy+GH//2-90,350,["Move Tab","Pin Tab","Close Tab"],hi,hv,title=None)
        fx,fy=(cx,cy) if lt/dur<0.5 else (cx+60,cy+GH//2-90+92+46)
        if 0.12<lt/dur<0.62: finger(ld,fx,fy,ring=(q(0.14,0.34) if lt/dur<0.34 else 0))
    elif kind=="groups":
        sd.text((SW//2,70),"6 Tabs",font=db(38),fill=INK,anchor="mm")
        for k in range(6): card(sd,*slot(k),GW,GH,CARDC[k],k)
        toolbar(sd)
        cx,cy=slot(1); cx+=GW//2; cy+=GH//2
        m1=q(0.22,0.32)*(1-q(0.78,0.82))
        if m1>0:
            popup(sd,cx-160,cy+40,330,["Move Tab","Pin Tab","Close Tab"],0,q(0.34,0.42))
        m2=q(0.42,0.5)*(1-q(0.78,0.82))
        if m2>0:
            popup(sd,cx-210,cy+150,420,["Work","Trip Plans","New Tab Group"],2,q(0.58,0.66))
        if 0.1<lt/dur<0.75:
            ty=cy if lt/dur<0.34 else (cy+86 if lt/dur<0.58 else cy+150+92*2+46)
            tx=cx if lt/dur<0.34 else cx+(0 if lt/dur<0.58 else 40)
            finger(ld,tx,ty,ring=(q(0.12,0.3) if lt/dur<0.3 else 0))
        gb=q(0.8,0.92)
        if gb>0:
            y=SH-250+int((1-gb)*200); sd.rounded_rectangle((20,y,SW-20,y+110),55,fill=(255,255,255),outline=(206,208,222),width=3)
            xx=44
            for lab,act in (("All Tabs",0),("Trip",0),("Gift Ideas",1)):
                ww=tw(lab,db(32))+50
                sd.rounded_rectangle((xx,y+14,xx+ww,y+96),40,fill=SUN if act else LIGHT); sd.text((xx+ww/2,y+55),lab,font=db(32),fill=INK,anchor="mm"); xx+=ww+14
    elif kind=="recent":
        sd.rounded_rectangle((40,70,SW-40,150),40,fill=(255,255,255)); sd.text((SW//2,110),"search or enter site name",font=dm(30),fill=GREY,anchor="mm")
        sd.rounded_rectangle((40,200,SW-40,520),28,fill=CARDC[1])
        for j in range(8):
            ww=(SW-120)*(1-0.15*(j%3)); sd.rounded_rectangle((60,570+j*58,60+ww,586+j*58),8,fill=LIGHT)
        pos=toolbar(sd); nx,ny=pos["new"]
        mh=q(0.3,0.42)*(1-q(0.8,0.86))
        if mh>0:
            h=3*84+66; popup(sd,SW//2-250,ny-h-50,500,["Recipe ideas","Flight deals","Gift guide"],0,q(0.55,0.65),rh=84,title="Recently Closed Tabs")
        if 0.12<lt/dur<0.78:
            if lt/dur<0.5: finger(ld,nx,ny,ring=q(0.14,0.4)%1 if lt/dur<0.4 else 0)
            else: finger(ld,SW//2-100,ny-h-50+66+42)
        rv=q(0.78,0.9)
        if rv>0:
            sd.rounded_rectangle((60,400,SW-60,400+130),30,fill=INK+(int(235*rv),)); sd.text((SW//2,465),"Tab reopened",font=db(44),fill=AQUA,anchor="mm")
    elif kind=="closeall":
        n_cards=int(14-14*q(0.72,0.84)); sd.text((SW//2,70),f"{n_cards} Tabs",font=db(38),fill=INK,anchor="mm")
        cl=q(0.66,0.84)
        for k in range(6):
            x,y=slot(k); sc=1-cl;
            if sc>0.2: card(sd,x,y+int(cl*-40),GW,GH,CARDC[k],k,sc)
        if cl>0.85:
            sd.text((SW//2,SH//2-60),"All clear",font=an(90),fill=AQUA if False else INK,anchor="mm")
        pos=toolbar(sd,done=True); dx,dy=pos["done"]
        mh=q(0.28,0.4)*(1-q(0.6,0.66))
        if mh>0:
            popup(sd,SW//2-230,dy-92-50,460,["Close All 14 Tabs"],0,q(0.46,0.56),rh=92,coral=0)
        if 0.12<lt/dur<0.62:
            if lt/dur<0.44: finger(ld,dx,dy,ring=q(0.14,0.4))
            else: finger(ld,SW//2,dy-50-46)
    elif kind=="hide":
        ban=1-q(0.78,0.9); shift=q(0.8,0.92)
        sd.text((60,76),"Daily News",font=db(40),fill=INK,anchor="lm")
        sd.rounded_rectangle((40,130,SW-40,400),28,fill=CARDC[0])
        y=430
        for j in range(3):
            ww=(SW-120)*(1-0.12*(j%3)); sd.rounded_rectangle((60,y,60+ww,y+18),9,fill=(200,204,222)); y+=44
        by=y+10
        if ban>0.02:
            bh=int(250*ban); sel=q(0.52,0.62)
            sd.rounded_rectangle((40,by,SW-40,by+bh),26,fill=(255,236,236) if sel<0.5 else (255,214,214),outline=CORAL if sel>0.3 else (240,190,190),width=6 if sel>0.3 else 3)
            if bh>180:
                sd.text((SW//2,by+70),"SUBSCRIBE NOW",font=an(52),fill=CORAL,anchor="mm"); sd.text((SW//2,by+130),"Pop-up banner",font=dm(30),fill=GREY,anchor="mm")
                if sel>0.5:
                    sd.rounded_rectangle((SW//2-80,by+160,SW//2+80,by+226),33,fill=INK); sd.text((SW//2,by+193),"Hide",font=db(36),fill=SUN,anchor="mm")
        y=by+int(270*ban)+30
        for j in range(5):
            ww=(SW-120)*(1-0.12*((j+1)%3)); sd.rounded_rectangle((60,y,60+ww,y+18),9,fill=(200,204,222)); y+=44
        pos=toolbar(sd); mx_,my_=pos["menu"]
        mh=q(0.18,0.3)*(1-q(0.46,0.52))
        if mh>0:
            popup(sd,24,my_-3*92-50,470,["Show Reader","Hide Toolbar","Hide Distracting Items"],2,q(0.34,0.44))
        if lt/dur<0.2: finger(ld,mx_,my_,ring=q(0.04,0.2))
        elif lt/dur<0.46: finger(ld,150,my_-3*92-50+92*2+46)
        elif lt/dur<0.66: finger(ld,SW//2,by+60)
        elif lt/dur<0.78: finger(ld,SW//2,by+193)
    scr.alpha_composite(lay)
    m=Image.new("L",scr.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,SW-1,SH-1),64,fill=255)
    im.paste(scr,(16,16),m)
    return im

# ---------- frames ----------
PX,PY=380,370
def chips(im,it,lt,dur):
    d=ImageDraw.Draw(im); y=840; path=it["path"]; n=len(path)
    cur=min(n-1,int(max(0,lt-0.5)/max(0.1,dur*0.6)*n))
    for k,s in enumerate(path):
        a=ease((lt-0.35-k*0.18)/0.35)
        if a<=0: continue
        lines=wrap2(s,db,34,270); h=24+len(lines)*44
        x0=40-int((1-a)*300); on=(k<=cur)
        d.rounded_rectangle((x0,y,x0+320,y+h),26,fill=SUN if k==cur else (22,26,78),outline=AQUA if on else (60,66,130),width=3)
        d.ellipse((x0+14,y+h//2-17,x0+48,y+h//2+17),fill=INK if k==cur else AQUA); d.text((x0+31,y+h//2),str(k+1),font=mo(24),fill=SUN if k==cur else INK,anchor="mm")
        for j,ln in enumerate(lines):
            d.text((x0+62,y+12+22+j*44),ln,font=db(34),fill=INK if k==cur else PAPER,anchor="lm")
        y+=h+22
    return im

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; im=background(t); d=ImageDraw.Draw(im)
    a=ease(lt/0.5)
    pill=f"TRICK {it['n']}"; pw=tw(pill,mo(38))+50
    d.rounded_rectangle((60,70,60+pw,128),29,fill=AQUA); d.text((60+pw/2,99),pill,font=mo(38),fill=INK,anchor="mm")
    tf=fit(it["title"],an,150,W-120)
    d.text((60,150+int((1-a)*60)),it["title"],font=tf,fill=PAPER,anchor="lt")
    d.text((64,150+tf.size+14),it["tag"],font=dm(42),fill=SUN,anchor="lt")
    # giant countdown number, left
    sc=1+0.04*math.sin(t*2.0)
    d.text((40,420),str(it["n"]),font=an(int(430*sc)),fill=AQUA,anchor="lt")
    chips(im,it,lt,dur); d=ImageDraw.Draw(im)
    ph=phone(it,lt,dur,t); z=0.98+0.02*(lt/dur)
    phs=ph.resize((int(PW*z),int(PH*z)),Image.LANCZOS)
    s_in=ease((lt-0.1)/0.5)
    im.alpha_composite(phs,(PX+int((1-s_in)*400),PY+(PH-phs.height)//2))
    # progress pips
    for k in range(5):
        x=W//2-160+k*80; done=k<i or (k==i and lt>dur*0.6); cur=(k==i)
        d.rounded_rectangle((x-26,H-250,x+26,H-214),18,fill=SUN if done else ((70,76,150) if cur else (36,40,100)))
    d.text((W//2,H-180),"Mockup for illustration",font=dm(26),fill=(120,126,190),anchor="mm")
    return iris(im,lt,PX+PW//2,PY+PH//2)

def hook_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    a=back(lt/0.4)
    d.text((W//2,360),"5",font=an(max(20,int(620*a))),fill=AQUA,anchor="mm")
    d.text((W//2,730),"iPHONE SAFARI",font=fit("iPHONE SAFARI",an,150,W-80),fill=PAPER,anchor="mm")
    d.text((W//2,905),"TRICKS",font=an(200),fill=SUN,anchor="mm")
    b=ease((lt-0.3)/0.4)
    if b>0:
        y=1060+int((1-b)*50); txt="THAT SAVE YOU TIME"
        pw=tw(txt,an(70))+90
        d.rounded_rectangle((W//2-pw/2,y,W//2+pw/2,y+120),60,fill=CORAL); d.text((W//2,y+62),txt,font=an(70),fill=PAPER,anchor="mm")
    # mini browser tab strip animating
    c=ease((lt-0.6)/0.5)
    if c>0:
        for k in range(5):
            x=130+k*170; yy=1300+int((1-c)*120)+int(8*math.sin(t*2+k))
            d.rounded_rectangle((x,yy,x+150,yy+210),22,fill=PAPER,outline=AQUA if k==4 else (214,216,228),width=5)
            d.rounded_rectangle((x+12,yy+12,x+138,yy+80),12,fill=CARDC[k])
            for j in range(3): d.rounded_rectangle((x+18,yy+104+j*28,x+18+(112-j*20),yy+116+j*28),6,fill=LIGHT)
        d.text((W//2,1600),"Number 1 is my favorite",font=db(50),fill=SUN,anchor="mm")
    return iris(im,lt)

def outro_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    d.text((W//2,150),"5 SAFARI TRICKS",font=fit("5 SAFARI TRICKS",an,130,W-100),fill=PAPER,anchor="mm")
    names=["Pin a tab","Tab Groups","Reopen closed tabs","Close all tabs","Hide Distracting Items"]; nums=[5,4,3,2,1]
    for k,nm in enumerate(names):
        y=260+k*108; a=ease((lt-k*0.1)/0.3)
        if a<=0: continue
        x0=70+int((1-a)*320)
        d.rounded_rectangle((x0,y,x0+W-140,y+90),26,fill=(22,26,78),outline=(60,66,130),width=3)
        d.rounded_rectangle((x0+18,y+14,x0+80,y+76),16,fill=AQUA); d.text((x0+49,y+45),str(nums[k]),font=an(44),fill=INK,anchor="mm")
        d.text((x0+104,y+45),nm,font=db(42),fill=PAPER,anchor="lm")
    b=back((lt-0.5)/0.45)
    if b>0.02:
        y0=830; hgt=int(250*min(1.05,b))
        d.rounded_rectangle((70,y0+(250-hgt)//2,W-70,y0+(250+hgt)//2),46,fill=CORAL)
        if b>0.8:
            d.text((W//2,y0+88),"WHICH ONE DID YOU",font=an(74),fill=PAPER,anchor="mm")
            d.text((W//2,y0+172),"NOT KNOW? COMMENT BELOW",font=fit("NOT KNOW? COMMENT BELOW",an,62,W-200),fill=SUN,anchor="mm")
    u=ease((lt-1.0)/0.5)
    if u>0:
        y0=1180+int((1-u)*60)
        d.rounded_rectangle((50,y0,W-50,y0+380),44,fill=(246,247,252))
        d.text((W//2,y0+80),"FULL GUIDE:",font=an(84),fill=(20,22,48),anchor="mm")
        d.text((W//2,y0+200),URL,font=fit(URL,db,50,W-170),fill=(10,90,200),anchor="mm")
        d.text((W//2,y0+290),"every step, on our blog",font=dm(40),fill=GREY,anchor="mm")
    return iris(im,lt)

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st; kind=segs[k][0]
    if kind=="hook": im=hook_frame(lt,dur,t)
    elif kind=="outro": im=outro_frame(lt,dur,t)
    else: im=item_frame(k-1,lt,dur,t)
    return im.convert("RGB")

def thumb():
    im=background(1.0); d=ImageDraw.Draw(im)
    ph=phone(ITEMS[4],ITEMS[4]["say"] and 3.4,4.2,1.0)
    phs=ph.resize((int(PW*0.78),int(PH*0.78)),Image.LANCZOS); im.alpha_composite(phs,(W-phs.width-30,820))
    d.text((60,60),"5",font=an(700),fill=AQUA,anchor="lt")
    d.text((60,760),"iPHONE",font=an(170),fill=PAPER,anchor="lt")
    d.text((60,930),"SAFARI",font=an(170),fill=PAPER,anchor="lt")
    d.text((60,1100),"TRICKS",font=an(170),fill=SUN,anchor="lt")
    d.rounded_rectangle((50,1330,500,1450),60,fill=CORAL); d.text((275,1390),"SAVE TIME",font=an(74),fill=PAPER,anchor="mm")
    return im.convert("RGB")

if len(sys.argv)>1 and sys.argv[1]=="preview":
    print("TOT",TOT,[round(b[0],2) for b in bounds])
    for x_ in sys.argv[2:]: frame(float(x_)).save(f"{O}/prev_{float(x_):05.1f}.png")
    thumb().save(f"{O}/thumb.jpg",quality=92)
    sys.exit()

N=int(TOT*FPS)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(N): p.stdin.write(frame(fi/FPS).tobytes())
p.stdin.close(); p.wait()
thumb().save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
