import os, subprocess, math
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# English Jobs Japan Short 4: how to put ALT experience on a business CV (rewrite the lines).
# Theme: a dark code editor showing a diff. Red "before" lines get struck out, green "after"
# lines type in with a cursor, a yellow "why" chip pops under each rewrite.
# Layout: green-on-black header bar with the site, editor tab strip, gutter line numbers,
# one diff hunk at a time sliding up, status bar above the Shorts overlay zone.
# Motion: hunks slide up, strikethrough wipes, typewriter text, blinking cursor, chip pop.
B="/home/claude/tts"; O=f"{B}/gg4"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
G="/usr/share/fonts/truetype/google-fonts/ofl"
ARC=f"{G}/archivoblack/ArchivoBlack-Regular.ttf"
MONO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"; MONOB="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
ANB=f"{G}/anonymouspro/AnonymousPro-Bold.ttf"
_fc={}
def fnt(p,s):
    k=(p,s)
    if k not in _fc: _fc[k]=ImageFont.truetype(p,s)
    return _fc[k]
BG=(13,17,23); BG2=(20,25,33); GUT=(70,80,94); TXT=(220,226,234); DIM=(120,132,148)
RED=(248,81,73); REDBG=(64,22,26); GRN=(63,214,120); GRNBG=(16,52,32); CYAN=(88,196,255)
YEL=(255,214,70); HEAD=(6,10,8)

SITE="englishjobsjapan.com"
HUNKS=[
 dict(old="Taught English",new="Presented to groups of students every day",why="PUBLIC SPEAKING",
  say="Taught English becomes: presented to groups of students every day. That's public speaking."),
 dict(old="Made lesson plans",new="Planned and delivered [N] lessons a week",why="ADD YOUR REAL NUMBER",
  say="Made lesson plans becomes: planned and delivered lessons every week. Put in your real number."),
 dict(old="Worked with Japanese teachers",new="Coordinated with Japanese colleagues every day",why="CROSS-CULTURAL TEAMWORK",
  say="Worked with Japanese teachers becomes: coordinated with Japanese colleagues every day. That's cross-cultural teamwork."),
 dict(old="Ran the English club",new="Built and ran an after-school program",why="OWNERSHIP",
  say="Ran the English club? You built and ran an after-school program. That's ownership."),
]
HOOK_SAY="Your CV says, taught English. A recruiter reads: teacher. Here's the rewrite."
TIP_SAY="Same job, stronger words. Just keep every line true."
OUT_SAY="Then send it to jobs that aren't teaching. Filter by Japanese level and visa sponsorship at English Jobs Japan dot com. It's free. Link on the channel page."

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="am_michael",speed=1.28,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.3)]
for h in HUNKS: segs.append(("hunk",h,say(h["say"]),0.5,0.35))
segs.append(("tip",None,say(TIP_SAY),0.45,0.3))
segs.append(("outro",None,say(OUT_SAY),0.6,1.6))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR; L=len(v)
rng=np.random.default_rng(44)

# timing inside a hunk (seconds after the hunk starts)
SLIDE=0.35; STRIKE0=0.45; STRIKE1=0.95; TYPE0=1.05; CPS=26.0
def why_at(h): return TYPE0+len(h["new"])/CPS+0.25

# music: lo-fi keys, minor 7 chords, 84 bpm, soft kick and dusty hats
BPM=84; beat=60/BPM
mus=np.zeros(L)
prog=[[110.0,130.81,164.81,196.0],[87.31,110.0,130.81,164.81],[130.81,164.81,196.0,246.94],[98.0,123.47,146.83,174.61]]
def keys(f,m):
    x=np.arange(m)/SR
    vib=1+0.002*np.sin(2*np.pi*5*x)
    return (np.sin(2*np.pi*f*x*vib)+0.3*np.sin(2*np.pi*3*f*x)*np.exp(-x*4)+0.1*np.sin(2*np.pi*5*f*x)*np.exp(-x*9))*np.exp(-x*1.1)*np.minimum(1,x/0.01)
nb=int(TOT/beat)+1
for b in range(nb):
    a0=int(b*beat*SR)
    if a0>=L: break
    bar=b//4; ch=prog[bar%4]
    if b%4==0:
        m=min(int(beat*4.2*SR),L-a0)
        for k,f in enumerate(ch):
            o=int(k*0.03*SR)
            if a0+o<L: mus[a0+o:a0+m]+=keys(f*2,m-o)[:m-o]*0.16
        mm=min(int(beat*3.5*SR),L-a0); x=np.arange(mm)/SR
        mus[a0:a0+mm]+=np.sin(2*np.pi*ch[0]/2*x)*np.exp(-x*0.9)*0.35
    if b%4 in (0,2) or (b%8==7):
        m=min(int(0.3*SR),L-a0); x=np.arange(m)/SR
        mus[a0:a0+m]+=np.sin(2*np.pi*(52+60*np.exp(-x*30))*x)*np.exp(-x*12)*0.8
    if b%4 in (1,3):
        m=min(int(0.25*SR),L-a0); x=np.arange(m)/SR
        mus[a0:a0+m]+=rng.normal(0,1,m)*np.exp(-x*18)*0.12
    for hh in (0,0.5):
        a1=int((b+hh)*beat*SR)
        if a1>=L: continue
        m=min(int(0.05*SR),L-a1); x=np.arange(m)/SR
        n=np.diff(rng.normal(0,1,m+1)); mus[a1:a1+m]+=n*np.exp(-x*80)*(0.05 if hh else 0.035)
crackle=np.zeros(L); idx=rng.integers(0,L,int(TOT*6)); crackle[idx]=rng.normal(0,0.25,len(idx))
mus+=crackle
mus*=10**(-23/20)
sfx=np.zeros(L)
def add(at,sig):
    i0=int(at*SR)
    if i0<0 or i0>=L: return
    n=min(len(sig),L-i0); sfx[i0:i0+n]+=sig[:n]
def key(at):
    m=int(0.03*SR); x=np.arange(m)/SR
    f=rng.uniform(1800,2600); add(at,(rng.normal(0,1,m)*0.5+np.sin(2*np.pi*f*x))*np.exp(-x*220)*0.05)
def swipe(at,dur=0.45):
    m=int(dur*SR); x=np.arange(m)/SR; n=rng.normal(0,1,m)
    n=np.convolve(n,np.ones(8)/8,mode="same"); add(at,n*np.sin(np.pi*x/dur)*0.12)
def pop(at):
    m=int(0.18*SR); x=np.arange(m)/SR
    add(at,np.sin(2*np.pi*(300+500*x/0.18)*x)*np.exp(-x*20)*0.22)
def chime(at):
    for k,f in enumerate([659.25,880.0,1318.5]):
        m=int(1.4*SR); x=np.arange(m)/SR
        add(at+k*0.09,np.sin(2*np.pi*f*x)*np.exp(-x*3.5)*0.12)
for (st,en),(kind,it,_,_,_) in zip(bounds,segs):
    if kind=="hook":
        swipe(st+1.0,0.4); pop(st+1.55)
    if kind=="hunk":
        swipe(st+0.02,0.3); swipe(st+STRIKE0,STRIKE1-STRIKE0)
        for c in range(0,len(it["new"]),2): key(st+TYPE0+c/CPS)
        pop(st+why_at(it))
    if kind=="tip": pop(st+0.3)
    if kind=="outro":
        for c in range(14): key(st+0.15+c*0.05)
        chime(st+1.0)
envm=np.minimum(1,np.minimum(tt/0.3,(tt[-1]-tt)/1.6))
mx=v*0.95+mus*envm+sfx; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- visuals ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x):
    x=max(0,min(1,x)); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def tw(d,s,f):
    bb=d.textbbox((0,0),s,font=f); return bb[2]-bb[0]
def fit(d,s,path,size,maxw):
    while size>20 and tw(d,s,fnt(path,size))>maxw: size-=2
    return fnt(path,size)
def wrap(d,s,f,maxw):
    out=[];cur=""
    for w in s.split():
        c=(cur+" "+w).strip()
        if tw(d,c,f)<=maxw: cur=c
        else: out.append(cur); cur=w
    if cur: out.append(cur)
    return out
def alpha(im,a):
    if a>=1: return im
    na=np.array(im); na[...,3]=(na[...,3]*max(0,a)).astype(np.uint8); return Image.fromarray(na)

# editor background with faint dot grid and scanline vignette
base=Image.new("RGB",(W,H),BG); bd=ImageDraw.Draw(base)
for y in range(300,1600,48):
    for x in range(150,W,48): bd.point((x,y),fill=(30,37,47))
bd.rectangle([0,280,118,1600],fill=BG2); bd.line([118,280,118,1600],fill=(34,41,52),width=2)
vig=np.ones((H,W),np.float32)
yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt(((xx-W/2)/(W*0.8))**2+((yy-H/2)/(H*0.75))**2)
vig=np.clip(1.08-0.35*r,0.6,1)[...,None]
base=Image.fromarray(np.clip(np.array(base).astype(np.float32)*vig,0,255).astype(np.uint8)).convert("RGBA")

def header(im,t):
    d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,196],fill=HEAD); d.line([0,196,W,196],fill=GRN,width=4)
    f=fit(d,SITE,MONOB,74,W-160); w=tw(d,SITE,f); x=(W-w)//2
    gl=Image.new("RGBA",(W,200),(0,0,0,0)); gd=ImageDraw.Draw(gl)
    gd.text((x,30),SITE,font=f,fill=GRN+(255,))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(10)),(0,0)); im.alpha_composite(gl,(0,0))
    d=ImageDraw.Draw(im)
    s="FREE JOB BOARD  /  NO TEACHING JOBS"; f2=fnt(MONOB,30); w2=tw(d,s,f2)
    d.text(((W-w2)//2,128),s,font=f2,fill=(160,210,175))
    # tab strip
    d.rectangle([0,200,W,280],fill=(9,12,17))
    d.rectangle([30,212,430,280],fill=BG2); d.line([30,212,430,212],fill=CYAN,width=4)
    d.text((56,228),"my_cv.txt",font=fnt(MONO,34),fill=TXT)
    d.text((340,226),"M",font=fnt(MONOB,34),fill=YEL)
    d.text((470,228),"business_cv.txt",font=fnt(MONO,34),fill=DIM)

def status(im,label,prog):
    d=ImageDraw.Draw(im)
    d.rectangle([0,1556,W,1612],fill=(22,60,110))
    d.text((40,1566),label,font=fnt(MONOB,30),fill=(230,240,255))
    if prog is not None:
        s=f"rewrite {prog}/4"; f=fnt(MONOB,30); d.text((760-tw(d,s,f)//2+80,1566),s,font=f,fill=(230,240,255))

def gutter(im,start,n,y0,step):
    d=ImageDraw.Draw(im)
    for k in range(n):
        y=y0+k*step
        if 300<y<1540: d.text((30,y),f"{start+k:>3}",font=fnt(MONO,30),fill=GUT)

def diff_row(w,lines,f,sign,col,bg,typed=None,strike=0.0,cursor=False,lh=78):
    h=lh*len(lines)+24
    im=Image.new("RGBA",(w,h),bg+(255,)); d=ImageDraw.Draw(im)
    d.rectangle([0,0,8,h],fill=col+(255,))
    d.text((24,12),sign,font=f,fill=col)
    left=typed
    ends=[]
    for k,ln in enumerate(lines):
        s=ln
        if left is not None:
            s=ln[:max(0,left)]; left-=len(ln)+1
        y=12+k*lh
        d.text((80,y),s,font=f,fill=TXT if sign=="+" else (255,200,196))
        ends.append((80+tw(d,s,f),y))
        if strike>0 and ln:
            sw=tw(d,ln,f); d.rectangle([76,y+lh//2-6,76+int((sw+8)*min(1,max(0,strike*len(lines)-k))),y+lh//2],fill=RED)
    if cursor and int(t_global*2.4)%2==0:
        if typed is not None:
            # cursor at last typed char
            tot=0;cx,cy=ends[0]
            for k,ln in enumerate(lines):
                if typed<=tot+len(ln): cx=80+tw(d,ln[:max(0,typed-tot)],f); cy=12+k*lh; break
                tot+=len(ln)+1; cx,cy=ends[k]
            d.rectangle([cx+4,cy+6,cx+30,cy+lh-14],fill=GRN)
    return im

t_global=0
CW=W-150-120  # content width: x 150 .. 930

def hunk_layer(h,k,lp):
    layer=Image.new("RGBA",(W,1260),(0,0,0,0)); d=ImageDraw.Draw(layer)
    d.text((150,30),f"@@ rewrite {k+1} of 4 @@",font=fnt(MONOB,40),fill=CYAN)
    d.text((150,110),"BEFORE",font=fnt(ARC,44),fill=RED)
    f=fnt(MONOB,54)
    ol=wrap(d,h["old"],f,CW-110)
    strike=(lp-STRIKE0)/(STRIKE1-STRIKE0)
    r1=diff_row(CW,ol,f,"-",RED,REDBG,strike=max(0,min(1,strike)))
    layer.alpha_composite(r1,(150,180))
    y=180+r1.height+60
    a=ease((lp-STRIKE1)/0.3)
    if a>0:
        d.text((150,y),"AFTER",font=fnt(ARC,44),fill=GRN+(int(255*a),))
        nl=wrap(d,h["new"],f,CW-110)
        typed=int(max(0,lp-TYPE0)*CPS)
        r2=diff_row(CW,nl,f,"+",GRN,GRNBG,typed=min(typed,len(h["new"])),cursor=True)
        layer.alpha_composite(alpha(r2,a),(150,y+70))
        y=y+70+r2.height+70
    wa=lp-why_at(h)
    if wa>0:
        s="= "+h["why"]; fw=fit(d,s,ARC,64,CW-60)
        pw=tw(d,s,fw)+70
        chip=Image.new("RGBA",(pw,124),(0,0,0,0)); cd=ImageDraw.Draw(chip)
        cd.rounded_rectangle([0,0,pw-1,123],22,fill=YEL)
        cd.text((35,18),s,font=fw,fill=HEAD)
        sc=max(0.05,back(wa/0.35))
        chip=chip.resize((max(1,int(pw*sc)),max(1,int(124*sc))),Image.BICUBIC)
        layer.alpha_composite(chip,(150+(pw-chip.width)//2,y+(124-chip.height)//2))
    return layer

def frame_at(t):
    global t_global; t_global=t
    idx=max(i for i,(st,_) in enumerate(bounds) if st<=t); st,en=bounds[idx]; lp=t-st; dur=en-st
    kind,it=segs[idx][0],segs[idx][1]
    im=base.copy(); d=ImageDraw.Draw(im)
    if kind=="hook":
        gutter(im,1,16,330,78)
        d.text((150,360),"YOUR ALT CV SAYS:",font=fit(d,"YOUR ALT CV SAYS:",ARC,76,CW),fill=TXT)
        f=fnt(MONOB,68)
        r=diff_row(CW,["Taught English."],f,"-",RED,REDBG,strike=max(0,min(1,(lp-1.0)/0.4)),lh=90)
        im.alpha_composite(r,(150,500))
        a=ease((lp-0.9)/0.3)
        if a>0:
            d=ImageDraw.Draw(im)
            d.text((150,720),"A RECRUITER READS:",font=fit(d,"A RECRUITER READS:",ARC,76,CW),fill=(DIM[0],DIM[1],DIM[2]))
        b=lp-1.5
        if b>0:
            s="TEACHER."; fs=fit(d,s,ARC,190,CW-110)
            sw=tw(d,s,fs)
            st_im=Image.new("RGBA",(sw+100,300),(0,0,0,0)); sd=ImageDraw.Draw(st_im)
            sd.rounded_rectangle([0,10,sw+60,235],18,outline=YEL,width=10)
            sd.text((30,30),s,font=fs,fill=YEL)
            st_im=st_im.rotate(4,expand=True,resample=Image.BICUBIC)
            sc=max(0.05,1.5-0.5*back(b/0.3))
            s2=st_im.resize((int(st_im.width*sc),int(st_im.height*sc)),Image.BICUBIC)
            im.alpha_composite(alpha(s2,min(1,b/0.15)),(150+(st_im.width-s2.width)//2,840+(st_im.height-s2.height)//2))
        c=ease((lp-2.6)/0.3)
        if c>0:
            d=ImageDraw.Draw(im)
            s="Here's the rewrite"; fr=fnt(MONOB,56)
            d.text((150,1240),"$ "+s,font=fr,fill=GRN+(int(255*c),))
            if int(t*2.4)%2==0: x=150+tw(d,"$ "+s,fr)+12; d.rectangle([x,1248,x+28,1300],fill=GRN)
        status(im,"ALT CV  ->  BUSINESS CV",None)
    elif kind=="hunk":
        k=HUNKS.index(it)
        gutter(im,1+k*14,16,330,78)
        lay=hunk_layer(it,k,lp)
        yo=int(320+260*(1-ease(lp/SLIDE)))
        # fade out at end
        out=ease((lp-(dur-0.3))/0.3)
        lay=alpha(lay,min(1,lp/SLIDE)*(1-out))
        im.alpha_composite(lay,(0,yo-int(120*out)))
        status(im,"ALT CV  ->  BUSINESS CV",k+1)
    elif kind=="tip":
        gutter(im,57,16,330,78)
        a=ease(lp/0.35)
        box=Image.new("RGBA",(CW,760),(0,0,0,0)); bx=ImageDraw.Draw(box)
        bx.rounded_rectangle([0,0,CW-1,759],26,fill=(38,34,14,255),outline=YEL,width=6)
        bx.text((50,50),"// NOTE",font=fnt(MONOB,48),fill=YEL)
        bx.multiline_text((50,150),"SAME JOB.\nSTRONGER\nWORDS.",font=fit(bx,"STRONGER",ARC,120,CW-100),fill=TXT,spacing=20)
        bx.text((50,620),"Keep every line true.",font=fit(bx,"Keep every line true.",MONOB,52,CW-100),fill=YEL)
        box=alpha(box,a)
        im.alpha_composite(box,(150,380+int(60*(1-a))))
        status(im,"ALT CV  ->  BUSINESS CV",4)
    else:
        gutter(im,73,16,330,78)
        cmd="$ send cv --not-teaching"; n=int(max(0,lp-0.15)/0.05)
        fc=fit(d,cmd,MONOB,52,CW)
        d.text((150,350),cmd[:n],font=fc,fill=GRN)
        a=ease((lp-1.0)/0.5)
        if a>0:
            card=Image.new("RGBA",(CW+20,1020),(0,0,0,0)); cd=ImageDraw.Draw(card)
            cd.rounded_rectangle([0,0,CW+19,1019],30,fill=(10,26,18,255),outline=GRN,width=6)
            cd.text((50,46),"FIND YOUR NEXT JOB AT",font=fit(cd,"FIND YOUR NEXT JOB AT",ARC,52,CW-80),fill=DIM)
            fs=fit(cd,SITE,MONOB,100,CW-50)
            cd.text((32,130),SITE,font=fs,fill=GRN)
            cd.line([50,262,CW-30,262],fill=(40,90,60),width=3)
            cd.multiline_text((50,300),"Filter by your\nJapanese level and\nvisa sponsorship",font=fit(cd,"Japanese level and",ARC,70,CW-80),fill=TXT,spacing=18)
            b=ease((lp-2.4)/0.4)
            if b>0:
                fl=fnt(ARC,44); s="Link on the channel page"; lw=tw(cd,s,fl)
                pill=Image.new("RGBA",(lw+80,112),(0,0,0,0)); pd=ImageDraw.Draw(pill)
                pd.rounded_rectangle([0,0,lw+79,111],56,fill=YEL)
                pd.text((40,22),s,font=fl,fill=HEAD)
                card.alpha_composite(alpha(pill,b),(50,640+int(20*(1-b))))
            c=ease((lp-3.2)/0.5)
            if c>0:
                cd.text((50,810),"Free  /  no teaching jobs",font=fit(cd,"Free  /  no teaching jobs",MONOB,50,CW-80),fill=(160,210,175,int(255*c)))
            im.alpha_composite(alpha(card,a),(140,460+int(40*(1-a))))
        status(im,"READY TO SEND",None)
    header(im,t)
    return im.convert("RGB")

N=int(TOT*FPS)
chk={int(0.2*FPS):"hook_a",int(2.2*FPS):"hook_b"}
for i,(kd) in enumerate(segs):
    st,en=bounds[i]; chk[int((st+(en-st)*0.8)*FPS)]=f"seg{i}_{kd[0]}"
chk[N-5]="end"
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
    "-i",f"{O}/mix.wav","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest",f"{O}/gg_short4.mp4"],stdin=subprocess.PIPE)
for i in range(N):
    fr=frame_at(i/FPS); p.stdin.write(fr.tobytes())
    if i in chk: fr.save(f"{O}/chk_{chk[i]}.png")
p.stdin.close(); p.wait()
print("dur",round(TOT,1),"bounds",[(round(a,1),round(b,1)) for a,b in bounds])
