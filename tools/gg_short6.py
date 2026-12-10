import os, subprocess, math
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# English Jobs Japan Short 6: how to quit a teaching job in Japan (notice rules by contract type).
# Theme: tear-off daily calendar (himekuri) on a warm plaster wall with slow window-blind light bands.
# Header is a vermilion calendar binding strip with spiral rings. Pages tear off and fly away,
# a month grid gets a circled end date and red crosses, a one-year timeline bar fills.
# Palette: plaster beige, paper ivory, ink navy, vermilion, sage. Fonts: Archivo Black, Bitter, DM Sans.
# Music: soft electric-piano chords, clock-tick hats, round sub kick, 84 bpm.
B="/home/claude/tts"; O=f"{B}/gg6"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
G="/usr/share/fonts/truetype/google-fonts/ofl"
ARCH=f"{G}/archivoblack/ArchivoBlack-Regular.ttf"
BIT=f"{G}/bitter/Bitter[wght].ttf"
DMS=f"{G}/dmsans/DMSans[opsz,wght].ttf"
_fc={}
def fnt(p,s,ax=None):
    k=(p,s,tuple(ax) if ax else None)
    if k not in _fc:
        f=ImageFont.truetype(p,s)
        if ax: f.set_variation_by_axes(list(ax))
        _fc[k]=f
    return _fc[k]
def arch(s): return fnt(ARCH,s)
def bit(s,wt=700): return fnt(BIT,s,[wt])
def dm(s,wt=700): return fnt(DMS,s,[min(max(s,9),40),wt])
WALL=(233,221,200); PAPER=(252,248,238); INK=(28,38,66); VERM=(222,62,38); SAGE=(96,140,110)
GREY=(128,124,116); GOLD=(214,160,60)
SITE="englishjobsjapan.com"
CX=500  # content centre, kept left of the Shorts right-side buttons

SEGS=[
 ("hook",["Quitting your teaching job in Japan?","Check your contract before you say a word."]),
 ("open",["No end date on your contract?","Under Japan's Civil Code, two weeks notice is enough.",
          "Your work rules may ask for a month. Giving it keeps things smooth."]),
 ("fixed",["Fixed-term contract, like many ALT and eikaiwa jobs?","Then leaving early is only allowed for unavoidable reasons.",
           "So finish the term, or agree on an early end date in writing."]),
 ("year",["One exception.","If your contract is longer than one year,","after the first year you can resign any time."]),
 ("plan",["Best plan: line up your next job before your last day."]),
 ("outro",["Start now on English Jobs Japan dot com.",
           "Filter English-speaking jobs by Japanese level and visa sponsorship. No teaching jobs.",
           "Link on the channel page."]),
]

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="am_michael",speed=1.22,lang="en-us"); return a
GAP=0.2
segs=[];aud=[];bounds=[];t=0
for i,(kind,parts) in enumerate(SEGS):
    lead=0.05 if i==0 else 0.35; tail=1.6 if kind=="outro" else 0.3
    chunks=[np.zeros(int(lead*SR))]; marks=[]; pos=lead
    for j,p in enumerate(parts):
        a=say(p); marks.append(pos); chunks.append(a); pos+=len(a)/SR
        if j<len(parts)-1: chunks.append(np.zeros(int(GAP*SR))); pos+=GAP
    chunks.append(np.zeros(int(tail*SR)))
    s=np.concatenate(chunks); aud.append(s); d=len(s)/SR
    segs.append((kind,marks)); bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); L=len(v); tt=np.arange(L)/SR
rng=np.random.default_rng(66)

BPM=84; beat=60/BPM
mus=np.zeros(L)
def ep(f,m):
    x=np.arange(m)/SR
    s=np.sin(2*np.pi*f*x+0.6*np.sin(2*np.pi*f*x)*np.exp(-x*3))
    return s*np.exp(-x*1.4)*np.minimum(1,x/0.01)
chords=[[220.0,277.18,329.63,415.30],[196.0,246.94,293.66,369.99],[174.61,220.0,261.63,329.63],[196.0,246.94,293.66,349.23]]
nb=int(TOT/beat)+2
for b in range(nb):
    a0=int(b*beat*SR)
    if a0>=L: break
    if b%4==0:
        ch=chords[(b//4)%4]; m=min(int(4*beat*SR),L-a0)
        for f in ch: mus[a0:a0+m]+=ep(f,m)[:m]*0.11
        m2=min(int(0.6*SR),L-a0); x=np.arange(m2)/SR
        mus[a0:a0+m2]+=np.sin(2*np.pi*ch[0]/2*x)*np.exp(-x*3)*0.25
    if b%4 in (0,2):
        m=min(int(0.4*SR),L-a0); x=np.arange(m)/SR
        mus[a0:a0+m]+=np.sin(2*np.pi*(50+40*np.exp(-x*30))*x)*np.exp(-x*8)*0.8
    for h in (0,1):
        a1=int((b+h*0.5)*beat*SR)
        if a1>=L: continue
        m=min(int(0.03*SR),L-a1); x=np.arange(m)/SR
        mus[a1:a1+m]+=np.sin(2*np.pi*(3200 if h==0 else 2400)*x)*np.exp(-x*160)*0.09
mus*=10**(-21/20)
sfx=np.zeros(L)
def add(at,sig):
    i0=int(at*SR)
    if i0<0 or i0>=L: return
    n=min(len(sig),L-i0); sfx[i0:i0+n]+=sig[:n]
def tear(at,dur=0.22):
    m=int(dur*SR); x=np.arange(m)/SR
    n=rng.normal(0,1,m)*(0.6+0.4*(rng.random(m)>0.7)); n=np.diff(np.concatenate([[0],n]))
    add(at,n*np.sin(np.pi*x/dur)*0.12)
def whoosh(at,dur=0.35):
    m=int(dur*SR); x=np.arange(m)/SR; n=np.convolve(rng.normal(0,1,m),np.ones(12)/12,mode="same")
    add(at,n*np.sin(np.pi*x/dur)*0.16)
def stamp(at):
    m=int(0.25*SR); x=np.arange(m)/SR
    add(at,(np.sin(2*np.pi*(90+60*np.exp(-x*40))*x)*0.6+rng.normal(0,1,m)*0.2*np.exp(-x*50))*np.exp(-x*14)*0.35)
def pen(at,dur=0.5):
    m=int(dur*SR); x=np.arange(m)/SR; n=np.convolve(rng.normal(0,1,m),np.ones(3)/3,mode="same")
    add(at,n*(0.4+0.6*np.abs(np.sin(2*np.pi*5*x)))*np.minimum(1,(dur-x)/0.08)*0.05)
def ding(at):
    for k,f in enumerate([659.25,880.0,1318.5]):
        m=int(1.5*SR); x=np.arange(m)/SR; add(at+k*0.09,np.sin(2*np.pi*f*x)*np.exp(-x*3.2)*0.11)

for (st,en),(kind,mk) in zip(bounds,segs):
    if kind=="hook": tear(st+0.1); whoosh(st+mk[1])
    if kind=="open":
        whoosh(st+0.05)
        for k in range(6): tear(st+mk[1]+0.3+k*0.28,0.14)
        stamp(st+mk[2]+0.2)
    if kind=="fixed": whoosh(st+0.05); pen(st+mk[0]+1.0,0.6); stamp(st+mk[1]+0.4); whoosh(st+mk[2]); whoosh(st+mk[2]+0.9)
    if kind=="year": stamp(st+mk[0]+0.1); whoosh(st+mk[1]); ding(st+mk[2]+0.6)
    if kind=="plan": whoosh(st+0.05); pen(st+0.9,0.5)
    if kind=="outro": whoosh(st+0.1); ding(st+mk[2])
envm=np.minimum(1,np.minimum(tt/0.3,(tt[-1]-tt)/1.6))
mx=v*0.95+mus*envm+sfx; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- visuals ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x):
    x=max(0,min(1,x)); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def tw(d,s,f):
    bb=d.textbbox((0,0),s,font=f); return bb[2]-bb[0]
def fit(d,s,mk,size,maxw):
    while size>18 and tw(d,s,mk(size))>maxw: size-=2
    return mk(size)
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
def ctext(d,y,s,f,fill,cx=CX):
    d.text((cx-tw(d,s,f)//2,y),s,font=f,fill=fill)
def layer(h=H): return Image.new("RGBA",(W,h),(0,0,0,0))
def pasteS(im,g,cx,cy,sc,a=1):
    sc=max(0.03,sc); g2=g.resize((max(1,int(g.width*sc)),max(1,int(g.height*sc))),Image.BICUBIC)
    im.alpha_composite(alpha(g2,a),(int(cx-g2.width/2),int(cy-g2.height/2)))

# plaster wall with grain
base=np.zeros((H,W,3),np.float32); base[:]=WALL
yy,xx=np.mgrid[0:H,0:W]
r=np.sqrt(((xx-W*0.45)/(W*0.9))**2+((yy-H*0.5)/(H*0.75))**2)
base*=np.clip(1.08-0.3*r,0.7,1.05)[...,None]
n=rng.normal(0,1,(H//4,W//4)); n=np.array(Image.fromarray(((n+3)*40).clip(0,255).astype(np.uint8)).resize((W,H),Image.BICUBIC),np.float32)
base+=(n[...,None]-120)*0.06
WALLIMG=np.clip(base,0,255)
def blinds(t):
    # diagonal light bands drifting slowly
    ph=t*18
    band=(np.sin(((xx*0.55+yy)-ph)*2*np.pi/260)>0.35).astype(np.float32)
    return band
BL=[None]*4
def wall_at(t):
    k=int(t*6)%4  # cheap: precompute 4 phases per cycle second? compute on demand with cache
    key=round(t*6)
    if not hasattr(wall_at,"c"): wall_at.c={}
    if key not in wall_at.c:
        if len(wall_at.c)>8: wall_at.c.clear()
        b=blinds(key/6)
        b=np.array(Image.fromarray((b*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)),np.float32)/255
        img=WALLIMG*(1+0.07*b[...,None])
        wall_at.c[key]=Image.fromarray(np.clip(img,0,255).astype(np.uint8)).convert("RGBA")
    return wall_at.c[key].copy()

def header(im):
    d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,196],fill=VERM)
    d.rectangle([0,196,W,204],fill=(170,40,24))
    f=fit(d,SITE,arch,74,W-190)
    gl=layer(200); gd=ImageDraw.Draw(gl)
    ctext(gd,22,SITE,f,PAPER+(255,),W//2)
    im.alpha_composite(gl,(0,0))
    d=ImageDraw.Draw(im)
    ctext(d,124,"FREE JOB BOARD  ·  NO TEACHING JOBS",dm(30,700),(255,226,200),W//2)
    # spiral binding rings
    for x in range(70,W-40,64):
        d.ellipse([x-9,190,x+9,208],fill=(60,52,48))
        d.rounded_rectangle([x-4,170,x+4,226],4,fill=(196,196,200),outline=(120,120,128),width=2)

def cal_page(num,label,top_col=VERM,w=560,h=640,sub=None):
    p=Image.new("RGBA",(w,h),(0,0,0,0)); pd=ImageDraw.Draw(p)
    pd.rounded_rectangle([6,10,w-1,h-1],18,fill=(0,0,0,50))
    pd.rounded_rectangle([0,0,w-7,h-11],18,fill=PAPER)
    pd.rounded_rectangle([0,0,w-7,120],18,fill=top_col); pd.rectangle([0,90,w-7,120],fill=top_col)
    fl=fit(pd,label,dm,52,w-60); pd.text(((w-7-tw(pd,label,fl))//2,30),label,font=fl,fill=PAPER)
    fn=fit(pd,num,arch,330,w-70)
    bb=pd.textbbox((0,0),num,font=fn)
    pd.text(((w-7-(bb[2]-bb[0]))//2-bb[0],150+(h-300-(bb[3]-bb[1]))//2-bb[1]),num,font=fn,fill=INK if top_col!=SAGE else SAGE)
    if sub:
        fs=fit(pd,sub,bit,52,w-60); pd.text(((w-7-tw(pd,sub,fs))//2,h-120),sub,font=fs,fill=GREY)
    for x in range(40,w-30,48): pd.ellipse([x-7,8,x+7,22],fill=(150,40,24))
    return p

def torn(p,t,dirn=1):
    # page tearing away: rotate and fly up-right
    e=ease(t)
    q=p.rotate(-dirn*28*e,resample=Image.BICUBIC,expand=True)
    return q,int(dirn*420*e),int(-520*e*e),1-e

def note(im,y,s,col=GREY,size=34):
    d=ImageDraw.Draw(im); ctext(d,y,s,dm(size,500),col)

def frame_at(t):
    idx=max(i for i,(st,_) in enumerate(bounds) if st<=t); st,en=bounds[idx]; lp=t-st
    kind,mk=segs[idx]
    im=wall_at(t); d=ImageDraw.Draw(im)
    if kind=="hook":
        # stack of pages, top page "DAY 1" tears to "?"
        under=cal_page("?","YOUR LAST DAY",INK,sub="when is it?")
        top=cal_page("1","QUITTING?",VERM,sub="day one")
        y0=330
        im.alpha_composite(under,(CX-280,y0))
        tp=(lp-0.15)/0.5
        if tp<1:
            q,dx,dy,a=torn(top,max(0,tp))
            im.alpha_composite(alpha(q,a),(CX-q.width//2+dx,y0+320-q.height//2+dy))
        b=lp-mk[0]
        a=ease(b/0.3)
        g=layer(400); gd=ImageDraw.Draw(g)
        ctext(gd,0,"QUITTING TEACHING",fit(gd,"QUITTING TEACHING",arch,86,860),INK+(255,))
        ctext(gd,110,"IN JAPAN?",arch(110),VERM+(255,))
        im.alpha_composite(alpha(g,a),(0,1010+int(30*(1-a))))
        c=lp-mk[1]
        if c>0:
            s="CHECK YOUR CONTRACT FIRST"; f=fit(d,s,dm,54,820)
            pl=Image.new("RGBA",(tw(d,s,f)+70,104),(0,0,0,0)); pdd=ImageDraw.Draw(pl)
            pdd.rounded_rectangle([0,0,pl.width-1,103],52,fill=INK)
            pdd.text((35,20),s,font=f,fill=PAPER)
            pasteS(im,pl,CX,1330,back(c/0.35))
    elif kind=="open":
        a=ease(lp/0.3)
        g=layer(200); gd=ImageDraw.Draw(g)
        gd.rounded_rectangle([CX-300,0,CX+300,92],46,fill=SAGE)
        ctext(gd,14,"NO END DATE",dm(56,800),PAPER+(255,))
        im.alpha_composite(alpha(g,a),(0,260))
        # countdown pages 14 -> 0 tear off during part 2
        b=lp-mk[1]-0.3
        k=int(max(0,b)/0.28) if b>0 else 0
        k=min(k,6)
        nums=[14,12,10,8,6,4,2]
        y0=400
        last=cal_page("14","DAYS NOTICE",VERM,sub="Civil Code")
        if k<6:
            nxt=cal_page(str(nums[k+1]),"DAYS LEFT",VERM)
            im.alpha_composite(nxt,(CX-280,y0))
            cur=cal_page(str(nums[k]),"DAYS LEFT",VERM) if b>0 else cal_page("?","NOTICE",INK)
            fp=(b-k*0.28)/0.28 if b>0 else 0
            if b>0 and fp>0.45:
                q,dx,dy,aa=torn(cur,(fp-0.45)/0.55,1 if k%2==0 else -1)
                im.alpha_composite(alpha(q,aa),(CX-q.width//2+dx,y0+320-q.height//2+dy))
            else:
                im.alpha_composite(cur,(CX-280,y0))
        else:
            c=ease((b-6*0.28)/0.3)
            pasteS(im,last,CX,y0+320,0.9+0.1*back(c))
        tw2=lp-mk[1]
        if tw2>0:
            g=layer(120); gd=ImageDraw.Draw(g)
            ctext(gd,0,"2 WEEKS IS ENOUGH",fit(gd,"2 WEEKS IS ENOUGH",arch,84,860),INK+(255,))
            e=ease(tw2/0.35); im.alpha_composite(alpha(g,e),(0,1080+int(20*(1-e))))
        c=lp-mk[2]
        if c>0:
            # sticky note: work rules may ask 1 month
            s=Image.new("RGBA",(680,250),(0,0,0,0)); sd=ImageDraw.Draw(s)
            sd.rectangle([8,10,679,249],fill=(0,0,0,40)); sd.rectangle([0,0,670,240],fill=(255,226,120))
            ctext(sd,36,"WORK RULES MAY ASK",dm(46,800),INK,335)
            ctext(sd,104,"FOR 1 MONTH",arch(78),VERM,335)
            s=s.rotate(3,resample=Image.BICUBIC,expand=True)
            pasteS(im,s,CX,1340,back(c/0.35))
            if c>1.4:
                f=dm(42,700); ctext(ImageDraw.Draw(im),1510,"Giving it = smoother exit",f,SAGE)
    elif kind=="fixed":
        a=ease(lp/0.3)
        g=layer(200); gd=ImageDraw.Draw(g)
        gd.rounded_rectangle([CX-300,0,CX+300,92],46,fill=INK)
        ctext(gd,14,"FIXED TERM",dm(56,800),PAPER+(255,))
        im.alpha_composite(alpha(g,a),(0,260))
        ctext(d,380,"many ALT and eikaiwa contracts",bit(40,500),GREY)
        # month grid
        gx,gy,cs=CX-385,470,110
        mg=Image.new("RGBA",(7*cs+20,5*cs+110),(0,0,0,0)); md=ImageDraw.Draw(mg)
        md.rounded_rectangle([0,0,mg.width-1,mg.height-1],18,fill=PAPER)
        md.rounded_rectangle([0,0,mg.width-1,80],18,fill=VERM); md.rectangle([0,50,mg.width-1,80],fill=VERM)
        ctext(md,14,"CONTRACT TERM",dm(44,800),PAPER,mg.width//2)
        for k in range(31):
            r_,c_=divmod(k,7)
            x=10+c_*cs; y=95+r_*cs
            col=VERM if c_==0 else INK
            md.text((x+18,y+10),str(k+1),font=dm(40,600),fill=col)
        im.alpha_composite(alpha(mg,a),(gx,gy))
        # circle the last day (31) with pen
        pc=ease((lp-mk[0]-1.0)/0.6)
        if pc>0:
            r_,c_=divmod(30,7); x=gx+10+c_*cs+45; y=gy+95+r_*cs+38
            d=ImageDraw.Draw(im)
            d.arc([x-50,y-44,x+50,y+44],-90,-90+int(360*pc),fill=SAGE,width=9)
            if pc>0.9: d.text((x+60,y-30),"END",font=dm(40,800),fill=SAGE)
        # red crosses on middle days
        b=lp-mk[1]
        if b>0:
            d=ImageDraw.Draw(im)
            for j,k in enumerate([9,10,11,12,16,17,18,19]):
                cb=ease((b-0.1*j)/0.2)
                if cb<=0: continue
                r_,c_=divmod(k,7); x=gx+10+c_*cs+48; y=gy+95+r_*cs+48
                L2=int(36*cb)
                d.line([x-L2,y-L2,x+L2,y+L2],fill=VERM,width=10); d.line([x-L2,y+L2,x+L2,y-L2],fill=VERM,width=10)
            g=layer(200); gd=ImageDraw.Draw(g)
            ctext(gd,0,"EARLY EXIT ONLY FOR",dm(48,800),INK+(255,))
            ctext(gd,64,"UNAVOIDABLE REASONS",fit(gd,"UNAVOIDABLE REASONS",arch,76,860),VERM+(255,))
            e=ease(b/0.35); im.alpha_composite(alpha(g,e),(0,1110+int(20*(1-e))))
        c=lp-mk[2]
        if c>0:
            opts=[("1","Finish the term"),("2","Agree an end date in writing")]
            for j,(nm,tx) in enumerate(opts):
                cb=c-j*0.9
                if cb<=0: continue
                card=Image.new("RGBA",(820,110),(0,0,0,0)); cd=ImageDraw.Draw(card)
                cd.rounded_rectangle([0,0,819,109],24,fill=PAPER,outline=SAGE,width=5)
                cd.ellipse([18,15,98,95],fill=SAGE); ctext(cd,22,nm,arch(50),PAPER,58)
                cd.text((122,26),tx,font=fit(cd,tx,dm,48,670),fill=INK)
                e=ease(cb/0.35)
                im.alpha_composite(alpha(card,e),(CX-410+int(-80*(1-e)),1290+j*130))
    elif kind=="year":
        a=ease(lp/0.3)
        s=Image.new("RGBA",(560,130),(0,0,0,0)); sd=ImageDraw.Draw(s)
        sd.rounded_rectangle([0,0,559,129],20,outline=VERM,width=8)
        ctext(sd,14,"EXCEPTION",arch(78),VERM,280)
        s=s.rotate(-5,resample=Image.BICUBIC,expand=True)
        pasteS(im,s,CX,360,1.6-0.6*ease(lp/0.25),a)
        b=lp-mk[1]
        if b>0:
            g=layer(200); gd=ImageDraw.Draw(g)
            ctext(gd,0,"CONTRACT LONGER",arch(80),INK+(255,))
            ctext(gd,100,"THAN 1 YEAR?",arch(80),INK+(255,))
            e=ease(b/0.35); im.alpha_composite(alpha(g,e),(0,520+int(20*(1-e))))
            # timeline bar
            x0,x1,y=CX-400,CX+400,880
            d=ImageDraw.Draw(im)
            d.rounded_rectangle([x0,y,x1,y+60],30,fill=(214,202,180))
            mid=x0+int((x1-x0)*0.5)
            fp=ease((b-0.4)/1.2)
            if fp>0: d.rounded_rectangle([x0,y,x0+max(60,int((mid-x0)*fp)),y+60],30,fill=INK)
            d.line([mid,y-30,mid,y+90],fill=VERM,width=8)
            d.text((x0,y+90),"START",font=dm(38,800),fill=GREY)
            ctext(d,y+100,"1 YEAR",dm(42,800),VERM,mid)
            d.text((x1-tw(d,"END",dm(38,800)),y+90),"END",font=dm(38,800),fill=GREY)
        c=lp-mk[2]
        if c>0:
            d=ImageDraw.Draw(im)
            x0,x1,y=CX-400,CX+400,880; mid=x0+(x1-x0)//2
            fp=ease(c/0.8)
            d.rounded_rectangle([mid-30,y,mid+int((x1-mid)*fp),y+60],30,fill=SAGE)
            g=layer(260); gd=ImageDraw.Draw(g)
            ctext(gd,0,"AFTER YEAR ONE:",dm(54,800),INK+(255,))
            ctext(gd,80,"RESIGN ANY TIME",fit(gd,"RESIGN ANY TIME",arch,96,860),SAGE+(255,))
            e=ease(c/0.35); pasteS(im,g,W//2-(W//2-CX),1210+130,0.9+0.1*back(c/0.35),e)
            note(im,1520,"Labor Standards Act. Some exceptions apply.",GREY,32)
    elif kind=="plan":
        a=ease(lp/0.3)
        g=layer(160); gd=ImageDraw.Draw(g)
        ctext(gd,0,"BEST PLAN",arch(110),INK+(255,))
        im.alpha_composite(alpha(g,a),(0,290+int(20*(1-a))))
        # two calendar pages side by side: NEXT JOB flag before LAST DAY
        # marks are drawn by hand (no glyph dependence)
        p1=cal_page("","NEXT JOB",SAGE,w=380,h=470,sub="offer signed"); pd=ImageDraw.Draw(p1)
        ck=ease((lp-0.9)/0.5)
        if ck>0:
            pts=[(100,270),(160,330),(280,190)]
            if ck<0.4: pd.line([pts[0],(pts[0][0]+(pts[1][0]-pts[0][0])*ck/0.4,pts[0][1]+(pts[1][1]-pts[0][1])*ck/0.4)],fill=SAGE,width=26)
            else:
                k2=(ck-0.4)/0.6
                pd.line([pts[0],pts[1]],fill=SAGE,width=26)
                pd.line([pts[1],(pts[1][0]+(pts[2][0]-pts[1][0])*k2,pts[1][1]+(pts[2][1]-pts[1][1])*k2)],fill=SAGE,width=26)
        p2=cal_page("","LAST DAY",VERM,w=380,h=470,sub="then leave"); pd2=ImageDraw.Draw(p2)
        pd2.rectangle([170,170,206,300],fill=VERM); pd2.ellipse([168,320,208,360],fill=VERM)
        e1=ease((lp-0.2)/0.4); e2=ease((lp-0.5)/0.4)
        im.alpha_composite(alpha(p1,e1),(CX-410,520+int(40*(1-e1))))
        im.alpha_composite(alpha(p2,e2),(CX+30,520+int(40*(1-e2))))
        d=ImageDraw.Draw(im)
        if lp>0.8:
            d.text((CX-40,720),"→",font=fnt("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",70),fill=INK)
        e3=ease((lp-1.3)/0.4)
        if e3>0:
            g=layer(200); gd=ImageDraw.Draw(g)
            ctext(gd,0,"Line up your next job",bit(60,700),INK+(255,))
            ctext(gd,80,"before your last day",bit(60,700),VERM+(255,))
            im.alpha_composite(alpha(g,e3),(0,1100))
        note(im,1520,"General info, not legal advice. Check your contract.",GREY,30)
    else:
        a=ease(lp/0.45)
        cw,ch=880,1180
        card=Image.new("RGBA",(cw,ch),(0,0,0,0)); cd=ImageDraw.Draw(card)
        cd.rounded_rectangle([8,12,cw-1,ch-1],30,fill=(0,0,0,45))
        cd.rounded_rectangle([0,0,cw-9,ch-13],30,fill=PAPER)
        cd.rounded_rectangle([0,0,cw-9,150],30,fill=VERM); cd.rectangle([0,110,cw-9,150],fill=VERM)
        for x in range(50,cw-40,56): cd.ellipse([x-8,10,x+8,26],fill=(150,40,24))
        ctext(cd,52,"YOUR NEXT JOB STARTS AT",fit(cd,"YOUR NEXT JOB STARTS AT",dm,48,cw-120),PAPER,(cw-9)//2)
        fs=fit(cd,SITE,arch,84,cw-90)
        ctext(cd,200,SITE,fs,INK,(cw-9)//2)
        cd.line([70,330,cw-80,330],fill=(220,210,190),width=4)
        b=ease((lp-mk[1])/0.4)
        lines=["Filter by Japanese level","and visa sponsorship","No teaching jobs. Free."]
        fm=fit(cd,"Filter by Japanese level",bit,64,cw-140)
        for k,ln in enumerate(lines):
            col=SAGE if k==2 else INK
            if k==2: fm2=fit(cd,ln,bit,56,cw-140)
            ctext(cd,370+k*96,ln,fm if k<2 else fm2,col+(int(255*max(0.25,b)),),(cw-9)//2)
        c=ease((lp-mk[2])/0.4)
        if c>0:
            fl=dm(50,800); s="Link on the channel page"; lw=tw(cd,s,fl)
            pill=Image.new("RGBA",(lw+90,124),(0,0,0,0)); pd=ImageDraw.Draw(pill)
            pd.rounded_rectangle([0,0,lw+89,123],62,fill=VERM)
            pd.text((45,28),s,font=fl,fill=PAPER)
            pill=alpha(pill,c); card.alpha_composite(pill,((cw-9-pill.width)//2,720+int(20*(1-c))))
        ctext(cd,920,"Part-time jobs and internships too",fit(cd,"Part-time jobs and internships too",dm,42,cw-140),GREY,(cw-9)//2)
        sc=0.93+0.07*ease(lp/0.45)
        c2=card.resize((int(cw*sc),int(ch*sc)),Image.BICUBIC)
        im.alpha_composite(alpha(c2,a),(CX-c2.width//2,290+(ch-c2.height)//2))
    header(im)
    return im.convert("RGB")

if __name__=="__main__":
    N=int(TOT*FPS)
    chk={int(0.4*FPS):"hook_a",int(3.0*FPS):"hook_b"}
    for i,(kd) in enumerate(segs):
        st,en=bounds[i]; chk[int((st+(en-st)*0.85)*FPS)]=f"seg{i}_{kd[0]}"
        chk[int((st+(en-st)*0.45)*FPS)]=f"seg{i}_{kd[0]}_mid"
    chk[N-5]="end"
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-i",f"{O}/mix.wav","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest",f"{O}/gg_short6.mp4"],stdin=subprocess.PIPE)
    for i in range(N):
        fr=frame_at(i/FPS); p.stdin.write(fr.tobytes())
        if i in chk: fr.save(f"{O}/chk_{chk[i]}.png")
    p.stdin.close(); p.wait()
    print("dur",round(TOT,1),"bounds",[(round(a,1),round(b,1)) for a,b in bounds])
