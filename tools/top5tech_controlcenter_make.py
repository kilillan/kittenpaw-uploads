import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
# Top5tech: 5 iPhone Control Center tricks. "Mixing console" theme: brushed warm-grey metal panel, vertical faders that
# slide in the background, orange / cobalt / lime LED accents, Anton condensed headlines + mono LCD readouts.
# Layout: rotary knob with the number (pointer sweeps into place) + stacked headline top, phone centred, black LCD strip
# at the bottom with breadcrumb chips. Transition: eight vertical faders pull down like shutters. Voice am_michael, synth arp.
B="/home/claude/tts"; O=f"{B}/top5_cc"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
GF="/usr/share/fonts/truetype/google-fonts/ofl"
def _find(d): return f"{GF}/{d}/"+sorted(f for f in os.listdir(f"{GF}/{d}") if f.endswith(".ttf") and "italic" not in f.lower())[0]
ANT=_find("anton"); MONO=_find("anonymouspro"); DMS=_find("dmsans")
_fc={}
def _f(p,s,w=None):
    k=(p,s,w)
    if k not in _fc:
        f=ImageFont.truetype(p,s)
        if w:
            try: f.set_variation_by_axes([w if a.get("name") in (b"Weight","Weight") else a["default"] for a in f.get_variation_axes()])
            except Exception: pass
        _fc[k]=f
    return _fc[k]
def hd(s): return _f(ANT,s)
def mo(s):
    try: return _f(f"{GF}/anonymouspro/AnonymousPro-Bold.ttf",s)
    except Exception: return _f(MONO,s)
def bb(s): return _f(DMS,s,800)
def bm(s): return _f(DMS,s,600)
METAL=(208,208,204); ORG=(255,98,32); COB=(30,64,255); LIME=(176,232,32); INK=(20,22,26); WHITE=(255,255,255)
LCD=(14,26,20); GREY=(120,122,126); DARK=(40,42,48)

ITEMS=[
 dict(n=5,title="TOUCH AND HOLD CAMERA",sub="Jump straight to selfie mode",
  path=["Control Center","Touch and hold Camera","Pick Selfie, Video or Photo"],
  say="Five. Touch and hold the Camera control. Now jump straight to selfie, video, or photo."),
 dict(n=4,title="RESIZE ANY CONTROL",sub="Make the big ones bigger",
  path=["Control Center","Tap Add, top left","Drag the lower right handle"],
  say="Four. Tap the Add button, top left. Then drag the little handle to resize a control."),
 dict(n=3,title="BUILD YOUR OWN SECTION",sub="Keep favorites together",
  path=["Edit Control Center","Tap the bottom circle on the right","Add a Control"],
  say="Three. Still in edit mode? Tap the bottom circle on the right edge, then Add a Control. That is a brand new section."),
 dict(n=2,title="RECORD WITH SOUND",sub="Mic on, then roll",
  path=["Hold Screen Recording","Microphone","Start Recording"],
  say="Two. Touch and hold Screen Recording. Turn on Microphone, then tap Start Recording. It saves to Photos."),
 dict(n=1,title="DIMMABLE FLASHLIGHT",sub="Perfect for bedtime",
  path=["Control Center","Tap Flashlight","Drag the Brightness button"],
  say="Number one. Tap the flashlight, then drag the Brightness button up or down on the image. Bright for the garage, dim for bedtime."),
]
HOOK_SAY="Five iPhone Control Center tricks. Number one gives your flashlight a dimmer."
OUT_SAY="Which one did you not know? Comment below."
URL="kittenpawtutorials.com/en/iphone-control-center-tricks"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="am_michael",speed=1.18,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.2)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.25,0.35))
segs.append(("outro",None,say(OUT_SAY),0.3,2.6))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
mus=np.zeros_like(v); fx=np.zeros_like(v)
rng=np.random.default_rng(23)
def add(buf,at,sig):
    a0=int(at*SR)
    if a0>=len(buf) or a0<0: return
    a1=min(len(buf),a0+len(sig)); buf[a0:a1]+=sig[:a1-a0]
def saw(f,dur,decay,att=0.005):
    x=np.arange(int(dur*SR))/SR
    s=sum(np.sin(2*np.pi*f*h*x)/h for h in range(1,7))
    return s*np.exp(-x*decay)*np.minimum(1,x/att)*np.minimum(1,(dur-x)/0.02)
def kick():
    x=np.arange(int(0.2*SR))/SR
    return np.sin(2*np.pi*(48*x+70*(1-np.exp(-x*30))/30))*np.exp(-x*13)
def clap():
    x=np.arange(int(0.14*SR))/SR; n=rng.standard_normal(len(x)); n=n-np.convolve(n,np.ones(6)/6,"same")
    return n*np.exp(-x*30)*0.7
def hat():
    x=np.arange(int(0.04*SR))/SR; n=np.diff(rng.standard_normal(len(x)),prepend=0); return n*np.exp(-x*110)
beat=60/104
ROOT=[110,87.3,98,82.4]          # A F G E (sub bass roots)
ARP=[[220,261.6,329.6,392],[174.6,220,261.6,349.2],[196,246.9,293.7,392],[164.8,207.7,246.9,329.6]]
for bar in range(int(TOT/(beat*4))+1):
    t0=bar*beat*4
    add(mus,t0,saw(ROOT[bar%4],beat*3.6,0.9)*0.35)
    for k in range(16):
        f=ARP[bar%4][[0,1,2,3,2,1,2,3][k%8]]*(2 if k%8>=4 else 1)
        add(mus,t0+k*beat/4,saw(f,beat/4*1.6,9)*0.10)
    for q in (0,1,2,3): add(mus,t0+q*beat,kick()*0.5)
    for q in (1,3): add(mus,t0+q*beat,clap()*0.16)
    for e in range(8): add(mus,t0+e*beat/2+beat/4,hat()*0.06)
mus*=10**(-19/20)
for k,(st,en) in enumerate(bounds[1:],1):
    n=int(0.35*SR); x=np.arange(n)/SR
    add(fx,max(0,st-0.05),np.sin(2*np.pi*(180+700*x/0.35)*x)*np.sin(np.pi*x/0.35)*0.10)
    if segs[k][0]=="item":
        at=st+(en-st)*0.7
        add(fx,at,saw(880,0.2,16)*0.10); add(fx,at+0.07,saw(1318.5,0.3,12)*0.10)
env=np.minimum(1,np.minimum(tt/0.3,(tt[-1]-tt)/1.5))
mx=v*0.95+mus*env+fx; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- helpers ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x):
    x=max(0,min(1,x)); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
_dd=ImageDraw.Draw(Image.new("RGB",(1,1)))
def tw(s,f): return _dd.textlength(s,font=f)
def fit(s,ff,size,maxw):
    while size>16 and tw(s,ff(size))>maxw: size-=2
    return ff(size)
def wrap(s,ff,size,maxw):
    words=s.split(); lines=[]; cur=""
    for w_ in words:
        c=(cur+" "+w_).strip()
        if tw(c,ff(size))<=maxw: cur=c
        else: lines.append(cur); cur=w_
    lines.append(cur); return lines

# brushed metal base
_r=np.random.default_rng(9)
_row=_r.normal(0,5,(H,1,1)); _px=_r.normal(0,2.5,(H,W,1))
PANEL=Image.fromarray(np.clip(np.zeros((H,W,3),np.float32)+np.array(METAL,np.float32)+_row+_px,0,255).astype(np.uint8))
FAD=[(70,0.5,ORG,0.0),(250,0.34,COB,1.7),(430,0.62,LIME,0.8),(610,0.41,ORG,2.6),(790,0.55,COB,0.3),(970,0.47,LIME,2.1)]
def bg(t):
    im=PANEL.copy(); d=ImageDraw.Draw(im)
    for x,s,col,ph in FAD:
        d.rounded_rectangle((x-9,170,x+9,1840),9,fill=(168,168,164))
        for k in range(14): d.line((x-26,200+k*118,x-14,200+k*118),fill=(150,150,146),width=3)
        y=int(1000+620*math.sin(t*s+ph)*0.9)
        d.rounded_rectangle((x-38,y-24,x+38,y+24),9,fill=(236,236,232),outline=(120,120,116),width=3)
        d.rectangle((x-30,y-3,x+30,y+3),fill=col)
    return im

# ---------- phone ----------
PW,PH=600,860
WALL=np.zeros((PH,PW,3),np.uint8)
for y in range(PH):
    q=y/PH; WALL[y,:]=(int(70-30*q),int(48+80*q),int(150+40*q))
WALLIM=Image.fromarray(WALL)
TILE=(98,104,172); TILEHI=(244,244,252)
TC={"fl":(102,457),"cam":(237,457),"rec":(372,457),"tmr":(507,457)}
def tile(d,cx,cy,s=125,fill=TILE,r=34):
    d.rounded_rectangle((cx-s/2,cy-s/2,cx+s/2,cy+s/2),r,fill=fill)
def icon(d,kind,cx,cy,col,s=1.0):
    if kind=="fl":
        d.rounded_rectangle((cx-14*s,cy-34*s,cx+14*s,cy-6*s),6,fill=col)
        d.polygon([(cx-14*s,cy-4*s),(cx+14*s,cy-4*s),(cx+9*s,cy+34*s),(cx-9*s,cy+34*s)],fill=col)
    elif kind=="cam":
        d.rounded_rectangle((cx-36*s,cy-22*s,cx+36*s,cy+26*s),10,outline=col,width=int(7*s))
        d.ellipse((cx-14*s,cy-8*s,cx+14*s,cy+20*s),outline=col,width=int(6*s))
    elif kind=="rec":
        d.ellipse((cx-34*s,cy-34*s,cx+34*s,cy+34*s),outline=col,width=int(7*s)); d.ellipse((cx-16*s,cy-16*s,cx+16*s,cy+16*s),fill=col)
    elif kind=="tmr":
        d.ellipse((cx-32*s,cy-30*s,cx+32*s,cy+34*s),outline=col,width=int(7*s)); d.line((cx,cy+2*s,cx+14*s,cy-14*s),fill=col,width=int(6*s)); d.rectangle((cx-8*s,cy-42*s,cx+8*s,cy-36*s),fill=col)
def tap(d,x,y,t,hold=False):
    q=(t*1.5)%1; rr=int(30+44*q)
    d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=LIME,width=max(2,int(8*(1-q))))
    d.ellipse((x-26,y-26,x+26,y+26),fill=(255,255,255),outline=ORG,width=6)
def base_cc(d,t,edit=False,skip=(),amt=0):
    d.ellipse((24,44,76,96),fill=TILEHI if not edit else ORG)
    d.line((50-12,70,50+12,70),fill=INK,width=6); d.line((50,58,50,82),fill=INK,width=6)
    d.ellipse((524,44,576,96),fill=TILE); d.arc((534,54,566,86),-60,240,fill=WHITE,width=5); d.line((550,52,550,70),fill=WHITE,width=5)
    d.rounded_rectangle((40,120,290,370),42,fill=TILE); d.rounded_rectangle((310,120,560,370),42,fill=TILE)
    for k,(x,y) in enumerate(((102,182),(228,182),(102,308),(228,308))): d.ellipse((x-38,y-38,x+38,y+38),fill=(238,238,250) if k<2 else (60,64,120))
    d.polygon([(405,200),(405,290),(460,245)],fill=WHITE)
    for key,(cx,cy) in TC.items():
        if key in skip: continue
        j=3*math.sin(t*14+cx)*amt
        tile(d,cx+j,cy)
        icon(d,key,cx+j,cy,WHITE)
        if edit:
            d.ellipse((cx-62-4+j,cy-62-4,cx-62+24+j,cy-62+24),fill=(235,60,60)); d.line((cx-56+j,cy-52,cx-38+j,cy-52),fill=WHITE,width=5)
    d.rounded_rectangle((40,535,165,800),42,fill=TILE); d.rounded_rectangle((175,535,300,800),42,fill=TILE)
    d.rounded_rectangle((40,700,165,800),42,fill=TILEHI)
    d.rounded_rectangle((175,660,300,800),42,fill=TILEHI)
    d.rounded_rectangle((310,535,560,660),42,fill=TILE); d.rounded_rectangle((310,675,560,800),42,fill=TILE)
def screen(d,i,p,t):
    d.rectangle((0,0,PW,PH),fill=(70,60,150))
    d._image.paste(WALLIM,(0,0))
    if i is None:
        d.text((PW//2,170),"9:41",font=hd(150),fill=WHITE,anchor="mm")
        d.text((PW//2,270),"Thursday, December 11",font=bb(34),fill=(230,230,250),anchor="mm")
        base_cc(d,t); return
    if i==0:
        base_cc(d,t)
        cx,cy=TC["cam"]
        if p<0.3:
            if p>0.06: tap(d,cx,cy,t)
        else:
            q=(p-0.3)/0.7; a=ease(q/0.3)
            tile(d,cx,cy,125+30*a,fill=TILEHI); icon(d,"cam",cx,cy,INK,1.1)
            y0=cy+80
            d.rounded_rectangle((100,y0,520,y0+int(300*a)),38,fill=(245,245,250))
            if a>0.95:
                for k,l in enumerate(["Selfie","Video","Photo"]):
                    y=y0+22+k*92; hi=(k==0)
                    d.rounded_rectangle((116,y,504,y+80),24,fill=ORG if hi else (228,230,240))
                    d.text((152,y+40),l,font=bb(40),fill=WHITE if hi else INK,anchor="lm")
                    d.ellipse((440,y+22,484,y+58),outline=WHITE if hi else GREY,width=5)
                if q>0.5: tap(d,430,y0+62,t)
        return
    if i==1:
        edit=p>0.22
        base_cc(d,t,edit=edit,skip=("rec",) if edit else (),amt=1 if edit else 0)
        cx,cy=TC["rec"]
        if p<0.22:
            if p>0.05: tap(d,50,70,t)
            return
        u=ease((p-0.4)/0.4) if p>0.4 else 0
        w=125+135*u; h=125+0*u
        tile(d,cx+(w-125)/2,cy+3*math.sin(t*14),w,fill=TILE); d.rounded_rectangle((cx-62.5,cy-62.5,cx-62.5+w,cy+62.5+0),34,fill=TILE) if False else None
        icon(d,"rec",cx+(w-125)/2,cy,WHITE)
        hx,hy=cx-62.5+w-8,cy+62.5-8
        d.arc((hx-36,hy-36,hx+4,hy+4),0,90,fill=WHITE,width=7)
        if p<0.8: tap(d,hx-8,hy-8,t)
        return
    if i==2:
        base_cc(d,t,edit=True,amt=1)
        for k in range(4):
            y=330+k*82; hi=(k==3)
            d.ellipse((568,y-9,588,y+11),fill=ORG if hi else (220,222,240))
        if p<0.5:
            if p>0.1: tap(d,578,328+3*82,t)
        else:
            a=ease((p-0.5)/0.3)
            d.rectangle((0,0,PW,PH),fill=(60,52,140)); d._image.paste(WALLIM,(0,0))
            d.ellipse((24,44,76,96),fill=ORG); d.line((38,70,62,70),fill=INK,width=6); d.line((50,58,50,82),fill=INK,width=6)
            for k in range(4):
                y=330+k*82; d.ellipse((568,y-9,588,y+11),fill=ORG if k==3 else (220,222,240))
            d.text((PW//2,150),"New section",font=bb(40),fill=WHITE,anchor="mm")
            d.rounded_rectangle((120,360,480,470),55,fill=(244,244,252))
            d.text((300,415),"+  Add a Control",font=bb(40),fill=INK,anchor="mm")
            if p<0.78: tap(d,420,415,t)
            else:
                b=back((p-0.78)/0.2); s=int(125*b)
                if s>10:
                    tile(d,170,560,s,fill=TILEHI); icon(d,"tmr",170,560,INK,s/125)
                    tile(d,310,560,s,fill=TILE); icon(d,"fl",310,560,WHITE,s/125)
        return
    if i==3:
        base_cc(d,t,skip=("rec",))
        cx,cy=TC["rec"]
        tile(d,cx,cy,125,fill=TILEHI); icon(d,"rec",cx,cy,(235,50,50))
        if p<0.2:
            if p>0.05: tap(d,cx,cy,t)
        else:
            q=(p-0.2)/0.8
            if q<0.7:
                a=ease(q/0.18)
                d.rounded_rectangle((60,200,540,200+int(520*a)),44,fill=(245,245,250))
                if a>0.95:
                    d.text((300,262),"Screen Recording",font=bb(40),fill=INK,anchor="mm")
                    d.rounded_rectangle((90,320,510,410),26,fill=(226,228,238)); d.text((120,365),"Microphone",font=bb(38),fill=INK,anchor="lm")
                    on=q>0.38
                    d.rounded_rectangle((400,342,484,388),23,fill=(60,200,90) if on else (190,190,200))
                    kx=462 if on else 422
                    d.ellipse((kx-19,346,kx+19,384),fill=WHITE)
                    d.rounded_rectangle((90,440,510,540),30,fill=ORG if q>0.45 else (226,228,238))
                    d.text((300,490),"Start Recording",font=bb(42),fill=WHITE if q>0.45 else INK,anchor="mm")
                    if q<0.38: tap(d,440,365,t)
                    elif q<0.58: tap(d,400,490,t)
                    d.text((300,610),"Saved to Photos",font=bm(32),fill=GREY,anchor="mm") if q>0.5 else None
            else:
                n=3-int((q-0.7)/0.1); n=max(1,min(3,n))
                d.ellipse((150,300,450,600),fill=(20,20,30)); d.text((300,450),str(n),font=hd(220),fill=WHITE,anchor="mm")
                d.ellipse((250,670,350,770),outline=(235,50,50),width=8)
        return
    # flashlight
    if p<0.24:
        base_cc(d,t,skip=("fl",)); cx,cy=TC["fl"]; tile(d,cx,cy,125,fill=(255,214,60) if p>0.14 else TILE); icon(d,"fl",cx,cy,INK if p>0.14 else WHITE)
        if p<0.14: tap(d,cx,cy,t)
        return
    u=(p-0.24)/0.76
    lvl=0.5+0.5*math.sin(u*math.pi*2.4+1.2) if u>0.15 else 1.0
    lvl=max(0.12,min(1,lvl))
    d.rectangle((0,0,PW,PH),fill=(14,14,22))
    glow=int(40+200*lvl)
    d.polygon([(300,150),(200,PH),(400,PH)],fill=(glow,glow-10,int(glow*0.55)))
    d.polygon([(300,150),(250,PH),(350,PH)],fill=(min(255,glow+30),min(255,glow+20),int(glow*0.8)))
    d.rounded_rectangle((250,70,350,170),22,fill=(230,230,236)); d.rounded_rectangle((266,40,334,90),14,fill=(180,180,190))
    d.ellipse((276,150,324,198),fill=(255,244,200))
    d.rounded_rectangle((500,200,570,760),35,fill=(36,36,48))
    fy=int(760-(760-200)*lvl)
    d.rounded_rectangle((500,fy,570,760),35,fill=(255,214,60))
    d.ellipse((492,fy-30,578,fy+56),fill=WHITE,outline=ORG,width=5)
    for k in range(8):
        a=k*math.pi/4; d.line((535+22*math.cos(a),fy+13+22*math.sin(a),535+32*math.cos(a),fy+13+32*math.sin(a)),fill=ORG,width=4)
    d.ellipse((520,fy-3,550,fy+27),fill=ORG)
    tap(d,535,fy+13,t)
    d.text((60,780),f"{int(lvl*100)}%",font=mo(52),fill=(255,214,60),anchor="lm")

def phone(im,i,p,t,cx,cy,ang,scale=1.0):
    pad=40
    layer=Image.new("RGBA",(PW+2*pad,PH+2*pad),(0,0,0,0)); d=ImageDraw.Draw(layer,"RGBA")
    d.rounded_rectangle((pad-18+20,pad-18+26,pad+PW+18+20,pad+PH+18+26),92,fill=ORG+(255,))
    d.rounded_rectangle((pad-18,pad-18,pad+PW+18,pad+PH+18),92,fill=INK)
    scr=Image.new("RGB",(PW,PH),(0,0,0)); sd=ImageDraw.Draw(scr)
    screen(sd,i,p,t)
    sd.rounded_rectangle((PW//2-70,14,PW//2+70,46),16,fill=INK)
    mask=Image.new("L",(PW,PH),0); ImageDraw.Draw(mask).rounded_rectangle((0,0,PW-1,PH-1),72,fill=255)
    layer.paste(scr,(pad,pad),mask)
    if scale!=1: layer=layer.resize((int(layer.width*scale),int(layer.height*scale)),Image.LANCZOS)
    if ang: layer=layer.rotate(ang,resample=Image.BICUBIC,expand=True)
    im.paste(layer,(int(cx-layer.width/2),int(cy-layer.height/2)),layer)

def knob(d,cx,cy,r,n,ang):
    d.ellipse((cx-r+10,cy-r+14,cx+r+10,cy+r+14),fill=(150,150,146))
    for k in range(11):
        a=math.radians(135+k*27); d.line((cx+(r+8)*math.cos(a),cy+(r+8)*math.sin(a),cx+(r+24)*math.cos(a),cy+(r+24)*math.sin(a)),fill=INK,width=5)
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=INK); d.ellipse((cx-r+14,cy-r+14,cx+r-14,cy+r-14),fill=(52,54,62))
    a=math.radians(ang); d.line((cx+(r-12)*math.cos(a),cy+(r-12)*math.sin(a),cx+(r-52)*math.cos(a),cy+(r-52)*math.sin(a)),fill=ORG,width=12)
    d.text((cx,cy+6),str(n),font=hd(int(r*1.15)),fill=WHITE,anchor="mm")

def header(im,it,lt):
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,420),fill=METAL); d.rectangle((0,420,W,432),fill=INK)
    k=back((lt-0.05)/0.45); r=max(32,int(96*k))
    ang=135+(5-it["n"])*54*ease(lt/0.7)+ (1-ease(lt/0.7))*-200
    knob(d,160,206,r,it["n"],ang)
    x0=320; lines=wrap(it["title"],hd,76,720)
    for j,l in enumerate(lines):
        a=ease((lt-0.12-j*0.07)/0.3)
        d.text((x0+int((1-a)*700),84+j*88),l,font=hd(76),fill=INK,anchor="lm")
    f=fit(it["sub"],mo,36,700); wd=tw(it["sub"],f)
    y=84+len(lines)*88+34
    d.rounded_rectangle((x0,y,x0+wd+50,y+66),12,fill=LCD)
    s=it["sub"][:int(len(it["sub"])*min(1,(lt-0.3)/0.6))]
    d.text((x0+24,y+33),s,font=f,fill=LIME,anchor="lm")

def path_block(im,it,lt,dur):
    d=ImageDraw.Draw(im,"RGBA"); n=len(it["path"])
    y0=1388
    d.rounded_rectangle((40,y0,1040,1868),36,fill=LCD,outline=INK,width=8)
    d.text((80,y0+44),"PATH",font=mo(34),fill=(100,150,110),anchor="lm")
    d.ellipse((960,y0+30,986,y0+56),fill=LIME if int(lt*3)%2==0 else (60,110,40))
    chips=[]
    for k,step in enumerate(it["path"]):
        a=ease((lt-0.25-k*dur*0.12)/0.35)
        f=fit(step,bb,50,880); wd=tw(step,f)
        y=y0+98+k*122
        if a>0:
            x=70+int((1-a)*-500)
            last=k==n-1
            d.rounded_rectangle((x,y,x+wd+90,y+100),22,fill=ORG if last else (230,232,226))
            d.ellipse((x+14,y+22,x+70,y+78),fill=INK); d.text((x+42,y+50),str(k+1),font=mo(40),fill=LIME,anchor="mm")
            d.text((x+86,y+50),step,font=f,fill=WHITE if last else INK,anchor="lm")
            if k<n-1 and a>0.9: d.polygon([(x+44,y+104),(x+60,y+104),(x+52,y+116)],fill=LIME)

def shutters(im,lt):
    if lt>=0.45: return im
    d=ImageDraw.Draw(im); q=lt/0.45
    for k in range(8):
        w=W//8; x=k*w
        top=int((H+60)*ease((q-k*0.05)/0.62))
        if top<H: d.rectangle((x,top,x+w+1,H),fill=ORG if k%2==0 else COB)
        if 0<top<H: d.rounded_rectangle((x+4,top-22,x+w-4,top+22),10,fill=(236,236,232),outline=INK,width=4)
    return im

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; im=bg(t); p=lt/dur
    dx=int((1-ease((lt-0.05)/0.5))*(900 if i%2==0 else -900))
    phone(im,i,p,t,540+dx,908+6*math.sin(t*1.7),0,1.0)
    header(im,it,lt); path_block(im,it,lt,dur)
    return shutters(im,lt)

def title_block(d,lt):
    a=ease(lt/0.5)
    knob(d,200,300,150,5,135+54*0*a+ (1-a)*-260)
    d.text((410,200),"iPhone",font=hd(190),fill=INK,anchor="lm")
    d.text((410,372),"CONTROL",font=hd(130),fill=ORG,anchor="lm")
    d.text((410,500),"CENTER",font=hd(130),fill=COB,anchor="lm")
    d.rounded_rectangle((60,580,520,670),14,fill=LCD); d.text((290,625),"5 TRICKS",font=mo(60),fill=LIME,anchor="mm")

def hook_frame(lt,dur,t):
    im=bg(t)
    phone(im,None,0,t,540,1220+int(8*math.sin(t*2)),0,0.92)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,720),fill=METAL); d.rectangle((0,720,W,732),fill=INK)
    title_block(d,lt)
    return im

NAMES=["Camera shortcuts","Resize controls","Your own section","Record with sound","Dimmable flashlight"]
def outro_frame(lt,dur,t):
    im=bg(t); d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,1000),fill=METAL); d.rectangle((0,1000,W,1012),fill=INK)
    d.text((540,92),"ALL FIVE",font=hd(120),fill=INK,anchor="mm")
    for k,nm in enumerate(NAMES):
        a=ease((lt-0.1-k*0.08)/0.3)
        if a<=0: continue
        y=170+k*150; x=int((1-a)*1100)
        d.rounded_rectangle((60+x,y,1020+x,y+128),30,fill=WHITE,outline=INK,width=6)
        d.text((110+x,y+64),str(5-k),font=hd(76),fill=ORG,anchor="mm")
        d.text((190+x,y+64),nm,font=fit(nm,bb,52,560),fill=INK,anchor="lm")
        on=ease((lt-0.3-k*0.08)/0.25)
        d.rounded_rectangle((840+x,y+30,980+x,y+98),34,fill=(70,205,100) if on>0.5 else (190,190,196))
        kx=946 if on>0.5 else 874
        d.ellipse((kx-28+x,y+36,kx+28+x,y+92),fill=WHITE)
    b=back((lt-0.45)/0.4)
    if b>0.05:
        y=1070+int((1-b)*80)
        d.text((540,y),"Which one did you",font=hd(96),fill=INK,anchor="mm")
        d.text((540,y+100),"not know?",font=hd(96),fill=ORG,anchor="mm")
        d.text((540,y+190),"COMMENT BELOW",font=mo(54),fill=COB,anchor="mm")
    u=ease((lt-0.55)/0.35)
    if u>0:
        y=1380+int((1-u)*90)
        d.rounded_rectangle((40,y,1040,y+460),36,fill=LCD,outline=INK,width=8)
        d.text((540,y+86),"FULL GUIDE:",font=hd(110),fill=LIME,anchor="mm")
        d.rectangle((90,y+160,990,y+168),fill=ORG)
        host,path=URL.split("/",1)
        d.text((540,y+250),host,font=fit(host,mo,64,900),fill=WHITE,anchor="mm")
        d.text((540,y+350),"/"+path,font=fit("/"+path,mo,64,900),fill=WHITE,anchor="mm")
    return shutters(im,lt)

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st; kind=segs[k][0]
    if kind=="hook": return hook_frame(lt,dur,t)
    if kind=="outro": return outro_frame(lt,dur,t)
    return item_frame(k-1,lt,dur,t)

def thumb():
    im=bg(0.9)
    phone(im,4,0.85,1.3,540,1230,0,0.92)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,720),fill=METAL); d.rectangle((0,720,W,732),fill=INK)
    title_block(d,1)
    return im

if len(sys.argv)>1 and sys.argv[1]=="preview":
    print("TOT",TOT,[round(b[0],2) for b in bounds])
    fr=[0.04,0.25,0.55,0.93]
    sh=Image.new("RGB",(360*7,640*4),WHITE)
    for k,(st,en) in enumerate(bounds):
        for j,q in enumerate(fr): sh.paste(frame(st+(en-st)*q).resize((360,640)),(360*k,640*j))
    sh.save(f"{O}/sheet.png")
    frame(TOT-0.3).save(f"{O}/last.png")
    thumb().save(f"{O}/thumb.jpg",quality=92); sys.exit()

N=int(TOT*FPS)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(N): p.stdin.write(frame(fi/FPS).tobytes())
p.stdin.close(); p.wait()
thumb().save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
