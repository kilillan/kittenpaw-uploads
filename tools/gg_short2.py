import os, subprocess, random, math
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Gaishikei Gateway Short 2: changing jobs on an Instructor visa (ALT to office job).
# Theme: immigration paperwork on a desk. Cream form on sage green, navy ink, red rubber stamps,
# typewriter text, checklist that fills in. Layout: navy header bar with the site, form in the middle.
B="/home/claude/tts"; O=f"{B}/gg2"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
F="/usr/share/fonts/truetype/google-fonts/ofl"
BLK=f"{F}/archivoblack/ArchivoBlack-Regular.ttf"; MONO=f"{F}/anonymouspro/AnonymousPro-Bold.ttf"; MONOR=f"{F}/anonymouspro/AnonymousPro-Regular.ttf"
MONT=f"{F}/montserrat/Montserrat[wght].ttf"
_fc={}
def fnt(p,s,var=None):
    k=(p,s,var)
    if k not in _fc:
        f=ImageFont.truetype(p,s)
        if var:
            try: f.set_variation_by_name(var)
            except Exception: pass
        _fc[k]=f
    return _fc[k]
DESK=(120,150,132); DESK2=(108,138,120); PAPER=(246,241,228); LINE=(214,206,186); NAVY=(27,42,78); INK=(30,38,60)
RED=(206,46,46); DIM=(120,116,104); GREEN=(46,140,84); WHITE=(250,248,242)

STEPS=[
 dict(n="1",label="WHAT YOUR VISA COVERS",big="A TYPE OF WORK",sub="Instructor = teaching at schools.\nSales or recruiting is\na different activity.",
  check="Visa = a type of work",stamp="NOTE",
  say="A visa covers a type of work. Instructor means teaching at schools. Sales or recruiting is a different activity."),
 dict(n="2",label="WHAT YOU APPLY FOR",big="CHANGE OF STATUS",sub="Usually to Engineer / Specialist\nin Humanities / International\nServices. Normally needs a degree\nor years of related experience.",
  check="Change of status",stamp="FORM",
  say="So you apply for a change of status, usually to Engineer, Specialist in Humanities, International Services. That normally needs a degree, or years of related experience."),
 dict(n="3",label="WHO HELPS YOU",big="YOUR NEW EMPLOYER",sub="They provide company papers.\nDon't start the new job\nuntil it is approved.",
  check="Employer documents",stamp="WAIT",
  say="Your new employer usually provides company papers for it. Don't start the new job until it's approved."),
 dict(n="4",label="DEADLINE",big="14 DAYS",sub="Notify immigration when you\nleave or join an employer.",
  check="Notify within 14 days",stamp="14 DAYS",
  say="And when you leave or join an employer, notify immigration within fourteen days."),
]
HOOK_SAY="On an Instructor visa? You can't just walk into an office job tomorrow."
OUT_SAY="So target companies that sponsor visas. My free job board shows which non-teaching jobs do. Gaishikei gateway dot com. Link on the channel page."

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="am_michael",speed=1.24,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.3)]
for it in STEPS: segs.append(("step",it,say(it["say"]),0.2,0.3))
segs.append(("outro",None,say(OUT_SAY),0.2,1.8))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR; L=len(v)
rng=np.random.default_rng(7)
# music: plucked marimba arpeggio (D major pentatonic) with soft bass, 104 bpm
BPM=104; beat=60/BPM; step8=beat/2
mus=np.zeros(L)
prog=[(146.83,[293.66,369.99,440,587.33]),(123.47,[246.94,293.66,369.99,493.88]),(98.0,[293.66,392,493.88,587.33]),(110.0,[277.18,329.63,440,554.37])]
for i in range(int(TOT/step8)+1):
    bar=int(i*step8/(beat*4)); root,notes=prog[bar%4]
    a0=int(i*step8*SR); m=int(0.5*SR)
    if a0>=L: break
    m=min(m,L-a0); x=np.arange(m)/SR
    f=notes[[0,2,1,3,2,1,3,2][i%8]]
    mus[a0:a0+m]+=(np.sin(2*np.pi*f*x)+0.35*np.sin(2*np.pi*4*f*x)*np.exp(-x*40))*np.exp(-x*9)*0.5
    if i%4==0:
        mb=min(int(1.2*SR),L-a0); xb=np.arange(mb)/SR
        mus[a0:a0+mb]+=np.sin(2*np.pi*root*xb)*np.exp(-xb*2.5)*0.45
mus*=10**(-25/20)
sfx=np.zeros(L)
def add(at,sig):
    i0=int(at*SR)
    if i0<0 or i0>=L: return
    n=min(len(sig),L-i0); sfx[i0:i0+n]+=sig[:n]
def click(at,amp=0.07):
    m=int(0.014*SR); x=np.arange(m)/SR; add(at,rng.normal(0,1,m)*np.exp(-x*500)*amp)
def thump(at):
    m=int(0.35*SR); x=np.arange(m)/SR
    add(at,(np.sin(2*np.pi*70*x)*np.exp(-x*14)*0.6+rng.normal(0,1,m)*np.exp(-x*60)*0.25))
def swish(at):
    m=int(0.3*SR); x=np.arange(m)/SR; n=rng.normal(0,1,m)
    n=np.convolve(n,np.ones(8)/8,mode="same"); add(at,n*np.sin(np.pi*x/0.3)*0.12)

# timing helpers used by both audio and video
TYPE_START=0.35; CPS=22
STAMP_AT={"hook":1.15}
def stamp_time(kind,lp_total):
    return 1.15 if kind=="hook" else 1.6
for idx,((st,en),(kind,it,_,_,_)) in enumerate(zip(bounds,segs)):
    if kind!="hook": swish(st)
    if kind=="hook": txt="INSTRUCTOR VISA"
    elif kind=="step": txt=it["big"]
    else: txt="GAISHIKEIGATEWAY.COM"
    for j,c in enumerate(txt):
        if c!=" ": click(st+TYPE_START+j/CPS, 0.06+0.02*rng.random())
    if kind!="outro": thump(st+stamp_time(kind,en-st))
    else: thump(st+2.0)
envm=np.minimum(1,np.minimum(tt/0.4,(tt[-1]-tt)/1.5))
mx=v*0.95+mus*envm+sfx; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- visuals ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def tw(d,s,f):
    bb=d.textbbox((0,0),s,font=f); return bb[2]-bb[0]
def fit(d,s,path,size,maxw,var=None):
    while size>30 and tw(d,s,fnt(path,size,var))>maxw: size-=4
    return fnt(path,size,var)

def make_stamp(text,size=120,rot=-12,col=RED):
    f=fnt(BLK,size); tmp=Image.new("RGBA",(10,10)); td=ImageDraw.Draw(tmp)
    bb=td.textbbox((0,0),text,font=f); w=bb[2]-bb[0]; h=bb[3]-bb[1]
    pad=int(size*0.35); im=Image.new("RGBA",(w+2*pad,h+2*pad),(0,0,0,0)); d=ImageDraw.Draw(im)
    lw=max(6,size//12)
    d.rounded_rectangle([lw,lw,im.width-lw,im.height-lw],size//5,outline=col+(255,),width=lw)
    d.text((pad-bb[0],pad-bb[1]),text,font=f,fill=col+(255,))
    a=np.array(im); r=np.random.default_rng(len(text)*31)
    holes=r.random(a.shape[:2])<0.10; a[...,3][holes]=(a[...,3][holes]*0.35).astype(np.uint8)
    im=Image.fromarray(a).rotate(rot,expand=True,resample=Image.BICUBIC)
    return im
def paste_stamp(im,st,cx,cy,p):
    # p: time since stamp start; slams from 1.7x to 1x in 0.12s, then stays
    if p<0: return
    k=min(1,p/0.12); sc=1.7-0.7*k; al=0.35+0.65*k
    s=st.resize((int(st.width*sc),int(st.height*sc)),Image.BICUBIC)
    if al<1:
        a=np.array(s); a[...,3]=(a[...,3]*al).astype(np.uint8); s=Image.fromarray(a)
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)

# desk + header
desk=Image.new("RGB",(W,H),DESK); dd=ImageDraw.Draw(desk)
for yy in range(0,H,4): dd.line([0,yy,W,yy],fill=DESK2 if (yy//4)%3==0 else DESK)
desk=desk.filter(ImageFilter.GaussianBlur(1.2))
def header(im):
    d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,176],fill=NAVY); d.rectangle([0,176,W,184],fill=RED)
    d.text((54,30),"FREE JOB BOARD",font=fnt(MONO,32),fill=(200,208,228))
    f=fit(d,"gaishikeigateway.com",BLK,64,W-108)
    d.text((54,74),"gaishikeigateway.com",font=f,fill=WHITE)

# paper sheet (drawn once, pasted with slow drift)
PX0,PY0,PW,PH=60,250,960,1320
paper=Image.new("RGBA",(PW+30,PH+30),(0,0,0,0)); pd=ImageDraw.Draw(paper)
pd.rounded_rectangle([18,22,PW+18,PH+22],10,fill=(0,0,0,70))
paper=paper.filter(ImageFilter.GaussianBlur(8)); pd=ImageDraw.Draw(paper)
pd.rectangle([0,0,PW,PH],fill=PAPER+(255,))
for yy in range(150,PH,64): pd.line([40,yy,PW-40,yy],fill=LINE+(255,),width=2)
pd.line([110,0,110,PH],fill=(232,180,170,255),width=3)
pd.text((40,40),"APPLICATION CHECKLIST",font=fnt(MONO,34),fill=DIM+(255,))
pd.text((40,84),"Instructor  >  office job",font=fnt(MONOR,32),fill=DIM+(255,))

STAMPS={k:make_stamp(k,72) for k in ["NOTE","FORM","WAIT","14 DAYS"]}
HOOK_ST=make_stamp("NOT YET",150,-9)
FREE_ST=make_stamp("FREE",130,10,GREEN)

def typed(txt,lp):
    n=int(max(0,lp-TYPE_START)*CPS); return txt[:n]

def frame(t):
    im=desk.copy()
    idx=max(i for i,(st,_) in enumerate(bounds) if st<=t); st,en=bounds[idx]; lp=t-st
    kind,it=segs[idx][0],segs[idx][1]
    # slow drift of the paper
    dx=int(6*math.sin(t*0.35)); dy=int(5*math.sin(t*0.27))
    slide=0
    if kind!="hook": slide=int(-140*(1-ease(lp/0.3))) if idx>0 else 0
    im.paste(paper,(PX0+dx,PY0+dy),paper)
    d=ImageDraw.Draw(im)
    ox,oy=PX0+dx,PY0+dy
    if kind=="hook":
        f=fit(d,"INSTRUCTOR VISA",BLK,120,PW-180)
        s=typed("INSTRUCTOR VISA",lp); d.text((ox+140,oy+200),s,font=f,fill=INK)
        if int(t*3)%2==0 and len(s)<15: d.text((ox+140+tw(d,s,f)+6,oy+200),"_",font=f,fill=INK)
        a=ease((lp-0.6)/0.3)
        if a>0:
            f2=fnt(MONT,74,"Bold")
            d.text((ox+140,oy+420+int(20*(1-a))),"to an office job?",font=f2,fill=NAVY)
        paste_stamp(im,HOOK_ST,ox+PW//2,oy+820,lp-1.15)
        a=ease((lp-2.0)/0.4)
        if a>0:
            d=ImageDraw.Draw(im)
            d.text((ox+140,oy+1100+int(20*(1-a))),"4 steps, in order",font=fnt(MONO,56),fill=INK)
    elif kind=="step":
        k=idx-1
        # field header
        d.rounded_rectangle([ox+140,oy+170+slide,ox+250,oy+280+slide],14,fill=NAVY)
        fn=fnt(BLK,76); nb=d.textbbox((0,0),it["n"],font=fn)
        d.text((ox+195-(nb[2]-nb[0])//2-nb[0],oy+225-(nb[3]-nb[1])//2-nb[1]+slide),it["n"],font=fn,fill=WHITE)
        d.text((ox+280,oy+205+slide),it["label"],font=fnt(MONO,40),fill=DIM)
        f=fit(d,it["big"],BLK,104,PW-200)
        s=typed(it["big"],lp); d.text((ox+140,oy+330+slide),s,font=f,fill=INK)
        if int(t*3)%2==0 and len(s)<len(it["big"]): d.text((ox+140+tw(d,s,f)+6,oy+330+slide),"_",font=f,fill=INK)
        a=ease((lp-0.9)/0.45)
        if a>0:
            sub=Image.new("RGBA",(PW-180,330),(0,0,0,0)); sd=ImageDraw.Draw(sub)
            sd.multiline_text((0,0),it["sub"],font=fnt(MONT,44,"SemiBold"),fill=NAVY+(int(255*a),),spacing=14)
            im.paste(sub,(ox+140,oy+480+int(24*(1-a))),sub)
        paste_stamp(im,STAMPS[it["stamp"]],ox+PW-200,oy+830,lp-1.6)
        d=ImageDraw.Draw(im)
        # checklist of all four, done ones ticked
        y0=oy+960
        d.text((ox+140,y0-60),"CHECKLIST",font=fnt(MONO,32),fill=DIM)
        for j,sj in enumerate(STEPS):
            y=y0+j*86; cur=(j==k); done=j<k or (cur and lp>1.6)
            col=INK if (j<=k) else (190,184,168)
            d.rectangle([ox+140,y,ox+190,y+50],outline=col,width=5)
            if done:
                tp=1 if j<k else ease((lp-1.6)/0.2)
                pts=[(ox+146,y+26),(ox+162,y+44),(ox+200,y-6)]
                if tp>=0.5: d.line(pts,fill=RED,width=9,joint="curve")
                else: d.line(pts[:2],fill=RED,width=9)
            d.text((ox+215,y+4),sj["check"],font=fnt(MONT,42,"Bold" if cur else "Medium"),fill=col)
            if cur: d.rectangle([ox+120,y-8,ox+128,y+58],fill=RED)
    else:
        a=ease(lp/0.4)
        d.text((ox+140,oy+190),"WHERE TO START",font=fnt(MONO,40),fill=DIM)
        f=fit(d,"gaishikeigateway",BLK,120,PW-190)
        s=typed("GAISHIKEIGATEWAY.COM",lp)
        d.text((ox+140,oy+270),s[:16].lower(),font=f,fill=INK)
        if len(s)>16: d.text((ox+140,oy+410),s[16:].lower(),font=f,fill=INK)
        b=ease((lp-1.1)/0.4)
        if b>0:
            ov=Image.new("RGBA",(PW-160,420),(0,0,0,0)); od=ImageDraw.Draw(ov); al=int(255*b)
            od.multiline_text((0,0),"See which non-teaching\njobs sponsor visas",font=fnt(MONT,58,"Bold"),fill=NAVY+(al,),spacing=14)
            od.multiline_text((0,190),"Filter by your Japanese level",font=fnt(MONT,44,"Medium"),fill=DIM+(al,),spacing=12)
            im.paste(ov,(ox+140,oy+600+int(24*(1-b))),ov)
        paste_stamp(im,FREE_ST,ox+PW-200,oy+150,lp-2.0)
        c=ease((lp-1.8)/0.4)
        if c>0:
            d=ImageDraw.Draw(im)
            fl=fnt(MONT,44,"Bold"); lw=tw(d,"Link on the channel page",fl)
            d.rounded_rectangle([ox+130,oy+900,ox+190+lw,oy+1000],16,fill=RED)
            d.text((ox+160,oy+922),"Link on the channel page",font=fl,fill=WHITE)
    header(im)
    return im

N=int(TOT*FPS)
chk=[int(0.5*FPS),int(1.8*FPS),int((bounds[1][0]+2.5)*FPS),int((bounds[2][0]+3.5)*FPS),int((bounds[3][0]+4)*FPS),int((bounds[4][0]+3)*FPS),int((bounds[5][0]+3.5)*FPS),N-5]
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
    "-i",f"{O}/mix.wav","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest",f"{O}/gg_short2.mp4"],stdin=subprocess.PIPE)
for i in range(N):
    fr=frame(i/FPS); p.stdin.write(fr.tobytes())
    if i in chk: fr.save(f"{O}/chk_{i:04d}.png")
p.stdin.close(); p.wait()
print("dur",round(TOT,1),"bounds",[(round(a,1),round(b,1)) for a,b in bounds])
