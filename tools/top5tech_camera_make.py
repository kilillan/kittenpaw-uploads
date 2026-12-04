import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 iPhone camera settings to turn on. Dark "viewfinder" theme: graphite + amber + record red,
# Anton headlines / DM Sans body, top viewfinder demo of each setting, settings card + lit breadcrumb chips below,
# shutter-blade wipe transitions with a flash, drifting bokeh lights. Count-up order #5 -> #1.
B="/home/claude/tts"; O=f"{B}/top5_camera"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
GF="/usr/share/fonts/truetype/google-fonts/ofl"
def _find(d,key):
    for f in sorted(os.listdir(f"{GF}/{d}")):
        if key in f and "Italic" not in f and f.endswith(".ttf"): return f"{GF}/{d}/{f}"
ANT=_find("anton","Anton"); DMS=_find("dmsans","DMSans")
_fc={}
def _f(path,s,wg=None):
    k=(path,s,wg)
    if k not in _fc:
        f=ImageFont.truetype(path,s)
        if wg:
            try: f.set_variation_by_axes([14,wg])
            except Exception:
                try: f.set_variation_by_axes([wg])
                except Exception: pass
        _fc[k]=f
    return _fc[k]
def an(s): return _f(ANT,s)
def db(s): return _f(DMS,s,700)
def dm(s): return _f(DMS,s,500)
BG0=(18,18,22); BG1=(34,30,36); AMB=(255,184,0); RED=(255,59,48); WHITE=(255,255,255); GREY=(150,150,160)
CARD=(28,28,32); ROW=(44,44,50); LINE=(60,60,68); GREEN=(52,199,89)

ITEMS=[
 dict(n=5,title="GRID",path=["Settings","Camera","Grid"],screen="Camera",
  rows=["Formats","Grid","Level","Mirror Front Camera"],hit=1,demo="grid",
  tag="Balanced shots, instantly",
  say="Five. Grid. Settings, Camera, Grid. Put your subject on a line and the shot feels balanced."),
 dict(n=4,title="LEVEL",path=["Settings","Camera","Level"],screen="Camera",
  rows=["Grid","Level","Mirror Front Camera","Preserve Settings"],hit=1,demo="level",
  tag="No more crooked horizons",
  say="Four. Level, right below it. A guide line keeps your horizon straight."),
 dict(n=3,title="MIRROR FRONT CAMERA",path=["Settings","Camera","Mirror Front Camera"],screen="Camera",
  rows=["Grid","Level","Mirror Front Camera","Preserve Settings"],hit=2,demo="mirror",
  tag="Selfies saved like the preview",
  say="Three. Mirror Front Camera. Selfies save the way you saw them, not flipped."),
 dict(n=2,title="KEEP EXPOSURE",path=["Settings","Camera","Preserve Settings","Exposure Adjustment"],screen="Preserve Settings",
  rows=["Camera Mode","Creative Controls","Exposure Adjustment","Live Photo"],hit=2,demo="exposure",
  tag="Your brightness, remembered",
  say="Two. In Preserve Settings, turn on Exposure Adjustment, so your brightness tweak sticks for next time."),
 dict(n=1,title="KEEP CAMERA MODE",path=["Settings","Camera","Preserve Settings","Camera Mode"],screen="Preserve Settings",
  rows=["Camera Mode","Photographic Style","Creative Controls","Exposure Adjustment"],hit=0,demo="mode",
  tag="Opens in the mode you used last",
  say="And number one. Same menu, Camera Mode. Close the app in Portrait or Pano, and it opens right back there."),
]
HOOK_SAY="Five iPhone camera settings to turn on before your next photo."
OUT_SAY="Which one did you not know? Comment below."

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="am_michael",speed=1.28,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.25)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.25,0.3))
segs.append(("outro",None,say(OUT_SAY),0.2,1.8))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
# music: pulsing synth bass + soft hats, 100 bpm, minor
BPM=100; bt=60/BPM; mus=np.zeros_like(v)
ROOTS=[110.0,87.31,130.81,98.0]
nb=int(bt*SR/2); x=np.arange(nb)/SR
for i in range(int(TOT/(bt/2))+1):
    a0=i*nb; a1=min(len(v),a0+nb)
    if a0>=len(v): break
    f=ROOTS[(i//16)%4]*(2 if i%4==3 else 1)
    bass=(np.sign(np.sin(2*np.pi*f*x))*0.25+np.sin(2*np.pi*f*x))*np.exp(-x*7)*0.22
    pad=sum(np.sin(2*np.pi*f*m*2*x) for m in (1,1.2,1.5))*0.03
    hat=np.random.default_rng(i).normal(0,1,nb)*np.exp(-x*90)*(0.08 if i%2 else 0.04)
    mus[a0:a1]+=(bass+pad+hat)[:a1-a0]
    if i%4==0:
        k=np.sin(2*np.pi*(45+80*np.exp(-x*35))*x)*np.exp(-x*10)*0.55; mus[a0:a1]+=k[:a1-a0]
mus*=10**(-27/20)
fx=np.zeros_like(v)
for st,_ in bounds[1:]:  # shutter click at each cut
    i0=int(st*SR); m=int(0.09*SR); xx=np.arange(m)/SR
    click=np.random.default_rng(int(st*100)).normal(0,1,m)*np.exp(-xx*70)
    fx[i0:i0+m]+=click*0.25
    i1=i0+int(0.05*SR); fx[i1:i1+m]+=click*0.18
env=np.minimum(1,np.minimum(tt/0.4,(tt[-1]-tt)/1.2))
mx=v*0.95+mus*env+fx; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- helpers ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x):
    x=max(0,min(1,x)); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def lerp(a,b,x): return tuple(int(a[i]+(b[i]-a[i])*x) for i in range(len(a)))
_dd=ImageDraw.Draw(Image.new("RGB",(1,1)))
def tw(s,f): return _dd.textlength(s,font=f)
def fit(s,ff,size,maxw):
    while size>18 and tw(s,ff(size))>maxw: size-=2
    return ff(size)

base=Image.new("RGB",(W,H)); bd=ImageDraw.Draw(base)
for y in range(H): bd.line([(0,y),(W,y)],fill=lerp(BG0,BG1,y/H))
base=base.convert("RGBA")
BOK=[(int((k*397)%W),int((k*613)%H),20+(k*37)%60,[AMB,RED,(255,140,60)][k%3]) for k in range(16)]
def background(t):
    im=base.copy(); lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    for k,(x,y,r,c) in enumerate(BOK):
        xx=(x+t*12*(1+k%3))%W; yy=(y-t*20*(1+k%2))%H; al=int(22+14*math.sin(t*1.5+k))
        d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=c+(al,))
    lay=lay.filter(ImageFilter.GaussianBlur(6)); im.alpha_composite(lay); return im

def shutter(im,lt):
    # aperture-blade style wipe: two dark bars open from the middle, plus a quick white flash
    if lt>0.35: return im
    o=ease(lt/0.3); gap=int(H/2*o)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,H//2-gap),fill=(8,8,10)); d.rectangle((0,H//2+gap,W,H),fill=(8,8,10))
    if lt<0.12:
        fl=Image.new("RGBA",(W,H),(255,255,255,int(160*(1-lt/0.12)))); im.alpha_composite(fl)
    return im

# ---------- viewfinder demos ----------
VW,VH=920,620
def scene(t,tilt=0.0,bright=1.0,mirror=False):
    # generic landscape: sky gradient, sun, hills, a figure-free scene
    im=Image.new("RGBA",(VW,VH)); d=ImageDraw.Draw(im)
    for y in range(VH):
        c=lerp((255,170,90),(110,90,160),y/VH) if y<VH*0.6 else lerp((60,80,70),(30,40,36),(y-VH*0.6)/(VH*0.4))
        d.line([(0,y),(VW,y)],fill=c)
    sx=int(VW*0.66+20*math.sin(t*0.5)); d.ellipse((sx-60,180,sx+60,300),fill=(255,226,150))
    d.polygon([(0,VH*0.62),(220,VH*0.45),(420,VH*0.6),(640,VH*0.42),(VW,VH*0.58),(VW,VH),(0,VH)],fill=(40,62,54))
    d.rectangle((0,int(VH*0.72),VW,VH),fill=(30,48,44))
    if tilt: im=im.rotate(tilt,resample=Image.BICUBIC,expand=False,fillcolor=(20,20,24))
    if mirror: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if bright!=1.0:
        arr=np.asarray(im).astype(np.float32); arr[...,:3]=np.clip(arr[...,:3]*bright,0,255); im=Image.fromarray(arr.astype(np.uint8),"RGBA")
    return im

def viewfinder(it,lt,dur,t,on):
    demo=it["demo"]
    if demo=="level":
        tilt=6*(1-on)*math.cos(t*2); im=scene(t,tilt=tilt)
    elif demo=="exposure":
        im=scene(t,bright=0.55+0.5*on)
    elif demo=="mirror":
        im=Image.new("RGBA",(VW,VH),(40,44,58,255))
    else: im=scene(t)
    d=ImageDraw.Draw(im)
    if demo=="grid":
        for k in (1,2):
            p=ease(on*1.4-(k-1)*0.2)
            x=VW*k//3; d.line([(x,0),(x,int(VH*p))],fill=(255,255,255,220),width=3)
            y=VH*k//3; d.line([(0,y),(int(VW*p),y)],fill=(255,255,255,220),width=3)
        if on>0.6:
            x,y=VW*2//3,VH//3; r=int(26+6*math.sin(t*5)); d.ellipse((x-r,y-r,x+r,y+r),outline=AMB,width=5)
    elif demo=="level":
        cx,cy=VW//2,VH//2; ang=math.radians(6*(1-on)*math.cos(t*2))
        col=AMB if on>0.85 else WHITE
        dx=int(170*math.cos(ang)); dy=int(170*math.sin(ang))
        d.line([(cx-260,cy),(cx-190,cy)],fill=col,width=5); d.line([(cx+190,cy),(cx+260,cy)],fill=col,width=5)
        d.line([(cx-dx,cy-dy),(cx+dx,cy+dy)],fill=col,width=5)
    elif demo=="mirror":
        # a sign held up in a selfie: text reads backwards until the setting turns on
        card=Image.new("RGBA",(560,240),(0,0,0,0)); cd=ImageDraw.Draw(card)
        cd.rounded_rectangle((0,0,559,239),36,fill=(255,250,240)); cd.text((280,124),"HELLO",font=an(150),fill=(30,30,36),anchor="mm")
        flip=on>0.5
        if not flip: card=card.transpose(Image.FLIP_LEFT_RIGHT)
        sq=abs(math.cos(math.pi*min(1,max(0,on))))  # squash during flip
        cw=max(4,int(560*max(0.05,sq)))
        card=card.resize((cw,240),Image.LANCZOS)
        im.alpha_composite(card,((VW-cw)//2,170))
        d.text((VW//2,500),"saved photo" if flip else "flipped",font=db(42),fill=GREEN if flip else RED,anchor="mm")
    elif demo=="exposure":
        x=VW-80; d.line([(x,120),(x,VH-120)],fill=(255,255,255,200),width=4)
        y=int(VH-120-(VH-240)*(0.3+0.5*on)); d.ellipse((x-24,y-24,x+24,y+24),fill=AMB)
        d.text((VW-120,VH-60),f"+{0.7*on:.1f}",font=db(40),fill=AMB,anchor="rm")
    elif demo=="mode":
        modes=["SLO-MO","VIDEO","PHOTO","PORTRAIT","PANO"]; sel=2+int(on>0.4)*1
        off=(2-sel)*180 if on<=0.4 else -180*ease((on-0.4)/0.3)
        lay=Image.new("RGBA",(VW,VH),(0,0,0,0)); ld=ImageDraw.Draw(lay); ld.rectangle((0,VH-110,VW,VH),fill=(0,0,0,150)); im.alpha_composite(lay); d=ImageDraw.Draw(im)
        for k,m in enumerate(modes):
            x=VW//2+(k-2)*180+int(off if on>0.4 else 0)
            cur=(k==3 and on>0.6) or (k==2 and on<=0.6)
            d.text((x,VH-55),m,font=db(36) if cur else dm(34),fill=AMB if cur else WHITE,anchor="mm")
        if on>0.6:
            pw=tw("opens in PORTRAIT",db(32))/2+30; d.rounded_rectangle((VW//2-pw,40,VW//2+pw,104),32,fill=(0,0,0,170)); d.text((VW//2,72),"opens in PORTRAIT",font=db(32),fill=AMB,anchor="mm")
    # viewfinder chrome: corner brackets, REC dot
    for (x0,y0,sx,sy) in ((16,16,1,1),(VW-16,16,-1,1),(16,VH-16,1,-1),(VW-16,VH-16,-1,-1)):
        d.line([(x0,y0),(x0+sx*70,y0)],fill=WHITE,width=6); d.line([(x0,y0),(x0,y0+sy*70)],fill=WHITE,width=6)
    if int(t*2)%2==0: d.ellipse((50,48,74,72),fill=RED)
    d.text((86,60),"LIVE",font=db(28),fill=WHITE,anchor="lm")
    m=Image.new("L",(VW,VH),0); ImageDraw.Draw(m).rounded_rectangle((0,0,VW-1,VH-1),44,fill=255)
    out=Image.new("RGBA",(VW,VH),(0,0,0,0)); out.paste(im,(0,0),m); return out

def settings_card(it,on,pulse):
    CW=W-120; RH=96; rows=it["rows"]; CH=110+len(rows)*RH+20
    im=Image.new("RGBA",(CW,CH),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,CW-1,CH-1),40,fill=CARD)
    d.text((40,62),"‹",font=db(50),fill=AMB,anchor="lm"); d.text((CW//2,60),it["screen"],font=db(44),fill=WHITE,anchor="mm")
    y=110
    for r,name in enumerate(rows):
        cy=y+r*RH+RH//2; hit=r==it["hit"]
        if hit:
            g=int(4*math.sin(pulse*8)) if pulse>0 else 0
            d.rounded_rectangle((18-g,cy-RH//2+4-g,CW-18+g,cy+RH//2-4+g),26,fill=(58,48,20),outline=AMB if pulse>0 else ROW,width=5)
        elif r: d.line([(40,cy-RH//2),(CW-40,cy-RH//2)],fill=LINE,width=2)
        d.text((48,cy),name,font=fit(name,db if hit else dm,38 if hit else 34,CW-260),fill=WHITE if hit else GREY,anchor="lm")
        if name in ("Formats","Preserve Settings"):
            d.text((CW-50,cy),"›",font=db(46),fill=GREY,anchor="rm"); continue
        s=on if hit else (1.0 if (r+it["n"])%3==0 else 0.0)
        sx=CW-150
        d.rounded_rectangle((sx,cy-24,sx+92,cy+24),24,fill=lerp((80,80,88),GREEN,s))
        kx=sx+4+int(44*s); d.ellipse((kx,cy-20,kx+40,cy+20),fill=WHITE)
    return im

def crumbs(im,path,prog,y0):
    d=ImageDraw.Draw(im); f=db(38); pad=26; gap=46
    widths=[tw(p,f)+pad*2 for p in path]
    # shrink if too wide for one line, else wrap to two lines
    rows=[[]]; x=0; maxw=W-120
    for i,wid in enumerate(widths):
        if rows[-1] and x+gap+wid>maxw: rows.append([]); x=0
        rows[-1].append(i); x+=(gap if x else 0)+wid
    y=y0; n=len(path)
    for row in rows:
        tot=sum(widths[i] for i in row)+gap*(len(row)-1); x=(W-tot)//2
        for i in row:
            a=ease(prog*n-i)
            if a<=0: x+=widths[i]+gap; continue
            last=i==n-1
            fill=AMB if last else (60,60,68)
            d.rounded_rectangle((x,y+int((1-a)*20),x+widths[i],y+70+int((1-a)*20)),35,fill=fill)
            d.text((x+widths[i]/2,y+35+int((1-a)*20)),path[i],font=f,fill=(20,20,24) if last else WHITE,anchor="mm")
            if i!=row[-1] or (i<n-1 and row is not rows[-1]):
                if i!=row[-1]: d.text((x+widths[i]+gap/2,y+35),"›",font=db(44),fill=AMB,anchor="mm")
            x+=widths[i]+gap
        y+=92
    return y

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; im=background(t); d=ImageDraw.Draw(im)
    flip=dur*0.55; on=ease((lt-flip)/0.35); pulse=(lt-flip+0.3) if lt>flip-0.3 else 0
    # header: big outlined number + title (slides in from left)
    a=ease(lt/0.4)
    d.text((70-int((1-a)*200),70),f"#{it['n']}",font=an(190),fill=AMB,anchor="lt")
    tf=fit(it["title"],an,96,W-420)
    d.text((350+int((1-a)*300),130),it["title"],font=tf,fill=WHITE,anchor="lm")
    d.text((352+int((1-a)*300),222),it["tag"],font=fit(it["tag"],dm,38,W-420),fill=GREY,anchor="lm")
    # viewfinder with slow push-in
    vf=viewfinder(it,lt,dur,t,on); z=1.0+0.03*(lt/dur)
    vfs=vf.resize((int(VW*z),int(VH*z)),Image.LANCZOS)
    s_in=ease((lt-0.05)/0.45)
    im.alpha_composite(vfs,((W-vfs.width)//2,320+int((1-s_in)*60)))
    d=ImageDraw.Draw(im)
    # breadcrumb chips light up one by one
    yb=crumbs(im,it["path"],min(1,max(0,(lt-0.25)/(dur*0.4))),1000)
    # settings card rises in
    c=settings_card(it,on,pulse); ci=ease((lt-0.35)/0.45)
    im.alpha_composite(c,(60,yb+20+int((1-ci)*300)))
    d=ImageDraw.Draw(im)
    # progress dots
    for k in range(5):
        x=W//2-160+k*80; done=k<i or (k==i and on>0.5)
        d.ellipse((x-14,H-110,x+14,H-82),fill=AMB if done else (70,70,78))
    d.text((W//2,H-40),"Mockup for illustration",font=dm(24),fill=(110,110,120),anchor="mm")
    return shutter(im,lt)

def hook_frame(lt,dur,t):
    im=background(t)
    vf=viewfinder(dict(demo="grid"),lt,dur,t,ease(lt/0.8))
    im.alpha_composite(vf,((W-VW)//2,700))
    d=ImageDraw.Draw(im)
    a=back(lt/0.35)
    d.text((W//2,330),"5",font=an(max(20,int(420*a))),fill=AMB,anchor="mm")
    d.text((W//2,560),"iPHONE CAMERA SETTINGS",font=fit("iPHONE CAMERA SETTINGS",an,100,W-80),fill=WHITE,anchor="mm")
    b=ease((lt-0.4)/0.4)
    if b>0:
        y=1400+int((1-b)*50)
        d.rounded_rectangle((90,y,W-90,y+130),65,fill=RED)
        d.text((W//2,y+66),"TURN THEM ON NOW",font=an(76),fill=WHITE,anchor="mm")
    c=ease((lt-0.9)/0.4)
    if c>0: d.text((W//2,1610),"#1 saves you a tap every time",font=db(46),fill=AMB,anchor="mm")
    d.text((W//2,1720),"Works on recent iOS versions",font=dm(34),fill=GREY,anchor="mm")
    return im

def outro_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    d.text((W//2,200),"YOUR CAMERA",font=an(120),fill=WHITE,anchor="mm")
    d.text((W//2,330),"CHECKLIST",font=an(120),fill=AMB,anchor="mm")
    for k,it in enumerate(ITEMS):
        y=470+k*130; a=ease((lt-k*0.12)/0.3)
        if a<=0: continue
        d.rounded_rectangle((80,y,W-80,y+108),30,fill=CARD)
        ck=ease((lt-k*0.12-0.2)/0.2)
        d.rounded_rectangle((108,y+24,168,y+84),14,fill=lerp((70,70,78),AMB,ck))
        if ck>0.5: d.line([(122,y+54),(134,y+68),(156,y+38)],fill=(20,20,24),width=8)
        name=" › ".join(it["path"][-2:]) if it["n"]<=2 else it["path"][-1]
        d.text((196,y+54),name,font=fit(name,db,42,W-320),fill=WHITE,anchor="lm")
    b=back((lt-0.8)/0.45)
    if b>0.02:
        y0=1170; hgt=int(380*min(1.05,b))
        d.rounded_rectangle((70,y0+(380-hgt)//2,W-70,y0+(380+hgt)//2),50,fill=RED)
        if b>0.8:
            d.text((W//2,y0+120),"WHICH ONE DID",font=an(86),fill=WHITE,anchor="mm")
            d.text((W//2,y0+220),"YOU NOT KNOW?",font=an(86),fill=WHITE,anchor="mm")
            d.text((W//2,y0+310),"Comment below",font=db(46),fill=(255,230,200),anchor="mm")
    return im

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st; kind=segs[k][0]
    if kind=="hook": im=hook_frame(lt,dur,t)
    elif kind=="outro": im=shutter(outro_frame(lt,dur,t),lt)
    else: im=item_frame(k-1,lt,dur,t)
    return im.convert("RGB")

def thumb():
    im=background(1.0)
    vf=viewfinder(dict(demo="grid"),2,3,0.0,1.0); im.alpha_composite(vf,((W-VW)//2,760))
    d=ImageDraw.Draw(im)
    d.text((W//2,290),"5",font=an(420),fill=AMB,anchor="mm")
    d.text((W//2,580),"iPHONE CAMERA",font=fit("iPHONE CAMERA",an,130,W-80),fill=WHITE,anchor="mm")
    d.text((W//2,700),"SETTINGS",font=an(100),fill=WHITE,anchor="mm")
    d.rounded_rectangle((90,1450,W-90,1590),70,fill=RED); d.text((W//2,1520),"TURN THEM ON",font=an(84),fill=WHITE,anchor="mm")
    return im.convert("RGB")

if len(sys.argv)>1 and sys.argv[1]=="preview":
    print("TOT",TOT,[round(b[0],2) for b in bounds])
    for x_ in sys.argv[2:]: frame(float(x_)).save(f"{O}/prev_{float(x_):.1f}.png")
    thumb().save(f"{O}/thumb.jpg",quality=92)
    sys.exit()

N=int(TOT*FPS)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(N): p.stdin.write(frame(fi/FPS).tobytes())
p.stdin.close(); p.wait()
thumb().save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
