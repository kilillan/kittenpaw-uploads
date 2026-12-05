import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech: 5 iPhone keyboard tricks. Forest green + electric lime + peach on cream phone, Archivo Black headlines,
# Roboto body, Anonymous Pro mono for a typewriter "path terminal" strip. Count-up order #1 -> #5 (best last).
# Centered phone with live keyboard demos (finger dots, gray trackpad mode, three-finger swipe), diagonal lime
# wipe transitions, drifting keycap grid background, marimba-style arpeggio music.
B="/home/claude/tts"; O=f"{B}/top5_keyboard"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
GF="/usr/share/fonts/truetype/google-fonts/ofl"
ARC=f"{GF}/archivoblack/ArchivoBlack-Regular.ttf"; ROB=f"{GF}/roboto/Roboto[wdth,wght].ttf"
MONO=f"{GF}/anonymouspro/AnonymousPro-Bold.ttf"
_fc={}
def _f(path,s,wg=None):
    k=(path,s,wg)
    if k not in _fc:
        f=ImageFont.truetype(path,s)
        if wg:
            try: f.set_variation_by_name({700:"Bold",500:"Medium",400:"Regular"}[wg])
            except Exception: pass
        _fc[k]=f
    return _fc[k]
def ar(s): return _f(ARC,s)
def rb(s): return _f(ROB,s,700)
def rm(s): return _f(ROB,s,500)
def mo(s): return _f(MONO,s)
BG0=(10,36,28); BG1=(20,62,46); LIME=(198,255,92); PEACH=(255,168,120); CREAM=(250,246,232)
INK=(22,30,26); KEY=(255,255,255); KBD=(210,214,206); GREY=(120,128,122); GREEN=(52,199,89); SEP=(222,222,214)

ITEMS=[
 dict(n=1,title="KEYBOARD HAPTICS",tag="Feel every key you press",kind="haptic",
  path=["Settings","Sounds & Haptics","Keyboard Feedback","Haptic"],
  say="One. Settings, Sounds and Haptics, Keyboard Feedback, turn on Haptic. Now every key taps back."),
 dict(n=2,title="ONE-HANDED MODE",tag="Keys slide toward your thumb",kind="onehand",
  path=["Hold the Emoji key","Pick left or right layout"],
  say="Two. Hold the emoji key and pick a side layout. The keys shift toward your thumb."),
 dict(n=3,title="THREE-FINGER UNDO",tag="Erase a mistake in one swipe",kind="undo",
  path=["Swipe left with 3 fingers","Tap Undo"],
  say="Three. Typo spree? Swipe left with three fingers to undo. Swipe right to redo."),
 dict(n=4,title="TEXT REPLACEMENT",tag="Short code, whole phrase",kind="textrep",
  path=["Settings","General","Keyboard","Text Replacement","+"],
  say="Four. Settings, General, Keyboard, Text Replacement. Tap plus, and O M W types a whole phrase."),
 dict(n=5,title="SPACE BAR TRACKPAD",tag="The cursor follows your finger",kind="trackpad",
  path=["Hold the Space bar","Keyboard turns gray","Slide to move cursor"],
  say="Five, the best one. Hold the space bar until the keyboard turns gray, then slide. Your cursor follows like a trackpad."),
]
HOOK_SAY="Five iPhone keyboard tricks you're not using. Stay for number five."
OUT_SAY="Which one did you not know? Comment below."

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="am_michael",speed=1.25,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.3)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.25,0.35))
segs.append(("outro",None,say(OUT_SAY),0.2,1.8))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
# music: marimba-like arpeggio, 112 bpm, major, with soft shaker
BPM=112; st16=60/BPM/4; mus=np.zeros_like(v)
CH=[[261.63,329.63,392.0,523.25],[220.0,261.63,329.63,440.0],[174.61,220.0,261.63,349.23],[196.0,246.94,293.66,392.0]]
n=int(st16*SR); x=np.arange(n)/SR
for i in range(int(TOT/st16)+1):
    a0=i*n; a1=min(len(v),a0+n)
    if a0>=len(v): break
    ch=CH[(i//32)%4]; f=ch[[0,2,1,3,2,1,3,2][i%8]]
    mar=(np.sin(2*np.pi*f*x)+0.35*np.sin(2*np.pi*f*4*x)*np.exp(-x*40))*np.exp(-x*14)*0.16
    shk=np.random.default_rng(i).normal(0,1,n)*np.exp(-x*120)*(0.05 if i%2 else 0.025)
    seg=mar+shk
    if i%8==0: seg=seg+np.sin(2*np.pi*ch[0]/2*x)*np.exp(-x*5)*0.25
    mus[a0:a1]+=seg[:a1-a0]
mus*=10**(-26/20)
fx=np.zeros_like(v)
for st,_ in bounds[1:]:  # double key tick at each cut
    for off in (0.0,0.07):
        i0=int((st+off)*SR); m=int(0.04*SR); xx=np.arange(m)/SR
        fx[i0:i0+m]+=np.random.default_rng(int(st*90+off*1000)).normal(0,1,m)*np.exp(-xx*150)*0.22
env=np.minimum(1,np.minimum(tt/0.4,(tt[-1]-tt)/1.2))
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
    while size>18 and tw(s,ff(size))>maxw: size-=2
    return ff(size)

base=Image.new("RGB",(W,H)); bd=ImageDraw.Draw(base)
for y in range(H): bd.line([(0,y),(W,y)],fill=lerp(BG0,BG1,y/H))
base=base.convert("RGBA")
def background(t):
    im=base.copy(); lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    S=150; ox=(t*18)%S; oy=(t*30)%S
    for gx in range(-1,W//S+2):
        for gy in range(-1,H//S+2):
            x=gx*S+ox; y=gy*S-oy; k=(gx*7+gy*13)%11
            al=int(16+12*math.sin(t*1.3+k))
            d.rounded_rectangle((x+18,y+18,x+S-18,y+S-18),20,outline=LIME+(al,),width=3)
    im.alpha_composite(lay); return im

def wipe(im,lt):
    # diagonal lime band sweeps across at the start of a segment
    if lt>0.42: return im
    p=ease(lt/0.4); off=int(-900+(W+1800)*p)
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.polygon([(off,0),(off+520,0),(off+520-700,H),(off-700,H)],fill=LIME+(255,))
    d.polygon([(off+540,0),(off+600,0),(off+600-700,H),(off+540-700,H)],fill=PEACH+(255,))
    im.alpha_composite(lay); return im

# ---------- phone + keyboard ----------
PW,PH=780,1040
KROWS=["QWERTYUIOP","ASDFGHJKL","ZXCVBNM"]
def keyboard(w,h,gray=0.0,shift=0.0,glow=None,pulse=0.0,hold_emoji=0.0):
    """Generic keyboard mockup. shift>0 compresses keys to the right (one-handed)."""
    im=Image.new("RGBA",(w,h),lerp(KBD,(176,180,172),gray)+(255,)); d=ImageDraw.Draw(im)
    pad=10; rh=(h-pad*5-40)//4; gap=10
    kx0=int(pad+shift*130); kw_all=w-pad-kx0
    keypos={}
    for r,row in enumerate(KROWS):
        cols=10; kw=(kw_all-gap*(cols-1))/cols
        indent=(cols-len(row))*(kw+gap)/2
        for c,ch in enumerate(row):
            x=kx0+indent+c*(kw+gap); y=pad+r*(rh+pad)
            fill=lerp(KEY,(190,194,186),gray)
            if glow==ch: fill=lerp(fill,LIME,pulse)
            d.rounded_rectangle((x,y,x+kw,y+rh),12,fill=fill)
            if gray<0.95:
                d.text((x+kw/2,y+rh/2),ch,font=rm(int(rh*0.48)),fill=lerp(INK,(176,180,172),gray),anchor="mm")
            keypos[ch]=(x+kw/2,y+rh/2)
    y=pad+3*(rh+pad); bw=(kw_all-gap*3)
    xs=[kx0, kx0+bw*0.14+gap, kx0+bw*0.28+gap*2, kx0+bw*0.80+gap*3]; ws=[bw*0.14,bw*0.14,bw*0.52,bw*0.20]
    labels=["123","emoji","space","return"]
    for x,ww,lab in zip(xs,ws,labels):
        fill=lerp((172,178,168),(160,164,156),gray) if lab!="space" else lerp(KEY,(190,194,186),gray)
        if lab=="emoji" and hold_emoji>0: fill=lerp(fill,PEACH,hold_emoji)
        d.rounded_rectangle((x,y,x+ww,y+rh),12,fill=fill)
        if gray<0.95:
            if lab=="emoji":
                cx,cy=x+ww/2,y+rh/2; r=rh*0.24
                d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=INK,width=4)
                d.ellipse((cx-r*0.45-4,cy-r*0.3-4,cx-r*0.45+4,cy-r*0.3+4),fill=INK); d.ellipse((cx+r*0.45-4,cy-r*0.3-4,cx+r*0.45+4,cy-r*0.3+4),fill=INK)
                d.arc((cx-r*0.55,cy-r*0.4,cx+r*0.55,cy+r*0.6),20,160,fill=INK,width=4)
            else:
                d.text((x+ww/2,y+rh/2),lab,font=rm(int(rh*0.36)),fill=INK,anchor="mm")
        keypos[lab]=(x+ww/2,y+rh/2)
    if shift>0.02:  # side handle for one-handed layout
        d.rounded_rectangle((pad,pad+rh,pad+int(shift*110),pad+rh*2+pad),16,fill=lerp(KBD,(196,200,192),1))
        d.text((pad+shift*55,pad+rh*1.5+pad/2),"‹",font=rb(60),fill=GREY,anchor="mm")
    return im,keypos

def finger(d,x,y,r=34,al=200,col=PEACH):
    d.ellipse((x-r-10,y-r-10,x+r+10,y+r+10),fill=col+(70,)); d.ellipse((x-r,y-r,x+r,y+r),fill=col+(al,))

def settings_rows(d,x0,y0,w,title,rows,hit,on,pulse,toggles=True):
    d.text((x0+30,y0+40),"‹",font=rb(50),fill=(10,122,255),anchor="lm")
    d.text((x0+w//2,y0+40),title,font=fit(title,rb,40,w-140),fill=INK,anchor="mm")
    RH=92; y=y0+100
    d.rounded_rectangle((x0+20,y,x0+w-20,y+RH*len(rows)),28,fill=(255,255,255))
    for r,(name,typ) in enumerate(rows):
        cy=y+r*RH+RH//2; h=r==hit
        if h:
            g=int(3*math.sin(pulse*9)) if pulse>0 else 0
            d.rounded_rectangle((x0+24-g,cy-RH//2+4-g,x0+w-24+g,cy+RH//2-4+g),24,fill=(238,255,214),outline=LIME if pulse>0 else (255,255,255),width=6)
        elif r: d.line([(x0+50,cy-RH//2),(x0+w-50,cy-RH//2)],fill=SEP,width=2)
        d.text((x0+56,cy),name,font=fit(name,rb if h else rm,36,w-260),fill=INK,anchor="lm")
        if typ=="toggle":
            s=on if h else 0.0
            sx=x0+w-150; d.rounded_rectangle((sx,cy-24,sx+90,cy+24),24,fill=lerp((214,214,210),GREEN,s))
            kx=sx+4+int(42*s); d.ellipse((kx,cy-20,kx+40,cy+20),fill=(255,255,255))
        elif typ=="nav":
            d.text((x0+w-56,cy),"›",font=rb(48),fill=(170,170,166),anchor="rm")
    return y+RH*len(rows)

def text_field(d,x0,y0,w,text,cursor_i=None,t=0,hl=None):
    d.rounded_rectangle((x0+20,y0,x0+w-20,y0+170),30,fill=(255,255,255))
    f=rm(44); x=x0+50; y=y0+85
    if hl:  # highlighted substring range
        a,b=hl; xa=x+tw(text[:a],f); xb=x+tw(text[:b],f); d.rounded_rectangle((xa-4,y-32,xb+4,y+32),8,fill=(238,255,214))
    d.text((x,y),text,font=f,fill=INK,anchor="lm")
    ci=len(text) if cursor_i is None else cursor_i
    cx=x+tw(text[:ci],f)
    if int(t*2.5)%2==0 or cursor_i is not None: d.rectangle((cx+2,y-30,cx+6,y+30),fill=(10,122,255))
    return cx

def phone(it,lt,dur,t):
    im=Image.new("RGBA",(PW,PH),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,PW-1,PH-1),80,fill=(16,20,18)); d.rounded_rectangle((16,16,PW-17,PH-17),66,fill=CREAM)
    d.rounded_rectangle((PW//2-90,34,PW//2+90,74),20,fill=(16,20,18))
    sw=PW-32; KH=430; ky=PH-17-KH
    scr=Image.new("RGBA",(sw,PH-32),CREAM+(255,)); sd=ImageDraw.Draw(scr)
    kind=it["kind"]; on=ease((lt-dur*0.45)/0.35); pulse=(lt-dur*0.45+0.3) if lt>dur*0.45-0.3 else 0
    gray=0; shift=0; glow=None; kp=0; hold=0; fingers=[]
    if kind=="haptic":
        settings_rows(sd,0,70,sw,"Keyboard Feedback",[("Sound","toggle"),("Haptic","toggle")],1,on,pulse)
        text_field(sd,0,400,sw,"hello"[:max(0,min(5,int((lt-dur*0.6)*6)))],t=t)
        if on>0.5:
            ph=(lt*6)%1; glow="HELLO"[int(lt*6)%5]; kp=1-ph
    elif kind=="onehand":
        text_field(sd,0,110,sw,"Typing with one hand",t=t)
        hold=ease((lt-0.6)/0.3)*(1 if lt<dur*0.6 else 0)
        shift=ease((lt-dur*0.55)/0.4)
        if 0.6<lt<dur*0.62: fingers.append(("emoji",0,0))
    elif kind=="undo":
        full="See you at 7 tonight"; junk=" xqzjv!!"
        tl=len(full)+int(len(junk)*min(1,lt/(dur*0.35)))
        gone=ease((lt-dur*0.5)/0.25)
        s=(full+junk)[:tl] if gone<0.5 else full
        text_field(sd,0,110,sw,s,t=t,hl=(len(full),len(s)) if (gone<0.5 and lt>dur*0.3) else None)
        if lt>dur*0.4:
            sx=int(sw*0.75-sw*0.45*ease((lt-dur*0.42)/0.3))
            for k in range(3): fingers.append(("free",sx+k*70,ky-32+200+(k%2)*30))
        if gone>0.5:
            pw=230; sd.rounded_rectangle((sw//2-pw//2,320,sw//2+pw//2,390),35,fill=INK); sd.text((sw//2,355),"Undo Typing",font=rb(30),fill=LIME,anchor="mm")
    elif kind=="textrep":
        if lt<dur*0.55:
            settings_rows(sd,0,70,sw,"Keyboard",[("Keyboards","nav"),("Text Replacement","nav"),("Auto-Correction","toggle"),("Predictive Text","toggle")],1,0,pulse if lt>dur*0.25 else 0)
        else:
            q=ease((lt-dur*0.55)/0.2)
            sd.text((sw//2,110),"Text Replacement",font=rb(40),fill=INK,anchor="mm"); sd.text((sw-50,110),"+",font=rb(56),fill=(10,122,255),anchor="mm")
            sd.rounded_rectangle((20,170,sw-20,320),28,fill=(255,255,255))
            sd.text((56,215),"Phrase",font=rm(28),fill=GREY,anchor="lm"); sd.text((220,215),"On my way!",font=rb(36),fill=INK,anchor="lm")
            sd.line([(50,245),(sw-50,245)],fill=SEP,width=2)
            sd.text((56,280),"Shortcut",font=rm(28),fill=GREY,anchor="lm"); sd.text((220,280),"omw",font=rb(36),fill=INK,anchor="lm")
            typed="omw"[:max(0,min(3,int((lt-dur*0.6)*7)))]
            shown="On my way!" if lt>dur*0.8 else typed
            text_field(sd,0,380,sw,shown,t=t,hl=(0,len(shown)) if lt>dur*0.8 else None)
            if q<1: sd.rectangle((0,150,sw,560),fill=CREAM+(int(255*(1-q)),))
    elif kind=="trackpad":
        msg="Meet me at the cafe at noon"
        gray=ease((lt-dur*0.3)/0.25)
        if gray>0.5:
            pos=int(len(msg)*(0.95-0.7*(0.5+0.5*math.sin((lt-dur*0.45)*2.2-1.57))))
        else: pos=len(msg)
        f=rm(40); sd.rounded_rectangle((20,110,sw-20,280),30,fill=(255,255,255))
        sd.text((50,195),msg,font=fit(msg,rm,40,sw-110),fill=INK,anchor="lm")
        ff=fit(msg,rm,40,sw-110); cx=50+tw(msg[:pos],ff)
        sd.rectangle((cx,160,cx+5,230),fill=(10,122,255))
        if gray>0.5:
            fx=int(sw*0.2+sw*0.6*(pos/len(msg))); fingers.append(("free",fx,ky-32+250))
        elif lt>dur*0.15: fingers.append(("space",0,0))
    kb,kpos=keyboard(sw,KH,gray=gray,shift=shift,glow=glow,pulse=kp,hold_emoji=hold)
    scr.alpha_composite(kb,(0,ky-16))
    sd=ImageDraw.Draw(scr)
    if kind=="onehand" and hold>0.5 and lt<dur*0.62:  # layout picker popup above emoji key
        ex,ey=kpos["emoji"]; px=int(ex-40); py=int(ky-16+ey-260)
        sd.rounded_rectangle((px,py,px+330,py+150),30,fill=(255,255,255),outline=SEP,width=3)
        for k in range(3):
            bx=px+30+k*100; sel=k==2 and lt>dur*0.45
            sd.rounded_rectangle((bx,py+35,bx+74,py+115),14,fill=LIME if sel else (236,236,230))
            off=[0,-14,14][k]; sd.rounded_rectangle((bx+16+off*0.6+(6 if k else 0),py+55,bx+58+off*0.6-(6 if k else 0),py+95),6,outline=INK,width=4)
    lay=Image.new("RGBA",scr.size,(0,0,0,0)); ld=ImageDraw.Draw(lay)
    for kind2,x,y in fingers:
        if kind2 in kpos: x,y=kpos[kind2]; y+=ky-16
        finger(ld,x,y)
    if kind=="haptic" and on>0.5 and glow:
        x,y=kpos[glow]; y+=ky-16; r=int(30+60*(1-kp))
        ld.ellipse((x-r,y-r,x+r,y+r),outline=LIME+(int(255*kp),),width=6)
    scr.alpha_composite(lay)
    m=Image.new("L",scr.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,sw-1,PH-33),66,fill=255)
    im.paste(scr,(16,16),m)
    return im

def terminal(im,path,prog,y0,t):
    """Mono typewriter path strip; wraps onto extra lines."""
    d=ImageDraw.Draw(im); f=mo(44); maxw=W-200
    full=" > ".join(path); nch=int(len(full)*prog)
    words=full.split(" "); lines=[""]
    for w_ in words:
        cand=(lines[-1]+" "+w_).strip()
        if tw(cand,f)>maxw and lines[-1]: lines.append(w_)
        else: lines[-1]=cand
    hgt=40+len(lines)*62
    d.rounded_rectangle((60,y0,W-60,y0+hgt),30,fill=(6,22,16))
    d.ellipse((90,y0+22,104,y0+36),fill=PEACH); d.ellipse((114,y0+22,128,y0+36),fill=LIME)
    left=nch; y=y0+60
    for ln in lines:
        part=ln[:max(0,left)]; left-=len(ln)+1
        x=100
        # color separators lime, words cream
        for tok in part.split(" "):
            col=LIME if tok==">" else CREAM
            d.text((x,y),tok,font=f,fill=col,anchor="lm"); x+=tw(tok+" ",f)
        if left<0 and part!=ln or (ln is lines[-1] and prog<1):
            if int(t*3)%2==0: d.rectangle((x-tw(" ",f)+4,y-24,x-tw(" ",f)+26,y+24),fill=LIME)
            if part!=ln: break
        y+=62
    return y0+hgt

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; im=background(t); d=ImageDraw.Draw(im)
    a=ease(lt/0.45)
    pill=f"TRICK {it['n']}/5"; pw=tw(pill,mo(40))+56
    d.rounded_rectangle((60,70,60+pw,134),32,fill=LIME); d.text((60+pw/2,102),pill,font=mo(40),fill=INK,anchor="mm")
    tf=fit(it["title"],ar,92,W-120)
    d.text((60+int((1-a)*-500),160),it["title"],font=tf,fill=CREAM,anchor="lt")
    d.text((62,290+int((1-a)*30)),it["tag"],font=rm(40),fill=PEACH,anchor="lt")
    ph=phone(it,lt,dur,t); z=0.98+0.02*(lt/dur)
    phs=ph.resize((int(PW*z),int(PH*z)),Image.LANCZOS)
    s_in=ease((lt-0.1)/0.5)
    im.alpha_composite(phs,((W-phs.width)//2,360+int((1-s_in)*120)))
    terminal(im,it["path"],min(1,max(0,(lt-0.3)/(dur*0.45))),1450,t)
    d=ImageDraw.Draw(im)
    for k in range(5):
        x=W//2-200+k*100; done=k<i or (k==i and lt>dur*0.6)
        d.rounded_rectangle((x-36,H-150,x+36,H-90),12,fill=LIME if done else (34,74,56))
        d.text((x,H-120),str(k+1),font=rb(34),fill=INK if done else (120,160,140),anchor="mm")
    d.text((W//2,H-48),"Mockup for illustration",font=rm(26),fill=(110,150,130),anchor="mm")
    return wipe(im,lt)

def hook_frame(lt,dur,t):
    im=background(t)
    kb,_=keyboard(W-160,430,glow="QWERTYUIOPASDFGHJKL"[int(t*8)%19],pulse=1.0)
    s_in=ease(lt/0.5); im.alpha_composite(kb,(80,1080+int((1-s_in)*200)))
    d=ImageDraw.Draw(im)
    a=back(lt/0.35)
    d.text((W//2,330),"5",font=ar(max(20,int(400*a))),fill=LIME,anchor="mm")
    d.text((W//2,600),"iPHONE KEYBOARD",font=fit("iPHONE KEYBOARD",ar,104,W-80),fill=CREAM,anchor="mm")
    d.text((W//2,730),"TRICKS",font=ar(130),fill=CREAM,anchor="mm")
    b=ease((lt-0.35)/0.4)
    if b>0:
        y=860+int((1-b)*40); txt="YOU'RE NOT USING"
        pw=tw(txt,ar(62))+80
        d.rounded_rectangle((W//2-pw/2,y,W//2+pw/2,y+110),55,fill=PEACH); d.text((W//2,y+56),txt,font=ar(62),fill=INK,anchor="mm")
    c=ease((lt-0.9)/0.4)
    if c>0: d.text((W//2,1620),"Stay for #5",font=mo(56),fill=LIME,anchor="mm")
    return im

def outro_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    d.text((W//2,200),"5 KEYBOARD",font=ar(110),fill=CREAM,anchor="mm")
    d.text((W//2,330),"TRICKS",font=ar(110),fill=LIME,anchor="mm")
    names=["Keyboard haptics","One-handed mode","Three-finger undo","Text Replacement","Space bar trackpad"]
    for k,nm in enumerate(names):
        y=460+k*124; a=ease((lt-k*0.12)/0.3)
        if a<=0: continue
        x0=80+int((1-a)*-300)
        d.rounded_rectangle((x0,y,x0+W-160,y+104),26,fill=(6,22,16))
        d.rounded_rectangle((x0+22,y+18,x0+90,y+86),14,fill=LIME); d.text((x0+56,y+52),str(k+1),font=rb(40),fill=INK,anchor="mm")
        d.text((x0+120,y+52),nm,font=rb(44),fill=CREAM,anchor="lm")
    b=back((lt-0.8)/0.45)
    if b>0.02:
        y0=1150; hgt=int(380*min(1.05,b))
        d.rounded_rectangle((70,y0+(380-hgt)//2,W-70,y0+(380+hgt)//2),50,fill=PEACH)
        if b>0.8:
            d.text((W//2,y0+120),"WHICH ONE DID",font=ar(80),fill=INK,anchor="mm")
            d.text((W//2,y0+220),"YOU NOT KNOW?",font=ar(80),fill=INK,anchor="mm")
            d.text((W//2,y0+310),"Comment below",font=rb(46),fill=(90,40,20),anchor="mm")
    return im

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st; kind=segs[k][0]
    if kind=="hook": im=hook_frame(lt,dur,t)
    elif kind=="outro": im=wipe(outro_frame(lt,dur,t),lt)
    else: im=item_frame(k-1,lt,dur,t)
    return im.convert("RGB")

def thumb():
    im=background(1.0)
    kb,kp=keyboard(W-160,430,gray=0.0,glow=None)
    d0=ImageDraw.Draw(kb); x,y=kp["space"]; d0.rounded_rectangle((x-150,y-40,x+150,y+40),12,outline=LIME,width=8)
    im.alpha_composite(kb,(80,1120))
    d=ImageDraw.Draw(im)
    d.text((W//2,300),"5",font=ar(400),fill=LIME,anchor="mm")
    d.text((W//2,580),"iPHONE",font=ar(150),fill=CREAM,anchor="mm")
    d.text((W//2,740),"KEYBOARD TRICKS",font=fit("KEYBOARD TRICKS",ar,110,W-80),fill=CREAM,anchor="mm")
    d.rounded_rectangle((150,860,W-150,990),65,fill=PEACH); d.text((W//2,926),"YOU'RE NOT USING",font=fit("YOU'RE NOT USING",ar,66,W-360),fill=INK,anchor="mm")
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
