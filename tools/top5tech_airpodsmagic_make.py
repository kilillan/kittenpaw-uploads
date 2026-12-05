import os, sys, math, subprocess, random
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 hidden AirPods tricks that feel like magic. "Stage magic" theme: oxblood velvet curtain that sways,
# warm gold spotlight and sparkles, Lora serif headlines + Poppins body, card-flip transitions, vertical gold
# "spell steps" ladder for the menu path, 3/4-time celesta waltz. Count-down #5 -> #1. Voice af_heart.
B="/home/claude/tts"; O=f"{B}/top5_airpodsmagic"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
GF="/usr/share/fonts/truetype/google-fonts"
_fc={}
def lo(s,w="Bold"):
    k=("lo",s,w)
    if k not in _fc:
        f=ImageFont.truetype(f"{GF}/Lora-Variable.ttf",s); f.set_variation_by_name(w); _fc[k]=f
    return _fc[k]
def _p(n,s):
    k=(n,s)
    if k not in _fc: _fc[k]=ImageFont.truetype(f"{GF}/Poppins-{n}.ttf",s)
    return _fc[k]
def pb(s): return _p("Bold",s)
def pm(s): return _p("Medium",s)
def pr(s): return _p("Regular",s)

WINE=(74,10,28); WINE2=(30,4,14); GOLD=(240,196,92); IVORY=(252,244,226); ROSE=(255,138,128)
INK=(36,18,24); GREY=(128,112,116); SEP=(230,218,206); TEAL=(64,196,180); GREEN=(52,199,89); NIGHT=(24,16,30)

URL1="kilillan.github.io/kittenpaw-blog"; URL2="/en/airpods-hidden-tricks"

ITEMS=[
 dict(n=5,title="One-Bud Quiet",kind="onebud",tag="Noise cancelling with a single AirPod",
  path=["Settings","Accessibility","AirPods","Noise Cancellation with One AirPod"],
  note=["AirPods Pro, AirPods 4 (ANC), AirPods 5"],
  say="Five. Wearing just one AirPod? Go to Settings, Accessibility, AirPods, and turn on Noise Cancellation with One AirPod."),
 dict(n=4,title="Split the Sound",kind="share",tag="Two pairs of AirPods, one iPhone",
  path=["Control Center","Tap the AirPods icon","Share Audio","Bring friend's pair close"],
  note=["AirPods or compatible Beats"],
  say="Four. Watching with a friend? In Control Center, tap the AirPods icon, then Share Audio, and bring their pair close."),
 dict(n=3,title="Far-Away Hearing",kind="listen",tag="Your iPhone becomes your microphone",
  path=["Control Center","Add Controls","Add a Control","Live Listen"],
  note=["Then tap Live Listen with AirPods in"],
  say="Three. Add Live Listen to Control Center. Set your iPhone near the speaker, and the voice comes to your ears."),
 dict(n=2,title="Nod to Answer",kind="nod",tag="Nod for yes, shake for no",
  path=["Settings","Your AirPods name","Head Gestures","Turn it on"],
  note=["AirPods 4 or later, Pro 2 or later, Max 2","Announce Calls and Notifications must be on"],
  say="Two. In your AirPods settings, turn on Head Gestures. With call announcements on, nod to answer, or shake to decline."),
 dict(n=1,title="Live Translation",kind="translate",tag="Hear another language in yours (beta)",
  path=["Settings","Your AirPods name","Live Translation (Beta)","Hold both stems to start"],
  note=["iPhone 15 Pro or later with Apple Intelligence","AirPods 4 (ANC), 5, Pro 2, Pro 3, Max 2"],
  say="And number one. Live Translation. Download your languages, then press and hold both stems, and hear them translated."),
]
HOOK_SAY="Five hidden AirPods tricks that feel like magic. Number one speaks another language."
OUT_SAY="Which one did you not know? Comment below. The full guide is at the link on screen."

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="af_heart",speed=1.28,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.25)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.25,0.3))
segs.append(("outro",None,say(OUT_SAY),0.25,1.5))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
# music: celesta waltz in A minor, 3/4
beat=60/132; mus=np.zeros_like(v)
CH=[[220.0,261.63,329.63],[174.61,220.0,261.63],[146.83,174.61,220.0],[164.81,207.65,246.94]]
def note(t0,f,amp,dec):
    i0=int(t0*SR); n=int(1.2*SR)
    if i0>=len(mus): return
    x=np.arange(n)/SR
    s=(np.sin(2*np.pi*f*x)+0.4*np.sin(2*np.pi*f*3.01*x)*np.exp(-x*9)+0.2*np.sin(2*np.pi*f*6.8*x)*np.exp(-x*20))*np.exp(-x*dec)*amp*np.minimum(1,x/0.004)
    n=min(n,len(mus)-i0); mus[i0:i0+n]+=s[:n]
i=0
while i*beat<TOT:
    ch=CH[(i//6)%4]; b=i%3
    if b==0: note(i*beat,ch[0]/2,0.22,3.5); note(i*beat,ch[0]*4,0.07,5)
    else: note(i*beat,ch[1]*2,0.08,6); note(i*beat,ch[2]*2,0.08,6)
    if i%6==4: note(i*beat+beat/2,ch[2]*4,0.06,6)
    i+=1
mus*=10**(-16/20)
fx=np.zeros_like(v)
def chime(t0):
    for k,f in enumerate([1318.5,1760,2217.5,2637]):
        i0=int((t0+k*0.05)*SR); n=min(int(0.35*SR),len(fx)-i0); x=np.arange(n)/SR
        fx[i0:i0+n]+=np.sin(2*np.pi*f*x)*np.exp(-x*14)*0.07
for st,_ in bounds[1:]: chime(st)
env=np.minimum(1,np.minimum(tt/0.3,(tt[-1]-tt)/1.0))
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

# velvet curtain: precompute a wide strip of folds and slide it
xs=np.arange(W+200)
fold=0.5+0.5*np.sin(xs/200*2*math.pi); fold=fold**1.6
yy=np.linspace(0,1,H)
shade=(1.05-0.55*yy)[:,None]
curt=np.zeros((H,W+200,3),np.float32)
for c in range(3): curt[:,:,c]=(WINE2[c]+(WINE[c]-WINE2[c])*fold[None,:])*shade
curt=Image.fromarray(np.clip(curt,0,255).astype(np.uint8))
spot=Image.new("L",(W,H),0); ImageDraw.Draw(spot).ellipse((40,230,W-40,1330),fill=62); spot=spot.filter(ImageFilter.GaussianBlur(130))
spotc=Image.new("RGBA",(W,H),(255,170,90,0)); spotc.putalpha(spot)
rnd=random.Random(7)
STARS=[(rnd.randrange(W),rnd.randrange(H),rnd.uniform(5,15),rnd.uniform(0,6.28),rnd.uniform(15,45)) for _ in range(34)]
def sparkle(d,x,y,r,al,col=GOLD):
    d.polygon([(x,y-r),(x+r*0.22,y-r*0.22),(x+r,y),(x+r*0.22,y+r*0.22),(x,y+r),(x-r*0.22,y+r*0.22),(x-r,y),(x-r*0.22,y-r*0.22)],fill=col+(al,))
def background(t):
    off=int(100+90*math.sin(t*0.55))
    im=curt.crop((off,0,off+W,H)).convert("RGBA"); im.alpha_composite(spotc)
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    for x,y,r,ph,sp in STARS:
        yy_=(y-t*sp)%H; al=int(40+150*max(0,math.sin(t*2.2+ph)))
        sparkle(d,x,yy_,r,al)
    im.alpha_composite(lay); return im

def bud(d,x,y,s=1.0,col=IVORY,flip=1):
    d.rounded_rectangle((x-13*s,y,x+13*s,y+110*s),int(13*s),fill=col)
    d.ellipse((x-42*s+flip*14*s,y-42*s,x+42*s+flip*14*s,y+38*s),fill=col)
    d.ellipse((x+flip*30*s-11*s,y-17*s,x+flip*30*s+11*s,y+7*s),fill=(70,50,56))

def toggle(d,x,y,s):
    d.rounded_rectangle((x,y-27,x+100,y+27),27,fill=lerp((214,204,196),GREEN,s))
    kx=x+5+int(46*s); d.ellipse((kx,y-22,kx+44,y+22),fill=(255,255,255))
def tapring(d,x,y,lt,t0,col=ROSE):
    p=(lt-t0)/0.6
    if 0<p<1:
        r=20+70*p; d.ellipse((x-r,y-r,x+r,y+r),outline=col+(int(255*(1-p)),),width=8)
    if -0.25<p<0.5: d.ellipse((x-24,y-24,x+24,y+24),fill=col+(150,))

PW,PH=760,880
def rows_card(d,y,rows,hit,on,pulse):
    RH=100
    d.rounded_rectangle((40,y,PW-40,y+RH*len(rows)),30,fill=(255,255,255))
    for r,(name,typ) in enumerate(rows):
        cy=y+r*RH+RH//2; h=r==hit
        if h:
            g=int(3*math.sin(pulse*9))
            d.rounded_rectangle((46-g,cy-46-g,PW-46+g,cy+46+g),26,fill=(255,243,212),outline=GOLD,width=6)
        elif r and r-1!=hit: d.line([(70,cy-50),(PW-70,cy-50)],fill=SEP,width=2)
        maxw=PW-290 if typ=="toggle" else PW-220
        f=pm(32)
        if tw(name,f)>maxw:
            words=name.split(); l1=""
            while words and tw((l1+" "+words[0]).strip(),f)<=maxw: l1=(l1+" "+words.pop(0)).strip()
            d.text((76,cy-19),l1,font=f,fill=INK,anchor="lm"); d.text((76,cy+21)," ".join(words),font=f,fill=INK,anchor="lm")
        else: d.text((76,cy),name,font=f,fill=INK,anchor="lm")
        if typ=="toggle": toggle(d,PW-180,cy,on if h else 0)
        else: d.text((PW-84,cy),"›",font=pr(50),fill=GREY,anchor="rm")

def header(d,title):
    d.text((60,80),"‹",font=pr(56),fill=(180,70,70),anchor="lm")
    d.text((PW//2,80),title,font=fit(title,pb,38,PW-200),fill=INK,anchor="mm")

def screen(kind,lt,dur,t):
    dark=kind in("share","listen")
    im=Image.new("RGBA",(PW,PH),(NIGHT if dark else IVORY)+(255,)); d=ImageDraw.Draw(im,"RGBA")
    on=ease((lt-dur*0.6)/0.35); pulse=max(0,lt-dur*0.4)
    if kind=="onebud":
        header(d,"AirPods")
        d.text((PW//2,135),"in Accessibility",font=pr(28),fill=GREY,anchor="mm")
        rows_card(d,190,[("Noise Cancellation with One AirPod","toggle")],0,on,pulse)
        tapring(d,PW-130,240,lt,dur*0.58)
        cx,cy=PW//2,545
        for k in range(4):
            p=(t*0.7+k/4)%1; r=100+175*p
            if on>0.5:  # quiet ring closing in
                r=275-175*p; d.ellipse((cx-r,cy-r*0.82,cx+r,cy+r*0.82),outline=TEAL+(int(220*p),),width=7)
            else:
                pts=[(cx+(r+12*math.sin(a*14+t*20))*math.cos(a),cy+(r+12*math.sin(a*14+t*20))*0.82*math.sin(a)) for a in np.linspace(0,2*math.pi,160)]
                d.line(pts,fill=ROSE+(int(200*(1-p)),),width=5)
        bud(d,cx-8,cy-40,1.35,col=(255,255,255))
        d.ellipse((cx-95,cy-95,cx+95,cy+130),outline=INK+(40,),width=3)
        d.text((PW//2,830),"Quiet with one in" if on>0.5 else "Noisy room...",font=lo(44),fill=INK,anchor="mm")
    elif kind=="share":
        d.text((PW//2,70),"Control Center",font=pm(32),fill=(190,175,190),anchor="mm")
        d.rounded_rectangle((60,130,PW-60,430),46,fill=(58,44,68))
        d.rounded_rectangle((95,165,215,285),22,fill=ROSE); sparkle(d,155,225,36,255,IVORY)
        d.text((245,195),"Now Playing",font=pb(34),fill=IVORY,anchor="lm")
        d.text((245,248),"Friday Movie",font=pr(30),fill=(190,175,190),anchor="lm")
        d.ellipse((PW-185,165,PW-95,255),fill=TEAL); bud(d,PW-155,196,0.36,col=(255,255,255),flip=1); bud(d,PW-124,196,0.36,col=(255,255,255),flip=-1)
        tapring(d,PW-140,210,lt,dur*0.3)
        prog=(0.3+t*0.01)%1
        d.rounded_rectangle((100,350,PW-100,364),7,fill=(100,84,110)); d.rounded_rectangle((100,350,100+(PW-200)*prog,364),7,fill=IVORY)
        a=ease((lt-dur*0.42)/0.3)
        if a>0:
            y=480+int((1-a)*60)
            d.rounded_rectangle((130,y,PW-130,y+104),52,fill=GOLD+(int(255*a),))
            d.text((PW//2,y+52),"Share Audio",font=pb(42),fill=INK,anchor="mm")
            tapring(d,PW//2+180,y+52,lt,dur*0.55)
        c=ease((lt-dur*0.7)/0.5)
        if c>0:
            x1=170; x2=PW-170+int((1-c)*200); yb=720
            for x in (x1,x2): bud(d,x-34,yb,0.72,col=IVORY,flip=1); bud(d,x+34,yb,0.72,col=IVORY,flip=-1)
            for k in range(7):
                p=(k/7+t*0.6)%1; x=x1+90+(x2-x1-180)*p; sparkle(d,x,yb+30+22*math.sin(p*9+t*3),13,int(255*c))
            d.text((x1,850),"You",font=pm(30),fill=IVORY,anchor="mm"); d.text((x2,850),"Friend",font=pm(30),fill=IVORY,anchor="mm")
    elif kind=="listen":
        if lt<dur*0.5:
            d.text((PW//2,80),"Add a Control",font=pb(38),fill=IVORY,anchor="mm")
            d.text((70,180),"Hearing Accessibility",font=pm(32),fill=GOLD,anchor="lm")
            for k,nm in enumerate(["Hearing Devices","Live Listen"]):
                y=230+k*130; h=nm=="Live Listen" and lt>dur*0.2
                d.rounded_rectangle((60,y,PW-60,y+110),30,fill=(58,44,68),outline=GOLD if h else None,width=6)
                d.ellipse((90,y+24,152,y+86),fill=GOLD if h else (120,100,130))
                d.text((185,y+55),nm,font=pm(36),fill=IVORY,anchor="lm")
            tapring(d,PW-140,415,lt,dur*0.35)
        else:
            d.text((PW//2,80),"Control Center",font=pm(32),fill=(190,175,190),anchor="mm")
            on2=ease((lt-dur*0.6)/0.3)
            d.rounded_rectangle((220,150,540,430),60,fill=lerp((58,44,68),IVORY,on2))
            bud(d,370,235,0.7,col=lerp(IVORY,(200,130,40),on2))
            d.text((380,375),"Live Listen",font=pb(34),fill=lerp(IVORY,INK,on2),anchor="mm")
            tapring(d,470,220,lt,dur*0.58)
            # phone near speaker -> ear
            d.rounded_rectangle((70,600,190,820),22,outline=IVORY,width=6); d.ellipse((120,775,140,795),fill=IVORY)
            bud(d,PW-130,670,0.9)
            for k in range(26):
                x=220+k*14; amp=(14+46*abs(math.sin(t*5+k*0.7)))*on2
                d.rounded_rectangle((x,710-amp-3,x+7,710+amp+3),3,fill=TEAL)
            d.text((130,850),"iPhone",font=pm(26),fill=IVORY,anchor="mm"); d.text((PW-130,850),"You",font=pm(26),fill=IVORY,anchor="mm")
    elif kind=="nod":
        header(d,"My AirPods")
        rows_card(d,140,[("Noise Control","nav"),("Head Gestures","toggle")],1,ease((lt-dur*0.4)/0.35),pulse)
        tapring(d,PW-130,290,lt,dur*0.38)
        shake=lt>dur*0.75
        ph=math.sin(t*9)
        cx=PW//2+(int(34*ph) if shake else 0); cy=555+(0 if shake else int(26*ph))
        d.ellipse((cx-130,cy-140,cx+130,cy+140),fill=GOLD)
        d.ellipse((cx-60,cy-35,cx-34,cy-9),fill=INK); d.ellipse((cx+34,cy-35,cx+60,cy-9),fill=INK)
        d.arc((cx-55,cy+5,cx+55,cy+75),20,160,fill=INK,width=8)
        bud(d,cx-134,cy-12,0.6,col=(255,255,255),flip=1); bud(d,cx+134,cy-12,0.6,col=(255,255,255),flip=-1)
        ar=(lambda x1,y1,x2,y2: d.line((x1,y1,x2,y2),fill=INK+(190,),width=10))
        if shake:
            for sx,s in ((110,1),(PW-110,-1)): ar(sx,555,sx+s*40,515); ar(sx,555,sx+s*40,595); ar(sx,555,sx+s*85,555)
        else:
            for sy,s in ((445,1),(665,-1)): ar(110,sy,80,sy+s*40); ar(110,sy,140,sy+s*40); ar(110,sy,110,sy+s*85)
        lab="Shake = Decline" if shake else "Nod = Accept"
        pw=tw(lab,pb(40))+90
        d.rounded_rectangle((PW//2-pw/2,750,PW//2+pw/2,840),45,fill=(200,62,72) if shake else (30,140,80))
        d.text((PW//2,796),lab,font=pb(40),fill=(255,255,255),anchor="mm")
    elif kind=="translate":
        header(d,"My AirPods")
        rows_card(d,140,[("Noise Control","nav"),("Live Translation (Beta)","nav")],1,0,pulse)
        tapring(d,PW-100,290,lt,dur*0.2)
        a=ease((lt-dur*0.4)/0.3)
        if a>0:
            x=40-int((1-a)*500)
            d.rounded_rectangle((x,390,x+560,520),50,fill=(58,44,68))
            d.text((x+40,425),"Spanish",font=pr(24),fill=(200,180,200),anchor="lm")
            d.text((x+40,475),"¿Dónde está la estación?",font=fit("¿Dónde está la estación?",pm,34,490),fill=IVORY,anchor="lm")
        b=ease((lt-dur*0.68)/0.3)
        if b>0:
            x=PW-600+int((1-b)*600)
            d.rounded_rectangle((x,545,x+560,675),50,fill=GOLD)
            d.text((x+40,580),"In your ears",font=pr(24),fill=(110,70,20),anchor="lm")
            d.text((x+40,630),"Where is the station?",font=pb(34),fill=INK,anchor="lm")
        hold=ease((lt-dur*0.45)/0.3)
        for x,fl in ((PW//2-110,1),(PW//2+110,-1)):
            bud(d,x,730,0.85,col=(255,255,255),flip=fl)
            d.ellipse((x-16,729,x+16,831),outline=INK+(50,),width=2)
            if hold>0:
                r=26+8*math.sin(t*8); d.ellipse((x-r,785-r,x+r,785+r),fill=ROSE+(int(190*hold),))
        d.text((PW//2,852),"Press and hold both",font=pm(26),fill=GREY,anchor="mm")
    return im

def phone(kind,lt,dur,t):
    im=Image.new("RGBA",(PW+36,PH+36),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,PW+35,PH+35),84,fill=(14,8,12),outline=GOLD,width=5)
    scr=screen(kind,lt,dur,t)
    m=Image.new("L",(PW,PH),0); ImageDraw.Draw(m).rounded_rectangle((0,0,PW-1,PH-1),68,fill=255)
    im.paste(scr,(18,18),m); return im

def ladder(im,path,lt,dur,y0):
    d=ImageDraw.Draw(im); n=len(path); gap=96
    cur=min(n-1,int(max(0,lt-0.35)/(dur*0.6/n)))
    d.line([(122,y0+40),(122,y0+40+gap*(n-1))],fill=(120,70,60),width=6)
    if cur>0: d.line([(122,y0+40),(122,y0+40+gap*cur)],fill=GOLD,width=6)
    for k,s in enumerate(path):
        cy=y0+40+k*gap; lit=k<=cur; act=k==cur
        f=fit(s,pb if act else pm,40,W-290)
        if act:
            g=3*math.sin(lt*8)
            d.rounded_rectangle((168-g,cy-40-g,168+tw(s,f)+60+g,cy+40+g),40,fill=GOLD)
        r=28 if act else 22
        d.ellipse((122-r,cy-r,122+r,cy+r),fill=GOLD if lit else (92,40,48),outline=GOLD,width=3)
        d.text((122,cy),str(k+1),font=pb(26),fill=INK if lit else IVORY,anchor="mm")
        d.text((198,cy+1),s,font=f,fill=INK if act else (IVORY if lit else (176,134,134)),anchor="lm")

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; im=background(t); d=ImageDraw.Draw(im)
    # numbered playing card
    d.rounded_rectangle((56,62,190,252),22,fill=IVORY,outline=GOLD,width=6)
    d.text((123,150),str(it["n"]),font=lo(112),fill=WINE,anchor="mm")
    sparkle(ImageDraw.Draw(im),82,90,17,255,(190,60,70)); sparkle(ImageDraw.Draw(im),164,224,17,255,(190,60,70))
    a=ease((lt-0.1)/0.45)
    d.text((222+int((1-a)*120),122),it["title"],font=fit(it["title"],lo,82,W-262),fill=IVORY,anchor="lm")
    d.text((224,208),it["tag"],font=fit(it["tag"],pm,34,W-260),fill=GOLD,anchor="lm")
    ph=phone(it["kind"],lt,dur,t); z=0.98+0.025*(lt/dur)
    ph=ph.resize((int(ph.width*z),int(ph.height*z)),Image.LANCZOS)
    bob=int(6*math.sin(t*1.7))
    im.alpha_composite(ph,((W-ph.width)//2,300+bob))
    ladder(im,it["path"],lt,dur,1275)
    d=ImageDraw.Draw(im)
    for k,s in enumerate(it["note"]):
        d.text((W//2,1710+k*48),s,font=fit(s,pr,32,W-100),fill=(240,212,196),anchor="mm")
    d.text((W//2,1868),"Mockup for illustration",font=pr(24),fill=(170,130,130),anchor="mm")
    return im

def hook_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    a=back(lt/0.35+0.35)
    d.text((W//2,380),"5",font=lo(max(20,int(440*a))),fill=GOLD,anchor="mm")
    d.text((W//2,700),"Hidden AirPods",font=fit("Hidden AirPods",lo,134,W-100),fill=IVORY,anchor="mm")
    d.text((W//2,850),"Tricks",font=lo(170),fill=IVORY,anchor="mm")
    b=ease((lt-0.3)/0.4)
    if b>0:
        y=990+int((1-b)*40); s="that feel like magic"; pw=tw(s,pb(54))+90
        d.rounded_rectangle((W//2-pw/2,y,W//2+pw/2,y+110),55,fill=GOLD); d.text((W//2,y+55),s,font=pb(54),fill=INK,anchor="mm")
    # fan of five cards
    for k in range(5):
        c=back((lt-0.25-k*0.09)/0.4)
        if c<=0: continue
        card=Image.new("RGBA",(180,260),(0,0,0,0)); cd=ImageDraw.Draw(card)
        cd.rounded_rectangle((0,0,179,259),24,fill=IVORY,outline=GOLD,width=7)
        cd.text((90,130),str(5-k),font=lo(120),fill=WINE,anchor="mm")
        ang=(2-k)*11+2*math.sin(t*2+k)
        rc=card.rotate(ang,expand=True,resample=Image.BICUBIC)
        x=W//2+(k-2)*165-rc.width//2; y=1260+abs(k-2)**2*22+int((1-c)*600)
        im.alpha_composite(rc,(int(x),int(y)))
    d=ImageDraw.Draw(im)
    c=ease((lt-1.1)/0.4)
    if c>0: d.text((W//2,1680),"#1 speaks another language",font=pm(48),fill=lerp(WINE,IVORY,c),anchor="mm")
    return im

def outro_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    d.text((W//2,150),"Which one did",font=lo(92),fill=IVORY,anchor="mm")
    d.text((W//2,265),"you not know?",font=lo(92),fill=GOLD,anchor="mm")
    names=["One-bud noise cancelling","Share Audio","Live Listen","Head Gestures","Live Translation"]
    for k,nm in enumerate(names):
        y=380+k*116; a=ease((lt-k*0.09)/0.3)
        if a<=0: continue
        x=100+int((1-a)*600)
        d.rounded_rectangle((x,y,x+W-200,y+96),24,fill=IVORY)
        d.rounded_rectangle((x+16,y+12,x+80,y+84),12,fill=WINE); d.text((x+48,y+47),str(5-k),font=lo(46),fill=GOLD,anchor="mm")
        d.text((x+110,y+49),nm,font=pm(40),fill=INK,anchor="lm")
    d.text((W//2,1015),"Comment below",font=pb(50),fill=ROSE,anchor="mm")
    b=ease((lt-0.35)/0.4)
    if b>0:
        y=1100+int((1-b)*80); g=int(4+3*math.sin(t*5))
        d.rounded_rectangle((40,y,W-40,y+370),40,fill=(18,8,12),outline=GOLD,width=g+3)
        d.text((W//2,y+80),"Full guide:",font=pb(62),fill=GOLD,anchor="mm")
        f=fit(URL1,pm,54,W-150)
        d.text((W//2,y+192),URL1,font=f,fill=(255,255,255),anchor="mm")
        d.text((W//2,y+278),URL2,font=f,fill=(255,255,255),anchor="mm")
    return im

def render_seg(k,lt,t):
    st,en=bounds[k]; dur=en-st; kind=segs[k][0]
    if kind=="hook": return hook_frame(lt,dur,t)
    if kind=="outro": return outro_frame(lt,dur,t)
    return item_frame(k-1,lt,dur,t)

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st
    FL=0.34
    if k>0 and lt<FL:  # card flip: old scene narrows, new scene widens
        p=lt/FL
        if p<0.5: src=render_seg(k-1,bounds[k-1][1]-bounds[k-1][0],t); sx=1-ease(p*2)*0.98
        else: src=render_seg(k,lt,t); sx=0.02+0.98*ease((p-0.5)*2)
        im=background(t)
        sm=src.resize((max(2,int(W*sx)),int(H*(0.94+0.06*sx))),Image.BILINEAR)
        x=(W-sm.width)//2; y=(H-sm.height)//2
        im.paste(sm,(x,y))
        d=ImageDraw.Draw(im); d.rectangle((x,y,x+sm.width,y+sm.height),outline=GOLD,width=8)
    else: im=render_seg(k,lt,t)
    return im.convert("RGB")

def thumb():
    im=background(2.0); d=ImageDraw.Draw(im)
    d.text((W//2,360),"5",font=lo(430),fill=GOLD,anchor="mm")
    d.text((W//2,660),"AirPods",font=lo(220),fill=IVORY,anchor="mm")
    d.text((W//2,870),"Magic Tricks",font=fit("Magic Tricks",lo,150,W-90),fill=IVORY,anchor="mm")
    d.rounded_rectangle((120,1020,W-120,1150),65,fill=GOLD); d.text((W//2,1086),"most people miss",font=pb(62),fill=INK,anchor="mm")
    bud(d,W//2-150,1330,2.1,flip=1); bud(d,W//2+150,1330,2.1,flip=-1)
    for x,y,r in ((180,1300,50),(900,1260,66),(540,1480,40),(220,1620,34),(870,1600,44),(190,300,44),(890,420,56)): sparkle(d,x,y,r,255)
    return im.convert("RGB")

if len(sys.argv)>1 and sys.argv[1]=="preview":
    print("TOT",TOT,[round(b[0],2) for b in bounds])
    for x_ in sys.argv[2:]: frame(float(x_)).save(f"{O}/prev_{float(x_):05.1f}.png")
    thumb().save(f"{O}/thumb.jpg",quality=92); sys.exit()
N=int(TOT*FPS)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(N): p.stdin.write(frame(fi/FPS).tobytes())
p.stdin.close(); p.wait()
thumb().save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
