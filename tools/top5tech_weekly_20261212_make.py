import os, sys, math, json, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech WEEKLY long-form (16:9, 1920x1080, 30 fps): "15 iPhone Tricks From This Week" (week ending 2026-12-12).
# Tips come from the week's Shorts guides: keyboard, photos, messages, battery, safari. Best performers first,
# Send Later (the top tip of the best Short) saved for last. No intro: tip 1 is on screen from frame 0.
# Look: "night glass". Near-black navy field with big soft colour glows that change with the feature area
# (keyboard violet, photos amber, messages green, battery lime, safari blue), drifting rounded app-tile outlines,
# Poppins Bold headlines + Inter UI. Layout: left column = number badge, title, menu path chips that light up
# step by step (last step filled), why line, spoken-word captions; right = large generic phone acting the tip out.
# 15-segment progress bar on top. Cut: a colour block wipes off to the right. Music: slow pad + plucked arpeggio
# in D, 92 bpm, about 11 dB under the voice. Voice af_heart.
B="/home/claude/tts"; O=f"{B}/top5_weekly_20261212"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1920,1080,30,24000
GF="/usr/share/fonts/truetype/google-fonts"; IT="/usr/share/fonts/opentype/inter"
_fc={}
def _f(p,s):
    k=(p,s)
    if k not in _fc: _fc[k]=ImageFont.truetype(p,s)
    return _fc[k]
def pb(s): return _f(f"{GF}/Poppins-Bold.ttf",s)
def pm(s): return _f(f"{GF}/Poppins-Medium.ttf",s)
def ib(s): return _f(f"{IT}/Inter-Bold.otf",s)
def isb(s): return _f(f"{IT}/Inter-SemiBold.otf",s)
def im_(s): return _f(f"{IT}/Inter-Medium.otf",s)
def ir(s): return _f(f"{IT}/Inter-Regular.otf",s)

NIGHT=(13,15,28); WHITE=(255,255,255); INK=(22,24,38); GREY=(142,146,166); SOFT=(206,210,226)
FING=(255,92,82); BUB=(10,122,255); GBUB=(232,232,238); LINE=(226,226,234); CARD=(244,244,249); YEL=(255,224,102)
CATS={"Keyboard":(150,140,255),"Photos":(255,190,70),"Messages":(70,214,120),"Battery":(196,232,76),"Safari":(84,176,255)}

TIPS=[
 dict(cat="Keyboard",kind="track",title=["Space bar","trackpad"],short="Space bar trackpad",
  path=["Touch and hold the Space bar","Keys go blank","Slide to move the cursor"],
  chap="touch and hold the Space bar › slide",
  why="Drop the cursor exactly where the typo is",note="Works anywhere you can type",clicks=[0.2,0.82],
  say=["Fifteen iPhone tricks from this week. One.","Your space bar is a hidden trackpad.","Touch and hold it until the keys go blank,","then slide your thumb.","The cursor lands exactly where you want it."]),
 dict(cat="Photos",kind="photorec",title=["Recover deleted","photos"],short="Recover deleted photos",
  path=["Photos","Collections","Utilities","Recently Deleted","View Album","Recover"],
  chap="Photos › Collections › Utilities › Recently Deleted › View Album › Recover",
  why="A slip of the thumb is not permanent",note="Kept for 30 days, then deleted for good",clicks=[0.2,0.52,0.68],
  say=["Two. Deleted the wrong photo?","Open Photos, tap Collections,","and under Utilities open Recently Deleted.","Tap View Album, pick the photo, and tap Recover.","You have thirty days."]),
 dict(cat="Messages",kind="unsend",title=["Unsend","a text"],short="Undo Send",
  path=["Touch and hold the message","Undo Send"],chap="touch and hold the message › Undo Send",
  why="Pull it back from the wrong chat",note="iMessage only, within 2 minutes",clicks=[0.2,0.42],
  say=["Three. Sent a text to the wrong chat?","Touch and hold the bubble,","then tap Undo Send.","It only works with iMessage,","and only for two minutes."]),
 dict(cat="Battery",kind="charge",title=["80% charge","limit"],short="Charge Limit",
  path=["Settings","Battery","Charging","80%"],chap="Settings › Battery › Charging › 80%",
  why="Less time at full charge, slower battery aging",note="iPhone 15 and later",clicks=[0.3,0.58],
  say=["Four. On iPhone fifteen and later,","open Settings, Battery, then Charging,","and choose eighty percent.","Less time sitting at a full charge","helps the battery age more slowly."]),
 dict(cat="Keyboard",kind="undo3",title=["Three finger","undo"],short="Three finger undo",
  path=["Swipe left with three fingers","Undo"],chap="swipe left with three fingers › Undo (swipe right to redo)",
  why="Get a deleted paragraph back in a second",note="Swipe right with three fingers to redo",clicks=[0.34,0.6],
  say=["Five. Erased a whole paragraph by accident?","Swipe left with three fingers,","then tap Undo.","Changed your mind? Swipe right to redo."]),
 dict(cat="Photos",kind="lift",title=["Lift the","subject"],short="Lift a subject from a photo",
  path=["Open a photo","Touch and hold the subject","Copy, Add Sticker or Share"],
  chap="open a photo › touch and hold the subject › Copy, Add Sticker or Share",
  why="A clean cutout with no editing app",note="Works in Photos, Safari and more",clicks=[0.2,0.6],
  say=["Six. Open a photo","and touch and hold the subject","until an outline appears.","Now you can copy it, share it,","or turn it into a sticker. No editing app needed."]),
 dict(cat="Messages",kind="edit",title=["Edit a","sent text"],short="Edit a sent text",
  path=["Touch and hold the message","Edit","Send Edit"],chap="touch and hold the message › Edit › Send Edit",
  why="One clean message beats three corrections",note="iMessage, 15 minutes, up to 5 edits",clicks=[0.16,0.4,0.72],
  say=["Seven. Typos happen.","Touch and hold your sent message, tap Edit,","fix it, and send it again.","You get fifteen minutes","and up to five edits."]),
 dict(cat="Safari",kind="closeall",title=["Close every","tab"],short="Close all tabs",
  path=["Safari","Tabs button","Touch and hold Done","Close All Tabs"],
  chap="Safari › Tabs button › touch and hold Done › Close All Tabs",
  why="Dozens of tabs gone in one move",note="Closes the tabs in the current Tab Group",clicks=[0.2,0.56],
  say=["Eight. Too many Safari tabs?","Tap the Tabs button,","then touch and hold Done,","and choose Close All Tabs.","Dozens gone in one move."]),
 dict(cat="Keyboard",kind="replace",title=["Text","Replacement"],short="Text Replacement",
  path=["Settings","General","Keyboard","Text Replacement","Add"],
  chap="Settings › General › Keyboard › Text Replacement › Add",
  why="Your email or a daily reply in three letters",note="Pair a phrase with a short code",clicks=[0.44,0.72],
  say=["Nine. Let a shortcut type for you.","In Settings, tap General, Keyboard,","then Text Replacement, and tap Add.",("Pair a phrase with a short code.","Pair a phrase with a short code."),("Type O M W, and get On my way.","Type omw, and get On my way.")]),
 dict(cat="Photos",kind="merge",title=["Merge","duplicates"],short="Merge duplicate photos",
  path=["Photos","Collections","Utilities","Duplicates","Merge"],
  chap="Photos › Collections › Utilities › Duplicates › Merge",
  why="Double shots stop eating your storage",note="Duplicates only appears if you have some",clicks=[0.22,0.52],
  say=["Ten. Double shots eat storage.","In Photos, open Collections, then Utilities,","tap Duplicates, and tap Merge.","The album only shows up","if you actually have duplicates."]),
 dict(cat="Messages",kind="msgrec",title=["Recover","deleted texts"],short="Recover deleted texts",
  path=["Messages list","Filter button","Recently Deleted","Recover"],
  chap="Messages list › Filter button › Recently Deleted › Recover",
  why="Save that address or code you swiped away",note="Up to 30 days after deleting",clicks=[0.2,0.48,0.8],
  say=["Eleven. A deleted conversation is not gone yet.","In the Messages list, tap the Filter button,","open Recently Deleted,","select the chat, and tap Recover.","Again, you have thirty days."]),
 dict(cat="Safari",kind="reopen",title=["Reopen a","closed tab"],short="Reopen a closed tab",
  path=["Safari","Tabs button","Touch and hold New Tab","Pick the page"],
  chap="Safari › Tabs button › touch and hold New Tab › pick the page",
  why="No more digging through your history",note="Shows your recently closed tabs",clicks=[0.2,0.6],
  say=["Twelve. Closed a tab by mistake?","Tap the Tabs button,","then touch and hold the New Tab button.","Safari lists your recently closed tabs.","Tap one to bring it back."]),
 dict(cat="Battery",kind="adaptive",title=["Adaptive","Power"],short="Adaptive Power",
  path=["Settings","Battery","Power Mode","Adaptive Power"],chap="Settings › Battery › Power Mode › Adaptive Power",
  why="Small tweaks stretch the battery on heavy days",note="Only on supported iPhone models",clicks=[0.34],
  say=["Thirteen. Adaptive Power.","In Settings, tap Battery, then Power Mode,","and switch it on.","On heavy days your iPhone makes small adjustments","to stretch the battery.","You will only see it on supported models."]),
 dict(cat="Safari",kind="hide",title=["Hide page","distractions"],short="Hide Distracting Items",
  path=["Safari","Page Menu button","Hide Distracting Items","Tap the item","Hide"],
  chap="Safari › Page Menu button › Hide Distracting Items › tap the item › Hide",
  why="Clear the banner covering what you came to read",note="Tap Clear later to bring items back",clicks=[0.14,0.36,0.56,0.66],
  say=["Fourteen. A banner covering the article?","Tap Safari's Page Menu button,","choose Hide Distracting Items,","then tap the banner and tap Hide.","Gone."]),
 dict(cat="Messages",kind="later",title=["Send it","later"],short="Send Later",
  path=["Open an iMessage chat","Add (+)","Send Later","Pick a time","Send"],
  chap="open an iMessage chat › Add (+) › Send Later › pick a time › Send",
  why="Write it now, deliver it at the right time",note="iMessage, up to 14 days ahead",clicks=[0.12,0.3,0.66],
  say=["And fifteen, the best one.","Write a text now and have it arrive later.","In an iMessage chat, tap the plus button,","tap Send Later, pick a time, and send.","You can schedule up to two weeks ahead."]),
]
N=len(TIPS)
OUT_SAY=["Which one did you not know? Comment below.","The full step by step guides are linked in the description."]

# ---------- audio ----------
from kokoro_onnx import Kokoro
K=Kokoro(f"{B}/kokoro-v1.0.fp16.onnx",f"{B}/voices-v1.0.bin")
def say(t):
    a,_=K.create(t,voice="af_heart",speed=1.0,lang="en-us")
    nz=np.where(np.abs(a)>0.01)[0]
    if len(nz): a=a[max(0,nz[0]-int(0.03*SR)):min(len(a),nz[-1]+int(0.08*SR))]
    return a
def build(sents,lead,tail,t0):
    parts=[np.zeros(int(lead*SR))]; words=[]; t=t0+lead
    for gi,s in enumerate(sents):
        spoken,shown=(s if isinstance(s,tuple) else (s,s))
        a=say(spoken); d=len(a)/SR; ws=shown.split(); wt=[len(w)+2 for w in ws]; tot=sum(wt); c=0
        # split long sentences into caption lines of at most 30 characters
        nl=max(1,math.ceil(len(shown)/30)); tgt=len(shown)/nl
        lines=[]; cur=[]
        for w in ws:
            if cur and len(lines)<nl-1 and len(" ".join(cur+[w]))>tgt+3: lines.append(cur); cur=[w]
            else: cur.append(w)
        lines.append(cur); li=0; k=0
        for j,w in enumerate(ws):
            if k>=len(lines[li]): li+=1; k=0
            words.append((t+d*c/tot,t+d*(c+wt[j])/tot,(gi,li),w)); c+=wt[j]; k+=1
        parts.append(a); gap=np.zeros(int(0.3*SR)); parts.append(gap); t+=d+0.3
    parts.append(np.zeros(int(tail*SR)))
    return np.concatenate(parts),words
aud=[]; bounds=[]; WORDS=[]; t=0.0
for i,tp in enumerate(TIPS):
    a,ws=build(tp["say"],0.0 if i==0 else 0.3,0.8,t); aud.append(a); WORDS.append(ws)
    d=len(a)/SR; bounds.append((t,t+d)); t+=d
a,ws=build(OUT_SAY,0.35,3.2,t); aud.append(a); WORDS.append(ws); d=len(a)/SR; bounds.append((t,t+d)); t+=d
TOT=t; v=np.concatenate(aud); v=v/np.abs(v).max()*0.9
def add(buf,at,sig):
    a0=int(at*SR)
    if a0>=len(buf) or a0<0: return
    a1=min(len(buf),a0+len(sig)); buf[a0:a1]+=sig[:a1-a0]
beat=60/92; bar=beat*4; LOOP=int(bar*4*SR); loop=np.zeros(LOOP+SR*3)
CH=[(146.83,[293.66,369.99,440.0]),(123.47,[293.66,369.99,493.88]),(98.0,[293.66,392.0,493.88]),(110.0,[277.18,329.63,440.0])]
def pad(f,dur):
    x=np.arange(int(dur*SR))/SR; env=np.minimum(1,x/0.5)*np.minimum(1,(dur-x)/0.6)
    return (np.sin(2*np.pi*f*x)+0.5*np.sin(2*np.pi*f*1.004*x)+0.25*np.sin(2*np.pi*f*2*x))*env
def pluck(f,dur=0.9):
    x=np.arange(int(dur*SR))/SR
    return (np.sin(2*np.pi*f*x)+0.3*np.sin(2*np.pi*f*2*x)*np.exp(-x*9))*np.exp(-x*5)*np.minimum(1,x/0.005)
def kick():
    x=np.arange(int(0.25*SR))/SR; return np.sin(2*np.pi*(48+70*np.exp(-x*30))*x)*np.exp(-x*14)
for b_,(root,tri) in enumerate(CH):
    t0=b_*bar
    add(loop,t0,pad(root,bar+0.5)*0.5)
    for f in tri: add(loop,t0,pad(f,bar+0.5)*0.14)
    seq=[tri[0],tri[1],tri[2],tri[1]*2,tri[2],tri[1],tri[0]*2,tri[1]]
    for q,f in enumerate(seq): add(loop,t0+q*beat/2,pluck(f*2)*(0.2 if q%2==0 else 0.13))
    add(loop,t0,kick()*0.5); add(loop,t0+2*beat,kick()*0.36)
loop[:SR*3]+=loop[LOOP:LOOP+SR*3]; loop=loop[:LOOP]
mus=np.tile(loop,int(len(v)/LOOP)+1)[:len(v)]
tt=np.arange(len(v))/SR
act=np.abs(v)>0.02
vr=np.sqrt(np.mean(v[act]**2)); mr=np.sqrt(np.mean(mus**2))
mus*=vr/mr*10**(-11/20)
fx=np.zeros_like(v)
def click(at,g=0.22):
    x=np.arange(int(0.05*SR))/SR
    add(fx,at,(np.sin(2*np.pi*1900*x)+0.5*np.sin(2*np.pi*3100*x))*np.exp(-x*110)*g)
def pop(at,g=0.2):
    x=np.arange(int(0.16*SR))/SR
    add(fx,at,np.sin(2*np.pi*(320+520*x/0.16)*x)*np.exp(-x*22)*g)
for i,tp in enumerate(TIPS):
    st,en=bounds[i]
    if i>0: pop(st+0.02)
    for c in tp["clicks"]: click(st+(en-st)*c)
pop(bounds[-1][0]+0.02)
env=np.minimum(1,np.minimum(0.35+tt/0.6,(tt[-1]-tt)/2.0)); env=np.maximum(env,0)
mx=v+mus*env+fx; pk=np.abs(mx).max(); mx=mx/pk*0.9
sf.write(f"{O}/mix.wav",mx,SR)
json.dump(dict(total=TOT,bounds=bounds,peak=float(np.abs(mx).max()),voice_rms_db=float(20*np.log10(vr)),
               music_under_voice_db=float(20*np.log10(vr/np.sqrt(np.mean(mus**2)))),rms=float(np.sqrt(np.mean(mx**2)))),open(f"{O}/meta.json","w"))

# ---------- helpers ----------
def cl(x): return max(0.0,min(1.0,x))
def P(p,a,b): return cl((p-a)/(b-a))
def ease(x): x=cl(x); return 1-(1-x)**3
def back(x):
    x=cl(x); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def lerp(a,b,x): x=cl(x); return tuple(int(a[i]+(b[i]-a[i])*x) for i in range(3))
_dd=ImageDraw.Draw(Image.new("RGB",(1,1)))
def tw(s,f): return _dd.textlength(s,font=f)
def fit(s,ff,size,maxw):
    while size>14 and tw(s,ff(size))>maxw: size-=2
    return ff(size)
def check(d,x,y,s,col=WHITE,w=5):
    d.line([(x-s,y),(x-s*0.3,y+s*0.7),(x+s,y-s*0.7)],fill=col,width=w,joint="curve")

BGS={}
def make_bg(cat):
    A=CATS[cat]; im=Image.new("RGB",(W//4,H//4),NIGHT); d=ImageDraw.Draw(im)
    d.ellipse((250,-60,520,200),fill=lerp(NIGHT,A,0.42)); d.ellipse((-90,150,150,340),fill=lerp(NIGHT,A,0.24))
    d.ellipse((330,170,480,300),fill=lerp(NIGHT,(255,255,255),0.07))
    im=im.filter(ImageFilter.GaussianBlur(34)).resize((W,H),Image.BICUBIC)
    return im
for c in CATS: BGS[c]=make_bg(c)
TILES=[(k*211%W,(k*397)%H,70+(k*53)%120,0.4+(k%5)*0.22) for k in range(16)]
def bg(cat,t):
    im=BGS[cat].copy(); d=ImageDraw.Draw(im); A=CATS[cat]
    for k,(x,y,s,sp) in enumerate(TILES):
        yy=(y-t*18*sp)%(H+300)-150; xx=x+30*math.sin(t*0.3+k)
        d.rounded_rectangle((xx,yy,xx+s,yy+s),int(s*0.26),outline=lerp(NIGHT,A,0.2+0.12*(k%3)),width=3)
    return im

# ---------- phone screen toolkit (screen is SWxSH) ----------
SW,SH=452,936
def sbar(d,fg=INK):
    d.text((44,36),"9:41",font=isb(20),fill=fg,anchor="mm")
    d.rounded_rectangle((SW//2-58,18,SW//2+58,52),17,fill=(10,10,14))
    d.rounded_rectangle((SW-70,28,SW-34,44),5,outline=fg,width=2); d.rectangle((SW-67,31,SW-46,41),fill=fg)
def nav(d,title,back_=None,right=None,A=BUB):
    d.text((SW//2,96),title,font=fit(title,ib,25,250),fill=INK,anchor="mm")
    if back_: d.text((18,96),"‹ "+back_,font=im_(21),fill=BUB,anchor="lm")
    if right: d.text((SW-20,96),right,font=isb(22),fill=BUB,anchor="rm")
    d.line((0,128,SW,128),fill=LINE,width=2)
def finger(d,x,y,t,hold=False):
    q=(t*1.5)%1; rr=int(24+34*q)
    d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=FING,width=max(2,int(7*(1-q))))
    d.ellipse((x-24,y-24,x+24,y+24),fill=(255,214,208),outline=FING,width=6)
    if hold: d.arc((x-36,y-36,x+36,y+36),-90,-90+360*((t*0.9)%1),fill=FING,width=5)
def menu(d,x0,y0,labels,hi,a,w=270,h=58,red=None):
    a=ease(a)
    if a<=0: return
    y0=y0+int((1-a)*26)
    d.rounded_rectangle((x0+5,y0+7,x0+w+5,y0+len(labels)*h+19),24,fill=(196,196,208))
    d.rounded_rectangle((x0,y0,x0+w,y0+len(labels)*h+12),24,fill=(248,248,251),outline=(204,204,214),width=2)
    for k,l in enumerate(labels):
        y=y0+6+k*h
        if k==hi: d.rounded_rectangle((x0+7,y+3,x0+w-7,y+h-3),17,fill=YEL)
        d.text((x0+24,y+h/2),l,font=fit(l,isb if k==hi else im_,24,w-44),fill=(220,50,50) if red==k else INK,anchor="lm")
def row(d,y,label,hi=False,right=None,h=70,sub=None):
    d.rounded_rectangle((18,y,SW-18,y+h),18,fill=YEL if hi else CARD)
    d.text((40,y+h/2-(10 if sub else 0)),label,font=isb(23),fill=INK,anchor="lm")
    if sub: d.text((40,y+h/2+16),sub,font=ir(17),fill=GREY,anchor="lm")
    if right: d.text((SW-40,y+h/2),right,font=im_(21),fill=GREY,anchor="rm")
def toggle(d,x,y,q,A=(52,199,89)):
    d.rounded_rectangle((x,y,x+70,y+40),20,fill=lerp((208,208,216),A,q))
    kx=x+20+30*q; d.ellipse((kx-17,y+3,kx+17,y+37),fill=WHITE)
def bubble(d,x1,y,text,col=BUB,fg=WHITE,left=None,size=24):
    f=im_(size); w=tw(text,f)+36
    if left is not None: x0=left; x1=left+w
    else: x0=x1-w
    d.rounded_rectangle((x0,y,x1,y+52),25,fill=col); d.text(((x0+x1)/2,y+25),text,font=f,fill=fg,anchor="mm")
    return x0
def chat_top(d,name):
    d.ellipse((SW//2-27,62,SW//2+27,116),fill=(170,174,192)); d.text((SW//2,89),name[0],font=ib(28),fill=WHITE,anchor="mm")
    d.text((SW//2,134),name,font=im_(19),fill=INK,anchor="mm"); d.line((0,154,SW,154),fill=LINE,width=2)
def inputbar(d,text,hi=False):
    y=SH-96
    d.ellipse((18,y,68,y+50),fill=YEL if hi else (232,232,238),outline=FING if hi else None,width=3)
    d.text((43,y+23),"+",font=isb(36),fill=INK,anchor="mm")
    d.rounded_rectangle((80,y,SW-18,y+50),25,outline=(198,198,208),width=2)
    d.text((100,y+25),text,font=fit(text,im_,22,SW-200),fill=GREY if text=="iMessage" else INK,anchor="lm")
    d.ellipse((SW-62,y+7,SW-26,y+43),fill=BUB)
    d.line([(SW-44,y+34),(SW-44,y+16)],fill=WHITE,width=4); d.line([(SW-53,y+24),(SW-44,y+15),(SW-35,y+24)],fill=WHITE,width=4,joint="curve")
KROWS=["qwertyuiop","asdfghjkl","zxcvbnm"]
def keyboard(d,y0,blank=False,space_hi=False):
    d.rectangle((0,y0,SW,SH),fill=(214,216,224))
    kw=38; gap=6
    for r,rowk in enumerate(KROWS):
        x0=(SW-(len(rowk)*(kw+gap)-gap))//2; y=y0+14+r*62
        for j,ch in enumerate(rowk):
            x=x0+j*(kw+gap)
            d.rounded_rectangle((x,y,x+kw,y+50),8,fill=(236,237,242) if blank else WHITE)
            if not blank: d.text((x+kw/2,y+24),ch,font=im_(24),fill=INK,anchor="mm")
    y=y0+14+3*62
    d.rounded_rectangle((8,y,92,y+50),8,fill=(236,237,242) if blank else (172,176,188))
    d.rounded_rectangle((SW-108,y,SW-8,y+50),8,fill=(236,237,242) if blank else (172,176,188))
    d.rounded_rectangle((100,y,SW-116,y+50),8,fill=YEL if space_hi else ((236,237,242) if blank else WHITE),outline=FING if space_hi else None,width=3)
    if not blank:
        d.text((50,y+25),"123",font=im_(19),fill=INK,anchor="mm"); d.text((SW-58,y+25),"return",font=im_(19),fill=INK,anchor="mm")
        d.text(((100+SW-116)/2,y+25),"space",font=im_(19),fill=GREY,anchor="mm")
    return y+25
def photo(d,x0,y0,x1,y1,k,r=10):
    sky=[(120,190,255),(255,170,120),(150,220,190),(190,170,255),(255,210,130),(130,200,230),(240,150,170),(170,210,140),(120,160,220)][k%9]
    d.rounded_rectangle((x0,y0,x1,y1),r,fill=sky)
    w=x1-x0; h=y1-y0
    d.ellipse((x0+w*0.62,y0+h*0.14,x0+w*0.84,y0+h*0.14+w*0.22),fill=(255,244,200))
    d.polygon([(x0,y1-r),(x0+w*0.3,y0+h*0.5),(x0+w*0.55,y1-r)],fill=lerp(sky,(40,60,80),0.45))
    d.polygon([(x0+w*0.3,y1-r),(x0+w*0.68,y0+h*0.42),(x1,y1-r)],fill=lerp(sky,(40,60,80),0.6))
    d.rounded_rectangle((x0,y1-max(r,h*0.14),x1,y1),r,fill=lerp(sky,(40,60,80),0.7))
def webtext(d,y0,n,seed=0,x0=24,x1=None):
    x1=x1 or SW-24
    for j in range(n):
        wv=(x1-x0)*(0.62+0.38*(((j+seed)*37)%10)/10)
        d.rounded_rectangle((x0,y0+j*26,x0+wv,y0+j*26+12),6,fill=(214,216,226))

# ---------- the 15 demos ----------
def s_track(d,im,p,t,A):
    nav(d,"Note",right="Done")
    l1="Meet at the cafe on"; l2a="Main Str"; l2b="et at noon"
    fixed=p>0.84
    l2=l2a+("e" if fixed else "")+l2b
    f=im_(30); d.text((28,180),l1,font=f,fill=INK,anchor="lm"); d.text((28,226),l2,font=f,fill=INK,anchor="lm")
    full=tw(l2a+l2b,f); tgt=tw(l2a,f); q=ease(P(p,0.42,0.74))
    cx=28+full+(tgt-full)*q
    if fixed: cx=28+tw(l2a+"e",f)
    if int(t*2.6)%2 or 0.3<p<0.8: d.rectangle((cx,208,cx+3,246),fill=BUB)
    if not fixed and p>0.3:
        d.rounded_rectangle((28+tgt-4,250,28+tgt+tw("et",f)+2,254),2,fill=(255,120,110))
    blank=0.3<p<0.8
    ky=keyboard(d,SH-330,blank=blank,space_hi=0.14<p<=0.3)
    if 0.14<p<0.8:
        fx_=SW//2-8+int(-110*q); finger(d,fx_,ky,t,hold=p<0.42)
    if blank and p<0.42: d.text((SW//2,SH-360),"Keys go blank",font=isb(22),fill=GREY,anchor="mm")
    if fixed:
        a=back(P(p,0.84,0.92)); d.rounded_rectangle((SW//2-110,300,SW//2+110,300+int(50*a)),22,fill=(52,199,89))
        if a>0.8: d.text((SW//2,324),"Typo fixed",font=isb(22),fill=WHITE,anchor="mm")
def s_photorec(d,im,p,t,A):
    if p<0.4:
        nav(d,"Collections"); d.text((28,166),"Utilities",font=ib(30),fill=INK,anchor="lm")
        for j,(l,r_) in enumerate((("Hidden",""),("Recently Deleted","3"),("Duplicates","8"),("Receipts","12"),("Handwriting","5"))):
            row(d,200+j*82,l,hi=(j==1 and p>0.12),right=r_ or None)
        if 0.12<p<0.36: finger(d,SW-110,200+82+38,t)
    else:
        nav(d,"Recently Deleted",back_="Back")
        sel=p>0.52; done=p>0.72
        for k in range(9):
            x=18+(k%3)*142; y=150+(k//3)*142
            if done and k==4:
                d.rounded_rectangle((x,y,x+132,y+132),10,outline=(200,200,210),width=2); continue
            photo(d,x,y,x+132,y+132,k)
            d.text((x+10,y+118),f"{29-k*3} days",font=isb(15),fill=WHITE,anchor="lm")
            if k==4 and sel:
                d.rounded_rectangle((x,y,x+132,y+132),10,outline=BUB,width=6)
                d.ellipse((x+96,y+8,x+124,y+36),fill=BUB); check(d,x+110,y+23,7,w=4)
        if 0.44<p<0.56: finger(d,18+142+66,150+142+80,t)
        y=SH-190
        d.rounded_rectangle((SW//2-120,y,SW//2+120,y+62),31,fill=YEL if sel and not done else CARD,outline=FING if sel and not done else None,width=3)
        d.text((SW//2,y+30),"Recover",font=isb(26),fill=INK,anchor="mm")
        if 0.6<p<0.72: finger(d,SW//2+70,y+36,t)
        if done:
            a=back(P(p,0.72,0.8)); yy=SH-290+int((1-a)*40)
            d.rounded_rectangle((60,yy,SW-60,yy+64),32,fill=(52,199,89)); d.text((SW//2+14,yy+31),"Photo recovered",font=isb(23),fill=WHITE,anchor="mm")
            check(d,96,yy+32,8,w=4)
def s_unsend(d,im,p,t,A):
    chat_top(d,"Boss"); bubble(d,0,176,"Report is due Friday",GBUB,INK,left=20)
    y=250; msg="ugh, my boss again"
    if p<0.52: bubble(d,SW-20,y,msg)
    elif p<0.66:
        q=P(p,0.52,0.66); cx,cy=SW-140,y+26
        for j in range(30):
            a=j*2.4; r=20+q*140*((j%5+2)/6); s=max(1,int(14*(1-q)))
            d.ellipse((cx+math.cos(a)*r-s,cy+math.sin(a)*r*0.7-s,cx+math.cos(a)*r+s,cy+math.sin(a)*r*0.7+s),fill=BUB)
    else: d.text((SW//2,y+26),"You unsent a message.",font=im_(21),fill=GREY,anchor="mm")
    if 0.1<p<0.3: finger(d,SW-120,y+30,t,hold=True)
    if 0.26<p<0.52:
        menu(d,SW-300,y+70,["Reply","Undo Send","Copy","Translate"],1,P(p,0.26,0.34))
        if p>0.38: finger(d,SW-90,y+70+6+58+34,t)
    if p>0.7:
        a=back(P(p,0.7,0.8)); d.rounded_rectangle((70,420+int((1-a)*30),SW-70,484+int((1-a)*30)),30,fill=INK)
        d.text((SW//2,451+int((1-a)*30)),"2 minute window",font=isb(22),fill=WHITE,anchor="mm")
    inputbar(d,"iMessage")
def s_charge(d,im,p,t,A):
    nav(d,"Charging",back_="Battery")
    q=ease(P(p,0.34,0.58)); lim=100-20*q
    lvl=42+ (lim-42)*ease(P(p,0.6,0.9)) if p>0.6 else 42+6*P(p,0,0.6)
    bx0,by0,bx1,by1=86,180,346,300
    d.rounded_rectangle((bx0,by0,bx1,by1),26,outline=INK,width=7); d.rounded_rectangle((bx1+6,by0+36,bx1+22,by1-36),6,fill=INK)
    fw=(bx1-bx0-24)*lvl/100
    d.rounded_rectangle((bx0+12,by0+12,bx0+12+fw,by1-12),16,fill=(52,199,89))
    lx=bx0+12+(bx1-bx0-24)*lim/100
    if q>0.02: d.line((lx,by0-14,lx,by1+14),fill=FING,width=5)
    d.text(((bx0+bx1)/2,(by0+by1)/2),f"{int(round(lvl))}%",font=ib(44),fill=INK,anchor="mm")
    d.text((28,370),"Charge Limit",font=ib(27),fill=INK,anchor="lm")
    d.rounded_rectangle((18,400,SW-18,530),20,fill=CARD)
    x0,x1=56,SW-56; d.line((x0,470,x1,470),fill=(200,202,214),width=8)
    for j,vv in enumerate((80,85,90,95,100)):
        x=x0+(x1-x0)*j/4; d.ellipse((x-6,464,x+6,476),fill=(170,172,186))
        d.text((x,506),f"{vv}%",font=isb(17) if vv==80 else ir(17),fill=INK if vv==80 else GREY,anchor="mm")
    kx=x1-(x1-x0)*q; d.line((x0,470,kx,470),fill=(52,199,89),width=8)
    d.ellipse((kx-22,448,kx+22,492),fill=WHITE,outline=(190,192,204),width=2)
    if 0.22<p<0.62: finger(d,kx,476,t)
    if p>0.66:
        a=back(P(p,0.66,0.76)); y=580+int((1-a)*30)
        d.rounded_rectangle((36,y,SW-36,y+70),24,fill=INK); d.text((SW//2,y+34),"Charging stops at 80%",font=isb(23),fill=WHITE,anchor="mm")
    webtext(d,690,4,2)
def s_undo3(d,im,p,t,A):
    nav(d,"Note",right="Done")
    lines=["Dinner at 7. Bring the","salad, the good plates","and the long candles."]
    tot=sum(len(l) for l in lines)
    if p<0.26: keep=int(tot*(1-P(p,0.06,0.22)))
    elif p<0.66: keep=0
    else: keep=tot
    k=keep
    for j,l in enumerate(lines):
        s=l[:max(0,k)]; k-=len(l); d.text((28,180+j*46),s,font=im_(29),fill=INK if p<0.66 else lerp((52,199,89),INK,P(p,0.7,0.9)),anchor="lm")
    if keep==0 and int(t*2.6)%2: d.rectangle((28,162,31,198),fill=BUB)
    if 0.26<p<0.34: d.text((SW//2,330),"Oops, all gone",font=isb(22),fill=GREY,anchor="mm")
    if 0.3<p<0.52:
        q=ease(P(p,0.32,0.5)); bx=SW-110-170*q
        for j in range(3):
            fy=420+j*66; fxx=bx+(14 if j==1 else 0)
            d.line((fxx+26,fy,SW-60+(14 if j==1 else 0),fy),fill=(255,206,200),width=10)
            d.ellipse((fxx-22,fy-22,fxx+22,fy+22),fill=(255,214,208),outline=FING,width=6)
    if 0.5<p<0.68:
        a=back(P(p,0.5,0.56)); y=70+int((1-a)*-40)
        d.rounded_rectangle((SW//2-130,y+70,SW//2+130,y+128),29,fill=INK)
        d.rounded_rectangle((SW//2-122,y+76,SW//2-10,y+122),23,fill=YEL); d.text((SW//2-66,y+98),"Undo",font=isb(23),fill=INK,anchor="mm")
        d.text((SW//2+62,y+98),"Redo",font=im_(22),fill=(170,174,190),anchor="mm")
        if p>0.57: finger(d,SW//2-50,y+106,t)
    if p>0.76:
        a=back(P(p,0.76,0.84)); y=400+int((1-a)*30)
        d.rounded_rectangle((40,y,SW-40,y+64),30,fill=CARD); d.text((SW//2,y+31),"Swipe right = redo",font=isb(22),fill=INK,anchor="mm")
    keyboard(d,SH-330)
def mug(d,cx,cy,s,outline=None):
    w=int(74*s); h=int(92*s)
    if outline:
        o=int(8*s)+4
        d.rounded_rectangle((cx-w-o,cy-h-o,cx+w+o,cy+h+o),int(22*s)+o,fill=outline)
        d.ellipse((cx+w-int(14*s)-o,cy-int(52*s)-o,cx+w+int(62*s)+o,cy+int(40*s)+o),fill=outline)
    d.ellipse((cx+w-int(14*s),cy-int(52*s),cx+w+int(62*s),cy+int(40*s)),outline=(230,88,70),width=max(4,int(18*s)))
    d.rounded_rectangle((cx-w,cy-h,cx+w,cy+h),int(22*s),fill=(240,104,84))
    d.rounded_rectangle((cx-w,cy-h,cx+w,cy-h+int(26*s)),int(13*s),fill=(250,140,120))
    d.ellipse((cx-int(28*s),cy-int(12*s),cx+int(28*s),cy+int(44*s)),fill=(255,236,214))
def s_lift(d,im,p,t,A):
    d.rectangle((0,0,SW,SH),fill=(24,24,30))
    d.rectangle((0,150,SW,720),fill=(178,214,226)); d.rectangle((0,520,SW,720),fill=(206,170,128))
    d.rectangle((40,190,190,400),fill=(214,236,244)); d.line((115,190,115,400),fill=(178,214,226),width=6)
    lifted=p>0.68
    q=ease(P(p,0.68,0.86))
    if lifted: d.ellipse((150,588,330,632),fill=(190,154,114))
    cy=520-int(150*q); s=1+0.18*q
    glow=(255,255,255) if p>0.3 else None
    if glow and not lifted and int(t*6)%2==0: glow=(236,246,255)
    mug(d,SW//2-10,cy,s,outline=glow)
    sbar(d,WHITE)
    if 0.12<p<0.44: finger(d,SW//2-10,530,t,hold=True)
    if 0.42<p<0.68:
        menu(d,90,270,["Copy","Add Sticker","Share..."],1,P(p,0.42,0.5))
        if p>0.54: finger(d,280,270+6+58+34,t)
    if p>0.8:
        a=back(P(p,0.8,0.88)); y=770+int((1-a)*30)
        d.rounded_rectangle((70,y,SW-70,y+64),32,fill=WHITE); d.text((SW//2,y+31),"Sticker added",font=isb(23),fill=INK,anchor="mm")
def s_edit(d,im,p,t,A):
    chat_top(d,"Sam"); bubble(d,0,176,"Are we still on?",GBUB,INK,left=20)
    y=250; msg="See you at 8 tonigth"; done=p>0.72
    if p<0.46 or done:
        bubble(d,SW-20,y,"See you at 8 tonight" if done else msg)
        if done: d.text((SW-26,y+68),"Edited",font=isb(18),fill=BUB,anchor="rm")
    else:
        d.rounded_rectangle((40,y,SW-20,y+56),28,fill=WHITE,outline=BUB,width=4)
        fixs="ight"; s=msg if p<0.52 else "See you at 8 ton"+fixs[:int(P(p,0.52,0.64)*4+0.01)]
        d.text((62,y+28),s+("|" if int(t*3)%2 else ""),font=im_(24),fill=INK,anchor="lm")
        d.ellipse((SW-68,y+8,SW-28,y+48),fill=BUB); check(d,SW-48,y+28,8,w=4)
        if p>0.66: finger(d,SW-44,y+36,t)
    if 0.08<p<0.24: finger(d,SW-120,y+30,t,hold=True)
    if 0.22<p<0.46:
        menu(d,SW-300,y+70,["Reply","Edit","Undo Send","Copy"],1,P(p,0.22,0.3))
        if p>0.34: finger(d,SW-90,y+70+6+58+34,t)
    if p>0.8:
        a=back(P(p,0.8,0.88)); yy=420+int((1-a)*30)
        d.rounded_rectangle((60,yy,SW-60,yy+64),30,fill=INK); d.text((SW//2,yy+31),"15 minutes, 5 edits",font=isb(22),fill=WHITE,anchor="mm")
    inputbar(d,"iMessage")
def tabgrid(d,q=0,n=6):
    names=["News","Recipes","Maps","Shop","Mail","Weather"]
    for k in range(n):
        x=20+(k%2)*212; y=150+(k//2)*212
        ox=int(q*(700 if k%2 else -700)*(1+0.2*k));
        if abs(ox)>680: continue
        d.rounded_rectangle((x+ox,y,x+200+ox,y+196),18,fill=WHITE,outline=(206,208,220),width=2)
        d.rounded_rectangle((x+ox,y,x+200+ox,y+40),18,fill=[(84,176,255),(255,150,110),(110,200,150),(255,200,90),(170,150,255),(120,200,230)][k])
        d.text((x+16+ox,y+20),names[k],font=isb(18),fill=WHITE,anchor="lm")
        for j in range(4): d.rounded_rectangle((x+16+ox,y+62+j*30,x+16+ox+150-(j*29)%60,y+74+j*30),6,fill=(220,222,232))
def tabbar(d,hi=None,count="24 Tabs"):
    y=SH-100; d.rectangle((0,y-16,SW,SH),fill=(246,246,250)); d.line((0,y-16,SW,y-16),fill=LINE,width=2)
    d.ellipse((24,y,74,y+50),fill=YEL if hi=="new" else (232,232,238),outline=FING if hi=="new" else None,width=3)
    d.text((49,y+23),"+",font=isb(36),fill=BUB,anchor="mm")
    d.text((SW//2,y+25),count,font=isb(21),fill=INK,anchor="mm")
    d.rounded_rectangle((SW-112,y,SW-22,y+50),25,fill=YEL if hi=="done" else (232,232,238),outline=FING if hi=="done" else None,width=3)
    d.text((SW-67,y+25),"Done",font=isb(22),fill=BUB,anchor="mm")
def s_closeall(d,im,p,t,A):
    d.rectangle((0,0,SW,SH),fill=(236,237,243)); sbar(d)
    d.text((SW//2,96),"Tabs",font=ib(25),fill=INK,anchor="mm")
    q=ease(P(p,0.6,0.8)); tabgrid(d,q)
    if p>0.8: d.text((SW//2,420),"All tabs closed",font=isb(26),fill=GREY,anchor="mm")
    tabbar(d,hi="done" if 0.12<p<0.6 else None,count="24 Tabs" if p<0.7 else "1 Tab")
    if 0.14<p<0.4: finger(d,SW-67,SH-70,t,hold=True)
    if 0.36<p<0.6:
        menu(d,SW-300,SH-250,["Close This Tab","Close All 24 Tabs"],1,P(p,0.36,0.44),w=282,red=1)
        if p>0.48: finger(d,SW-80,SH-250+6+58+34,t)
def s_replace(d,im,p,t,A):
    if p<0.5:
        nav(d,"Text Replacement",right="Save")
        ph="On my way!"; sc="omw"
        a=ph[:int(P(p,0.08,0.26)*len(ph)+0.01)]; b=sc[:int(P(p,0.28,0.38)*3+0.01)]
        d.rounded_rectangle((18,160,SW-18,304),20,fill=CARD); d.line((36,232,SW-36,232),fill=LINE,width=2)
        d.text((40,196),"Phrase",font=isb(22),fill=INK,anchor="lm"); d.text((170,196),a+("|" if p<0.27 and int(t*3)%2 else ""),font=im_(23),fill=BUB,anchor="lm")
        d.text((40,268),"Shortcut",font=isb(22),fill=INK,anchor="lm"); d.text((170,268),b+("|" if 0.27<=p<0.4 and int(t*3)%2 else ""),font=im_(23),fill=BUB,anchor="lm")
        if p>0.4:
            d.rounded_rectangle((SW-96,74,SW-10,118),20,fill=YEL,outline=FING,width=3); d.text((SW-53,96),"Save",font=isb(22),fill=INK,anchor="mm")
            finger(d,SW-50,106,t)
        keyboard(d,SH-330)
    else:
        chat_top(d,"Maya"); bubble(d,0,176,"Are you close?",GBUB,INK,left=20)
        typed="omw"[:int(P(p,0.54,0.64)*3+0.01)]; ex=p>0.72
        y=SH-330-76
        d.rounded_rectangle((18,y,SW-18,y+54),27,fill=WHITE,outline=(198,198,208),width=2)
        if not ex:
            d.text((40,y+27),typed+("|" if int(t*3)%2 else ""),font=im_(24),fill=INK,anchor="lm")
            if len(typed)==3:
                a=back(P(p,0.64,0.7)); d.rounded_rectangle((30,y-58,30+int(190*a),y-10),18,fill=INK)
                if a>0.8: d.text((125,y-35),"On my way!",font=isb(21),fill=WHITE,anchor="mm")
        else:
            a=back(P(p,0.72,0.8)); wv=tw("On my way!",im_(24))
            d.rounded_rectangle((34,y+8,46+wv*min(1,a)+6,y+46),10,fill=YEL)
            d.text((40,y+27),"On my way!",font=im_(24),fill=INK,anchor="lm")
        keyboard(d,SH-330)
def s_merge(d,im,p,t,A):
    nav(d,"Duplicates",back_="Utilities")
    q=ease(P(p,0.62,0.8)); done=p>0.8
    d.rounded_rectangle((18,150,SW-18,480),22,fill=CARD)
    d.text((38,184),"Today",font=isb(23),fill=INK,anchor="lm")
    hi=0.1<p<0.4
    if not done:
        d.rounded_rectangle((SW-136,162,SW-34,206),22,fill=YEL if hi else WHITE,outline=FING if hi else (206,208,220),width=3 if hi else 2)
        d.text((SW-85,184),"Merge",font=isb(21),fill=BUB if not hi else INK,anchor="mm")
    xa=38+int(98*q); xb=236-int(100*q)
    photo(d,xb,226,xb+180,406,3);
    photo(d,xa,226,xa+180,406,3)
    if done:
        d.ellipse((xa+134,234,xa+172,272),fill=(52,199,89)); check(d,xa+153,254,9,w=4)
        d.text((SW//2,444),"1 photo kept, best quality",font=im_(20),fill=GREY,anchor="mm")
    else: d.text((38,444),"2 photos, 6.2 MB",font=im_(20),fill=GREY,anchor="lm")
    for j in range(2):
        y=500+j*110; d.rounded_rectangle((18,y,SW-18,y+96),22,fill=CARD)
        photo(d,34,y+14,102,y+82,5+j,6); photo(d,112,y+14,180,y+82,5+j,6)
        d.text((200,y+48),"2 photos",font=im_(20),fill=GREY,anchor="lm"); d.text((SW-40,y+48),"Merge",font=isb(20),fill=BUB,anchor="rm")
    if 0.14<p<0.36: finger(d,SW-80,192,t)
    if 0.36<p<0.62:
        a=ease(P(p,0.36,0.44)); y=SH-int(230*a)
        d.rounded_rectangle((10,y,SW-10,y+210),30,fill=WHITE,outline=(206,208,220),width=2)
        d.rounded_rectangle((30,y+26,SW-30,y+92),24,fill=YEL,outline=FING,width=3); d.text((SW//2,y+58),"Merge 2 Items",font=isb(24),fill=INK,anchor="mm")
        d.text((SW//2,y+140),"Cancel",font=isb(23),fill=BUB,anchor="mm")
        if p>0.48: finger(d,SW//2+70,y+66,t)
def s_msgrec(d,im,p,t,A):
    if p<0.56:
        sbar(d); d.text((26,104),"Messages",font=ib(36),fill=INK,anchor="lm")
        fx_,fy=SW-48,104; hi=p>0.12
        d.ellipse((fx_-28,fy-28,fx_+28,fy+28),fill=YEL if hi else (232,232,238),outline=FING if hi else None,width=3)
        for j,wd in enumerate((28,19,10)): d.line((fx_-wd//2,fy-9+j*9,fx_+wd//2,fy-9+j*9),fill=INK,width=4)
        for j,(nm,pv) in enumerate((("Mom","Call me when you land"),("Alex","Photos from Saturday"),("Jordan","ok sounds good"),("Dentist","Reminder: 3 PM"),("Priya","See you there!"))):
            y=160+j*92
            d.ellipse((20,y+10,76,y+66),fill=(170,174,192)); d.text((48,y+38),nm[0],font=ib(26),fill=WHITE,anchor="mm")
            d.text((92,y+26),nm,font=isb(23),fill=INK,anchor="lm"); d.text((92,y+56),pv,font=ir(19),fill=GREY,anchor="lm")
            d.line((92,y+84,SW-14,y+84),fill=LINE,width=2)
        if 0.12<p<0.28: finger(d,fx_,fy+4,t)
        if p>0.26:
            menu(d,SW-300,150,["Unread","Recently Deleted"],1,P(p,0.26,0.34),w=282)
            if p>0.4: finger(d,SW-80,150+6+58+34,t)
    else:
        nav(d,"Recently Deleted",back_="Back")
        sel=p>0.64; done=p>0.86
        if not done:
            d.rounded_rectangle((18,150,SW-18,240),20,fill=(232,242,255) if sel else CARD)
            d.ellipse((36,180,66,210),fill=BUB if sel else None,outline=BUB,width=3)
            if sel: check(d,51,196,7,w=4)
            d.text((86,180),"Trip planning",font=isb(23),fill=INK,anchor="lm"); d.text((86,212),"24 messages, 28 days left",font=ir(18),fill=GREY,anchor="lm")
            if 0.58<p<0.68: finger(d,60,204,t)
        else:
            d.rounded_rectangle((60,170,SW-60,234),32,fill=(52,199,89)); d.text((SW//2+12,201),"Chat recovered",font=isb(23),fill=WHITE,anchor="mm"); check(d,96,202,8,w=4)
        y=SH-180
        d.rounded_rectangle((SW//2-110,y,SW//2+110,y+60),30,fill=YEL if sel and not done else CARD,outline=FING if sel and not done else None,width=3)
        d.text((SW//2,y+29),"Recover",font=isb(25),fill=INK,anchor="mm")
        if 0.74<p<0.86: finger(d,SW//2+60,y+36,t)
def s_reopen(d,im,p,t,A):
    if p<0.72:
        d.rectangle((0,0,SW,SH),fill=(236,237,243)); sbar(d); d.text((SW//2,96),"Tabs",font=ib(25),fill=INK,anchor="mm")
        tabgrid(d,0,4); tabbar(d,hi="new" if 0.12<p else None,count="4 Tabs")
        if 0.14<p<0.42: finger(d,49,SH-70,t,hold=True)
        if p>0.38:
            a=ease(P(p,0.38,0.46)); y0=SH-400+int((1-a)*26)
            d.rounded_rectangle((20,y0,330,y0+280),24,fill=(248,248,251),outline=(204,204,214),width=2)
            d.text((44,y0+32),"Recently Closed Tabs",font=isb(19),fill=GREY,anchor="lm")
            for j,nm in enumerate(("Lemon pasta recipe","Flight status","Hiking boots review")):
                y=y0+60+j*70
                if j==0: d.rounded_rectangle((28,y+2,322,y+64),16,fill=YEL)
                d.rounded_rectangle((42,y+16,74,y+48),8,fill=[(255,170,90),(84,176,255),(110,200,150)][j])
                d.text((88,y+32),nm,font=isb(21) if j==0 else im_(21),fill=INK,anchor="lm")
            if p>0.54: finger(d,250,y0+60+40,t)
    else:
        a=ease(P(p,0.72,0.84)); sbar(d)
        d.rounded_rectangle((18,70,SW-18,118),24,fill=CARD); d.text((SW//2,94),"lemon pasta recipe",font=im_(20),fill=GREY,anchor="mm")
        oy=int((1-a)*60)
        d.text((24,170+oy),"Lemon pasta",font=ib(36),fill=INK,anchor="lm")
        d.rounded_rectangle((24,210+oy,SW-24,430+oy),20,fill=(255,224,130)); d.ellipse((130,240+oy,320,400+oy),fill=(255,246,214)); d.ellipse((170,270+oy,280,370+oy),fill=(250,206,90))
        webtext(d,460+oy,9,3)
        d.rounded_rectangle((90,SH-190,SW-90,SH-130),30,fill=(52,199,89)); d.text((SW//2,SH-161),"Tab is back",font=isb(23),fill=WHITE,anchor="mm")
def s_adaptive(d,im,p,t,A):
    nav(d,"Power Mode",back_="Battery")
    q=ease(P(p,0.32,0.42))
    d.rounded_rectangle((18,150,SW-18,236),20,fill=YEL if 0.1<p<0.5 else CARD)
    d.text((40,193),"Adaptive Power",font=isb(24),fill=INK,anchor="lm"); toggle(d,SW-110,173,q)
    d.rounded_rectangle((18,248,SW-18,334),20,fill=CARD); d.text((40,291),"Low Power Mode",font=isb(24),fill=INK,anchor="lm"); toggle(d,SW-110,271,0)
    if 0.14<p<0.4: finger(d,SW-74,200,t)
    d.text((28,386),"Battery today",font=ib(24),fill=INK,anchor="lm")
    d.rounded_rectangle((18,410,SW-18,720),20,fill=CARD)
    hs=[0.3,0.42,0.38,0.7,0.92,0.84,0.5,0.36]; z=ease(P(p,0.5,0.8))
    for j,hv in enumerate(hs):
        x=44+j*46; heavy=hv>0.6; hh=hv*(1-0.28*z) if heavy else hv
        d.rounded_rectangle((x,690-int(hh*240),x+30,690),8,fill=(52,199,89) if not heavy else lerp((255,150,70),(52,199,89),z))
        if heavy and int(hv*240)-int(hh*240)>12: d.rounded_rectangle((x,690-int(hv*240),x+30,690-int(hh*240)-4),8,outline=(200,202,214),width=2)
    if p>0.56:
        a=back(P(p,0.56,0.66)); y=750+int((1-a)*30)
        d.rounded_rectangle((30,y,SW-30,y+92),26,fill=INK)
        d.text((SW//2,y+30),"Heavy day detected:",font=im_(20),fill=(190,196,214),anchor="mm"); d.text((SW//2,y+62),"small adjustments made",font=isb(22),fill=WHITE,anchor="mm")
def s_hide(d,im,p,t,A):
    sbar(d)
    d.text((24,100),"The Daily Read",font=ib(30),fill=INK,anchor="lm"); d.line((24,128,SW-24,128),fill=INK,width=3)
    d.text((24,166),"How to brew better",font=ib(27),fill=INK,anchor="lm"); d.text((24,200),"coffee at home",font=ib(27),fill=INK,anchor="lm")
    webtext(d,240,6,1)
    gone=p>0.8; q=P(p,0.68,0.8)
    by0,by1=410,600
    if p<0.68:
        sel=p>0.5
        d.rounded_rectangle((16,by0,SW-16,by1),18,fill=(255,120,70),outline=BUB if sel else None,width=6)
        d.text((SW//2,by0+52),"SUBSCRIBE NOW!",font=ib(30),fill=WHITE,anchor="mm"); d.text((SW//2,by0+96),"Get 50% off today only",font=im_(21),fill=WHITE,anchor="mm")
        d.rounded_rectangle((SW//2-80,by0+124,SW//2+80,by0+168),22,fill=WHITE); d.text((SW//2,by0+146),"Sign up",font=isb(21),fill=(255,120,70),anchor="mm")
        if 0.56<p:
            d.rounded_rectangle((SW//2-60,by0-26,SW//2+60,by0+22),24,fill=BUB,outline=WHITE,width=3); d.text((SW//2,by0-3),"Hide",font=isb(23),fill=WHITE,anchor="mm")
        if 0.46<p<0.56: finger(d,SW//2+90,by0+110,t)
        if 0.6<p<0.68: finger(d,SW//2+30,by0+6,t)
    elif not gone:
        for j in range(60):
            a=j*2.4; r=q*260*((j%7+2)/8); s=max(1,int(16*(1-q)))
            x=SW//2+math.cos(a)*r*1.2+((j*53)%200-100)*(1-q); y=(by0+by1)//2+math.sin(a)*r*0.6+((j*31)%120-60)*(1-q)
            d.ellipse((x-s,y-s,x+s,y+s),fill=(255,120,70))
    if gone or p>=0.68: webtext(d,410,7,4) if gone else None
    webtext(d,620,4,7)
    y=SH-104; d.rectangle((0,y-14,SW,SH),fill=(246,246,250)); d.line((0,y-14,SW,y-14),fill=LINE,width=2)
    hi=0.06<p<0.44
    d.rounded_rectangle((16,y,SW-16,y+54),27,fill=WHITE,outline=(206,208,220),width=2)
    d.rounded_rectangle((24,y+7,70,y+47),14,fill=YEL if hi else CARD,outline=FING if hi else None,width=3)
    d.rounded_rectangle((36,y+16,58,y+38),5,outline=INK,width=3); d.line((41,y+24,53,y+24),fill=INK,width=2); d.line((41,y+30,53,y+30),fill=INK,width=2)
    d.text((SW//2+10,y+27),"dailyread.example",font=im_(20),fill=INK,anchor="mm")
    if 0.08<p<0.2: finger(d,50,y+34,t)
    if 0.18<p<0.44:
        menu(d,20,y-200,["Show Reader","Hide Distracting Items","Translate"],1,P(p,0.18,0.26),w=330)
        if p>0.3: finger(d,270,y-200+6+58+34,t)
    if gone:
        a=back(P(p,0.8,0.88)); d.rounded_rectangle((110,y-90+int((1-a)*20),SW-110,y-34+int((1-a)*20)),28,fill=(52,199,89)); d.text((SW//2,y-63+int((1-a)*20)),"Banner hidden",font=isb(22),fill=WHITE,anchor="mm")
def s_later(d,im,p,t,A):
    chat_top(d,"Maya")
    if p<0.4:
        inputbar(d,"iMessage",hi=p>0.06)
        if 0.06<p<0.2: finger(d,43,SH-66,t)
        if p>0.18:
            menu(d,18,SH-360,["Camera","Photos","Polls","Send Later"],3,P(p,0.18,0.26))
            if p>0.3: finger(d,230,SH-360+6+58*3+34,t)
    else:
        y=176
        d.rounded_rectangle((40,y,SW-40,y+108),24,fill=CARD,outline=(210,210,220),width=2)
        d.text((SW//2,y+30),"Send Later",font=im_(19),fill=GREY,anchor="mm")
        d.rounded_rectangle((SW//2-150,y+50,SW//2+150,y+94),20,fill=YEL); d.text((SW//2,y+71),"Tomorrow, 12:00 AM",font=isb(23),fill=INK,anchor="mm")
        full="Happy birthday!!"
        if p<0.7:
            inputbar(d,full[:max(1,int(P(p,0.46,0.62)*len(full)))] if p>0.46 else "iMessage")
            if p>0.63: finger(d,SW-44,SH-64,t)
        else:
            inputbar(d,"iMessage")
            a=back(P(p,0.7,0.8)); yy=330+int((1-a)*120)
            f=im_(26); w=tw(full,f)+40; x0=SW-22-w
            d.rounded_rectangle((x0,yy,SW-22,yy+58),28,fill=(232,242,255))
            for s_ in range(0,int(w)-36,20):
                d.line((x0+18+s_,yy,x0+28+s_,yy),fill=BUB,width=3); d.line((x0+18+s_,yy+58,x0+28+s_,yy+58),fill=BUB,width=3)
            d.text(((x0+SW-22)/2,yy+28),full,font=f,fill=BUB,anchor="mm")
            d.text((SW-28,yy-18),"Scheduled",font=isb(18),fill=GREY,anchor="rm")
            if p>0.84: d.text((SW//2,yy+110),"Delivers by itself, even offline",font=im_(19),fill=GREY,anchor="mm")
SCREENS=dict(track=s_track,photorec=s_photorec,unsend=s_unsend,charge=s_charge,undo3=s_undo3,lift=s_lift,edit=s_edit,closeall=s_closeall,
             replace=s_replace,merge=s_merge,msgrec=s_msgrec,reopen=s_reopen,adaptive=s_adaptive,hide=s_hide,later=s_later)
NOBAR={"lift","closeall","reopen","msgrec","hide","unsend","edit","later"}
PWD,PHT=SW+32,SH+32
_mask=Image.new("L",(SW,SH),0); ImageDraw.Draw(_mask).rounded_rectangle((0,0,SW-1,SH-1),54,fill=255)
def phone(im,tp,p,t,px,py):
    A=CATS[tp["cat"]]; d=ImageDraw.Draw(im)
    d.rounded_rectangle((px+14,py+18,px+PWD+14,py+PHT+18),70,fill=(6,7,14))
    d.rounded_rectangle((px-4,py-4,px+PWD+4,py+PHT+4),74,fill=lerp(NIGHT,A,0.55))
    d.rounded_rectangle((px,py,px+PWD,py+PHT),70,fill=(24,26,36))
    sc=Image.new("RGB",(SW,SH),WHITE); sd=ImageDraw.Draw(sc)
    if tp["kind"] not in NOBAR and tp["kind"]!="replace": sbar(sd)
    if tp["kind"]=="replace": sbar(sd)
    SCREENS[tp["kind"]](sd,sc,p,t,A)
    if tp["kind"] in ("unsend","edit","later"): sbar(sd)
    im.paste(sc,(px+16,py+16),_mask)

# ---------- layout ----------
LX=90
def progress(d,i,p,A):
    gap=8; sw=(W-2*LX-gap*(N-1))/N
    for k in range(N):
        x=LX+k*(sw+gap); d.rounded_rectangle((x,30,x+sw,40),5,fill=(52,56,78))
        if k<i: d.rounded_rectangle((x,30,x+sw,40),5,fill=lerp(NIGHT,CATS[TIPS[k]["cat"]],0.85))
        elif k==i and p>0.02: d.rounded_rectangle((x,30,x+max(10,sw*p),40),5,fill=A)
def chips(d,path,x0,y0,maxw,stage,A,t):
    f=isb(33); hgt=62; x=x0; y=y0
    for k,s in enumerate(path):
        w=tw(s,f)+44
        if x+w>x0+maxw and x>x0: x=x0; y+=hgt+14
        last=k==len(path)-1; lit=k<=stage
        if last and lit:
            g=int(4+3*math.sin(t*5))
            d.rounded_rectangle((x-g,y-g,x+w+g,y+hgt+g),hgt//2+g,outline=lerp(NIGHT,A,0.6),width=3)
            d.rounded_rectangle((x,y,x+w,y+hgt),hgt//2,fill=A); d.text((x+w/2,y+hgt/2-1),s,font=f,fill=INK,anchor="mm")
        elif lit:
            d.rounded_rectangle((x,y,x+w,y+hgt),hgt//2,fill=(40,44,66),outline=A,width=3); d.text((x+w/2,y+hgt/2-1),s,font=f,fill=WHITE,anchor="mm")
        else:
            d.rounded_rectangle((x,y,x+w,y+hgt),hgt//2,fill=(30,33,52),outline=(70,74,100),width=2); d.text((x+w/2,y+hgt/2-1),s,font=f,fill=(150,154,178),anchor="mm")
        x+=w
        if not last:
            d.text((x+17,y+hgt/2-3),"›",font=ib(38),fill=A if lit else (90,94,120),anchor="mm"); x+=34
    return y+hgt
def caption(d,i,t,A):
    ws=WORDS[i]; cur=None
    for k,(a,b,g,w) in enumerate(ws):
        if a<=t: cur=k
    if cur is None: cur=0
    if t>ws[-1][1]+0.5: return
    g=ws[cur][2]; grp=[(k,w) for k,(a,b,gg,w) in enumerate(ws) if gg==g]
    f=ib(42); sp=tw(" ",f)+12; total=sum(tw(w,f) for _,w in grp)+sp*(len(grp)-1)
    x0=LX; y=968
    d.rounded_rectangle((x0-4,y-42,x0+total+52,y+42),26,fill=(8,9,18),outline=(52,56,80),width=2)
    x=x0+24
    for k,w in grp:
        wv=tw(w,f)
        if k==cur: d.rounded_rectangle((x-8,y-28,x+wv+8,y+28),12,fill=A)
        d.text((x,y-1),w,font=f,fill=INK if k==cur else (WHITE if k<cur else (176,180,200)),anchor="lm")
        x+=wv+sp
def tip_frame(i,lt,dur,t):
    tp=TIPS[i]; A=CATS[tp["cat"]]; p=lt/dur; im=bg(tp["cat"],t); d=ImageDraw.Draw(im)
    first=(i==0)
    a=1.0 if first else ease(lt/0.4)
    ox=int((1-a)*-70)
    # ghost number behind the phone
    d.text((1730,560),str(i+1),font=pb(560),fill=lerp(NIGHT,A,0.16),anchor="mm")
    progress(d,i,p,A)
    # badge + category
    d.rounded_rectangle((LX+ox,84,LX+136+ox,220),34,fill=A)
    d.text((LX+68+ox,150),str(i+1),font=fit(str(i+1),pb,96,112),fill=INK,anchor="mm")
    d.text((LX+164+ox,118),f"TIP {i+1} OF {N}",font=isb(28),fill=SOFT,anchor="lm")
    cw=tw(tp["cat"].upper(),ib(26))+40
    d.rounded_rectangle((LX+164+ox,146,LX+164+cw+ox,196),25,outline=A,width=3); d.text((LX+164+cw/2+ox,170),tp["cat"].upper(),font=ib(26),fill=A,anchor="mm")
    tf=fit(max(tp["title"],key=len),pb,104,900)
    d.text((LX+ox,300),tp["title"][0],font=tf,fill=WHITE,anchor="lm")
    d.text((LX+ox,412),tp["title"][1],font=tf,fill=A,anchor="lm")
    np_=len(tp["path"]); stage=min(np_-1,int(p/0.62*np_)) if p<0.62 else np_-1
    yb=chips(d,tp["path"],LX+ox,500,930,stage,A,t)
    wy=yb+52
    wa=1.0 if first else ease((lt-0.3)/0.4)
    d.rounded_rectangle((LX,wy-26,LX+8,wy+26),4,fill=A)
    d.text((LX+28+int((1-wa)*-30),wy-2),tp["why"],font=fit(tp["why"],im_,38,900),fill=WHITE,anchor="lm")
    d.text((LX+28,wy+50),tp["note"],font=ir(28),fill=GREY,anchor="lm")
    caption(d,i,t,A)
    px=1130; py=36+int(7*math.sin(t*1.25))+(0 if first else int((1-ease(lt/0.45))*90))
    phone(im,tp,p,t,px,py)
    d=ImageDraw.Draw(im)
    d.text((W-40,H-28),"Illustration. Menus can vary by iOS version and region.",font=ir(22),fill=(120,124,146),anchor="rm")
    if not first and lt<0.3:
        q=ease(lt/0.3); d.rectangle((int(q*W),0,W,H),fill=lerp(NIGHT,A,0.5)); d.rectangle((int(q*W),0,int(q*W)+14,H),fill=A)
    return im
def outro_frame(lt,dur,t):
    im=bg("Safari",t); d=ImageDraw.Draw(im); A=CATS["Messages"]
    d=ImageDraw.Draw(im)
    for k in range(N):
        x=LX+k*((W-2*LX-8*(N-1))/N+8); d.rounded_rectangle((x,30,x+(W-2*LX-8*(N-1))/N,40),5,fill=lerp(NIGHT,CATS[TIPS[k]["cat"]],0.85))
    d.text((LX,118),"Your 15 tricks",font=pb(70),fill=WHITE,anchor="lm")
    cwid=(W-2*LX-2*24)/3
    for k,tp in enumerate(TIPS):
        a=ease((lt-0.15-k*0.05)/0.3)
        if a<=0: continue
        c=k//5; r=k%5; x=LX+c*(cwid+24); y=180+r*84+int((1-a)*40); C=CATS[tp["cat"]]
        d.rounded_rectangle((x,y,x+cwid,y+70),22,fill=(26,29,46),outline=lerp(NIGHT,C,0.6),width=2)
        d.rounded_rectangle((x+8,y+8,x+70,y+62),16,fill=C); d.text((x+39,y+34),str(k+1),font=pb(30),fill=INK,anchor="mm")
        d.text((x+88,y+34),tp["short"],font=fit(tp["short"],isb,30,cwid-104),fill=WHITE,anchor="lm")
    b=back((lt-0.7)/0.45)
    if b>0.02:
        y=650+int((1-b)*60)
        d.text((W//2,y+30),"Which one did you not know?",font=pb(76),fill=WHITE,anchor="mm")
        cw=tw("Comment below",pb(60))+90; pul=int(5*math.sin(t*4))
        d.rounded_rectangle((W//2-cw/2-pul,y+96-pul,W//2+cw/2+pul,y+196+pul),50+pul,fill=A); d.text((W//2,y+144),"Comment below",font=pb(60),fill=INK,anchor="mm")
    u=ease((lt-1.1)/0.4)
    if u>0:
        y=900+int((1-u)*50); s="Full guides: kittenpawtutorials.com/en"
        wv=tw(s,isb(46))+80
        d.rounded_rectangle((W//2-wv/2,y,W//2+wv/2,y+92),30,fill=(8,9,18),outline=CATS["Safari"],width=3)
        d.text((W//2,y+45),s,font=isb(46),fill=WHITE,anchor="mm")
    if lt<0.3:
        q=ease(lt/0.3); d.rectangle((int(q*W),0,W,H),fill=lerp(NIGHT,CATS["Safari"],0.5))
    return im
def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st
    if k==N: return outro_frame(lt,dur,t)
    return tip_frame(k,lt,dur,t)
def thumb():
    im=bg("Messages",1.0).resize((1280,720),Image.LANCZOS); d=ImageDraw.Draw(im)
    d.text((70,250),"15",font=pb(400),fill=CATS["Messages"],anchor="lm")
    d.text((80,470),"iPHONE",font=pb(130),fill=WHITE,anchor="lm"); d.text((80,600),"TRICKS",font=pb(130),fill=CATS["Battery"],anchor="lm")
    big=Image.new("RGB",(W,H),NIGHT); phone(big,TIPS[14],0.86,0.3,600,60)
    ph=big.crop((580,40,580+PWD+50,40+PHT+50)).resize((int((PWD+50)*0.66),int((PHT+50)*0.66)),Image.LANCZOS)
    m=Image.new("L",(PWD+50,PHT+50),0); ImageDraw.Draw(m).rounded_rectangle((16,16,PWD+24,PHT+24),74,fill=255); m=m.resize(ph.size,Image.LANCZOS)
    im.paste(ph.rotate(-7,resample=Image.BICUBIC,expand=True),(850,10),m.rotate(-7,resample=Image.BICUBIC,expand=True))
    d=ImageDraw.Draw(im); d.rounded_rectangle((560,90,860,170),40,fill=FING); d.text((710,129),"THIS WEEK",font=pb(44),fill=WHITE,anchor="mm")
    return im

if len(sys.argv)>1 and sys.argv[1]=="preview":
    print("TOT",TOT,[round(b[0],2) for b in bounds])
    os.makedirs("prev",exist_ok=True)
    for k,(st,en) in enumerate(bounds):
        sheet=Image.new("RGB",(960*2,540*2))
        for j,q in enumerate((0.0,0.3,0.6,0.92) if k<N else (0.05,0.3,0.6,0.9)):
            sheet.paste(frame(st+(en-st)*q).resize((960,540)),(960*(j%2),540*(j//2)))
        sheet.save(f"prev/s{k:02d}.png")
    frame(0.0).save("prev/first.png"); thumb().save("thumb.jpg",quality=92); sys.exit()
if len(sys.argv)>2 and sys.argv[1]=="shot":
    for a in sys.argv[2:]: frame(float(a)).save(f"prev/shot_{a}.png")
    sys.exit()

if len(sys.argv)>1 and sys.argv[1]=="test":
    for fi in range(0,int(TOT*FPS),7): frame(fi/FPS)
    print("test ok"); sys.exit()
NF=int(TOT*FPS)
pr=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(NF): pr.stdin.write(frame(fi/FPS).tobytes())
pr.stdin.close(); pr.wait()
thumb().save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
