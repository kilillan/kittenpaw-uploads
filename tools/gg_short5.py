import os, subprocess, math
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# English Jobs Japan Short 5: what "gaishikei" (foreign-affiliated company) means and why it matters.
# Theme: deep teal chalkboard laid over drifting genkouyoushi (Japanese manuscript paper) squares.
# Big serif kanji 外資系 wipes in like a brush stroke, then three flashcards flip to show
# OUTSIDE / CAPITAL / AFFILIATED. A two-column chalk table (Japanese co. vs gaishikei) fills row by row.
# Palette: teal, chalk cream, coral, mint, mustard. Music: plucked pentatonic (koto-like) with soft taiko.
B="/home/claude/tts"; O=f"{B}/gg5"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
G="/usr/share/fonts/truetype/google-fonts/ofl"
ANTON=f"{G}/anton/Anton-Regular.ttf"
MONT=f"{G}/montserrat/Montserrat[wght].ttf"
SERIF="/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
_fc={}
def fnt(p,s,wt=None):
    k=(p,s,wt)
    if k not in _fc:
        f=ImageFont.truetype(p,s,index=0)
        if wt: f.set_variation_by_axes([wt])
        _fc[k]=f
    return _fc[k]
def mont(s,wt=700): return fnt(MONT,s,wt)
TEAL=(14,52,51); TEAL2=(10,40,39); HEAD=(7,26,25); CHALK=(240,234,218); DIM=(150,182,176)
CORAL=(255,111,89); MINT=(122,232,192); MUST=(246,196,72)
SITE="englishjobsjapan.com"

# segments: list of narration parts; marks = start time of each part inside the segment
SEGS=[
 ("hook",["Guy-shee-kay.","Teaching English in Japan and want out? Learn this word."]),
 ("kanji",["It's three characters.","Outside.","Capital.","Affiliated.","A foreign-affiliated company."]),
 ("meaning",["Usually the Japan office of a company run from overseas.","Think tech, finance, consulting."]),
 ("cmp",["Versus a Japanese company?",
         "Hiring. Japanese firms often train new grads. Guy-shee-kay often hire experienced people for one role.",
         "Promotion. It tends to follow results, not years served.",
         "Language. English is common, but many roles still want some Japanese."]),
 ("tip",["So check the Japanese level before you apply."]),
 ("outro",["On English Jobs Japan dot com, filter English-speaking jobs by Japanese level and visa sponsorship.",
           "No teaching jobs, and it's free. Link on the channel page."]),
]

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="am_michael",speed=1.27,lang="en-us"); return a
GAP=0.22
segs=[];aud=[];bounds=[];t=0
for i,(kind,parts) in enumerate(SEGS):
    lead=0.05 if i==0 else 0.4; tail=1.6 if kind=="outro" else 0.3
    chunks=[np.zeros(int(lead*SR))]; marks=[]; pos=lead
    for j,p in enumerate(parts):
        a=say(p); marks.append(pos); chunks.append(a); pos+=len(a)/SR
        if j<len(parts)-1: chunks.append(np.zeros(int(GAP*SR))); pos+=GAP
    chunks.append(np.zeros(int(tail*SR)))
    s=np.concatenate(chunks); aud.append(s); d=len(s)/SR
    segs.append((kind,marks)); bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); L=len(v); tt=np.arange(L)/SR
rng=np.random.default_rng(55)

# music: plucked Miyako-bushi pentatonic over soft taiko, 96 bpm
BPM=96; beat=60/BPM
mus=np.zeros(L)
scale=[293.66,311.13,392.0,440.0,466.16,587.33,622.25,783.99]
def pluck(f,m):
    x=np.arange(m)/SR
    s=(np.sin(2*np.pi*f*x)+0.5*np.sin(2*np.pi*2*f*x)*np.exp(-x*6)+0.25*np.sin(2*np.pi*3*f*x)*np.exp(-x*10))
    return s*np.exp(-x*3.2)*np.minimum(1,x/0.003)
pattern=[0,2,3,5,4,3,2,None, 1,2,4,3,None,2,0,None]
nb=int(TOT/beat)+2
for b in range(nb*2):
    a0=int(b*beat/2*SR)
    if a0>=L: break
    n=pattern[b%16]
    if n is not None and (b//16)%2==0 or (n is not None and b%2==0):
        m=min(int(1.2*SR),L-a0); mus[a0:a0+m]+=pluck(scale[n],m)[:m]*0.18
    if b%8==0:
        m=min(int(2.5*SR),L-a0); x=np.arange(m)/SR
        mus[a0:a0+m]+=np.sin(2*np.pi*73.42*x)*np.exp(-x*1.2)*0.22
for b in range(nb):
    a0=int(b*beat*SR)
    if a0>=L: break
    if b%4 in (0,3) or b%8==6:
        m=min(int(0.5*SR),L-a0); x=np.arange(m)/SR
        mus[a0:a0+m]+=np.sin(2*np.pi*(58+50*np.exp(-x*25))*x)*np.exp(-x*7)*0.85
    if b%4==2:
        m=min(int(0.08*SR),L-a0); x=np.arange(m)/SR
        mus[a0:a0+m]+=(rng.normal(0,1,m)*0.6+np.sin(2*np.pi*900*x))*np.exp(-x*60)*0.12
mus*=10**(-22/20)
sfx=np.zeros(L)
def add(at,sig):
    i0=int(at*SR)
    if i0<0 or i0>=L: return
    n=min(len(sig),L-i0); sfx[i0:i0+n]+=sig[:n]
def whoosh(at,dur=0.35):
    m=int(dur*SR); x=np.arange(m)/SR; n=np.convolve(rng.normal(0,1,m),np.ones(10)/10,mode="same")
    add(at,n*np.sin(np.pi*x/dur)*0.16)
def flip(at):
    m=int(0.12*SR); x=np.arange(m)/SR; add(at,rng.normal(0,1,m)*np.exp(-x*45)*0.18)
def chalk(at,dur=0.6):
    m=int(dur*SR); x=np.arange(m)/SR; n=rng.normal(0,1,m)*(0.5+0.5*np.abs(np.sin(2*np.pi*11*x)))
    n=np.diff(np.concatenate([[0],n])); add(at,n*np.minimum(1,(dur-x)/0.1)*0.05)
def pop(at):
    m=int(0.18*SR); x=np.arange(m)/SR; add(at,np.sin(2*np.pi*(320+520*x/0.18)*x)*np.exp(-x*20)*0.22)
def bell(at):
    for k,f in enumerate([587.33,783.99,1174.66]):
        m=int(1.6*SR); x=np.arange(m)/SR; add(at+k*0.1,np.sin(2*np.pi*f*x)*np.exp(-x*3)*0.12)

def kanji_reveal_t(lp,mk): return (lp-mk[0]+0.05)/0.9
for (st,en),(kind,mk) in zip(bounds,segs):
    if kind=="hook": chalk(st+0.05,0.9); whoosh(st+mk[1],0.3)
    if kind=="kanji":
        for j in (1,2,3): flip(st+mk[j]-0.05)
        pop(st+mk[4])
    if kind=="meaning": whoosh(st+0.05); pop(st+mk[1])
    if kind=="cmp":
        whoosh(st+0.05)
        for j in (1,2,3): whoosh(st+mk[j]-0.05,0.3); chalk(st+mk[j]+0.4,0.5)
    if kind=="tip":
        for j in range(4): pop(st+0.3+j*0.35)
    if kind=="outro": whoosh(st+0.1); bell(st+mk[1])
envm=np.minimum(1,np.minimum(tt/0.3,(tt[-1]-tt)/1.6))
mx=v*0.95+mus*envm+sfx; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- visuals ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x):
    x=max(0,min(1,x)); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def tw(d,s,f):
    bb=d.textbbox((0,0),s,font=f); return bb[2]-bb[0]
def fitm(d,s,size,maxw,wt=700):
    while size>20 and tw(d,s,mont(size,wt))>maxw: size-=2
    return mont(size,wt)
def fita(d,s,size,maxw):
    while size>20 and tw(d,s,fnt(ANTON,size))>maxw: size-=2
    return fnt(ANTON,size)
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
def ctext(d,y,s,f,fill,cx=W//2):
    d.text((cx-tw(d,s,f)//2,y),s,font=f,fill=fill)

# chalkboard base with genkouyoushi grid, taller than the frame so it can drift
CELL=96
bh=H+CELL
base=np.zeros((bh,W,3),np.float32); base[:]=TEAL
yy,xx=np.mgrid[0:bh,0:W]
r=np.sqrt(((xx-W/2)/(W*0.85))**2+((yy-bh/2)/(bh*0.7))**2)
base*=np.clip(1.1-0.38*r,0.62,1)[...,None]
base+=rng.normal(0,3.5,(bh,W,1))
bimg=Image.fromarray(np.clip(base,0,255).astype(np.uint8)); bd=ImageDraw.Draw(bimg)
gc=(28,74,72)
for x0 in range(36,W,CELL+12):
    for y0 in range(0,bh,CELL):
        bd.rectangle([x0,y0+8,x0+CELL-8,y0+CELL],outline=gc,width=2)
    bd.line([x0+CELL+2,0,x0+CELL+2,bh],fill=(22,64,62),width=1)
bimg=bimg.convert("RGBA")

def header(im):
    d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,200],fill=HEAD); d.rectangle([0,200,W,208],fill=CORAL)
    f=fitm(d,SITE,78,W-150,800)
    gl=Image.new("RGBA",(W,200),(0,0,0,0)); gd=ImageDraw.Draw(gl)
    ctext(gd,26,SITE,f,CHALK+(255,))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(8)),(0,0)); im.alpha_composite(gl,(0,0))
    d=ImageDraw.Draw(im)
    ctext(d,132,"FREE JOB BOARD  /  NO TEACHING JOBS",mont(30,700),MINT)

KANJI=["外","資","系"]; MEAN=["OUTSIDE","CAPITAL","AFFILIATED"]
TILE=300; TX=[(W-3*TILE-2*24)//2+k*(TILE+24) for k in range(3)]
def kanji_tiles(im,y,reveal,flips,lp):
    # reveal: 0..1 brush wipe across all three; flips[k]: 0..1 flip progress to meaning side
    d=ImageDraw.Draw(im)
    fk=fnt(SERIF,230)
    for k in range(3):
        fp=flips[k]
        card=Image.new("RGBA",(TILE,TILE+150),(0,0,0,0)); cd=ImageDraw.Draw(card)
        side_back=fp>0.5
        cd.rounded_rectangle([0,0,TILE-1,TILE-1],22,fill=(MUST if side_back else (20,66,64))+(255,),outline=CHALK+(255,) if not side_back else MUST+(255,),width=5)
        # inner genkou cross guide
        if not side_back:
            for q in range(10,TILE-10,22):
                cd.point((TILE//2,q),fill=(60,110,106)); cd.point((q,TILE//2),fill=(60,110,106))
        ch=KANJI[k]
        bb=cd.textbbox((0,0),ch,font=fk); cw=bb[2]-bb[0]; chh=bb[3]-bb[1]
        cd.text(((TILE-cw)//2-bb[0],(TILE-chh)//2-bb[1]),ch,font=fk,fill=(HEAD if side_back else CHALK)+(255,))
        if side_back:
            fm=fita(cd,MEAN[k],64,TILE-30)
            m=Image.new("RGBA",(TILE,140),(0,0,0,0)); md=ImageDraw.Draw(m)
            md.text(((TILE-tw(md,MEAN[k],fm))//2,30),MEAN[k],font=fm,fill=MINT)
            card.alpha_composite(m,(0,TILE+4))
        # wipe mask for the brush reveal
        rv=max(0,min(1,reveal*3-k))
        if rv<1:
            na=np.array(card); cut=int(TILE*rv); na[:,cut:,3]=0
            if 0<cut<TILE: na[:,max(0,cut-30):cut,3]=(na[:,max(0,cut-30):cut,3]*np.linspace(1,0,min(30,cut))[None,:]).astype(np.uint8)
            card=Image.fromarray(na)
        sx=abs(math.cos(math.pi*fp)) if 0<fp<1 else 1
        if sx<1:
            nw=max(2,int(TILE*sx)); card=card.resize((nw,card.height),Image.BICUBIC)
        im.alpha_composite(card,(TX[k]+(TILE-card.width)//2,y))

LEVELS=["ZERO","N3","N2","N1"]
ROWS=[("HIRING","New grads, trained in-house","Experienced hires for one role"),
      ("PROMOTION","Years served","Results"),
      ("LANGUAGE","Japanese","English common, Japanese often still wanted")]
COLX=[70,520]; COLW=410

def frame_at(t):
    idx=max(i for i,(st,_) in enumerate(bounds) if st<=t); st,en=bounds[idx]; lp=t-st; dur=en-st
    kind,mk=segs[idx]
    off=int((t*14)%CELL)
    im=bimg.crop((0,off,W,off+H)); d=ImageDraw.Draw(im)
    if kind=="hook":
        a=ease(lp/0.25)
        f=fnt(ANTON,170)
        g=Image.new("RGBA",(W,240),(0,0,0,0)); gd=ImageDraw.Draw(g)
        ctext(gd,0,"GAISHIKEI",f,CORAL+(255,))
        im.alpha_composite(alpha(g,a),(0,250+int(30*(1-a))))
        kanji_tiles(im,540,ease(kanji_reveal_t(lp,mk)),[0,0,0],lp)
        b=lp-mk[1]
        if b>0:
            d=ImageDraw.Draw(im)
            s1="TEACHING ENGLISH IN JAPAN?"; f1=fitm(d,s1,60,860,800)
            g=Image.new("RGBA",(W,260),(0,0,0,0)); gd=ImageDraw.Draw(g)
            ctext(gd,0,s1,f1,CHALK+(255,))
            im.alpha_composite(alpha(g,ease(b/0.3)),(0,980+int(30*(1-ease(b/0.3)))))
            c=lp-mk[1]-1.6
            if c>0:
                s2="LEARN THIS WORD"; f2=fnt(ANTON,120); w2=tw(d,s2,f2)
                p=Image.new("RGBA",(w2+80,190),(0,0,0,0)); pd=ImageDraw.Draw(p)
                pd.rounded_rectangle([0,10,w2+79,180],24,fill=MUST)
                pd.text((40,12),s2,font=f2,fill=HEAD)
                sc=max(0.05,back(c/0.35)); p2=p.resize((int(p.width*sc),int(p.height*sc)),Image.BICUBIC)
                im.alpha_composite(p2,((W-p2.width)//2,1100+(190-p2.height)//2))
    elif kind=="kanji":
        d.text((70,250),"GAISHIKEI",font=fnt(ANTON,90),fill=CORAL)
        d.text((70+tw(d,"GAISHIKEI",fnt(ANTON,90))+30,282),"= 3 characters",font=mont(48,600),fill=DIM)
        flips=[max(0,min(1,(lp-mk[j]+0.05)/0.3)) for j in (1,2,3)]
        kanji_tiles(im,460,1,flips,lp)
        b=lp-mk[4]
        if b>0:
            s="FOREIGN-AFFILIATED"; f=fitm(d,s,92,900,900); s2="COMPANY"
            g=Image.new("RGBA",(W,300),(0,0,0,0)); gd=ImageDraw.Draw(g)
            ctext(gd,0,"=",fnt(ANTON,90),MUST+(255,))
            ctext(gd,110,s,f,CHALK+(255,)); ctext(gd,215,s2,mont(72,800),MINT+(255,))
            sc=max(0.05,back(b/0.35)); g2=g.resize((int(W*sc),int(300*sc)),Image.BICUBIC)
            im.alpha_composite(g2,((W-g2.width)//2,1000+(300-g2.height)//2))
    elif kind=="meaning":
        d.text((70,250),"外資系企業",font=fnt(SERIF,110),fill=CHALK)
        d.text((70,400),"gaishikei kigyou",font=mont(46,600),fill=DIM)
        a=ease(lp/0.4)
        # HQ overseas -> Japan office diagram
        cx1,cx2,cy=250,780,720
        R=150
        g=Image.new("RGBA",(W,520),(0,0,0,0)); gd=ImageDraw.Draw(g)
        gd.ellipse([cx1-R,cy-560-R+100,cx1+R,cy-560+R+100],outline=MINT,width=8)
        for k in (-1,0,1):
            gd.arc([cx1-R+(R*0.55 if k else 0)*abs(k),cy-560-R+100,cx1+R-(R*0.55 if k else 0)*abs(k),cy-560+R+100],0,360,fill=MINT,width=4)
        gd.line([cx1-R,cy-460,cx1+R,cy-460],fill=MINT,width=4)
        ctext(gd,cy-560+100+R+20,"HQ OVERSEAS",mont(40,800),CHALK,cx1)
        p=ease((lp-0.5)/0.6)
        if p>0:
            x0=cx1+R+20; x1=x0+int((cx2-R-30-x0)*p)
            gd.line([x0,cy-460,x1,cy-460],fill=MUST,width=10)
            if p>0.95: gd.polygon([(x1+4,cy-460),(x1-30,cy-482),(x1-30,cy-438)],fill=MUST)
        q=ease((lp-1.0)/0.4)
        if q>0:
            gd.rounded_rectangle([cx2-R,cy-560-R+100,cx2+R,cy-560+R+100],24,fill=(CORAL[0],CORAL[1],CORAL[2],int(255*q)))
            gd.ellipse([cx2-46,cy-506,cx2+46,cy-414],fill=(255,255,255,int(255*q)))
            ctext(gd,cy-560+100+R+20,"JAPAN OFFICE",mont(40,800),CHALK+(int(255*q),),cx2)
        im.alpha_composite(alpha(g,a),(0,470))
        b=lp-mk[1]
        if b>0:
            chips=["TECH","FINANCE","CONSULTING"]
            fc=mont(46,800); x=70; y=1110
            for k,c in enumerate(chips):
                cb=b-k*0.3
                if cb<=0: continue
                w=tw(d,c,fc)+60
                if x+w>950: x=70; y+=120
                p=Image.new("RGBA",(w,96),(0,0,0,0)); pd=ImageDraw.Draw(p)
                pd.rounded_rectangle([0,0,w-1,95],48,outline=MINT,width=5,fill=(14,52,51,220))
                pd.text((30,18),c,font=fc,fill=MINT)
                sc=max(0.05,back(cb/0.3)); p2=p.resize((max(1,int(w*sc)),max(1,int(96*sc))),Image.BICUBIC)
                im.alpha_composite(p2,(x+(w-p2.width)//2,y+(96-p2.height)//2))
                x+=w+24
    elif kind=="cmp":
        a=ease(lp/0.35)
        g=Image.new("RGBA",(W,140),(0,0,0,0)); gd=ImageDraw.Draw(g)
        gd.text((COLX[0],20),"JAPANESE CO.",font=fita(gd,"JAPANESE CO.",76,COLW),fill=DIM)
        gd.text((COLX[1],20),"GAISHIKEI",font=fnt(ANTON,76),fill=CORAL)
        gd.line([COLX[0],130,930,130],fill=CHALK,width=4)
        im.alpha_composite(alpha(g,a),(0,250))
        d=ImageDraw.Draw(im)
        for r,(lab,lt,rt) in enumerate(ROWS):
            b=lp-mk[r+1]
            if b<=0: continue
            y=420+r*370
            e=ease(b/0.35)
            row=Image.new("RGBA",(W,350),(0,0,0,0)); rd=ImageDraw.Draw(row)
            fl=mont(38,800); lw=tw(rd,lab,fl)
            rd.rounded_rectangle([COLX[0],0,COLX[0]+lw+44,64],14,fill=MUST)
            rd.text((COLX[0]+22,10),lab,font=fl,fill=HEAD)
            fc=mont(48,700)
            ll=wrap(rd,lt,fc,COLW-10)
            for k,ln in enumerate(ll): rd.text((COLX[0],92+k*62),ln,font=fc,fill=(DIM[0],DIM[1],DIM[2]))
            rb=ease((b-0.5)/0.35)
            rl=wrap(rd,rt,fc,COLW-10)
            rr=Image.new("RGBA",(COLW+20,260),(0,0,0,0)); rrd=ImageDraw.Draw(rr)
            for k,ln in enumerate(rl): rrd.text((0,0+k*62),ln,font=fc,fill=CHALK)
            if rb>0:
                row.alpha_composite(alpha(rr,rb),(COLX[1]+int(40*(1-rb)),92))
                # chalk underline on the gaishikei answer
                u=ease((b-0.9)/0.5)
                if u>0:
                    lastw=tw(rd,rl[-1],fc); uy=92+len(rl)*62+4
                    rd.line([COLX[1],uy,COLX[1]+int(lastw*u),uy],fill=CORAL,width=6)
            rd.line([COLX[0],340,930,340],fill=(40,90,88),width=2)
            row=alpha(row,e)
            im.alpha_composite(row,(-int(60*(1-e)),y))
        ctext(d,1545,"General trends. Every company is different.",mont(34,500),DIM,500)
    elif kind=="tip":
        a=ease(lp/0.3)
        g=Image.new("RGBA",(W,460),(0,0,0,0)); gd=ImageDraw.Draw(g)
        ctext(gd,0,"BEFORE YOU APPLY",mont(56,800),MINT+(255,))
        ctext(gd,90,"CHECK THE",fnt(ANTON,150),CHALK+(255,))
        ctext(gd,270,"JAPANESE LEVEL",fita(gd,"JAPANESE LEVEL",150,900),CORAL+(255,))
        im.alpha_composite(alpha(g,a),(0,300+int(40*(1-a))))
        pw=190; gap=26; x0=(W-4*pw-3*gap)//2
        for k,lv in enumerate(LEVELS):
            b=lp-0.3-k*0.35
            if b<=0: continue
            hi=int((lp-0.3)/0.35)%4==k if lp>1.7 else k==int((lp-0.3)/0.35)
            p=Image.new("RGBA",(pw,150),(0,0,0,0)); pd=ImageDraw.Draw(p)
            pd.rounded_rectangle([0,0,pw-1,149],28,fill=MUST if hi else (20,66,64),outline=MUST,width=6)
            f=fita(pd,lv,84,pw-30); pd.text(((pw-tw(pd,lv,f))//2,18),lv,font=f,fill=HEAD if hi else CHALK)
            sc=max(0.05,back(b/0.3)); p2=p.resize((int(pw*sc),int(150*sc)),Image.BICUBIC)
            im.alpha_composite(p2,(x0+k*(pw+gap)+(pw-p2.width)//2,900+(150-p2.height)//2))
        c=ease((lp-1.8)/0.4)
        if c>0:
            d=ImageDraw.Draw(im)
            ctext(d,1140,"and whether they sponsor visas",mont(50,700),(DIM[0],DIM[1],DIM[2]))
    else:
        a=ease(lp/0.45)
        cw=920; ch=1180
        card=Image.new("RGBA",(cw,ch),(0,0,0,0)); cd=ImageDraw.Draw(card)
        cd.rounded_rectangle([0,0,cw-1,ch-1],34,fill=CHALK)
        cd.rounded_rectangle([18,18,cw-19,ch-19],24,outline=TEAL,width=4)
        ctext(cd,60,"FIND YOUR NEXT JOB AT",fitm(cd,"FIND YOUR NEXT JOB AT",44,cw-120,800),TEAL,cw//2)
        fs=fitm(cd,SITE,96,cw-80,800)
        ctext(cd,140,SITE,fs,CORAL,cw//2)
        cd.line([70,280,cw-70,280],fill=TEAL,width=4)
        fm=fitm(cd,"by Japanese level and",72,cw-120,800)
        for k,ln in enumerate(["Filter jobs","by Japanese level and","visa sponsorship"]):
            ctext(cd,320+k*92,ln,fm,HEAD,cw//2)
        b=ease((lp-mk[1])/0.4)
        if b>0:
            fl=mont(50,800); s="Link on the channel page"; lw=tw(cd,s,fl)
            pill=Image.new("RGBA",(lw+90,124),(0,0,0,0)); pd=ImageDraw.Draw(pill)
            pd.rounded_rectangle([0,0,lw+89,123],62,fill=CORAL)
            pd.text((45,30),s,font=fl,fill=(255,255,255))
            pill=alpha(pill,b); card.alpha_composite(pill,((cw-pill.width)//2,660+int(20*(1-b))))
        c=ease((lp-mk[1]-0.8)/0.5)
        if c>0:
            ctext(cd,860,"Free  /  no teaching jobs",fitm(cd,"Free  /  no teaching jobs",54,cw-120,700),TEAL+(int(255*c),),cw//2)
            ctext(cd,960,"Part-time jobs and internships too",fitm(cd,"Part-time jobs and internships too",42,cw-120,600),(90,120,116,int(255*c)),cw//2)
        sc=0.92+0.08*ease(lp/0.45)
        c2=card.resize((int(cw*sc),int(ch*sc)),Image.BICUBIC)
        im.alpha_composite(alpha(c2,a),((W-c2.width)//2-40+int(40*1),300+(ch-c2.height)//2))
    header(im)
    return im.convert("RGB")

N=int(TOT*FPS)
chk={int(0.3*FPS):"hook_a",int(2.6*FPS):"hook_b"}
for i,(kd) in enumerate(segs):
    st,en=bounds[i]; chk[int((st+(en-st)*0.85)*FPS)]=f"seg{i}_{kd[0]}"
chk[N-5]="end"
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
    "-i",f"{O}/mix.wav","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest",f"{O}/gg_short5.mp4"],stdin=subprocess.PIPE)
for i in range(N):
    fr=frame_at(i/FPS); p.stdin.write(fr.tobytes())
    if i in chk: fr.save(f"{O}/chk_{chk[i]}.png")
p.stdin.close(); p.wait()
print("dur",round(TOT,1),"bounds",[(round(a,1),round(b,1)) for a,b in bounds])
