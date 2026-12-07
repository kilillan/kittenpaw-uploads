import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
# Top5tech: 5 Pixel hidden settings. "Daylight settings app": bright paper-white light theme with ink navy hook/outro,
# Anton condensed headlines + Poppins. Layout: number badge + title on top, big Android-style phone that really
# navigates page to page (list -> list -> toggle), dark breadcrumb card under the phone that types out the path.
# Transition: colored iris (circle) that shrinks to reveal each scene. Music: plucky square-ish arpeggio in A minor
# pentatonic over a soft bass. Voice am_adam (varied from am_michael).
B="/home/claude/tts"; O=f"{B}/top5_pixel"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
ANT="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
POPB="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
POPM="/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
_fc={}
def _f(p,s):
    if (p,s) not in _fc: _fc[(p,s)]=ImageFont.truetype(p,s)
    return _fc[(p,s)]
def an(s): return _f(ANT,s)
def pb(s): return _f(POPB,s)
def pm(s): return _f(POPM,s)
PAPER=(244,246,240); INK=(18,26,52); NAVY=(14,20,44); LIME=(190,240,70); BLUE=(60,120,250); CORAL=(255,96,76)
GOLD=(255,196,40); GREEN=(30,188,120); VIOLET=(130,100,250); SOFT=(232,236,246); GREY=(120,128,150); WHITE=(255,255,255)
ACC=[BLUE,CORAL,GREEN,VIOLET,GOLD]

SETTINGS=["Network & internet","Notifications","Display & touch","Accessibility","System"]
ITEMS=[
 dict(n=5,title="NOTIFICATION HISTORY",tag="Find what you swiped away",kind="notif",
  path=["Settings","Notifications","Notification history"],
  pages=[("Settings",SETTINGS,1),("Notifications",["Conversations","Notification history","Do Not Disturb","Lock screen"],1),
         ("Notification history",None,0)],
  switch="Use notification history",
  say="Five. Notification history. Settings, Notifications, Notification history. Switch it on, and dismissed alerts are kept for a day."),
 dict(n=4,title="FLIP TO SHHH",tag="Face down means quiet",kind="flip",
  path=["Settings","System","Gestures","Flip to Shhh"],
  pages=[("Settings",SETTINGS,4),("System",["Languages & input","Gestures","Date & time","Backup"],1),
         ("Gestures",["Quick tap","Double press power button","Flip to Shhh","Hold power button"],2),("Flip to Shhh",None,0)],
  switch="Use flip to Shhh",
  say="Four. Flip to Shhh. Settings, System, Gestures, Flip to Shhh. Lay your phone face down, and it goes quiet."),
 dict(n=3,title="DOUBLE PRESS POWER",tag="Camera or Wallet, instantly",kind="power",
  path=["Settings","System","Gestures","Double press power button"],
  pages=[("Settings",SETTINGS,4),("System",["Languages & input","Gestures","Date & time","Backup"],1),
         ("Gestures",["Quick tap","Double press power button","Flip to Shhh","Hold power button"],1),("Double press power",None,0)],
  switch="Use double press",
  say="Three. Settings, System, Gestures, Double press power button. Camera or Wallet, one quick double press."),
 dict(n=2,title="LIVE CAPTION",tag="Captions for any sound",kind="caption",
  path=["Settings","Accessibility","Live Caption"],
  pages=[("Settings",SETTINGS,3),("Accessibility",["Display size and text","Live Caption","Interaction controls","Audio"],1),
         ("Live Caption",None,0)],
  switch="Live Caption",
  say="Two. Live Caption. Settings, Accessibility, Live Caption. Captions for any audio, even offline."),
 dict(n=1,title="QUICK TAP",tag="The back of your phone is a button",kind="tap",
  path=["Settings","System","Gestures","Quick tap"],
  pages=[("Settings",SETTINGS,4),("System",["Languages & input","Gestures","Date & time","Backup"],1),
         ("Gestures",["Quick tap","Double press power button","Flip to Shhh","Hold power button"],0),("Quick tap",None,0)],
  switch="Use quick tap",
  say="And one. Quick Tap. Settings, System, Gestures, Quick tap. Tap the back of your phone twice. Pixel four A five G and newer."),
]
HOOK_SAY="Five Pixel tricks hiding in your settings. Number one uses the back of your phone."
OUT_SAY="Which one did you not know? Comment below. Full guide on our blog."
URL="kittenpawtutorials.com/en/pixel-hidden-features"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
VOICE="am_adam" if "am_adam" in K.get_voices() else "am_michael"
def say(t):
    a,_=K.create(t,voice=VOICE,speed=1.25,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.3)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.2,0.45))
segs.append(("outro",None,say(OUT_SAY),0.25,2.5))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
mus=np.zeros_like(v)
PENT=[220.0,261.63,293.66,329.63,392.0,440.0,523.25,587.33]
rng=np.random.default_rng(11); spb=60/118
pat=[0,3,5,3,6,5,3,2]
for i in range(int(TOT/(spb/2))+1):
    a0=int(i*spb/2*SR)
    if a0>=len(v): break
    f=PENT[(pat[i%8]+(i//16)%2*2)%8]; n=int(0.3*SR); x=np.arange(n)/SR
    sq=np.sign(np.sin(2*np.pi*f*x))*0.5+np.sin(2*np.pi*f*x)*0.5
    note=sq*np.exp(-x*11)*0.4
    a1=min(len(v),a0+n); mus[a0:a1]+=note[:a1-a0]
for i in range(int(TOT/(spb*2))+1):
    a0=int(i*spb*2*SR); n=int(spb*2*SR); x=np.arange(n)/SR
    f0=[110.0,87.31,98.0,82.41][i%4]; b=np.sin(2*np.pi*f0*x)*np.minimum(1,x/0.05)*np.minimum(1,(x[-1]-x)/0.2)
    a1=min(len(v),a0+n)
    if a0<len(v): mus[a0:a1]+=b[:a1-a0]*0.6
mus*=10**(-23/20)
fx=np.zeros_like(v)
for st,_ in bounds[1:]:
    m=int(0.35*SR); xx=np.arange(m)/SR; i0=int(max(0,st-0.05)*SR)
    sw=np.sin(2*np.pi*(300+900*xx/0.35)*xx)*np.exp(-xx*6)*0.12
    e=min(len(fx)-i0,m); fx[i0:i0+e]+=sw[:e]
env=np.minimum(1,np.minimum(tt/0.5,(tt[-1]-tt)/1.5))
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
def rmask(w,h,r):
    m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255); return m

def bg_light(t,acc):
    im=Image.new("RGBA",(W,H),PAPER+(255,)); d=ImageDraw.Draw(im)
    off=int((t*40)%60)
    for y in range(-60,H+60,60):
        for x in range(-60,W+60,60): d.ellipse((x+off-3,y+off-3,x+off+3,y+off+3),fill=(205,212,226,255))
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
    cx=int(900+60*math.sin(t*0.6)); cy=int(380+40*math.cos(t*0.5)); ld.ellipse((cx-300,cy-300,cx+300,cy+300),fill=acc+(46,))
    cx=int(120+50*math.cos(t*0.5)); cy=int(1500+40*math.sin(t*0.7)); ld.ellipse((cx-340,cy-340,cx+340,cy+340),fill=acc+(34,))
    im.alpha_composite(lay); return im
def bg_dark(t):
    im=Image.new("RGBA",(W,H),NAVY+(255,)); d=ImageDraw.Draw(im)
    for k in range(7):
        y=(k*300+t*70)%(H+300)-150
        d.rounded_rectangle((-60,y,W+60,y+160),80,fill=(24,34,72,255))
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
    cx=int(840+50*math.sin(t*0.8)); ld.ellipse((cx-320,200-320,cx+320,200+320),fill=LIME+(30,))
    im.alpha_composite(lay); return im

def iris(im,lt,col):
    # scene opens as a circle shrinking away from centre-bottom (covering colour disc shrinks)
    if lt>0.55: return im
    p=ease(lt/0.55); R=int((1-p)*2300)
    if R<4: return im
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay); cx,cy=W//2,H//2+200
    d.ellipse((cx-R,cy-R,cx+R,cy+R),fill=col+(255,))
    if R>60: d.ellipse((cx-R+50,cy-R+50,cx+R-50,cy+R-50),fill=(0,0,0,0)) if False else None
    im.alpha_composite(lay); return im

PW,PH=600,1080; SW,SH=PW-28,PH-28; PX,PY=(W-PW)//2,385
def finger(d,x,y,r=30,col=CORAL,ring=0.0):
    d.ellipse((x-r-10,y-r-10,x+r+10,y+r+10),fill=col+(70,)); d.ellipse((x-r,y-r,x+r,y+r),fill=col+(215,))
    if ring>0:
        rr=int(r+12+70*ring); d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=col+(int(210*(1-ring)),),width=6)
def switch(d,x,y,on,col=BLUE):
    d.rounded_rectangle((x-52,y-28,x+52,y+28),28,fill=lerp((190,196,212),col,on))
    kx=x-26+int(52*on); d.ellipse((kx-22,y-22,kx+22,y+22),fill=WHITE)
def page_img(title,rows,hi,pv,swname=None,swon=0.0,extra=None,t=0,acc=BLUE):
    im=Image.new("RGBA",(SW,SH),(250,251,254,255)); d=ImageDraw.Draw(im)
    d.text((44,130),title,font=fit(title,pb,50,SW-90),fill=INK,anchor="lm")
    if rows:
        for r,txt in enumerate(rows):
            y=210+r*138
            col=SOFT
            if r==hi and pv>0: col=lerp(SOFT,(200,214,255),pv)
            d.rounded_rectangle((24,y,SW-24,y+118),34,fill=col,outline=acc if (r==hi and pv>0.3) else None,width=4)
            d.ellipse((50,y+28,112,y+90),fill=ACC[(r+hi)%5])
            d.text((138,y+59),txt,font=fit(txt,pb,32,SW-200),fill=INK,anchor="lm")
            d.text((SW-60,y+59),"›",font=pb(44),fill=GREY,anchor="mm")
    else:
        y=230; d.rounded_rectangle((24,y,SW-24,y+150),40,fill=lerp(SOFT,(200,244,222),swon))
        d.text((54,y+75),swname,font=fit(swname,pb,34,SW-240),fill=INK,anchor="lm")
        switch(d,SW-100,y+75,swon,GREEN)
        d.text((44,y+190),"Tip: turn it on, then try it.",font=pm(28),fill=GREY,anchor="lm")
        if extra: extra(d,im,swon,t)
    return im

def fingerplace(rows_y):
    return rows_y

def extra_draw(kind):
    def f(d,im,on,t):
        if on<0.5: return
        a=ease((on-0.5)/0.5)
        if kind=="notif":
            for k,txt in enumerate(["Messages: new photo","Calendar: Dinner at 7","Mail: your receipt"]):
                y=470+k*130+int((1-a)*60)
                d.rounded_rectangle((24,y,SW-24,y+108),30,fill=WHITE,outline=(206,212,228),width=3)
                d.ellipse((46,y+26,102,y+82),fill=ACC[k]); d.text((126,y+54),txt,font=fit(txt,pm,30,SW-190),fill=INK,anchor="lm")
            d.text((44,430),"Dismissed, last 24 hours",font=pb(28),fill=BLUE,anchor="lm")
        elif kind=="flip":
            cx,cy=SW//2,740; ang=ease((on-0.5)/0.5)
            w=int(260*(1-0.0*ang)); hh=int(420-200*ang)
            col=lerp((60,70,100),(30,36,60),ang)
            d.rounded_rectangle((cx-w//2,cy-hh//2,cx+w//2,cy+hh//2),34,fill=col)
            if ang>0.9:
                d.text((cx,cy+hh//2+70),"Do Not Disturb on",font=pb(34),fill=GREEN,anchor="mm")
                for k in range(3): d.arc((cx-60-k*30,cy-hh//2-90-k*10,cx+60+k*30,cy-hh//2-10+k*10),200,340,fill=GREY,width=5)
            else: d.text((cx,cy+hh//2+70),"Flip it face down",font=pb(34),fill=GREY,anchor="mm")
        elif kind=="power":
            cx=SW//2; d.rounded_rectangle((cx-150,470,cx+150,820),44,fill=(40,50,84))
            d.rounded_rectangle((cx+150,560,cx+168,660),9,fill=CORAL if int(t*5)%2 else GOLD)
            for k,(txt,c) in enumerate((("Camera",BLUE),("Wallet",GREEN))):
                x=cx-130+k*140; d.rounded_rectangle((x,860,x+120,860+60),30,fill=c if (k==0)==(int(t*1.2)%2==0) else SOFT)
                d.text((x+60,890),txt,font=pb(26),fill=WHITE if (k==0)==(int(t*1.2)%2==0) else INK,anchor="mm")
            d.text((cx,990),"Press twice",font=pb(34),fill=INK,anchor="mm")
        elif kind=="caption":
            cx=SW//2; d.rounded_rectangle((24,470,SW-24,800),36,fill=(36,44,78))
            d.polygon([(cx-40,590),(cx-40,680),(cx+50,635)],fill=LIME)
            n=min(3,int((on-0.5)*8))
            for k,txt in enumerate(["Welcome back, everyone.","Today we look at","hidden settings."][:n]):
                d.rounded_rectangle((60,720+k*0+0,60,720),0,fill=None) if False else None
            bx=60; by=830
            d.rounded_rectangle((bx,by,SW-bx,by+190),30,fill=(18,22,40))
            for k,txt in enumerate(["Welcome back, everyone.","Today we look at hidden","settings on your phone."]):
                if k<=int((on-0.5)*10): d.text((bx+28,by+44+k*50),txt,font=fit(txt,pm,30,SW-2*bx-56),fill=WHITE,anchor="lm")
        elif kind=="tap":
            cx=SW//2; d.rounded_rectangle((cx-150,470,cx+150,880),44,fill=(40,50,84)); d.rounded_rectangle((cx-150+20,480,cx+150-20,530),20,fill=(70,82,120))
            d.ellipse((cx-70,520,cx+70,660),fill=(70,82,120))
            ph=(t*2.2)%2
            for k in range(2):
                r=int(40+90*((ph+k*0.5)%1)); d.ellipse((cx-r,720-r,cx+r,720+r),outline=CORAL,width=6)
            d.text((cx,940),"Tap tap",font=pb(40),fill=CORAL,anchor="mm")
            d.rounded_rectangle((60,1000,SW-60,1075),34,fill=(200,244,222)); d.text((SW//2,1038),"Action: Take screenshot",font=pb(30),fill=INK,anchor="mm")
    return f

def phone(it,lt,dur,t):
    acc=ACC[(it["n"]-1)%5]
    im=Image.new("RGBA",(PW,PH),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,PW-1,PH-1),84,fill=(16,18,30)); d.ellipse((PW//2-14,40,PW//2+14,68),fill=(16,18,30))
    pages=it["pages"]; n=len(pages); p=lt/dur
    navend=0.56; span=navend/(n-1)
    scr=Image.new("RGBA",(SW,SH),(250,251,254,255)); fingerlay=Image.new("RGBA",(SW,SH),(0,0,0,0)); fd=ImageDraw.Draw(fingerlay)
    k=min(n-1,int(max(0,p-0.04)/span)) if p<0.04+navend else n-1
    local=(p-0.04-k*span)/span if k<n-1 else 0
    cur=min(k,n-1)
    def render(pi,pv):
        title,rows,hi=pages[pi]
        if rows is None:
            sw=ease((p-0.62)/0.08)
            return page_img(title,None,0,0,it["switch"],sw,extra_draw(it["kind"]),t,acc)
        return page_img(title,rows,hi,pv,t=t,acc=acc)
    if cur<n-1 and p>=0.04:
        pv=ease((local-0.25)/0.25)
        slide=ease((local-0.78)/0.22)
        a=render(cur,pv); b=render(cur+1,0)
        ox=int(slide*SW)
        scr.paste(a,(-ox,0)); scr.paste(b,(SW-ox,0))
        hi=pages[cur][2]
        fy=210+hi*138+59
        if 0.1<local<0.75 and slide==0: finger(fd,SW//2+80,fy,ring=ease((local-0.2)/0.4),col=acc)
    else:
        scr.paste(render(n-1,0),(0,0))
        if 0.56<p<0.74:
            finger(fd,SW-100,230+75,ring=ease((p-0.6)/0.12),col=acc)
    scr.alpha_composite(fingerlay)
    d.rounded_rectangle((SW//2-90+14,PH-52,SW//2+90+14,PH-44),4,fill=(120,126,150))
    im.paste(scr,(14,14),rmask(SW,SH,70)); d=ImageDraw.Draw(im)
    d.ellipse((PW//2-14,40,PW//2+14,68),fill=(16,18,30))
    return im,k+1 if p>=0.04 else 0,(p>=0.62)

def crumb(d,path,reached,done,y0,t):
    d.rounded_rectangle((50,y0,W-50,y0+330),46,fill=INK)
    d.text((90,y0+46),"PATH",font=pb(24),fill=LIME,anchor="lm")
    x=90; y=y0+110; hgt=70
    for kk,txt in enumerate(path):
        f=pb(34); w=int(tw(txt,f))+44
        if x+w>W-90 and x>90: x=90; y+=hgt+12
        on=reached>kk
        if on:
            cur=(kk==reached-1)
            d.rounded_rectangle((x,y,x+w,y+hgt),35,fill=LIME if cur else (52,64,108)); d.text((x+w/2,y+hgt/2),txt,font=f,fill=INK if cur else WHITE,anchor="mm")
        else:
            d.rounded_rectangle((x,y,x+w,y+hgt),35,outline=(70,82,124),width=3); d.text((x+w/2,y+hgt/2),txt,font=f,fill=(100,112,150),anchor="mm")
        x+=w
        if kk<len(path)-1: d.text((x+17,y+hgt/2),"›",font=pb(40),fill=LIME,anchor="mm"); x+=34
    if done: d.text((W-90,y0+46),"ON",font=pb(28),fill=LIME,anchor="rm")

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; acc=ACC[i%5]
    im=bg_light(t,acc); d=ImageDraw.Draw(im)
    a=back(lt/0.45); r=int(120*a)
    d.ellipse((60,60,60+2*r,60+2*r),fill=acc) if r>4 else None
    if r>30: d.text((60+r,60+r+6),str(it["n"]),font=an(max(20,int(2.0*r))),fill=WHITE,anchor="mm")
    b=ease((lt-0.12)/0.4); ox=int((1-b)*-500)
    ttl=it["title"]; words=ttl.split(" ")
    if len(words)>1 and tw(ttl,an(120))>W-380:
        l1=" ".join(words[:len(words)//2+(len(words)%2)]); l2=" ".join(words[len(words)//2+(len(words)%2):])
        d.text((330+ox,125),l1,font=fit(l1,an,120,W-360),fill=INK,anchor="lm"); d.text((330+ox,235),l2,font=fit(l2,an,120,W-360),fill=acc,anchor="lm")
        ty=300
    else:
        d.text((330+ox,150),ttl,font=fit(ttl,an,150,W-360),fill=INK,anchor="lm"); ty=250
    d.text((334+ox,ty+10),it["tag"],font=pm(34),fill=GREY,anchor="lm")
    ph,reached,done=phone(it,lt,dur,t)
    off=int(8*math.sin(t*1.5)); sh=Image.new("RGBA",(PW+80,PH+80),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((40,60,PW+40,PH+60),90,fill=(18,26,52,40))
    im.alpha_composite(sh,(PX-40,PY-40+off)); im.alpha_composite(ph,(PX,PY+off))
    c=ease((lt-0.3)/0.4)
    if c>0:
        d2=Image.new("RGBA",(W,420),(0,0,0,0)); crumb(ImageDraw.Draw(d2),it["path"],reached,done,0,t)
        im.alpha_composite(d2,(0,1490+int((1-c)*300)-0))
    ImageDraw.Draw(im).text((W//2,1870),"Mockup for illustration. Menus vary by model.",font=pm(24),fill=GREY,anchor="mm")
    return iris(im,lt,acc)

def hook_frame(lt,dur,t):
    im=bg_dark(t); d=ImageDraw.Draw(im)
    a=back(lt/0.45)
    d.text((W//2,430),"5",font=an(max(20,int(900*a))),fill=LIME,anchor="mm")
    d.text((W//2,840),"PIXEL",font=an(250),fill=WHITE,anchor="mm")
    d.text((W//2,1050),"TRICKS",font=an(250),fill=CORAL,anchor="mm")
    b=ease((lt-0.3)/0.4)
    if b>0:
        y=1220+int((1-b)*60); txt="HIDING IN SETTINGS"; pw=tw(txt,an(84))+90
        d.rounded_rectangle((W//2-pw/2,y,W//2+pw/2,y+130),65,fill=LIME); d.text((W//2,y+66),txt,font=an(84),fill=INK,anchor="mm")
    c=ease((lt-0.6)/0.5)
    if c>0:
        for k in range(5):
            x=130+k*205; yy=1500+int((1-c)*200)+int(12*math.sin(t*2.2+k))
            on=0.5+0.5*math.sin(t*2.4+k*1.3)
            d.rounded_rectangle((x-70,yy-42,x+70,yy+42),42,fill=lerp((70,82,124),ACC[k],on)); kx=x-30+int(60*on); d.ellipse((kx-32,yy-32,kx+32,yy+32),fill=WHITE)
        d.text((W//2,1700),"Number 1 uses the back of your phone",font=fit("Number 1 uses the back of your phone",pb,44,W-100),fill=(210,218,240),anchor="mm")
    return iris(im,lt,LIME)

def outro_frame(lt,dur,t):
    im=bg_dark(t); d=ImageDraw.Draw(im)
    d.text((W//2,150),"5 PIXEL TRICKS",font=an(150),fill=WHITE,anchor="mm")
    names=["Notification history","Flip to Shhh","Double press power","Live Caption","Quick Tap"]; nums=[5,4,3,2,1]
    for k,nm in enumerate(names):
        y=270+k*100; a=ease((lt-k*0.1)/0.3)
        if a<=0: continue
        x0=70+int((1-a)*600)
        d.rounded_rectangle((x0,y,x0+W-140,y+84),42,fill=(34,46,92))
        d.ellipse((x0+10,y+8,x0+74,y+72),fill=ACC[(nums[k]-1)%5]); d.text((x0+42,y+42),str(nums[k]),font=an(44),fill=WHITE,anchor="mm")
        d.text((x0+100,y+42),nm,font=pb(38),fill=WHITE,anchor="lm")
    b=back((lt-0.5)/0.45)
    if b>0.02:
        y0=800; hgt=int(240*min(1.05,b))
        d.rounded_rectangle((70,y0+(240-hgt)//2,W-70,y0+(240+hgt)//2),46,fill=CORAL)
        if b>0.8:
            d.text((W//2,y0+80),"WHICH ONE DID YOU",font=an(90),fill=WHITE,anchor="mm")
            d.text((W//2,y0+170),"NOT KNOW? COMMENT BELOW",font=fit("NOT KNOW? COMMENT BELOW",an,76,W-200),fill=INK,anchor="mm")
    u=ease((lt-1.0)/0.5)
    if u>0:
        y0=1130+int((1-u)*60)
        d.rounded_rectangle((50,y0,W-50,y0+400),44,fill=LIME)
        d.text((W//2,y0+85),"Full guide:",font=an(110),fill=INK,anchor="mm")
        d.text((W//2,y0+210),URL,font=fit(URL,pb,50,W-170),fill=INK,anchor="mm")
        d.text((W//2,y0+318),"every step, on our blog",font=pm(40),fill=(60,80,30),anchor="mm")
    return iris(im,lt,CORAL)

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st; kind=segs[k][0]
    if kind=="hook": im=hook_frame(lt,dur,t)
    elif kind=="outro": im=outro_frame(lt,dur,t)
    else: im=item_frame(k-1,lt,dur,t)
    return im.convert("RGB")

def thumb():
    im=bg_dark(1.0); d=ImageDraw.Draw(im)
    it=ITEMS[4]; ph,_,_=phone(it,it and 7.0,8.0,1.0); phs=ph.resize((int(PW*0.56),int(PH*0.56)),Image.LANCZOS); im.alpha_composite(phs,(W-phs.width-20,1010))
    d.text((40,20),"5",font=an(1000),fill=LIME,anchor="lt")
    d.text((50,880),"PIXEL",font=an(215),fill=WHITE,anchor="lt")
    d.text((50,1090),"TRICKS",font=an(215),fill=CORAL,anchor="lt")
    d.rounded_rectangle((50,1400,560,1530),65,fill=LIME); d.text((305,1468),"HIDDEN",font=an(90),fill=INK,anchor="mm")
    return im.convert("RGB")

if len(sys.argv)>1 and sys.argv[1]=="preview":
    print("TOT",TOT,[round(b[0],2) for b in bounds])
    for x_ in sys.argv[2:]: frame(float(x_)).save(f"{O}/prev_{float(x_):05.1f}.png")
    thumb().save(f"{O}/thumb.jpg",quality=92)
    sys.exit()

N=int(TOT*FPS)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(N): p.stdin.write(frame(fi/FPS).tobytes())
p.stdin.close(); p.wait()
thumb().save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
