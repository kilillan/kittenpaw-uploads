import os, sys, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
# Top5tech: 5 iPhone Photos tricks. "Sunset darkroom": warm plum-charcoal + peach + hot pink + teal.
# Archivo Black headlines, Poppins body. Layout: giant number + title on top, breadcrumb chips (they wrap and light up
# as the finger moves), big centred phone below. Transition: film-leader wipe (pink panel sliding left). Music: marimba
# pluck pentatonic + soft sine pad. Voice am_michael.
B="/home/claude/tts"; O=f"{B}/top5_photos"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1080,1920,30,24000
ARB="/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
POPB="/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
POPM="/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
_fc={}
def _f(p,s):
    if (p,s) not in _fc: _fc[(p,s)]=ImageFont.truetype(p,s)
    return _fc[(p,s)]
def ar(s): return _f(ARB,s)
def pb(s): return _f(POPB,s)
def pm(s): return _f(POPM,s)
BG0=(22,12,30); BG1=(74,26,52); PEACH=(255,176,116); PINK=(255,84,140); TEAL=(70,224,206); CREAM=(255,244,230)
INK=(34,20,38); GREY=(150,138,156); LIGHT=(236,230,238); BLUE=(10,122,255)

ITEMS=[
 dict(n=5,title="MERGE DUPLICATES",tag="Clean up double shots",kind="dup",
  path=["Photos","Collections","Utilities","Duplicates","Merge"],
  say="Five. Open Collections, then Utilities, then Duplicates. Tap Merge, and doubles become one."),
 dict(n=4,title="COPY YOUR EDITS",tag="One look, many photos",kind="copy",
  path=["Open edited photo","More","Copy Edits","Select photos","More","Paste Edits"],
  say="Four. Tap More, then Copy Edits. Select other photos, tap More, then Paste Edits. Same look, one tap."),
 dict(n=3,title="LIFT THE SUBJECT",tag="Cut it out instantly",kind="lift",
  path=["Touch and hold the subject","Copy, Add Sticker or Share"],
  say="Three. Touch and hold the subject of a photo. Then copy it, add a sticker, or share it."),
 dict(n=2,title="HIDE A PHOTO",tag="Locked behind Face ID",kind="hide",
  path=["Touch and hold a photo","Hide"],
  say="Two. Touch and hold a photo, then tap Hide. It goes to a Hidden album that needs Face ID."),
 dict(n=1,title="UNDELETE PHOTOS",tag="30 days to change your mind",kind="trash",
  path=["Collections","Utilities","Recently Deleted","View Album","Recover"],
  say="And one. Deleted by mistake? Open Utilities, Recently Deleted, unlock it, and tap Recover. You get thirty days."),
]
HOOK_SAY="Five iPhone Photos tricks you never found. Number one saves a picture you thought was gone."
OUT_SAY="Which one did you not know? Comment below, and grab the full guide on our blog."
URL="kittenpawtutorials.com/en/iphone-photos-tricks"

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
VOICE="am_michael"
def say(t):
    a,_=K.create(t,voice=VOICE,speed=1.2,lang="en-us"); return a
segs=[("hook",None,say(HOOK_SAY),0.05,0.3)]
for it in ITEMS: segs.append(("item",it,say(it["say"]),0.2,0.35))
segs.append(("outro",None,say(OUT_SAY),0.25,2.6))
aud=[];bounds=[];t=0
for kind,it,a,lead,tail in segs:
    s=np.concatenate([np.zeros(int(lead*SR)),a,np.zeros(int(tail*SR))]); aud.append(s)
    d=len(s)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); tt=np.arange(len(v))/SR
mus=np.zeros_like(v)
PENT=[261.63,293.66,329.63,392.0,440.0,523.25,587.33,659.25]
rng=np.random.default_rng(7); spb=60/104
pat=[0,2,4,2,5,4,2,3]
for i in range(int(TOT/(spb/2))+1):
    a0=int(i*spb/2*SR)
    if a0>=len(v): break
    f=PENT[(pat[i%8]+(i//16)%3)%8]; n=int(0.5*SR); x=np.arange(n)/SR
    note=(np.sin(2*np.pi*f*x)+0.4*np.sin(2*np.pi*f*4*x)*np.exp(-x*20))*np.exp(-x*7)*0.5
    a1=min(len(v),a0+n); mus[a0:a1]+=note[:a1-a0]
for i in range(int(TOT/(spb*4))+1):
    a0=int(i*spb*4*SR); n=int(spb*4*SR)+int(0.5*SR); x=np.arange(n)/SR
    f0=[130.81,110.0,98.0,110.0][i%4]; pad=np.sin(2*np.pi*f0*x)*0.5+np.sin(2*np.pi*f0*1.5*x)*0.25
    pad*=np.minimum(1,x/0.4)*np.minimum(1,(x[-1]-x)/0.5)
    a1=min(len(v),a0+n)
    if a0<len(v): mus[a0:a1]+=pad[:a1-a0]*0.35
mus*=10**(-23/20)
fx=np.zeros_like(v)
for st,_ in bounds[1:]:
    m=int(0.4*SR); xx=np.arange(m)/SR; i0=int(max(0,st-0.05)*SR)
    nz=rng.normal(0,1,m)*np.sin(np.pi*np.minimum(1,xx/0.4))*0.09
    nz=np.convolve(nz,np.ones(8)/8,mode="same"); e=min(len(fx)-i0,m); fx[i0:i0+e]+=nz[:e]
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
def gray(c,g):
    l=int(.3*c[0]+.59*c[1]+.11*c[2]); return lerp((l,l,l),c,g)

base=Image.new("RGB",(W,H)); bd=ImageDraw.Draw(base)
for y in range(H): bd.line([(0,y),(W,y)],fill=lerp(BG0,BG1,(y/H)**1.2))
base=base.convert("RGBA")
def background(t):
    im=base.copy(); lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    # drifting light-leak blobs + film perforations down both edges
    for k,(cx,cy,r,col) in enumerate([(160,1700,420,PINK),(940,260,360,PEACH),(900,1300,300,TEAL)]):
        ox=int(40*math.sin(t*0.5+k*2)); oy=int(30*math.cos(t*0.4+k))
        for j in range(5):
            rr=r-j*60; d.ellipse((cx+ox-rr,cy+oy-rr,cx+ox+rr,cy+oy+rr),fill=col+(9,))
    off=int((t*60)%80)
    for y in range(-80,H+80,80):
        for x in (14,W-38):
            d.rounded_rectangle((x,y+off,x+24,y+off+40),8,fill=(255,255,255,22))
    im.alpha_composite(lay); return im

def wipe(im,lt):
    if lt>0.5: return im
    p=ease(lt/0.5); x0=int(-p*(W+260))
    lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.rectangle((x0,0,x0+W,H),fill=PINK+(255,)); d.rectangle((x0+W,0,x0+W+60,H),fill=PEACH+(255,)); d.rectangle((x0+W+60,0,x0+W+90,H),fill=CREAM+(255,))
    for y in range(40,H,120): d.rounded_rectangle((x0+W-120,y,x0+W-70,y+70),14,fill=BG0+(255,))
    im.alpha_composite(lay); return im

PALS=[((255,170,110),(255,214,160),(255,246,200),(78,120,98),(46,84,80)),
      ((120,170,255),(210,230,255),(255,244,190),(90,150,90),(54,108,70)),
      ((255,120,150),(255,190,170),(255,236,170),(110,70,120),(70,40,96)),
      ((90,200,200),(190,240,230),(255,250,210),(60,130,120),(34,90,96)),
      ((250,200,90),(255,226,150),(255,255,230),(150,110,70),(104,70,56)),
      ((160,130,255),(220,200,255),(255,240,230),(80,70,150),(50,44,110))]
def rmask(w,h,r):
    m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255); return m
def tile(dst,x,y,w,h,pi,grade=1.0,r=22):
    p=PALS[pi%len(PALS)]; im=Image.new("RGBA",(w,h)); d=ImageDraw.Draw(im)
    for yy in range(h): d.line([(0,yy),(w,yy)],fill=gray(lerp(p[0],p[1],yy/h),grade))
    d.ellipse((w*0.62,h*0.16,w*0.62+w*0.2,h*0.16+w*0.2),fill=gray(p[2],grade))
    d.polygon([(0,h),(0,h*0.66),(w*0.35,h*0.5),(w*0.7,h*0.74),(w,h*0.6),(w,h)],fill=gray(p[3],grade))
    d.polygon([(0,h),(0,h*0.84),(w*0.45,h*0.7),(w,h*0.88),(w,h)],fill=gray(p[4],grade))
    dst.paste(im,(int(x),int(y)),rmask(w,h,r))

PW,PH=640,1160; SW,SH=PW-32,PH-32; PX,PY=(W-PW)//2,640
def finger(d,x,y,r=32,al=210,col=PINK,ring=0.0):
    d.ellipse((x-r-12,y-r-12,x+r+12,y+r+12),fill=col+(60,)); d.ellipse((x-r,y-r,x+r,y+r),fill=col+(al,))
    if ring>0:
        rr=int(r+14+70*ring); d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=col+(int(200*(1-ring)),),width=6)
def popup(d,x,y,w,rows,hi=-1,hv=0.0,rh=84,dim=()):
    x=max(14,min(x,SW-w-20)); hgt=rh*len(rows)
    d.rounded_rectangle((x+6,y+10,x+w+6,y+hgt+10),28,fill=(0,0,30,70))
    d.rounded_rectangle((x,y,x+w,y+hgt),28,fill=(255,255,255),outline=(206,200,214),width=3)
    for r,txt in enumerate(rows):
        cy=y+r*rh+rh//2
        if r==hi and hv>0: d.rounded_rectangle((x+10,cy-rh//2+6,x+w-10,cy+rh//2-6),20,fill=lerp((255,255,255),(255,224,196),hv))
        elif r: d.line([(x+28,cy-rh//2),(x+w-28,cy-rh//2)],fill=LIGHT,width=2)
        d.text((x+28,cy),txt,font=fit(txt,pb,32,w-60),fill=GREY if r in dim else INK,anchor="lm")
    return hgt
def topbar(d,title,right=None):
    d.text((SW//2,86),title,font=pb(36),fill=INK,anchor="mm")
    if right: d.text((SW-36,86),right,font=pb(32),fill=BLUE,anchor="rm")
def dots(d,x,y,col=BLUE):
    d.ellipse((x-34,y-34,x+34,y+34),outline=col,width=4)
    for j in range(3): d.ellipse((x-16+j*16,y-4,x-8+j*16,y+4),fill=col)
def lock(d,x,y,s=1.0,col=GREY):
    d.rounded_rectangle((x-18*s,y-2*s,x+18*s,y+24*s),6*s,fill=col)
    d.arc((x-12*s,y-24*s,x+12*s,y+8*s),180,360,fill=col,width=int(5*s))

def list_screen(d,rows,sel,sv,t_title="Utilities",badge=None,locked=()):
    topbar(d,t_title)
    for r,txt in enumerate(rows):
        y=170+r*130
        d.rounded_rectangle((26,y,SW-26,y+112),30,fill=(255,255,255))
        if r==sel and sv>0: d.rounded_rectangle((26,y,SW-26,y+112),30,fill=lerp((255,255,255),(255,226,200),sv),outline=PINK,width=4)
        d.rounded_rectangle((52,y+26,112,y+86),14,fill=lerp(PEACH,TEAL,(r%3)/2))
        d.text((136,y+56),txt,font=pb(34),fill=INK,anchor="lm")
        if r in locked: lock(d,SW-90,y+48,0.9)
        elif badge and r==badge[0]: d.ellipse((SW-120,y+28,SW-60,y+88),fill=PINK); d.text((SW-90,y+58),badge[1],font=pb(30),fill=CREAM,anchor="mm")
    return 170,130

def phone(it,lt,dur,t):
    im=Image.new("RGBA",(PW,PH),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,PW-1,PH-1),88,fill=(10,8,20)); d.rounded_rectangle((16,16,PW-17,PH-17),72,fill=(244,240,246))
    d.rounded_rectangle((PW//2-80,36,PW//2+80,72),18,fill=(10,8,20))
    scr=Image.new("RGBA",(SW,SH),(244,240,246,255)); sd=ImageDraw.Draw(scr)
    lay=Image.new("RGBA",(SW,SH),(0,0,0,0)); ld=ImageDraw.Draw(lay)
    p=lt/dur; q=lambda a,b: ease((p-a)/(b-a)); kind=it["kind"]
    if kind=="dup":
        if p<0.36:
            rows=["Imports","Duplicates","Hidden","Recently Deleted"]; list_screen(sd,rows,1,q(0.18,0.26),badge=(1,"2"),locked=(2,3))
            if 0.08<p<0.34: finger(ld,SW//2+60,170+130+56,ring=q(0.1,0.3) if p<0.3 else 0)
        else:
            topbar(sd,"Duplicates","Select")
            sd.rounded_rectangle((26,170,SW-26,700),34,fill=(255,255,255))
            mv=q(0.58,0.74)
            gw=250; ax=70+int(mv*(SW//2-gw//2-70)); bx=SW-70-gw-int(mv*(SW-70-gw-(SW//2-gw//2)))
            tile(scr,ax,230,gw,330,0); tile(scr,bx,230,gw,330,0)
            sd.text((ax+gw//2,610),"Duplicate" if mv<0.9 else "",font=pm(28),fill=GREY,anchor="mm")
            if mv>=0.95: sd.text((SW//2,610),"1 photo",font=pb(32),fill=INK,anchor="mm")
            bw=ease((p-0.45)/0.1)
            if bw>0 and mv<0.9:
                sd.rounded_rectangle((SW-190,720,SW-40,792),36,fill=PINK if q(0.5,0.56)<0.5 else (230,60,120)); sd.text((SW-115,756),"Merge",font=pb(32),fill=CREAM,anchor="mm")
            if q(0.76,0.8)>0:
                done=q(0.86,0.94)
                sd.rounded_rectangle((60,820,SW-60,940),34,fill=INK+(int(240*q(0.76,0.82)),)); sd.text((SW//2,880),"Merged!" if done>0.5 else "Merge 2 Items",font=pb(40),fill=TEAL,anchor="mm")
            if 0.4<p<0.58: finger(ld,SW-115,756,ring=q(0.46,0.58))
            if 0.74<p<0.86: finger(ld,SW//2,880,ring=q(0.76,0.86))
    elif kind=="copy":
        if p<0.42:
            tile(scr,40,150,SW-80,620,2,1.0,30); topbar(sd,"Edited photo")
            dots(sd,SW-70,86)
            if 0.1<p<0.26: finger(ld,SW-70,86,ring=q(0.12,0.26))
            m=q(0.22,0.3)*(1-q(0.38,0.42))
            if m>0: popup(sd,SW-420,130,380,["Copy Edits","Paste Edits","Revert"],0,q(0.3,0.36),dim=(1,))
            if 0.26<p<0.4: finger(ld,SW-200,172,ring=q(0.3,0.4))
        else:
            topbar(sd,"3 Selected","Cancel")
            gr=q(0.78,0.92)
            for k in range(3):
                tile(scr,36+k*188,170+0,172,260,[2,2,2][k],1.0-0.85*(1-gr)+0.0,18)
                sd.ellipse((36+k*188+120,170+200,36+k*188+160,170+240),fill=BLUE); sd.text((36+k*188+140,170+220),"✓",font=pb(26),fill=CREAM,anchor="mm")
            for k in range(3): tile(scr,36+k*188,470,172,260,[0,1,3][k],1.0-0.85*(1-gr),18)
            dots(sd,SW-70,SH-80)
            m=q(0.58,0.64)*(1-q(0.76,0.8))
            if m>0: popup(sd,SW-420,SH-80-34-252,380,["Copy Edits","Paste Edits","Revert"],1,q(0.68,0.74),dim=(0,))
            if 0.44<p<0.58: finger(ld,SW-70,SH-80,ring=q(0.46,0.58))
            elif 0.62<p<0.78: finger(ld,SW-200,SH-80-34-252+84+42,ring=q(0.66,0.78))
    elif kind=="lift":
        tile(scr,40,150,SW-80,780,3,1.0,30); topbar(sd,"Photo")
        # subject: potted plant (generic)
        cx,cy=SW//2,620; hold=q(0.1,0.4); up=q(0.5,0.62)
        oy=-int(40*up); sc=1+0.06*up
        def subject(dd,ox,oy2,fill_pot,fill_leaf,outline=None,wd=0):
            pot=[(cx-80+ox,cy+oy2+60),(cx+80+ox,cy+oy2+60),(cx+60+ox,cy+oy2+200),(cx-60+ox,cy+oy2+200)]
            dd.polygon(pot,fill=fill_pot,outline=outline,width=wd) if outline is None else None
            for ang,ln in ((-50,150),(-15,190),(20,170),(55,130)):
                a=math.radians(ang-90); ex=cx+ox+int(math.cos(a)*ln); ey=cy+oy2+60+int(math.sin(a)*ln)
                dd.line([(cx+ox,cy+oy2+60),(ex,ey)],fill=fill_leaf,width=26)
                dd.ellipse((ex-34,ey-34,ex+34,ey+34),fill=fill_leaf)
        if up>0:
            sh=Image.new("RGBA",(SW,SH),(0,0,0,0)); subject(ImageDraw.Draw(sh),0,oy+28,(0,0,0,70),(0,0,0,70)); lay.alpha_composite(sh)
        if hold>0 and p<0.7:
            pulse=0.5+0.5*math.sin(t*9)
            glow=Image.new("RGBA",(SW,SH),(0,0,0,0)); gd=ImageDraw.Draw(glow)
            subject(gd,0,oy,(255,255,255,int(90*hold)),(255,255,255,int(90*hold)))
            for k in range(1,4):
                gd.line([],fill=None)
            lay.alpha_composite(glow)
        subject(sd,0,oy,(196,98,76),(40,150,84))
        if hold>0 and p<0.7:
            # white shiny outline: draw slightly bigger white strokes behind via offset copies
            ol=Image.new("RGBA",(SW,SH),(0,0,0,0)); od=ImageDraw.Draw(ol)
            for dx,dy in ((-5,0),(5,0),(0,-5),(0,5),(-4,-4),(4,4),(-4,4),(4,-4)):
                subject(od,dx,oy+dy,(255,255,255,int(210*hold*(0.6+0.4*pulse))),(255,255,255,int(210*hold*(0.6+0.4*pulse))))
            scr.alpha_composite(ol); subject(sd,0,oy,(196,98,76),(40,150,84))
        if up>0.2:
            popup(sd,SW//2-190,cy+260,380,["Copy","Add Sticker","Share"],0,q(0.74,0.84),rh=78)
        if 0.08<p<0.5: finger(ld,cx,cy+120,ring=q(0.1,0.4) if p<0.4 else 0)
        elif 0.7<p<0.86: finger(ld,SW//2,cy+260+39,ring=q(0.72,0.86))
    elif kind=="hide":
        topbar(sd,"Recents")
        pos=[(36,150),(36+190,150),(36+380,150),(36,150+270),(36+190,150+270),(36+380,150+270)]
        gone=q(0.58,0.7)
        for k in range(6):
            x,y=pos[k]
            if k==0 and gone>0: continue
            tile(scr,x,y,172,250,[0,1,2,3,4,5][k],1.0,18)
        if 0.5<p<0.7:
            pass
        m=q(0.2,0.3)*(1-q(0.52,0.56))
        if m>0: popup(sd,70,150+210,330,["Copy","Share","Hide","Delete"],2,q(0.38,0.46),rh=76)
        if q(0.5,0.58)>0 and p<0.7:
            sd.rounded_rectangle((50,830,SW-50,950),34,fill=INK+(int(240*q(0.5,0.56)),)); sd.text((SW//2,890),"Hide Photo",font=pb(40),fill=PINK,anchor="mm")
        if p>=0.72:
            h=q(0.72,0.84)
            sd.rounded_rectangle((26,int(1000-h*150),SW-26,int(1000-h*150)+112),30,fill=(255,255,255),outline=TEAL,width=4)
            sd.text((136,int(1000-h*150)+56),"Hidden",font=pb(34),fill=INK,anchor="lm")
            sd.rounded_rectangle((52,int(1000-h*150)+26,112,int(1000-h*150)+86),14,fill=TEAL); lock(sd,SW-90,int(1000-h*150)+48,0.9)
            sd.text((SW//2,int(1000-h*150)+150),"Face ID or Touch ID to open",font=pm(28),fill=GREY,anchor="mm")
        if 0.08<p<0.34: finger(ld,36+86,150+125,ring=q(0.1,0.3) if p<0.3 else 0)
        elif 0.36<p<0.5: finger(ld,70+120,150+210+76*2+38,ring=q(0.4,0.5))
        elif 0.5<p<0.6: finger(ld,SW//2,890,ring=q(0.5,0.6))
    elif kind=="trash":
        if p<0.3:
            rows=["Imports","Hidden","Recently Deleted"]; list_screen(sd,rows,2,q(0.14,0.22),locked=(1,2))
            if 0.06<p<0.28: finger(ld,SW//2+60,170+260+56,ring=q(0.08,0.26))
        elif p<0.52:
            topbar(sd,"Recently Deleted")
            sd.rounded_rectangle((60,330,SW-60,760),40,fill=(255,255,255))
            pul=0.5+0.5*math.sin(t*8)
            cx,cy=SW//2,500
            for sx,sy in ((-1,-1),(1,-1),(-1,1),(1,1)):
                sd.line([(cx+sx*70,cy+sy*40),(cx+sx*70,cy+sy*70)],fill=TEAL,width=8); sd.line([(cx+sx*70,cy+sy*70),(cx+sx*40,cy+sy*70)],fill=TEAL,width=8)
            sd.ellipse((cx-24,cy-22,cx-12,cy-10),fill=INK); sd.ellipse((cx+12,cy-22,cx+24,cy-10),fill=INK); sd.arc((cx-22,cy-4,cx+22,cy+24),20,160,fill=INK,width=5)
            sd.text((SW//2,640),"Face ID" if p<0.46 else "Unlocked",font=pb(36),fill=INK,anchor="mm")
            sd.rounded_rectangle((SW//2-200,690,SW//2+200,744),27,fill=(255,255,255,0))
        else:
            topbar(sd,"Recently Deleted","Select")
            for k in range(6):
                x=36+(k%3)*190; y=150+(k//3)*290
                tile(scr,x,y,172,250,[1,3,2,0,4,5][k],1.0,18)
                sd.rounded_rectangle((x+8,y+196,x+164,y+240),16,fill=(0,0,0,150) if False else INK)
                sd.text((x+86,y+218),f"{30-k*3-1} days",font=pm(24),fill=CREAM,anchor="mm")
            rv=q(0.74,0.84)
            sd.rounded_rectangle((60,860,SW-60,990),36,fill=INK+(int(240*rv),)); sd.text((SW//2,925),"Recover" if rv>0.3 else "",font=pb(44),fill=TEAL,anchor="mm")
            if q(0.88,1.0)>0: sd.text((SW//2,1040),"Back in your library",font=pb(32),fill=PINK,anchor="mm")
            if 0.56<p<0.74: finger(ld,36+86,150+125,ring=q(0.58,0.72))
            elif 0.76<p<0.9: finger(ld,SW//2,925,ring=q(0.78,0.9))
    scr.alpha_composite(lay)
    im.paste(scr,(16,16),rmask(SW,SH,64)); return im

def chips(d,path,reveal,y0):
    x=60; y=y0; hgt=76
    for k,txt in enumerate(path):
        f=pb(34); w=int(tw(txt,f))+52
        if x+w>W-60 and x>60: x=60; y+=hgt+14
        on=reveal>k
        last=(k==len(path)-1)
        if on:
            col=PINK if k==reveal-1 else (66,36,70)
            d.rounded_rectangle((x,y,x+w,y+hgt),38,fill=col,outline=PEACH if col==PINK else (110,70,110),width=3)
            d.text((x+w/2,y+hgt/2),txt,font=f,fill=CREAM,anchor="mm")
        else:
            d.rounded_rectangle((x,y,x+w,y+hgt),38,outline=(90,60,96),width=3)
            d.text((x+w/2,y+hgt/2),txt,font=f,fill=(120,92,126),anchor="mm")
        x+=w
        if not last:
            d.text((x+16,y+hgt/2),"›",font=pb(40),fill=PEACH,anchor="mm"); x+=32
    return y+hgt

def item_frame(i,lt,dur,t):
    it=ITEMS[i]; im=background(t); d=ImageDraw.Draw(im)
    a=back(lt/0.5)
    d.text((50,40),str(it["n"]),font=ar(max(20,int(400*a))),fill=PINK,anchor="lt")
    tl=it["title"].split(" "); two=[" ".join(tl[:1]),(" ".join(tl[1:]))] if len(tl)>1 else [it["title"],""]
    b=ease((lt-0.15)/0.4); ox=int((1-b)*400)
    d.text((400+ox,125),two[0],font=fit(two[0],ar,110,W-440),fill=CREAM,anchor="lm")
    d.text((400+ox,250),two[1],font=fit(two[1],ar,110,W-440),fill=PEACH,anchor="lm")
    d.text((404+ox,350),it["tag"],font=pm(36),fill=(210,190,210),anchor="lm")
    n=len(it["path"]); rv=min(n,int(max(0,(lt-0.5)/(dur*0.7))*n)+1) if lt>0.5 else 0
    chips(d,it["path"],rv,470)
    ph=phone(it,lt,dur,t); off=int(10*math.sin(t*1.6)); im.alpha_composite(ph,(PX,PY+off))
    d.text((W//2,1850),"Mockup for illustration",font=pm(26),fill=(150,120,150),anchor="mm")
    return wipe(im,lt)

def hook_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    a=back(lt/0.45)
    d.text((W//2,330),"5",font=ar(max(20,int(640*a))),fill=PINK,anchor="mm")
    d.text((W//2,700),"iPHONE",font=ar(170),fill=CREAM,anchor="mm")
    d.text((W//2,880),"PHOTOS",font=ar(200),fill=PEACH,anchor="mm")
    b=ease((lt-0.3)/0.4)
    if b>0:
        y=1030+int((1-b)*50); txt="YOU NEVER FOUND"; pw=tw(txt,ar(70))+90
        d.rounded_rectangle((W//2-pw/2,y,W//2+pw/2,y+120),60,fill=TEAL); d.text((W//2,y+62),txt,font=ar(70),fill=INK,anchor="mm")
    c=ease((lt-0.6)/0.5)
    if c>0:
        for k in range(5):
            x=90+k*190; yy=1260+int((1-c)*140)+int(10*math.sin(t*2+k)); im2=Image.new("RGBA",(170,230))
            frame=Image.new("RGBA",(176,236),(250,244,238,255)); tile(frame,8,8,160,200,k,1.0,10)
            fr=frame.rotate((k-2)*5,expand=True,resample=Image.BICUBIC); im.alpha_composite(fr,(x-10,yy))
        d.text((W//2,1640),"Number 1 can save a lost photo",font=fit("Number 1 can save a lost photo",pb,50,W-100),fill=PEACH,anchor="mm")
    return wipe(im,lt)

def outro_frame(lt,dur,t):
    im=background(t); d=ImageDraw.Draw(im)
    d.text((W//2,150),"5 PHOTOS TRICKS",font=fit("5 PHOTOS TRICKS",ar,120,W-100),fill=CREAM,anchor="mm")
    names=["Merge duplicates","Copy your edits","Lift the subject","Hide a photo","Undelete photos"]; nums=[5,4,3,2,1]
    for k,nm in enumerate(names):
        y=250+k*104; a=ease((lt-k*0.1)/0.3)
        if a<=0: continue
        x0=70-int((1-a)*500)
        d.rounded_rectangle((x0,y,x0+W-140,y+88),26,fill=(52,28,58),outline=(100,64,104),width=3)
        d.rounded_rectangle((x0+16,y+13,x0+78,y+75),16,fill=PINK); d.text((x0+47,y+44),str(nums[k]),font=ar(40),fill=CREAM,anchor="mm")
        d.text((x0+102,y+44),nm,font=pb(40),fill=CREAM,anchor="lm")
    b=back((lt-0.5)/0.45)
    if b>0.02:
        y0=800; hgt=int(240*min(1.05,b))
        d.rounded_rectangle((70,y0+(240-hgt)//2,W-70,y0+(240+hgt)//2),46,fill=TEAL)
        if b>0.8:
            d.text((W//2,y0+80),"WHICH ONE DID YOU",font=ar(70),fill=INK,anchor="mm")
            d.text((W//2,y0+164),"NOT KNOW? COMMENT BELOW",font=fit("NOT KNOW? COMMENT BELOW",ar,58,W-200),fill=PINK,anchor="mm")
    u=ease((lt-1.0)/0.5)
    if u>0:
        y0=1130+int((1-u)*60)
        d.rounded_rectangle((50,y0,W-50,y0+400),44,fill=CREAM)
        d.text((W//2,y0+85),"Full guide:",font=ar(84),fill=INK,anchor="mm")
        d.text((W//2,y0+205),URL,font=fit(URL,pb,48,W-170),fill=(200,40,100),anchor="mm")
        d.text((W//2,y0+310),"every step, on our blog",font=pm(40),fill=GREY,anchor="mm")
    return wipe(im,lt)

def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st; kind=segs[k][0]
    if kind=="hook": im=hook_frame(lt,dur,t)
    elif kind=="outro": im=outro_frame(lt,dur,t)
    else: im=item_frame(k-1,lt,dur,t)
    return im.convert("RGB")

def thumb():
    im=background(1.0); d=ImageDraw.Draw(im)
    ph=phone(ITEMS[2],3.4,5.0,1.0); phs=ph.resize((int(PW*0.66),int(PH*0.66)),Image.LANCZOS); im.alpha_composite(phs,(W-phs.width-8,820))
    d.text((50,40),"5",font=ar(720),fill=PINK,anchor="lt")
    d.text((60,820),"iPHONE",font=ar(118),fill=CREAM,anchor="lt")
    d.text((60,950),"PHOTOS",font=ar(118),fill=PEACH,anchor="lt")
    d.text((60,1080),"TRICKS",font=ar(118),fill=CREAM,anchor="lt")
    d.rounded_rectangle((50,1320,520,1440),60,fill=TEAL); d.text((285,1380),"YOU MISSED",font=ar(60),fill=INK,anchor="mm")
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
