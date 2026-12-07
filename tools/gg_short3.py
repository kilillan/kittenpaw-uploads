import os, subprocess, math
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# English Jobs Japan Short 3: which jobs open up at each Japanese level (zero, N3, N2, N1).
# Theme: an office building elevator. Brushed steel doors that slide open on each "floor",
# amber LED floor indicator, brass header plate with the site, warm room behind the doors.
# Layout: header plate top, floor indicator strip, elevator doors filling the middle.
# Motion: door open/close per floor, arrow bob, job rows slide out of the door gap, light sweep.
B="/home/claude/tts"; O=f"{B}/gg3"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
F="/usr/share/fonts/truetype/google-fonts/ofl"
ANT=f"{F}/anton/Anton-Regular.ttf"; FB=f"{F}/firasans/FiraSans-Bold.ttf"; FSB=f"{F}/firasans/FiraSans-SemiBold.ttf"
FM=f"{F}/firasans/FiraSans-Medium.ttf"; FBL=f"{F}/firasans/FiraSans-Black.ttf"
_fc={}
def fnt(p,s):
    k=(p,s)
    if k not in _fc: _fc[k]=ImageFont.truetype(p,s)
    return _fc[k]
WALL=(22,34,40); WALL2=(28,42,49); BRASS=(201,164,96); BRASSD=(150,118,62); DARK=(16,20,24)
AMBER=(255,170,40); AMBERD=(70,44,12); STEEL=(150,160,168); STEEL2=(112,122,132); CREAM=(250,244,232)
TEAL=(24,120,120); INK=(26,30,36)

SITE="englishjobsjapan.com"
FLOORS=[
 dict(code="0",name="ZERO JAPANESE",tag="English-first roles",room=(36,92,110),
  jobs=["Software engineering","International sales","English-speaking teams"],
  say="Zero Japanese: English-first roles, like software engineering, international sales, and English-speaking teams."),
 dict(code="N3",name="EVERYDAY JAPANESE",tag="English main, Japanese a plus",room=(46,110,86),
  jobs=["Inbound tourism","Customer support desks","Roles with foreign clients"],
  say="N3, everyday Japanese. More English-main jobs where Japanese is a plus: tourism, support desks, foreign clients."),
 dict(code="N2",name="BUSINESS LEVEL",tag="A common job ad requirement",room=(128,84,40),
  jobs=["Sales with Japanese clients","Recruitment consultant","Office and admin roles"],
  say="N2 is often called business level, and it's a common job ad requirement. It opens sales, recruiting and office jobs with Japanese clients."),
 dict(code="N1",name="NEAR NATIVE",tag="Work fully in Japanese",room=(120,46,70),
  jobs=["Translation","Interpreting","Japanese-only client work"],
  say="N1, near native: translation, interpreting, and client work fully in Japanese."),
]
HOOK_SAY="Zero Japanese, N3, N2, N1. Which jobs open at each level?"
TIP_SAY="One catch: certificates help, but interviews test how you actually speak."
OUT_SAY="Don't guess. Filter jobs by your Japanese level at English Jobs Japan dot com. Free, no teaching jobs. Link on the channel page."

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="am_michael",speed=1.33,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.25)]
for fl in FLOORS: segs.append(("floor",fl,say(fl["say"]),0.6,0.3))
segs.append(("tip",None,say(TIP_SAY),0.4,0.25))
segs.append(("outro",None,say(OUT_SAY),0.6,1.3))
aud=[];bounds=[];vstart=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); vstart.append((t+lead,t+lead+len(a)/SR)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR; L=len(v)
rng=np.random.default_rng(33)
# music: soft lounge electric piano, maj7/min7 chords, 88 bpm, brushed noise on 2 and 4
BPM=88; beat=60/BPM
mus=np.zeros(L)
prog=[[174.61,220,261.63,329.63],[146.83,174.61,220,261.63],[116.54,146.83,174.61,220],[130.81,164.81,196,246.94]]
def ep(f,m):
    x=np.arange(m)/SR
    return (np.sin(2*np.pi*f*x)+0.25*np.sin(2*np.pi*2*f*x)*np.exp(-x*6)+0.08*np.sin(2*np.pi*7*f*x)*np.exp(-x*30))*np.exp(-x*1.6)
nb=int(TOT/beat)+1
for b in range(nb):
    a0=int(b*beat*SR)
    if a0>=L: break
    bar=b//4; ch=prog[bar%4]
    if b%4 in (0,2) or (b%4==3 and bar%2==1):
        m=min(int(beat*2.2*SR),L-a0)
        for f in ch: mus[a0:a0+m]+=ep(f,m)[:m]*0.22
    if b%4 in (0,2):
        m=min(int(1.4*SR),L-a0); x=np.arange(m)/SR
        mus[a0:a0+m]+=np.sin(2*np.pi*ch[0]/2*x)*np.exp(-x*2.2)*0.5
    if b%2==1:
        m=min(int(0.18*SR),L-a0); x=np.arange(m)/SR
        n=np.diff(rng.normal(0,1,m+1)); mus[a0:a0+m]+=n*np.exp(-x*22)*0.07
mus*=10**(-24/20)
sfx=np.zeros(L)
def add(at,sig):
    i0=int(at*SR)
    if i0<0 or i0>=L: return
    n=min(len(sig),L-i0); sfx[i0:i0+n]+=sig[:n]
def ding(at,hi=True):
    for k,(f,dl) in enumerate([(1318.5,0),(1046.5,0.32)] if hi else [(1046.5,0)]):
        m=int(1.3*SR); x=np.arange(m)/SR
        s=(np.sin(2*np.pi*f*x)+0.4*np.sin(2*np.pi*2.76*f*x)*np.exp(-x*8))*np.exp(-x*3.2)*0.16
        add(at+dl,s)
def door(at,dur=0.55):
    m=int(dur*SR); x=np.arange(m)/SR; n=rng.normal(0,1,m)
    n=np.convolve(n,np.ones(24)/24,mode="same"); add(at,n*np.sin(np.pi*x/dur)**1.5*0.22)
def tick(at):
    m=int(0.02*SR); x=np.arange(m)/SR; add(at,rng.normal(0,1,m)*np.exp(-x*300)*0.06)
OPEN_AT=0.25   # door starts opening this long after the segment starts
for (st,en),(kind,it,_,_,_) in zip(bounds,segs):
    if kind in ("floor","outro"):
        ding(st+0.02); door(st+OPEN_AT)
        if kind=="floor":
            for j in range(3): tick(st+1.3+j*0.55)
        door(en-0.5,0.45)
    if kind=="hook":
        for j in range(4): tick(st+0.25+j*0.32)
envm=np.minimum(1,np.minimum(tt/0.3,(tt[-1]-tt)/1.5))
mx=v*0.95+mus*envm+sfx; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- visuals ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def eio(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def tw(d,s,f):
    bb=d.textbbox((0,0),s,font=f); return bb[2]-bb[0]
def fit(d,s,path,size,maxw):
    while size>24 and tw(d,s,fnt(path,size))>maxw: size-=2
    return fnt(path,size)

# lobby wall with marble-ish vertical panels
wall=Image.new("RGB",(W,H),WALL); wd=ImageDraw.Draw(wall)
for x in range(0,W,180): wd.rectangle([x,0,x+176,H],fill=WALL2 if (x//180)%2 else WALL)
for x in range(0,W,180): wd.line([x,0,x,H],fill=(14,22,26),width=4)
noise=(rng.random((H//4,W//4))*16).astype(np.uint8)
nz=Image.fromarray(noise).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
wall=Image.fromarray(np.clip(np.array(wall).astype(int)+np.array(nz)[...,None]-8,0,255).astype(np.uint8))

# door frame geometry
DX0,DY0,DX1,DY1=96,500,984,1560; DW=DX1-DX0; DH=DY1-DY0; HALF=DW//2
frame=Image.new("RGBA",(W,H),(0,0,0,0)); fd=ImageDraw.Draw(frame)
fd.rectangle([DX0-34,DY0-34,DX1+34,DY1+10],fill=BRASSD+(255,))
fd.rectangle([DX0-24,DY0-24,DX1+24,DY1],fill=BRASS+(255,))
fd.rectangle([DX0-4,DY0-4,DX1+4,DY1],fill=(10,12,14,255))
# floor in front of the doors
fd.rectangle([0,DY1+10,W,DY1+40],fill=(40,36,30,255))

def steel_panel(w,h,flip):
    a=np.zeros((h,w,3),np.float32)
    g=np.linspace(0,1,w)[None,:]
    if flip: g=g[:, ::-1]
    base=np.array(STEEL,np.float32)*(0.82+0.22*g[...,None])
    streak=(np.random.default_rng(5 if flip else 6).random((1,w))*18-9)
    a[:]=base+streak[...,None]
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert("RGBA")
    d=ImageDraw.Draw(im)
    d.rectangle([0,0,w-1,h-1],outline=STEEL2+(255,),width=4)
    ex=w-8 if not flip else 4
    d.rectangle([ex,0,ex+4,h],fill=(80,88,96,255))
    return im
LDOOR=steel_panel(HALF,DH,False); RDOOR=steel_panel(HALF,DH,True)

def room(fl,t):
    col=fl["room"] if fl else (30,96,104)
    im=Image.new("RGB",(DW,DH),col); d=ImageDraw.Draw(im)
    # back wall gradient and ceiling light
    top=tuple(min(255,int(c*1.6)+30) for c in col)
    for y in range(0,DH,6):
        k=y/DH; c=tuple(int(top[i]*(1-k)+col[i]*k) for i in range(3)); d.rectangle([0,y,DW,y+6],fill=c)
    d.rectangle([0,0,DW,28],fill=(255,236,200))
    sweep=int((t*180)%(DW+400))-200
    ov=Image.new("RGBA",(DW,DH),(0,0,0,0)); od=ImageDraw.Draw(ov)
    od.polygon([(sweep,0),(sweep+120,0),(sweep+20,DH),(sweep-100,DH)],fill=(255,255,255,22))
    im=Image.alpha_composite(im.convert("RGBA"),ov)
    return im

def doors(im,openk):
    off=int((HALF-6)*eio(openk))
    im.paste(LDOOR,(DX0-off,DY0),LDOOR); im.paste(RDOOR,(DX0+HALF+off,DY0),RDOOR)
    # clip by redrawing frame sides over the hidden parts
    for bx in ((0,DY0-40,DX0,DY1+10),(DX1,DY0-40,W,DY1+10)):
        im.paste(wall.crop(bx),bx[:2]); fc=frame.crop(bx); im.alpha_composite(fc,bx[:2])

def header(im):
    d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,196],fill=BRASSD); d.rectangle([0,0,W,188],fill=BRASS)
    for x in range(0,W,6): d.line([x,0,x,188],fill=(207,171,104) if (x//6)%3==0 else BRASS)
    d.rectangle([40,24,W-40,164],outline=BRASSD,width=4)
    f=fit(d,SITE,FBL,78,W-150)
    w=tw(d,SITE,f); d.text(((W-w)//2,34),SITE,font=f,fill=INK)
    s="FREE JOB BOARD  ·  NO TEACHING JOBS"; f2=fnt(FB,30); w2=tw(d,s,f2)
    d.text(((W-w2)//2,124),s,font=f2,fill=(60,46,20))

LEVELS=["0","N3","N2","N1"]
def indicator(im,cur,t,moving):
    d=ImageDraw.Draw(im)
    x0,y0,x1,y1=150,232,930,450
    d.rounded_rectangle([x0-10,y0-10,x1+10,y1+10],22,fill=BRASSD)
    d.rounded_rectangle([x0,y0,x1,y1],18,fill=DARK)
    # big LED code
    code=cur if cur is not None else "--"
    glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
    f=fnt(ANT,150); w=tw(d,code,f)
    cx=x0+250
    gd.text((cx-w//2,y0+8),code,font=f,fill=AMBER+(255,))
    glow2=glow.filter(ImageFilter.GaussianBlur(14))
    im.alpha_composite(glow2); im.alpha_composite(glow)
    d=ImageDraw.Draw(im)
    # arrow
    bob=int(8*math.sin(t*6)) if moving else 0
    ax=x0+70; ay=y0+108+bob
    col=AMBER if moving else AMBERD
    d.polygon([(ax,ay-42),(ax-34,ay+6),(ax+34,ay+6)],fill=col)
    d.rectangle([ax-12,ay+6,ax+12,ay+40],fill=col)
    # level lamps
    for j,lv in enumerate(LEVELS):
        lx=x0+400+j*100; ly=y0+64
        on=(cur==lv)
        d.ellipse([lx,ly,lx+86,ly+86],fill=AMBER if on else (40,40,40),outline=BRASS,width=4)
        f2=fnt(FB,36); w2=tw(d,lv,f2)
        d.text((lx+43-w2//2,ly+20),lv,font=f2,fill=DARK if on else (150,150,150))
    d.text((x0+400,y0+168),"JAPANESE LEVEL",font=fnt(FSB,26),fill=(170,150,110))

def frame_at(t):
    idx=max(i for i,(st,_) in enumerate(bounds) if st<=t); st,en=bounds[idx]; lp=t-st; dur=en-st
    kind,it=segs[idx][0],segs[idx][1]
    im=wall.copy().convert("RGBA")
    im.alpha_composite(frame)
    openk=0
    if kind in ("floor","outro"):
        openk=ease((lp-OPEN_AT)/0.6)
        if kind=="floor": openk*=1-eio((lp-(dur-0.5))/0.45)
    # room content
    if openk>0:
        rm=room(it,t); rd=ImageDraw.Draw(rm)
        if kind=="floor":
            k=FLOORS.index(it)
            f=fit(rd,it["name"],ANT,124,DW-140)
            rd.text((70,90),it["name"],font=f,fill=CREAM)
            rd.text((74,250),it["tag"],font=fnt(FSB,46),fill=(255,226,170))
            rd.line([74,330,DW-140,330],fill=(255,226,170),width=4)
            for j,job in enumerate(it["jobs"]):
                a=ease((lp-1.3-j*0.55)/0.4)
                if a<=0: continue
                y=400+j*170; xo=int(-80*(1-a))
                card=Image.new("RGBA",(DW-150,140),(0,0,0,0)); cd=ImageDraw.Draw(card)
                cd.rounded_rectangle([0,0,DW-151,139],22,fill=(250,244,232,int(235*a)))
                cd.rounded_rectangle([0,0,22,139],10,fill=it["room"]+(int(255*a),))
                ff=fit(cd,job,FB,54,DW-260)
                cd.text((52,36),job,font=ff,fill=INK+(int(255*a),))
                rm.alpha_composite(card,(74+xo,y))
        else:
            # outro room: the site and the reason to visit
            f=fit(rd,SITE,FBL,96,DW-110)
            a=ease((lp-0.9)/0.5)
            rd.text((56,90),"NEXT STOP",font=fnt(ANT,64),fill=(255,226,170))
            rd.text((56,180),SITE,font=f,fill=CREAM)
            if a>0:
                ov=Image.new("RGBA",(DW,500),(0,0,0,0)); od=ImageDraw.Draw(ov)
                od.multiline_text((0,0),"Filter jobs by\nyour Japanese level",font=fnt(FB,72),fill=CREAM+(int(255*a),),spacing=16)
                od.text((0,210),"Zero Japanese to N1  ·  visa sponsorship",font=fit(od,"Zero Japanese to N1  ·  visa sponsorship",FM,40,DW-140),fill=(255,226,170,int(255*a)))
                rm.alpha_composite(ov,(56,350+int(30*(1-a))))
            b=ease((lp-2.2)/0.4)
            if b>0:
                fl=fnt(FB,50); s="Link on the channel page"; lw=tw(rd,s,fl)
                pill=Image.new("RGBA",(lw+80,110),(0,0,0,0)); pd=ImageDraw.Draw(pill)
                pd.rounded_rectangle([0,0,lw+79,109],55,fill=(230,70,60,int(255*b)))
                pd.text((40,22),s,font=fl,fill=(255,255,255,int(255*b)))
                rm.alpha_composite(pill,(56,700+int(20*(1-b))))
            c=ease((lp-3.0)/0.5)
            if c>0:
                rd=ImageDraw.Draw(rm)
                rd.text((56,860),"Free  ·  no teaching jobs",font=fnt(FSB,46),fill=(255,236,200,int(255*c)))
        im.alpha_composite(rm,(DX0,DY0))
    doors(im,openk)
    d=ImageDraw.Draw(im)
    # text printed on the closed doors (hook and tip)
    if kind=="hook":
        a=ease(lp/0.25)
        lines=[("WHICH JOBS",ANT,150),("OPEN AT",ANT,150),("YOUR JAPANESE",ANT,112),("LEVEL?",ANT,150)]
        y=DY0+110
        for j,(s,p,sz) in enumerate(lines):
            aj=ease((lp-j*0.18)/0.25)
            if aj<=0: y+=sz+40; continue
            f=fit(d,s,p,sz,DW-120); w=tw(d,s,f)
            col=(DARK if j!=3 else (200,60,40))
            d.text((DX0+(DW-w)//2,y+int(20*(1-aj))),s,font=f,fill=col)
            y+=sz+40
    if kind=="tip":
        a=ease((lp)/0.3)
        note=Image.new("RGBA",(760,640),(0,0,0,0)); nd=ImageDraw.Draw(note)
        nd.rectangle([14,18,760,640],fill=(0,0,0,60))
        nd.rectangle([0,0,740,620],fill=(255,236,140,255))
        nd.text((50,50),"ONE CATCH",font=fnt(ANT,90),fill=(200,60,40))
        nd.multiline_text((50,190),"The certificate\nhelps, but interviews\ntest how you\nactually speak.",font=fnt(FB,60),fill=INK,spacing=14)
        note=note.rotate(-3,expand=True,resample=Image.BICUBIC)
        sc=0.92+0.08*a
        note=note.resize((int(note.width*sc),int(note.height*sc)),Image.BICUBIC)
        if a<1:
            na=np.array(note); na[...,3]=(na[...,3]*a).astype(np.uint8); note=Image.fromarray(na)
        im.alpha_composite(note,(DX0+(DW-note.width)//2,DY0+(DH-note.height)//2-20))
    # indicator: during the hook it cycles through levels, during floors it shows the floor
    if kind=="hook":
        j=min(3,int(max(0,lp-0.25)/0.32)); cur=LEVELS[j] if lp>0.25 else None; moving=True
    elif kind=="floor":
        cur=it["code"]; moving=lp<OPEN_AT+0.2
    elif kind=="tip":
        cur="N1"; moving=False
    else:
        cur=None; moving=lp<OPEN_AT+0.2
    indicator(im,cur,t,moving)
    header(im)
    return im.convert("RGB")

N=int(TOT*FPS)
chk={int(0.4*FPS):"hook_a",int(1.6*FPS):"hook_b"}
for i,(kd) in enumerate(segs):
    st,en=bounds[i]; chk[int((st+(en-st)*0.75)*FPS)]=f"seg{i}_{kd[0]}"
chk[N-5]="end"
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
    "-i",f"{O}/mix.wav","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest",f"{O}/gg_short3.mp4"],stdin=subprocess.PIPE)
for i in range(N):
    fr=frame_at(i/FPS); p.stdin.write(fr.tobytes())
    if i in chk: fr.save(f"{O}/chk_{chk[i]}.png")
p.stdin.close(); p.wait()
print("dur",round(TOT,1),"bounds",[(round(a,1),round(b,1)) for a,b in bounds])
