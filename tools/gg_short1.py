import os, subprocess, random
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
# Gaishikei Gateway Short 1: 5 jobs in Japan that need zero Japanese (not teaching).
# Theme: night train departure board (amber split-flap on charcoal), fits the "next stop" idea.
B="/home/claude/tts"; O=f"{B}/gg1"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
F="/usr/share/fonts/truetype/google-fonts/ofl"
ANT=f"{F}/anton/Anton-Regular.ttf"; FB=f"{F}/firasans/FiraSans-Bold.ttf"; FR=f"{F}/firasans/FiraSans-Medium.ttf"; MONO=f"{F}/anonymouspro/AnonymousPro-Bold.ttf"
_fc={}
def fnt(p,s):
    k=(p,s)
    if k not in _fc: _fc[k]=ImageFont.truetype(p,s)
    return _fc[k]
BG=(18,20,24); PANEL=(30,33,39); TILE=(40,44,52); AMBER=(255,183,3); GREEN=(80,220,140); WHITE=(240,240,236); DIM=(130,136,146); RED=(235,80,70)

ITEMS=[
 dict(n="05",title="CUSTOMER SUCCESS",sub="Global software companies.\nYour customers write in English anyway.",
  say="Five. Customer success at global software companies. Your customers mostly write in English anyway."),
 dict(n="04",title="INSIDE SALES",sub="Selling to overseas clients\nfrom an office in Tokyo.",
  say="Four. Inside sales for overseas markets. You sell to English speaking clients, from Tokyo."),
 dict(n="03",title="RECRUITMENT",sub="English-language agencies train you,\nand pay commission on top.",
  say="Three. Recruitment. Many agencies hire people with no industry background, train them, and pay commission."),
 dict(n="02",title="GAME LOCALIZATION QA",sub="Checking English text\nin Japanese games.",
  say="Two. Game localization QA. You check the English text in Japanese games before release."),
 dict(n="01",title="SOFTWARE ENGINEER",sub="If you can code, Japanese\nmatters the least here.",
  say="And number one. Software engineering. If you can code, this is where Japanese matters the least."),
]
HOOK_SAY="Teaching English in Japan and want out? Here are five jobs that need zero Japanese."
OUT_SAY="I keep a free board of jobs like these, filtered by Japanese level. Gaishikei gateway dot com."

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="am_michael",speed=1.22,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.25)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.1,0.3))
segs.append(("outro",None,say(OUT_SAY),0.1,2.0))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
# music: warm minor-7 pad chords + soft shaker, 96 bpm
BPM=96; beat=60/BPM
chords=[(220,261.63,329.63,392),(174.61,220,261.63,329.63),(196,246.94,293.66,349.23),(164.81,207.65,246.94,329.63)]
mus=np.zeros_like(v); bar=beat*4
for b in range(int(TOT/bar)+1):
    ch=chords[b%4]; a0=int(b*bar*SR); a1=min(len(v),int((b+1)*bar*SR)); n=a1-a0
    if n<=0: break
    x=np.arange(n)/SR; env=np.minimum(1,x/0.4)*np.minimum(1,(bar-x)/0.3)
    s=sum(np.sin(2*np.pi*f*x)+0.25*np.sin(2*np.pi*2.003*f*x) for f in ch)*env*0.18
    mus[a0:a1]+=s
rng=np.random.default_rng(3)
for i in range(int(TOT/(beat/2))):
    a0=int(i*beat/2*SR); m=int(0.05*SR)
    if a0+m>len(v): break
    xx=np.arange(m)/SR; mus[a0:a0+m]+=rng.normal(0,1,m)*np.exp(-xx*90)*(0.18 if i%2 else 0.1)
mus*=10**(-27/20)
# split-flap clatter at each reveal
clk=np.zeros_like(v)
for (st,en),(kind,_,_,_,_) in zip(bounds,segs):
    for j in range(14):
        i0=int((st+0.05+j*0.028)*SR); m=int(0.012*SR)
        if i0+m>len(v): break
        xx=np.arange(m)/SR; clk[i0:i0+m]+=rng.normal(0,1,m)*np.exp(-xx*400)*0.09
envm=np.minimum(1,np.minimum(tt/0.5,(tt[-1]-tt)/1.5))
mx=v*0.95+mus*envm+clk; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- visuals ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
CH="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
def flap(text,p,seed):
    # characters settle left to right; unsettled ones cycle
    r=random.Random(seed+int(p*40)); out=[]
    for i,c in enumerate(text):
        if c==" " or p*1.6-i/len(text)>0.0: out.append(c)
        else: out.append(r.choice(CH))
    return "".join(out)

def tiles(d,text,x,y,size,col,gap=8):
    f=fnt(ANT,size); cw=int(size*0.62); h=int(size*1.18)
    for i,c in enumerate(text):
        xx=x+i*(cw+gap)
        if c!=" ":
            d.rounded_rectangle([xx,y,xx+cw,y+h],6,fill=TILE)
            d.line([xx,y+h//2,xx+cw,y+h//2],fill=BG,width=3)
            bb=d.textbbox((0,0),c,font=f); tw=bb[2]-bb[0]
            d.text((xx+(cw-tw)//2-bb[0],y+(h-size)//2-bb[1]+int(size*0.06)),c,font=f,fill=col)
    return len(text)*(cw+gap)

def fit_tiles(text,maxw,size):
    while size>40 and len(text)*(int(size*0.62)+8)>maxw: size-=4
    return size

def ctext(d,txt,y,f,col,spacing=12):
    bb=d.multiline_textbbox((0,0),txt,font=f,spacing=spacing,align="center"); w=bb[2]-bb[0]
    d.multiline_text(((W-w)//2-bb[0],y),txt,font=f,fill=col,spacing=spacing,align="center")

base=Image.new("RGB",(W,H),BG); bd=ImageDraw.Draw(base)
for yy in range(0,H,6): bd.line([0,yy,W,yy],fill=(22,24,29))
bd.rectangle([0,0,W,150],fill=(10,11,13)); bd.rectangle([0,150,W,156],fill=AMBER)
bd.text((60,46),"DEPARTURES",font=fnt(ANT,64),fill=AMBER)
bd.text((W-60-330,62),"OUT OF TEACHING",font=fnt(MONO,44),fill=WHITE)

def frame(t):
    im=base.copy(); d=ImageDraw.Draw(im)
    # clock in header
    d.text((W//2-40,60),f"{int(7+t//60):02d}:{int(42+t)%60:02d}",font=fnt(MONO,40),fill=DIM)
    idx=max(i for i,(st,_) in enumerate(bounds) if st<=t); st,en=bounds[idx]; p=(t-st)/(en-st); lp=t-st
    kind,it=segs[idx][0],segs[idx][1]
    # departed list (bottom)
    done=[ITEMS[k] for k in range(5) if bounds[k+1][0]<=t and not (idx==k+1)]
    yb=1360
    if kind!="hook": d.text((60,yb-70),"PLATFORM  ROLE                     JAPANESE",font=fnt(MONO,30),fill=DIM)
    for j,itm in enumerate(done):
        y=yb+j*84; d.rounded_rectangle([50,y,W-50,y+70],10,fill=PANEL)
        d.text((80,y+16),itm["n"],font=fnt(MONO,38),fill=AMBER)
        d.text((210,y+16),itm["title"][:20],font=fnt(MONO,36),fill=WHITE)
        d.text((W-250,y+16),"NONE",font=fnt(MONO,36),fill=GREEN)
    if kind=="hook":
        a=ease(lp/0.5)
        for k,(line,col) in enumerate([("5 JOBS",AMBER),("ZERO",GREEN),("JAPANESE",GREEN),("NOT TEACHING",WHITE)]):
            s=fit_tiles(line,W-120,150 if k<3 else 110); w=len(line)*(int(s*0.62)+8)
            tiles(d,flap(line,max(0,lp-0.15*k),k*7),(W-w)//2,280+k*230,s,col)
        ctext(d,"in Japan",1240-int(20*(1-a)),fnt(FB,60),WHITE)
    elif kind=="item":
        d.rounded_rectangle([50,230,W-50,1210],24,fill=PANEL)
        d.text((90,270),"PLATFORM",font=fnt(MONO,34),fill=DIM)
        tiles(d,flap(it["n"],lp,1),90,320,170,AMBER)
        d.text((520,270),"STATUS",font=fnt(MONO,34),fill=DIM)
        blink=(int(t*2)%2==0) or lp>1.5
        d.text((520,340),"NOW BOARDING" if blink else "",font=fnt(ANT,80),fill=GREEN)
        s=fit_tiles(it["title"],W-180,120)
        tiles(d,flap(it["title"],max(0,lp-0.2),hash(it["n"])%97),90,600,s,WHITE)
        a=ease((lp-0.7)/0.5)
        if a>0:
            sub=Image.new("RGBA",(W,330),(0,0,0,0)); sd=ImageDraw.Draw(sub)
            sd.multiline_text((90,0),it["sub"],font=fnt(FR,54),fill=WHITE+(int(255*a),),spacing=14)
            im.paste(sub,(0,800+int(30*(1-a))),sub)
        d.rounded_rectangle([90,1080,520,1160],12,fill=(28,60,44))
        d.text((115,1094),"JAPANESE: NONE",font=fnt(MONO,44),fill=GREEN)
        # progress bar
        d.rectangle([50,1230,W-50,1240],fill=TILE); d.rectangle([50,1230,50+int((W-100)*min(1,p)),1240],fill=AMBER)
    else:
        a=ease(lp/0.5)
        d.rounded_rectangle([50,230,W-50,1210],24,fill=PANEL)
        ctext(d,"FREE JOB BOARD",300,fnt(MONO,48),DIM)
        s=fit_tiles("GAISHIKEI",W-160,150); w=9*(int(s*0.62)+8)
        tiles(d,flap("GAISHIKEI",lp,5),(W-w)//2,400,s,AMBER)
        s2=fit_tiles("GATEWAY",W-160,150); w2=7*(int(s2*0.62)+8)
        tiles(d,flap("GATEWAY",max(0,lp-0.15),6),(W-w2)//2,610,s2,AMBER)
        ctext(d,"gaishikeigateway.com",880-int(20*(1-a)),fnt(FB,74),WHITE)
        ctext(d,"Non-teaching jobs in Japan\nfiltered by Japanese level",1000,fnt(FR,48),DIM)
        if lp>1.0: ctext(d,"Link in description",1130,fnt(FB,52),AMBER)
    return im

N=int(TOT*FPS)
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
    "-i",f"{O}/mix.wav","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest",f"{O}/gg_short1.mp4"],stdin=subprocess.PIPE)
for i in range(N):
    fr=frame(i/FPS); p.stdin.write(fr.tobytes())
    if i in (int(1.0*FPS),int((bounds[1][0]+2)*FPS),int((bounds[3][0]+2)*FPS),int((bounds[6][0]+1.5)*FPS)): fr.save(f"{O}/chk_{i}.png")
p.stdin.close(); p.wait()
print("dur",round(TOT,1))
