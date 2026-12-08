import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
# Top5tech: 5 iPhone texting tricks. "Airmail" theme: cream letter paper, red/blue par-avion border that crawls,
# Lora serif headlines, Source Sans 3 body, Anonymous Pro typewriter path. Layout: title left + perforated postage
# stamp countdown number top RIGHT, phone in the middle, typewritten "address card" with the menu path BELOW the phone,
# round postmark thumps down when the trick is done. Transition: envelope flap closes and opens. Music: music-box waltz
# in F. Count-down #5 -> #1. Voice af_heart.
B="/home/claude/tts"; O=f"{B}/top5_messages"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
GF="/usr/share/fonts/truetype/google-fonts"
LORA=f"{GF}/Lora-Variable.ttf"
def _find(d,*keys):
    fs=sorted(f for f in os.listdir(f"{GF}/ofl/{d}") if f.endswith(".ttf") and "italic" not in f.lower())
    for k in keys:
        for f in fs:
            if k.lower() in f.lower(): return f"{GF}/ofl/{d}/{f}"
    return f"{GF}/ofl/{d}/{fs[0]}"
SS=_find("sourcesans3","SourceSans3"); ANP=_find("anonymouspro","-Bold","Bold")
_fc={}
def _f(p,s,w=None):
    k=(p,s,w)
    if k not in _fc:
        f=ImageFont.truetype(p,s)
        if w:
            try: f.set_variation_by_axes([w])
            except Exception: pass
        _fc[k]=f
    return _fc[k]
def lo(s): return _f(LORA,s,700)
def sb(s): return _f(SS,s,750)
def sm(s): return _f(SS,s,550)
def ty(s): return _f(ANP,s)
PAPER=(250,243,228); INK=(36,40,62); RED=(206,54,56); NAVY=(36,74,150); KRAFT=(206,166,116); KRAFT2=(188,146,98)
WHITE=(255,255,255); BUB=(10,122,255); GBUB=(230,230,236); GREY=(124,122,134); SCREEN=(255,255,255); GREEN=(46,160,100); YEL=(255,222,110)

ITEMS=[
 dict(n=5,title=["Run a","group poll"],tag="Settle the dinner debate",kind="poll",mark="VOTE",
  path=["Open a chat","Tap + (Add)","Tap Polls"],note="Needs iMessage, iOS 26 or later",
  say="Five. End the group chat debate. Tap plus, then Polls. This needs iMessage on iOS twenty six or later."),
 dict(n=4,title=["Edit a","sent text"],tag="Typo? Fix it after sending",kind="edit",mark="FIXED",
  path=["Touch and hold it","Tap Edit"],note="iMessage only, within 15 minutes",
  say="Four. Spotted a typo? Touch and hold your message, then tap Edit. You get fifteen minutes."),
 dict(n=3,title=["Unsend","a message"],tag="Wrong chat? Pull it back",kind="unsend",mark="GONE",
  path=["Touch and hold it","Tap Undo Send"],note="iMessage only, within 2 minutes",
  say="Three. Wrong person? Touch and hold, then Undo Send, within two minutes. They'll see that you unsent something."),
 dict(n=2,title=["Recover","deleted texts"],tag="That thread may not be gone",kind="recover",mark="BACK",
  path=["Message list","Filter button","Recently Deleted","Recover"],note="Up to 30 days after deleting",
  say="Two. Deleted a thread? Tap Filter, then Recently Deleted, and Recover it. You have up to thirty days."),
 dict(n=1,title=["Send it","later"],tag="Write now, deliver on time",kind="later",mark="QUEUED",
  path=["Tap + (Add)","Send Later","Pick a time","Send"],note="iMessage, up to 14 days ahead",
  say="And number one. Tap plus, then Send Later. Pick a time and hit send. Midnight birthday text, handled."),
]
HOOK_SAY="Five iPhone texting tricks. Number one sends your message while you sleep."
OUT_SAY="Which one did you not know? Comment below. Every step is in the full guide."
URL="kittenpawtutorials.com/en/iphone-messages-tricks"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="af_heart",speed=1.22,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.2)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.22,0.3))
segs.append(("outro",None,say(OUT_SAY),0.25,2.6))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
mus=np.zeros_like(v)
def add(buf,at,sig):
    a0=int(at*SR)
    if a0>=len(buf): return
    a1=min(len(buf),a0+len(sig)); buf[a0:a1]+=sig[:a1-a0]
def box_note(f,dur=1.1):
    x=np.arange(int(dur*SR))/SR
    return (np.sin(2*np.pi*f*x)+0.35*np.sin(2*np.pi*f*3.0*x)*np.exp(-x*8)+0.15*np.sin(2*np.pi*f*5.4*x)*np.exp(-x*14))*np.exp(-x*4.2)*np.minimum(1,x/0.004)
beat=60/126
CH=[(174.61,[440.0,523.25]),(146.83,[440.0,587.33]),(116.54,[466.16,587.33]),(130.81,[466.16,523.25])]
MEL=[[698.46,880,1046.5],[880,698.46,587.33],[932.33,1174.66,932.33],[1046.5,932.33,783.99]]
for bar in range(int(TOT/(beat*3))+1):
    t0=bar*beat*3; root,top=CH[bar%4]
    add(mus,t0,box_note(root,1.4)*0.55)
    for q in (1,2):
        for f in top: add(mus,t0+q*beat,box_note(f,0.7)*0.17)
    for q,f in enumerate(MEL[(bar+ (bar//4))%4]): add(mus,t0+q*beat,box_note(f)*0.2)
mus*=10**(-19/20)
fx=np.zeros_like(v)
for k,(st,en) in enumerate(bounds[1:],1):
    n=int(0.28*SR); x=np.arange(n)/SR
    nz=np.random.default_rng(k).standard_normal(n); nz=np.convolve(nz,np.ones(6)/6,"same")
    add(fx,max(0,st-0.05),nz*np.sin(np.pi*x/x[-1])**2*0.07)
    if segs[k][0]=="item":
        x=np.arange(int(0.18*SR))/SR
        add(fx,st+(en-st)*0.72,np.sin(2*np.pi*95*x)*np.exp(-x*28)*0.35)
env=np.minimum(1,np.minimum(tt/0.4,(tt[-1]-tt)/1.5))
mx=v*0.95+mus*env+fx; mx=mx/np.abs(mx).max()*0.89
sf.write(f"{O}/mix.wav",mx,SR)

# ---------- helpers ----------
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x):
    x=max(0,min(1,x)); c=1.8; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def lerp(a,b,x): x=max(0,min(1,x)); return tuple(int(a[i]+(b[i]-a[i])*x) for i in range(len(a)))
_dd=ImageDraw.Draw(Image.new("RGB",(1,1)))
def tw(s,f): return _dd.textlength(s,font=f)
def fit(s,ff,size,maxw):
    while size>16 and tw(s,ff(size))>maxw: size-=2
    return ff(size)

def bg(t):
    im=Image.new("RGB",(W,H),PAPER); d=ImageDraw.Draw(im)
    for y in range(int((t*14)%64),H,64): d.line((0,y,W,y),fill=(240,231,212),width=2)
    off=(t*38)%176; th=34
    def stripes(horiz,pos):
        L=W if horiz else H
        k=-3
        while k*88+off<L+176:
            a=k*88+off; col=RED if k%2==0 else NAVY
            if horiz: d.polygon([(a,pos),(a+44,pos),(a+44-th,pos+th),(a-th,pos+th)],fill=col)
            else: d.polygon([(pos,a),(pos+th,a-th),(pos+th,a+44-th),(pos,a+44)],fill=col)
            k+=1
    stripes(True,0); stripes(True,H-th); stripes(False,0); stripes(False,W-th)
    return im

def stamp(n,t,scale):
    s=Image.new("RGBA",(280,330),(0,0,0,0)); d=ImageDraw.Draw(s)
    d.rectangle((14,14,266,316),fill=WHITE)
    for x in range(14,267,36):
        for y in (14,316): d.ellipse((x-12,y-12,x+12,y+12),fill=(0,0,0,0))
    for y in range(14,317,38):
        for x in (14,266): d.ellipse((x-12,y-12,x+12,y+12),fill=(0,0,0,0))
    d.rectangle((38,38,242,292),fill=RED if n%2 else NAVY)
    d.text((140,66),"NUMBER",font=sb(34),fill=WHITE,anchor="mm")
    d.text((140,180),str(n),font=lo(190),fill=WHITE,anchor="mm")
    s=s.rotate(5+2.5*math.sin(t*2.2),resample=Image.BICUBIC,expand=True)
    sc=max(0.05,scale); return s.resize((int(s.width*sc),int(s.height*sc)),Image.LANCZOS)

def postmark(im,word,cx,cy,p,t):
    if p<=0: return
    s=Image.new("RGBA",(420,300),(0,0,0,0)); d=ImageDraw.Draw(s); c=(*RED,235)
    d.ellipse((20,20,280,280),fill=(255,250,240,246),outline=c,width=10); d.ellipse((46,46,254,254),outline=c,width=4)
    d.text((150,150),word,font=fit(word,lo,62,190),fill=c,anchor="mm")
    for j in range(4):
        pts=[(255+i*8,100+j*34+11*math.sin(i*0.8)) for i in range(21)]
        d.line(pts,fill=c,width=6)
    s=s.rotate(-12,resample=Image.BICUBIC)
    sc=1+0.9*(1-ease(p/0.12))
    s=s.resize((int(420*sc*0.9),int(300*sc*0.9)),Image.LANCZOS)
    im.paste(s,(cx-s.width//2,cy-s.height//2),s)

def envelope(im,lt):
    # flap fully covers at lt=0 and opens within 0.45s
    if lt>=0.45: return im
    d=ImageDraw.Draw(im); q=ease(lt/0.45)
    ty_=int(-q*(H+500))
    d.polygon([(0,ty_),(W,ty_),(W,ty_+H*0.55),(W//2,ty_+H*0.55+420),(0,ty_+H*0.55)],fill=KRAFT)
    d.line([(0,ty_+H*0.55),(W//2,ty_+H*0.55+420),(W,ty_+H*0.55)],fill=INK,width=8)
    by=int(q*(H*0.75))
    d.polygon([(0,H*0.5+by),(W//2,H*0.5+420+by),(W,H*0.5+by),(W,H+by),(0,H+by)],fill=KRAFT2)
    return im

# ---------- phone ----------
PX,PY,PW,PH=170,420,740,1010
SX0,SY0,SX1,SY1=PX+20,PY+20,PX+PW-20,PY+PH-20
CX=(SX0+SX1)//2
def bubble(d,x1,y,text,col=BUB,fg=WHITE,left=None,size=40,alpha=1.0):
    f=sm(size); w=tw(text,f)+60
    if left is not None: x0=left; x1=left+w
    else: x0=x1-w
    d.rounded_rectangle((x0,y,x1,y+82),40,fill=col)
    d.text(((x0+x1)/2,y+40),text,font=f,fill=fg,anchor="mm")
    return x0
def finger(d,x,y,t):
    r=34; rr=int(r+10+46*((t*1.5)%1))
    d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=RED,width=max(2,int(9*(1-(t*1.5)%1))))
    d.ellipse((x-r,y-r,x+r,y+r),outline=RED,width=9)
def menu(d,x0,y0,labels,hi,p,w=420,h=96):
    a=ease(p)
    if a<=0: return
    y0=y0+int((1-a)*50)
    d.rounded_rectangle((x0+8,y0+10,x0+w+8,y0+len(labels)*h+34),44,fill=(206,206,216))
    d.rounded_rectangle((x0,y0,x0+w,y0+len(labels)*h+24),44,fill=(244,244,248),outline=(200,200,210),width=3)
    for k,l in enumerate(labels):
        y=y0+12+k*h
        if k==hi: d.rounded_rectangle((x0+12,y+4,x0+w-12,y+h-4),28,fill=YEL)
        d.text((x0+44,y+h/2),l,font=sb(44) if k==hi else sm(42),fill=INK,anchor="lm")
def topbar(d,name):
    d.ellipse((CX-42,SY0+66,CX+42,SY0+150),fill=(168,172,188))
    d.text((CX,SY0+108),name[0],font=sb(46),fill=WHITE,anchor="mm")
    d.text((CX,SY0+180),name,font=sm(34),fill=INK,anchor="mm")
    d.line((SX0+20,SY0+215,SX1-20,SY0+215),fill=(226,226,232),width=3)
def inputbar(d,text,hi=False):
    y=SY1-110
    d.ellipse((SX0+26,y,SX0+106,y+80),fill=YEL if hi else (232,232,238),outline=RED if hi else None,width=5)
    d.text((SX0+66,y+37),"+",font=sb(60),fill=INK,anchor="mm")
    d.rounded_rectangle((SX0+124,y,SX1-26,y+80),40,outline=(196,196,206),width=3)
    d.text((SX0+154,y+40),text,font=fit(text,sm,38,SX1-SX0-280),fill=INK if text!="iMessage" else GREY,anchor="lm")
    d.ellipse((SX1-96,y+10,SX1-36,y+70),fill=BUB)
    d.line([(SX1-66,y+58),(SX1-66,y+24)],fill=WHITE,width=7); d.line([(SX1-82,y+38),(SX1-66,y+22),(SX1-50,y+38)],fill=WHITE,width=7,joint="curve")

def screen(d,it,p,t):
    k=it["kind"]
    if k=="poll":
        topbar(d,"Weekend Crew")
        bubble(d,0,SY0+245,"Where are we eating?",GBUB,INK,left=SX0+30)
        if p<0.58:
            inputbar(d,"iMessage",hi=p>0.12)
            if 0.12<p<0.3: finger(d,SX0+66,SY1-70,t)
            if p>0.28:
                menu(d,SX0+30,SY1-520,["Camera","Photos","Polls","Send Later"],2,(p-0.28)/0.1)
                if p>0.42: finger(d,SX0+350,SY1-260,t)
        else:
            a=back((p-0.58)/0.14); y=SY0+370+int((1-a)*150)
            d.rounded_rectangle((SX0+110,y,SX1-30,y+440),44,fill=BUB)
            d.text((SX0+150,y+50),"Poll",font=sb(40),fill=WHITE,anchor="lm")
            for j,(opt,v_) in enumerate((("Tacos",0.75),("Ramen",0.45),("Pizza",0.22))):
                yy=y+100+j*108
                d.rounded_rectangle((SX0+140,yy,SX1-60,yy+88),30,fill=(214,232,255))
                bw=int((SX1-SX0-200)*v_*ease((p-0.68-j*0.05)/0.25))
                if bw>60: d.rounded_rectangle((SX0+140,yy,SX0+140+bw,yy+88),30,fill=YEL)
                d.text((SX0+170,yy+43),opt,font=sb(40),fill=INK,anchor="lm")
            inputbar(d,"iMessage")
    elif k in ("edit","unsend"):
        topbar(d,"Sam" if k=="edit" else "Boss")
        bubble(d,0,SY0+250,"Are we still on?" if k=="edit" else "Report is due Friday",GBUB,INK,left=SX0+30)
        msg="See you at 8 tonigth" if k=="edit" else "ugh my boss again"
        y=SY0+370
        if k=="edit":
            done=p>0.7
            txt="See you at 8 tonight" if done else msg
            if p<0.48 or done: bubble(d,SX1-30,y,txt)
            else:
                d.rounded_rectangle((SX0+60,y,SX1-30,y+96),46,fill=WHITE,outline=BUB,width=6)
                n=len("See you at 8 ton"); fix="ight"
                s=msg if p<0.54 else "See you at 8 ton"+fix[:int((p-0.54)/0.14*4)]
                d.text((SX0+100,y+47),s+("|" if int(t*3)%2 else ""),font=sm(42),fill=INK,anchor="lm")
                d.ellipse((SX1-112,y+14,SX1-44,y+82),fill=BUB)
                d.line([(SX1-94,y+48),(SX1-82,y+62),(SX1-60,y+34)],fill=WHITE,width=8,joint="curve")
            if done: d.text((SX1-40,y+112),"Edited",font=sb(32),fill=BUB,anchor="rm")
        else:
            if p<0.62: bubble(d,SX1-30,y,msg)
            elif p<0.76:
                q=(p-0.62)/0.14; cx,cy=SX1-210,y+40
                for j in range(34):
                    a=j*2.4; r=40+q*230*((j%5+2)/6)
                    s=max(1,int(26*(1-q))); x_=cx+math.cos(a)*r*(1 if j%2 else 0.6); y_=cy+math.sin(a)*r*0.7
                    d.ellipse((x_-s,y_-s,x_+s,y_+s),fill=BUB)
            else:
                d.text((CX,y+40),"You unsent a message.",font=sm(38),fill=GREY,anchor="mm")
        if 0.1<p<0.28: finger(d,SX1-180,y+45,t)
        if 0.24<p<(0.48 if k=="edit" else 0.62):
            labs=["Reply","Edit","Copy"] if k=="edit" else ["Reply","Undo Send","Copy"]
            menu(d,SX1-460,y+120,labs,1,(p-0.24)/0.1)
            if p>0.36: finger(d,SX1-140,y+276,t)
        inputbar(d,"iMessage")
    elif k=="recover":
        if p<0.62:
            d.text((SX0+40,SY0+130),"Messages",font=sb(62),fill=INK,anchor="lm")
            fx_,fy=SX1-75,SY0+130
            d.ellipse((fx_-46,fy-46,fx_+46,fy+46),fill=YEL if p>0.14 else (232,232,238),outline=RED if p>0.14 else None,width=5)
            for j,wd in enumerate((46,32,16)): d.line((fx_-wd//2,fy-15+j*15,fx_+wd//2,fy-15+j*15),fill=INK,width=6)
            for j,(nm,pv) in enumerate((("Mom","Call me when you land"),("Alex","Photos from Saturday"),("Jordan","ok sounds good"),("Dentist","Reminder: 3 PM"))):
                y=SY0+230+j*150
                d.ellipse((SX0+30,y+14,SX0+122,y+106),fill=(168,172,188)); d.text((SX0+76,y+58),nm[0],font=sb(44),fill=WHITE,anchor="mm")
                d.text((SX0+150,y+40),nm,font=sb(40),fill=INK,anchor="lm"); d.text((SX0+150,y+88),pv,font=sm(34),fill=GREY,anchor="lm")
                d.line((SX0+150,y+135,SX1-20,y+135),fill=(228,228,234),width=3)
            if 0.14<p<0.32: finger(d,fx_,fy,t)
            if p>0.3:
                menu(d,SX1-480,SY0+200,["Unread","Recently Deleted"],1,(p-0.3)/0.1,w=450)
                if p>0.45: finger(d,SX1-120,SY0+356,t)
        else:
            d.text((CX,SY0+130),"Recently Deleted",font=sb(52),fill=INK,anchor="mm")
            sel=p>0.68
            d.rounded_rectangle((SX0+24,SY0+210,SX1-24,SY0+360),34,fill=(236,244,255) if sel else (246,246,250))
            d.ellipse((SX0+55,SY0+260,SX0+105,SY0+310),fill=BUB if sel else None,outline=BUB,width=5)
            if sel: d.line([(SX0+66,SY0+286),(SX0+77,SY0+297),(SX0+96,SY0+273)],fill=WHITE,width=7,joint="curve")
            d.text((SX0+135,SY0+260),"Trip planning",font=sb(42),fill=INK,anchor="lm")
            d.text((SX0+135,SY0+312),"24 messages",font=sm(34),fill=GREY,anchor="lm")
            y=SY1-190
            d.rounded_rectangle((CX-170,y,CX+170,y+100),50,fill=YEL,outline=RED,width=5)
            d.text((CX,y+48),"Recover",font=sb(50),fill=INK,anchor="mm")
            if 0.74<p<0.92: finger(d,CX+120,y+60,t)
    else:
        topbar(d,"Maya")
        if p<0.42:
            inputbar(d,"iMessage",hi=p>0.06)
            if 0.06<p<0.22: finger(d,SX0+66,SY1-70,t)
            if p>0.18:
                menu(d,SX0+30,SY1-520,["Camera","Photos","Polls","Send Later"],3,(p-0.18)/0.1)
                if p>0.3: finger(d,SX0+390,SY1-164,t)
        else:
            y=SY0+250
            d.rounded_rectangle((SX0+60,y,SX1-60,y+170),40,fill=(244,244,248),outline=(210,210,220),width=3)
            d.text((CX,y+50),"Send Later",font=sm(34),fill=GREY,anchor="mm")
            d.rounded_rectangle((CX-230,y+85,CX+230,y+150),30,fill=YEL)
            d.text((CX,y+116),"Tomorrow, 12:00 AM",font=sb(42),fill=INK,anchor="mm")
            full="Happy birthday!!"
            if p<0.7:
                inputbar(d,full[:max(1,int((p-0.46)/0.18*len(full)))] if p>0.46 else "iMessage")
                if p>0.64: finger(d,SX1-66,SY1-70,t)
            else:
                inputbar(d,"iMessage")
                a=back((p-0.7)/0.14); yy=SY0+520+int((1-a)*220)
                f=sm(46); w=tw(full,f)+70; x0=SX1-40-w
                d.rounded_rectangle((x0,yy,SX1-40,yy+100),48,fill=(236,244,255))
                for s_ in range(0,int(w)-60,34):
                    d.line((x0+30+s_,yy,x0+48+s_,yy),fill=BUB,width=6); d.line((x0+30+s_,yy+100,x0+48+s_,yy+100),fill=BUB,width=6)
                d.text(((x0+SX1-40)/2,yy+48),full,font=f,fill=BUB,anchor="mm")
                d.text((SX1-50,yy-30),"Scheduled",font=sb(32),fill=GREY,anchor="rm")

def phone(im,it,p,t,dy):
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    d.rounded_rectangle((PX+18,PY+22,PX+PW+18,PY+PH+22),100,fill=(36,40,62,60))
    d.rounded_rectangle((PX,PY,PX+PW,PY+PH),100,fill=INK)
    d.rounded_rectangle((SX0,SY0,SX1,SY1),82,fill=SCREEN)
    screen(d,it,p,t)
    d.rounded_rectangle((W//2-95,SY0+14,W//2+95,SY0+56),21,fill=INK)
    im.paste(layer,(0,dy),layer)

def path_card(d,it,lt,dur):
    y0=1465; y1=1808
    d.rectangle((72,y0+12,1028,y1+12),fill=(222,208,182))
    d.rectangle((60,y0,1016,y1),fill=WHITE,outline=INK,width=4)
    path=it["path"]
    lines=[]; cur=""
    for k,s in enumerate(path):
        piece=s+(" ›" if k<len(path)-1 else "")
        trial=(cur+" "+piece).strip()
        if cur and tw(trial,ty(52))>870: lines.append(cur); cur=piece
        else: cur=trial
    lines.append(cur)
    total=sum(len(l) for l in lines)
    shown=int(total*max(0,min(1,(lt-0.45)/(dur*0.5))))
    y=y0+62
    for l in lines:
        part=l[:max(0,shown)]; shown-=len(l)
        d.text((96,y),part,font=fit(l,ty,52,880),fill=INK,anchor="lm")
        d.line((96,y+36,980,y+36),fill=(196,206,232),width=3)
        y+=88
    d.rectangle((60,y1-92,1016,y1),fill=NAVY)
    d.text((538,y1-47),it["note"],font=fit(it["note"],sb,44,900),fill=WHITE,anchor="mm")

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; im=bg(t); d=ImageDraw.Draw(im); p=lt/dur
    ox=int((1-ease((lt-0.18)/0.4))*-900)
    f=fit(max(it["title"],key=len),lo,108,670)
    d.text((70+ox,135),it["title"][0],font=f,fill=INK,anchor="lm")
    d.text((70+ox,255),it["title"][1],font=f,fill=RED,anchor="lm")
    d.text((74+ox,355),it["tag"],font=fit(it["tag"],sm,46,700),fill=NAVY,anchor="lm")
    s=stamp(it["n"],t,back((lt-0.2)/0.4))
    im.paste(s,(895-s.width//2,222-s.height//2),s)
    dy=int((1-ease((lt-0.1)/0.5))*260)+int(7*math.sin(t*1.6))
    phone(im,it,p,t,dy)
    d=ImageDraw.Draw(im)
    path_card(d,it,lt,dur)
    postmark(im,it["mark"],905,1395,p-0.72,t)
    d=ImageDraw.Draw(im)
    d.text((W//2,1852),"Illustration. Menus can vary by iOS version and region.",font=sm(28),fill=GREY,anchor="mm")
    return envelope(im,lt)

def letter(d,cx,cy,w,h,t):
    x0,y0,x1,y1=cx-w//2,cy-h//2,cx+w//2,cy+h//2
    d.rectangle((x0+14,y0+16,x1+14,y1+16),fill=(214,198,170))
    d.rectangle((x0,y0,x1,y1),fill=KRAFT,outline=INK,width=8)
    d.line([(x0,y1),(cx,cy+10),(x1,y1)],fill=INK,width=5)
    d.polygon([(x0,y0),(x1,y0),(cx,cy+40)],fill=KRAFT2,outline=INK)
    d.line([(x0,y0),(cx,cy+40),(x1,y0)],fill=INK,width=8)
    d.rounded_rectangle((cx-72,cy-22,cx+72,cy+100),60,fill=BUB,outline=INK,width=7)
    for j in (-1,0,1): d.ellipse((cx+j*36-11,cy+28,cx+j*36+11,cy+50),fill=WHITE)

def title_block(im,d,lt,t,thumb=False):
    a=1+0.18*(1-ease(lt/0.3))
    d.text((W//2,330),"5",font=lo(int(430*a)),fill=RED,anchor="mm")
    d.text((W//2,660),"iPhone",font=lo(220),fill=INK,anchor="mm")
    d.text((W//2,880),"texting tricks",font=fit("texting tricks",lo,150,950),fill=NAVY,anchor="mm")

def hook_frame(lt,dur,t):
    im=bg(t); d=ImageDraw.Draw(im)
    title_block(im,d,lt,t)
    fly=ease(lt/0.7)
    letter(d,int(-300+fly*(W//2+300)),1250+int(18*math.sin(t*3)),560,360,t)
    b=back((lt-0.9)/0.4)
    if b>0.05:
        y=1530+int((1-b)*120)
        d.rectangle((90,y,990,y+230),fill=WHITE,outline=INK,width=5)
        d.text((W//2,y+72),"No. 1 sends your text",font=fit("No. 1 sends your text",sb,66,840),fill=INK,anchor="mm")
        d.text((W//2,y+160),"while you sleep",font=sb(66),fill=RED,anchor="mm")
    return im

NAMES=["Group polls","Edit a sent text","Undo Send","Recover deleted texts","Send Later"]
def outro_frame(lt,dur,t):
    im=bg(t); d=ImageDraw.Draw(im)
    d.text((W//2,160),"Your 5 tricks",font=lo(104),fill=INK,anchor="mm")
    for k,nm in enumerate(NAMES):
        a=ease((lt-0.2-k*0.1)/0.3)
        if a<=0: continue
        y=270+k*112; x=110+int((1-a)*1000)
        d.rectangle((x,y,x+860,y+90),fill=WHITE,outline=INK,width=4)
        d.rectangle((x,y,x+100,y+90),fill=RED if k%2==0 else NAVY)
        d.text((x+50,y+43),str(5-k),font=lo(52),fill=WHITE,anchor="mm")
        d.text((x+130,y+44),nm,font=sb(52),fill=INK,anchor="lm")
    b=back((lt-0.6)/0.4)
    if b>0.05:
        y=880+int((1-b)*80)
        d.text((W//2,y+40),"Which one did you not know?",font=fit("Which one did you not know?",lo,70,950),fill=INK,anchor="mm")
        d.text((W//2,y+145),"Comment below",font=lo(86),fill=RED,anchor="mm")
    u=ease((lt-0.8)/0.4)
    if u>0:
        y=1130+int((1-u)*90)
        d.rectangle((72,y+14,1032,y+374),fill=(214,198,170))
        d.rectangle((58,y,1020,y+360),fill=WHITE,outline=INK,width=8)
        d.text((W//2,y+100),"Full guide:",font=lo(100),fill=NAVY,anchor="mm")
        d.line((130,y+185,950,y+185),fill=RED,width=5)
        d.text((W//2,y+268),URL,font=fit(URL,sb,66,920),fill=INK,anchor="mm")
        letter(d,W//2,1690+int(10*math.sin(t*3)),300,190,t)
    return envelope(im,lt)

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st; kind=segs[k][0]
    if kind=="hook": return hook_frame(lt,dur,t)
    if kind=="outro": return outro_frame(lt,dur,t)
    return item_frame(k-1,lt,dur,t)

def thumb():
    im=bg(0.3); d=ImageDraw.Draw(im)
    title_block(im,d,1,0)
    letter(d,W//2,1240,620,400,0)
    d.rectangle((90,1530,990,1750),fill=NAVY)
    d.text((W//2,1638),"SEND IT LATER?",font=fit("SEND IT LATER?",lo,100,840),fill=WHITE,anchor="mm")
    postmark(im,"SECRET",860,1450,1,0)
    return im

if len(sys.argv)>1 and sys.argv[1]=="preview":
    print("TOT",TOT,[round(b[0],2) for b in bounds])
    fr=[0.4,0.64,0.93]
    sheet=Image.new("RGB",(360*7,640*3),WHITE)
    for k,(st,en) in enumerate(bounds):
        for j,q in enumerate(fr): sheet.paste(frame(st+(en-st)*q).resize((360,640)),(360*k,640*j))
    sheet.save(f"{O}/sheet.png")
    frame(TOT-0.3).save(f"{O}/last.png")
    thumb().save(f"{O}/thumb.jpg",quality=92); sys.exit()

N=int(TOT*FPS)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(N): p.stdin.write(frame(fi/FPS).tobytes())
p.stdin.close(); p.wait()
thumb().save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
