import os, sys, math, json, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
# Top5tech WEEKLY long-form (16:9, 1920x1080, 30 fps): "16 iPhone Tips and Tricks for iOS 27" (week ending 2026-12-19).
# Tips come from the week's Shorts guides: calculator, settings (Stolen Device Protection), screenshots, alarms,
# lock screen. Best performers first (Calculator led the week), Math Notes saved for last. No intro: tip 1 is
# being typed on screen from frame 0. Every path re-checked against Apple's iPhone User Guide (iOS 27) on 2026-12-19.
# Look: "calculator graphite". Charcoal field with drifting squared math paper grid and round key outlines,
# key orange as the lead colour plus one accent per feature area (security coral, screenshots sky, clock lemon,
# lock screen violet). Archivo Black headlines + Fira Sans UI. Layout (mirrors last week on purpose): phone on the
# LEFT acting the tip out, text on the right: round number key, title, menu path chips that light up step by step
# (last step filled), why line, spoken-word captions. 16 small keys top right as the progress counter plus a thin
# bar. Cut: the number key "presses" and an accent circle irises down into it. Music: 100 bpm A minor, soft
# electric piano stabs, sub bass and a brushed tick, about 11 dB under the voice. Voice af_heart.
B="/home/claude/tts"; O=f"{B}/top5_weekly_20261219"; os.makedirs(O,exist_ok=True); os.chdir(O)
W,H,FPS,SR=1920,1080,30,24000
GF="/usr/share/fonts/truetype/google-fonts/ofl"
_fc={}
def _f(p,s):
    k=(p,int(s))
    if k not in _fc: _fc[k]=ImageFont.truetype(p,int(s))
    return _fc[k]
def ab(s): return _f(f"{GF}/archivoblack/ArchivoBlack-Regular.ttf",s)
def fb(s): return _f(f"{GF}/firasans/FiraSans-Bold.ttf",s)
def fs(s): return _f(f"{GF}/firasans/FiraSans-SemiBold.ttf",s)
def fm(s): return _f(f"{GF}/firasans/FiraSans-Medium.ttf",s)
def fr(s): return _f(f"{GF}/firasans/FiraSans-Regular.ttf",s)

GRAPH=(24,24,27); WHITE=(255,255,255); INK=(20,20,24); GREY=(142,142,150); SOFT=(214,214,220)
FING=(255,69,58); BLUE=(10,132,255); LINE=(224,224,230); CARD=(255,255,255); PAGE=(242,242,247); GREEN=(52,199,89)
ORANGE=(255,159,10); YEL=(255,230,120)
CATS={"Calculator":(255,159,10),"Security":(255,110,100),"Screenshots":(90,200,250),"Clock":(255,221,70),"Lock Screen":(191,160,255)}

TIPS=[
 dict(cat="Calculator",kind="cdel",title=["Delete","one digit"],short="Delete one digit",
  path=["Calculator","Type a number","Delete key"],chap="Calculator › Delete key",
  why="One wrong digit should not cost you the whole number",note="Each tap removes one more digit",clicks=[0.05,0.1,0.15,0.2,0.25,0.57,0.74],
  say=["Sixteen iPhone tricks, starting now.","One. Typed a wrong digit in Calculator?","Do not clear the whole thing.","Tap the Delete key,","and only the last digit goes."]),
 dict(cat="Security",kind="sdp",title=["Stolen Device","Protection"],short="Stolen Device Protection",
  path=["Settings","Face ID & Passcode","Enter passcode","Stolen Device Protection","On"],
  chap="Settings › Face ID & Passcode › Stolen Device Protection",
  why="A passcode alone is no longer enough for a thief",note="Touch ID models: Touch ID & Passcode",clicks=[0.28,0.52,0.7],
  say=["Two. Stolen Device Protection.",("In Settings, tap Face I D and Passcode,","In Settings, tap Face ID & Passcode,"),"enter your passcode,","and switch on Stolen Device Protection.","Now sensitive changes need your face or fingerprint,","not just the passcode."]),
 dict(cat="Calculator",kind="cconv",title=["Unit and currency","converter"],short="Convert units and currency",
  path=["Calculator","Change Mode button","Convert","Pick units"],chap="Calculator › Change Mode button › Convert",
  why="Miles, kilos and currencies without a search",note="The result updates as you type",clicks=[0.17,0.39,0.56,0.66,0.76],
  say=["Three. Calculator is also a converter.","Tap the Change Mode button,","then tap Convert.","Pick your units or currencies,","and it converts as you type."]),
 dict(cat="Screenshots",kind="backtap",title=["Tap the back","to screenshot"],short="Back Tap screenshot",
  path=["Settings","Accessibility","Touch","Back Tap","Double Tap","Screenshot"],
  chap="Settings › Accessibility › Touch › Back Tap › Double Tap › Screenshot",
  why="No more squeezing two buttons at once",note="iPhone 8 or later",clicks=[0.15,0.31,0.62,0.68],
  say=["Four. Take a screenshot without the buttons.","In Settings, open Accessibility, then Touch, then Back Tap.","Tap Double Tap, and choose Screenshot.","Now tap the back of your iPhone twice."]),
 dict(cat="Clock",kind="alarmvol",title=["Separate","alarm volume"],short="Separate alarm volume (iOS 27)",
  path=["Settings","Sounds & Haptics","Alarms and Timers","Match Ringtone Volume off","Drag the slider"],
  chap="Settings › Sounds & Haptics › Alarms and Timers › turn off Match Ringtone Volume",
  why="A loud alarm and a quiet ringtone at the same time",note="New in iOS 27",clicks=[0.4,0.62],
  say=[("Five. New in i O S twenty seven,","Five. New in iOS 27,"),"your alarm gets its own volume.",("In Settings, tap Sounds and Haptics.","In Settings, tap Sounds & Haptics."),"Under Alarms and Timers, turn off Match Ringtone Volume,","then drag the slider."]),
 dict(cat="Calculator",kind="ccopy",title=["Copy","the answer"],short="Copy the result",
  path=["Calculator","Touch and hold the result","Copy"],chap="Calculator › touch and hold the result › Copy",
  why="Paste the exact number, no retyping",note="Works for any result in the display",clicks=[0.2,0.5,0.7],
  say=["Six. Need that answer in another app?","Touch and hold the result,","and tap Copy.","Then paste it anywhere.","No retyping, no typos."]),
 dict(cat="Screenshots",kind="fullpage",title=["Full page","screenshot"],short="Full Page screenshot",
  path=["Open a web page","Take a screenshot","Full Page"],chap="take a screenshot › Full Page",
  why="The whole article in one capture",note="Works in Safari and other apps with long pages",clicks=[0.22,0.46],
  say=["Seven. Capture an entire web page.","Open the page and take a screenshot,","then tap Full Page.","You get everything,","not only what fits on the screen."]),
 dict(cat="Clock",kind="snooze",title=["Your own","snooze time"],short="Snooze Duration",
  path=["Clock","Alarms","Tap the alarm","Snooze Duration"],chap="Clock › Alarms › tap the alarm › Snooze Duration",
  why="Nine minutes is no longer the only choice",note="Snooze has to be turned on",clicks=[0.46,0.72],
  say=["Eight. Is nine minutes of snooze too long?","Open Clock, tap Alarms, and tap your alarm.","With Snooze turned on, tap Snooze Duration,","and choose how long the alarm should pause."]),
 dict(cat="Lock Screen",kind="clock",title=["A taller","Lock Screen clock"],short="Taller Lock Screen clock",
  path=["Touch and hold the Lock Screen","Customize","Drag the clock corner down","Done"],
  chap="touch and hold the Lock Screen › Customize › drag the bottom right corner of the clock",
  why="Read the time from across the room",note="Tap the time to change its font too",clicks=[0.34,0.52,0.88],
  say=["Nine. Make the Lock Screen clock taller.","Touch and hold the Lock Screen, and tap Customize.","Then drag the bottom right corner of the clock down,","and tap Done."]),
 dict(cat="Calculator",kind="cpct",title=["Add a tip","with %"],short="Add a percentage",
  path=["Amount","+","Percentage","%","="],chap="Calculator › amount › + › percentage › % › =",
  why="Tip or tax added in one line",note="100 + 15% = 115",clicks=[0.08,0.14,0.2,0.32,0.44,0.5,0.62,0.76],
  say=["Ten. Adding a tip, or tax?","Type the amount, and tap plus.","Type the percentage, then tap the percent key,","and tap equals.",("One hundred plus fifteen percent gives one hundred fifteen.","100 + 15% gives 115.")]),
 dict(cat="Screenshots",kind="scap",title=["Bring back the","small preview"],short="Small screenshot preview",
  path=["Settings","General","Screen Capture","Full-Screen Previews off"],
  chap="Settings › General › Screen Capture › turn off Full-Screen Previews",
  why="A screenshot no longer takes over the screen",note="iOS 26 and later",clicks=[0.36,0.6],
  say=["Eleven. Miss the small screenshot preview?","In Settings, tap General, then Screen Capture,",("and turn off Full Screen Previews.","and turn off Full-Screen Previews."),"Screenshots go back to a small thumbnail","in the corner."]),
 dict(cat="Clock",kind="stopplay",title=["A timer that","stops your music"],short="Stop Playing timer",
  path=["Clock","Timers","When Timer Ends","Stop Playing"],chap="Clock › Timers › When Timer Ends › Stop Playing",
  why="Fall asleep without draining the battery",note="Stop Playing is at the bottom of the list",clicks=[0.26,0.56,0.86],
  say=["Twelve. Fall asleep to music, and let it stop by itself.","Open Clock, tap Timers, and set a time.","Tap When Timer Ends,","scroll to the bottom, and choose Stop Playing."]),
 dict(cat="Lock Screen",kind="count",title=["Notifications","as a number"],short="Notification Count",
  path=["Settings","Notifications","Display As","Count"],chap="Settings › Notifications › Display As › Count",
  why="A clean Lock Screen that still tells you what is waiting",note="Tap the count to see them all",clicks=[0.32,0.5],
  say=["Thirteen. A messy pile of notifications?","In Settings, tap Notifications.","Under Display As, tap Count.","The Lock Screen shows just a number,","until you tap it."]),
 dict(cat="Lock Screen",kind="flash",title=["Swap the","flashlight button"],short="Swap the flashlight control",
  path=["Touch and hold the Lock Screen","Customize","Remove button","Add a control"],
  chap="touch and hold the Lock Screen › Customize › Remove button › add a control",
  why="Put something you use in that corner",note="Works for both bottom controls",clicks=[0.45,0.61,0.75,0.88],
  say=["Fourteen. Never use the flashlight button on the Lock Screen?","Touch and hold the Lock Screen, and tap Customize.","Tap the Remove button on the flashlight,","then add a control you actually use."]),
 dict(cat="Security",kind="cclock",title=["Lock down","Control Center"],short="Control Center off when locked",
  path=["Settings","Face ID & Passcode","Allow Access When Locked","Control Center off"],
  chap="Settings › Face ID & Passcode › Allow Access When Locked › turn off Control Center",
  why="Nobody can flip your switches without unlocking",note="You lose quick access while locked too",clicks=[0.4,0.7],
  say=["Fifteen. Anyone can open Control Center on a locked iPhone.",("To stop that, open Settings, then Face I D and Passcode.","To stop that, open Settings, then Face ID & Passcode."),"Under Allow Access When Locked,","turn off Control Center."]),
 dict(cat="Calculator",kind="cnotes",title=["Math Notes","solves it for you"],short="Math Notes",
  path=["Calculator","Change Mode button","Math Notes","New note","Type a sum and ="],
  chap="Calculator › Change Mode button › Math Notes › type a sum and an equals sign",
  why="Type it like a sentence, get the answer",note="Also works in the Notes app",clicks=[0.1,0.3,0.44,0.8],
  say=["And sixteen, the best one. Math Notes.","In Calculator, tap the Change Mode button, then Math Notes.","Start a new note, type a sum,","and add an equals sign.","The answer appears on its own."]),
]
N=len(TIPS)
OUT_SAY=["Which one did you not know? Comment below.","The step by step guides are linked in the description."]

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
        nl=max(1,math.ceil(len(shown)/34)); tgt=len(shown)/nl
        lines=[]; cur=[]
        for w in ws:
            if cur and len(lines)<nl-1 and len(" ".join(cur+[w]))>tgt+3: lines.append(cur); cur=[w]
            else: cur.append(w)
        lines.append(cur); li=0; k=0
        for j,w in enumerate(ws):
            if k>=len(lines[li]): li+=1; k=0
            words.append((t+d*c/tot,t+d*(c+wt[j])/tot,(gi,li),w)); c+=wt[j]; k+=1
        parts.append(a); parts.append(np.zeros(int(0.28*SR))); t+=d+0.28
    parts.append(np.zeros(int(tail*SR)))
    return np.concatenate(parts),words
CACHE=f"{O}/voice.npz"
if os.path.exists(CACHE) and "--fresh" not in sys.argv:
    z=np.load(CACHE,allow_pickle=True); v=z["v"]; bounds=[tuple(x) for x in z["bounds"]]; WORDS=list(z["words"]); TOT=float(z["tot"])
else:
    aud=[]; bounds=[]; WORDS=[]; t=0.0
    for i,tp in enumerate(TIPS):
        a,ws=build(tp["say"],0.0 if i==0 else 0.3,0.9,t); aud.append(a); WORDS.append(ws)
        d=len(a)/SR; bounds.append((t,t+d)); t+=d
    a,ws=build(OUT_SAY,0.35,3.4,t); aud.append(a); WORDS.append(ws); d=len(a)/SR; bounds.append((t,t+d)); t+=d
    TOT=t; v=np.concatenate(aud); v=v/np.abs(v).max()*0.9
    wo=np.empty(len(WORDS),dtype=object)
    for k_,w_ in enumerate(WORDS): wo[k_]=w_
    np.savez(CACHE,v=v,bounds=np.array(bounds),words=wo,tot=TOT)
def add(buf,at,sig):
    a0=int(at*SR)
    if a0>=len(buf) or a0<0: return
    a1=min(len(buf),a0+len(sig)); buf[a0:a1]+=sig[:a1-a0]
beat=60/100; bar=beat*4; LOOP=int(bar*4*SR); loop=np.zeros(LOOP+SR*3)
CH=[(110.0,[220.0,261.63,329.63]),(87.31,[220.0,261.63,349.23]),(130.81,[196.0,261.63,329.63]),(98.0,[196.0,246.94,293.66])]
def epiano(f,dur=0.7):
    x=np.arange(int(dur*SR))/SR
    return (np.sin(2*np.pi*f*x+1.6*np.sin(2*np.pi*f*2*x)*np.exp(-x*7)))*np.exp(-x*4.2)*np.minimum(1,x/0.004)
def sub(f,dur):
    x=np.arange(int(dur*SR))/SR; return np.sin(2*np.pi*f*x)*np.minimum(1,x/0.02)*np.minimum(1,(dur-x)/0.08)
rng=np.random.default_rng(7)
def tick(g=1.0):
    x=np.arange(int(0.05*SR))/SR; n=rng.standard_normal(len(x)); n=np.diff(n,prepend=0)
    return n*np.exp(-x*90)*g
for b_,(root,tri) in enumerate(CH):
    t0=b_*bar
    add(loop,t0,sub(root/2,beat*1.5)*0.55); add(loop,t0+beat*2.5,sub(root/2,beat*1.2)*0.45)
    for st_ in (0.5,1.5,2.75,3.5):
        for f in tri: add(loop,t0+st_*beat,epiano(f*2)*0.11)
    add(loop,t0+3*beat,epiano(tri[2]*4,0.5)*0.07)
    for q in range(8): add(loop,t0+q*beat/2,tick(0.05 if q%2 else 0.022))
loop[:SR*3]+=loop[LOOP:LOOP+SR*3]; loop=loop[:LOOP]
mus=np.tile(loop,int(len(v)/LOOP)+1)[:len(v)]
tt=np.arange(len(v))/SR
act=np.abs(v)>0.02
vr=np.sqrt(np.mean(v[act]**2)); mr=np.sqrt(np.mean(mus**2))
mus*=vr/mr*10**(-11/20)
fx=np.zeros_like(v)
def click(at,g=0.2):
    x=np.arange(int(0.045*SR))/SR
    add(fx,at,(np.sin(2*np.pi*1500*x)+0.6*np.sin(2*np.pi*2600*x))*np.exp(-x*120)*g)
def pop(at,g=0.22):
    x=np.arange(int(0.18*SR))/SR
    add(fx,at,np.sin(2*np.pi*(520-300*x/0.18)*x)*np.exp(-x*20)*g)
for i,tp in enumerate(TIPS):
    st,en=bounds[i]
    if i>0: pop(st+0.02)
    for c in tp["clicks"]: click(st+(en-st)*c)
pop(bounds[-1][0]+0.02)
env=np.minimum(1,np.minimum(0.4+tt/0.6,(tt[-1]-tt)/2.0)); env=np.maximum(env,0)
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

# background: charcoal squared paper, drifting, with a glow in the category colour behind the phone
GRID=Image.new("RGB",(W+120,H+120),GRAPH); _g=ImageDraw.Draw(GRID)
for x in range(0,W+121,60): _g.line((x,0,x,H+120),fill=(36,36,41) if x%240 else (46,46,52),width=2)
for y in range(0,H+121,60): _g.line((0,y,W+120,y),fill=(36,36,41) if y%240 else (46,46,52),width=2)
GLOW={}
for c,A in CATS.items():
    g=Image.new("L",(W//8,H//8),0); gd=ImageDraw.Draw(g)
    gd.ellipse((0,10,105,125),fill=150); gd.ellipse((170,-30,250,40),fill=60)
    GLOW[c]=(g.filter(ImageFilter.GaussianBlur(16)).resize((W,H),Image.BICUBIC),Image.new("RGB",(W,H),lerp(GRAPH,A,0.5)))
KEYS=[((k*263)%W,(k*419)%H,34+(k*37)%60,0.5+(k%4)*0.3,"+-x=%/"[k%6]) for k in range(13)]
def bg(cat,t):
    ox=int((t*9)%60); oy=int((t*6)%60)
    im=GRID.crop((ox,oy,ox+W,oy+H)); m,colr=GLOW[cat]; im.paste(colr,(0,0),m)
    d=ImageDraw.Draw(im); A=CATS[cat]
    for k,(x,y,s,sp,ch) in enumerate(KEYS):
        if x<660: continue
        yy=(y-t*14*sp)%(H+240)-120; xx=x+18*math.sin(t*0.4+k)
        col=lerp(GRAPH,A,0.16+0.08*(k%3))
        d.ellipse((xx-s,yy-s,xx+s,yy+s),outline=col,width=3)
        d.text((xx,yy-2),{"x":"×","/":"÷","-":"−"}.get(ch,ch),font=fm(s),fill=col,anchor="mm")
    return im

# ---------- phone screen toolkit (screen is SWxSH) ----------
SW,SH=452,936
def sbar(d,fg=INK):
    d.text((50,36),"9:41",font=fs(21),fill=fg,anchor="mm")
    d.rounded_rectangle((SW//2-58,18,SW//2+58,52),17,fill=(8,8,10))
    d.rounded_rectangle((SW-72,28,SW-36,44),5,outline=fg,width=2); d.rectangle((SW-69,31,SW-48,41),fill=fg)
def nav(d,title,back_=None,right=None):
    d.text((SW//2,98),title,font=fit(title,fb,25,240),fill=INK,anchor="mm")
    if back_: d.text((16,98),"‹ "+back_,font=fit("‹ "+back_,fm,21,120),fill=BLUE,anchor="lm")
    if right: d.text((SW-20,98),right,font=fs(22),fill=BLUE,anchor="rm")
def finger(d,x,y,t,hold=False):
    q=(t*1.5)%1; rr=int(24+34*q)
    d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=FING,width=max(2,int(7*(1-q))))
    d.ellipse((x-24,y-24,x+24,y+24),fill=(255,218,214),outline=FING,width=6)
    if hold: d.arc((x-37,y-37,x+37,y+37),-90,-90+360*((t*0.9)%1),fill=FING,width=5)
def toggle(d,x,y,q):
    d.rounded_rectangle((x,y,x+68,y+40),20,fill=lerp((208,208,214),GREEN,q))
    kx=x+20+28*q; d.ellipse((kx-17,y+3,kx+17,y+37),fill=WHITE)
def section(d,y,text): d.text((34,y),text,font=fm(17),fill=GREY,anchor="lm")
def card(d,y,rows,hi=None,h=64):
    """rows: (label, right text or None, toggle q or None). Returns row centre ys."""
    d.rounded_rectangle((16,y,SW-16,y+h*len(rows)),20,fill=CARD)
    ys=[]
    for k,(l,r_,tg) in enumerate(rows):
        yy=y+k*h
        if k==hi: d.rounded_rectangle((16,yy,SW-16,yy+h),20,fill=YEL)
        if k and k!=hi and k-1!=hi: d.line((36,yy,SW-16,yy),fill=LINE,width=2)
        maxw=SW-72-(90 if tg is not None else (tw(r_,fr(20))+30 if r_ else 20))
        d.text((36,yy+h/2),l,font=fit(l,fm,22,maxw),fill=INK,anchor="lm")
        if tg is not None: toggle(d,SW-102,yy+h/2-20,tg)
        elif r_ is not None: d.text((SW-34,yy+h/2),r_+" ›",font=fr(20),fill=GREY,anchor="rm")
        ys.append(yy+h/2)
    return ys
def pill(d,text,y,a,col=GREEN,fg=WHITE):
    a=back(a)
    if a<=0.02: return
    f=fs(22); w=tw(text,f)+48; yy=y+int((1-a)*24)
    d.rounded_rectangle((SW/2-w/2,yy,SW/2+w/2,yy+50),25,fill=col); d.text((SW/2,yy+24),text,font=f,fill=fg,anchor="mm")
def menu(d,x0,y0,labels,hi,a,w=250,h=58):
    a=ease(a)
    if a<=0: return
    y0=y0+int((1-a)*26)
    d.rounded_rectangle((x0+4,y0+6,x0+w+4,y0+len(labels)*h+18),22,fill=(10,10,12))
    d.rounded_rectangle((x0,y0,x0+w,y0+len(labels)*h+12),22,fill=(248,248,251))
    for k,l in enumerate(labels):
        y=y0+6+k*h
        if k==hi: d.rounded_rectangle((x0+7,y+3,x0+w-7,y+h-3),16,fill=YEL)
        d.text((x0+24,y+h/2),l,font=(fs if k==hi else fm)(23),fill=INK,anchor="lm")
def flash(im,q):
    if q>0: im.paste(Image.blend(im,Image.new("RGB",im.size,WHITE),cl(q)),(0,0))
def slider(d,x0,x1,y,val,col=BLUE):
    d.rounded_rectangle((x0,y-4,x1,y+4),4,fill=(214,214,220)); xk=x0+(x1-x0)*val
    d.rounded_rectangle((x0,y-4,xk,y+4),4,fill=col); d.ellipse((xk-17,y-17,xk+17,y+17),fill=WHITE,outline=(200,200,208),width=2)
    return xk
def webpage(d,y0=120,title=("Weekend trail guide","for beginners")):
    d.text((24,y0),title[0],font=fb(29),fill=INK,anchor="lm"); d.text((24,y0+36),title[1],font=fb(29),fill=INK,anchor="lm")
    d.rounded_rectangle((24,y0+70,SW-24,y0+250),14,fill=(150,200,170))
    d.polygon([(24,y0+250),(170,y0+120),(300,y0+250)],fill=(90,140,120)); d.polygon([(200,y0+250),(340,y0+150),(SW-24,y0+250)],fill=(70,115,100))
    d.ellipse((330,y0+90,380,y0+140),fill=(255,236,170))
    for j in range(16):
        wv=(SW-48)*(0.6+0.4*((j*37)%10)/10); d.rounded_rectangle((24,y0+280+j*26,24+wv,y0+292+j*26),6,fill=(210,212,222))
def safaribar(d):
    y=SH-92; d.rectangle((0,y-12,SW,SH),fill=(246,246,250)); d.rounded_rectangle((16,y,SW-16,y+52),26,fill=WHITE,outline=(206,208,220),width=2)
    d.text((SW//2,y+26),"trailnotes.example",font=fm(20),fill=INK,anchor="mm")

# calculator
KX=[62,171,280,389]; KY=[452,562,672,782,892]; KR=47
KLAB=[["DEL","+/-","%","÷"],["7","8","9","×"],["4","5","6","−"],["1","2","3","+"],["MODE","0",".","="]]
KPOS={KLAB[r][c]:(KX[c],KY[r]) for r in range(5) for c in range(4)}
def calc(d,disp=None,expr="",hi=None,keys=True):
    d.rectangle((0,0,SW,SH),fill=(0,0,0)); sbar(d,WHITE)
    if disp is not None:
        if expr: d.text((SW-30,236),expr,font=fr(30),fill=(150,150,158),anchor="rm")
        d.text((SW-28,318),disp,font=fit(disp,fr,96,SW-56),fill=WHITE,anchor="rm")
    if not keys: return
    for r in range(5):
        for c in range(4):
            l=KLAB[r][c]; x,y=KX[c],KY[r]
            col=(255,159,10) if c==3 else ((165,165,170) if r==0 else (51,51,54))
            fg=INK if (r==0 and c<3) else WHITE
            if l==hi: col=lerp(col,WHITE,0.45); d.ellipse((x-KR-6,y-KR-6,x+KR+6,y+KR+6),outline=FING,width=4)
            d.ellipse((x-KR,y-KR,x+KR,y+KR),fill=col)
            if l=="DEL":
                d.polygon([(x-24,y),(x-8,y-16),(x+24,y-16),(x+24,y+16),(x-8,y+16)],outline=fg,width=4)
                d.line((x,y-7,x+14,y+7),fill=fg,width=4); d.line((x,y+7,x+14,y-7),fill=fg,width=4)
            elif l=="MODE":
                d.rounded_rectangle((x-16,y-22,x+16,y+22),6,outline=fg,width=4); d.line((x-8,y-11,x+8,y-11),fill=fg,width=4)
                for a_ in (-7,7):
                    for b_ in (2,12): d.ellipse((x+a_-3,y+b_-3,x+a_+3,y+b_+3),fill=fg)
            else: d.text((x,y-3),l,font=fm(44 if len(l)==1 else 30),fill=fg,anchor="mm")

# lock screen
def _grad(c0,c1,c2):
    yy=np.linspace(0,1,SH)[:,None,None]; xx=np.linspace(0,1,SW)[None,:,None]
    a=np.array(c0)[None,None,:]*(1-yy)+np.array(c1)[None,None,:]*yy
    a=a*(1-0.35*xx)+np.array(c2)[None,None,:]*0.35*xx
    return Image.fromarray(a.astype(np.uint8))
WALL=dict(a=_grad((70,50,150),(230,120,160),(255,190,120)),b=_grad((20,70,110),(60,170,160),(180,230,180)),c=_grad((18,20,40),(60,50,110),(30,30,60)))
_ck=Image.new("L",(340,130),0); ImageDraw.Draw(_ck).text((170,62),"9:41",font=fb(140),fill=255,anchor="mm")
_ck=_ck.crop(_ck.getbbox())
def lockscreen(d,im,wall,scale=1.0,edit=False,date=True,clock=True):
    im.paste(WALL[wall],(0,0)); sbar(d,WHITE)
    if date: d.text((SW//2,116),"Saturday, December 19",font=fs(24),fill=WHITE,anchor="mm")
    if clock:
        w,h=_ck.size; hh=int(h*scale); ck=_ck.resize((w,hh),Image.LANCZOS)
        im.paste(Image.new("RGB",(w,hh),WHITE),((SW-w)//2,150),ck)
        return ((SW-w)//2,150,(SW+w)//2,150+hh)
def torch(d,x,y,fg=WHITE):
    d.polygon([(x-13,y-22),(x+13,y-22),(x+8,y-8),(x-8,y-8)],fill=fg); d.rounded_rectangle((x-8,y-6,x+8,y+24),4,fill=fg)
def camglyph(d,x,y,fg=WHITE):
    d.rounded_rectangle((x-22,y-13,x+22,y+17),7,outline=fg,width=4); d.ellipse((x-9,y-7,x+9,y+11),outline=fg,width=4); d.rectangle((x-9,y-20,x+3,y-13),fill=fg)
def calcglyph(d,x,y,fg=WHITE):
    d.rounded_rectangle((x-15,y-21,x+15,y+21),6,outline=fg,width=4); d.line((x-7,y-11,x+7,y-11),fill=fg,width=4)
    for a_ in (-6,6):
        for b_ in (1,11): d.ellipse((x+a_-3,y+b_-3,x+a_+3,y+b_+3),fill=fg)
def timerglyph(d,x,y,fg=WHITE):
    d.ellipse((x-19,y-16,x+19,y+22),outline=fg,width=4); d.line((x,y+3,x+9,y-6),fill=fg,width=4); d.rectangle((x-5,y-24,x+5,y-19),fill=fg)
def control(d,x,y,glyph,col=(40,40,48)):
    d.ellipse((x-42,y-42,x+42,y+42),fill=col)
    if glyph: glyph(d,x,y)

# ---------- the 16 demos (p = progress through the tip, t = absolute time) ----------
def s_cdel(d,im,p,t,A):
    seq=[("4",0.05),("8",0.10),(".",0.15),("5",0.20),("5",0.25)]
    s="".join(ch for ch,a in seq if p>=a) or "0"
    hi=None
    for ch,a in seq:
        if a-0.02<p<a+0.035: hi=ch
    if p>=0.57: s="48.5"
    if p>=0.74: s="48.50"
    if 0.52<p<0.62: hi="DEL"
    if 0.70<p<0.79: hi="0"
    calc(d,s,hi=hi)
    if 0.3<p<0.57:
        f=fit("48.55",fr,96,SW-56); wl=tw("5",f)
        d.rounded_rectangle((SW-28-wl-2,372,SW-26,380),4,fill=FING)
        d.text((SW-30,404),"wrong digit",font=fm(22),fill=FING,anchor="rm")
    if hi: finger(d,KPOS[hi][0]+8,KPOS[hi][1]+14,t)
    pill(d,"Fixed, nothing cleared",150,P(p,0.8,0.88))
def s_sdp(d,im,p,t,A):
    d.rectangle((0,0,SW,SH),fill=PAGE); sbar(d)
    if p<0.42:
        nav(d,"Face ID & Passcode",back_="Settings")
        section(d,160,"USE FACE ID FOR")
        card(d,180,[("iPhone Unlock",None,1),("Wallet & Apple Pay",None,1),("Password AutoFill",None,1)])
        ys=card(d,410,[("Stolen Device Protection","Off",None)],hi=0 if p>0.12 else None,h=72)
        card(d,520,[("Turn Passcode Off",None,None),("Change Passcode",None,None)])
        if 0.2<p<0.4: finger(d,300,ys[0]+10,t)
    else:
        nav(d,"Stolen Device Protection",back_="Back")
        q=ease(P(p,0.5,0.58)); cx=SW//2
        d.polygon([(cx,160),(cx+56,182),(cx+56,240),(cx,292),(cx-56,240),(cx-56,182)],fill=lerp((190,190,198),GREEN,q))
        if q>0.5: check(d,cx,226,22,w=8)
        ys=card(d,330,[("Stolen Device Protection",None,q)],hi=0 if p<0.62 else None,h=72)
        if 0.44<p<0.56: finger(d,SW-66,ys[0]+10,t)
        a=ease(P(p,0.64,0.74))
        if a>0:
            section(d,444,"REQUIRE SECURITY DELAY")
            yy=card(d,464,[("Away from Familiar Locations",None,None),("Always",None,None)])
            check(d,SW-52,yy[0],9,col=BLUE,w=4)
        pill(d,"Face ID now required",660,P(p,0.78,0.86))
def s_cconv(d,im,p,t,A):
    if p<0.48:
        calc(d,"0",hi="MODE" if 0.1<p<0.24 else None)
        if 0.1<p<0.22: finger(d,KPOS["MODE"][0]+8,KPOS["MODE"][1]+10,t)
        if p>0.2:
            menu(d,22,560,["Basic","Scientific","Math Notes","Convert"],3,P(p,0.2,0.28))
            if 0.32<p<0.46: finger(d,200,560+6+58*3+34,t)
    else:
        vals=[("2","3.22",0.56),("26","41.84",0.66),("26.2","42.16",0.76)]
        a_,b_="0","0"
        for x,y,at in vals:
            if p>=at: a_,b_=x,y
        calc(d,None)
        for k,(val,unit,code) in enumerate(((a_,"Miles","mi"),(b_,"Kilometers","km"))):
            y=150+k*130
            d.text((SW-28,y+40),val,font=fr(72),fill=WHITE if k==0 else A,anchor="rm")
            d.rounded_rectangle((24,y+12,168,y+68),28,fill=(44,44,48)); d.text((96,y+38),unit,font=fm(22),fill=WHITE,anchor="mm")
            if k==0: d.line((24,y+104,SW-24,y+104),fill=(60,60,66),width=2)
        d.ellipse((SW//2-24,230,SW//2+24,278),fill=(44,44,48)); d.line((SW//2-8,244,SW//2-8,266),fill=A,width=4); d.line((SW//2+8,242,SW//2+8,264),fill=A,width=4)
        for x,y,at in vals:
            if at-0.02<p<at+0.05:
                kx,ky=KPOS[x[-1]]; finger(d,kx+8,ky+12,t)
def s_backtap(d,im,p,t,A):
    if p<0.2 or 0.36<=p<0.52:
        d.rectangle((0,0,SW,SH),fill=PAGE); sbar(d); nav(d,"Back Tap",back_="Touch")
        ys=card(d,170,[("Double Tap","Screenshot" if p>0.3 else "None",None),("Triple Tap","None",None)],hi=0 if (0.08<p<0.2 or p>0.36) else None,h=72)
        if 0.1<p<0.2: finger(d,220,ys[0]+10,t)
        d.text((34,340),"Double or triple tap the back of",font=fr(19),fill=GREY,anchor="lm"); d.text((34,366),"your iPhone to perform actions quickly.",font=fr(19),fill=GREY,anchor="lm")
    elif p<0.36:
        d.rectangle((0,0,SW,SH),fill=PAGE); sbar(d); nav(d,"Double Tap",back_="Back Tap")
        rows=["None","App Switcher","Control Center","Home","Lock Screen","Screenshot","Shake"]
        ys=card(d,170,[(r_,None,None) for r_ in rows],hi=5 if p>0.24 else None)
        check(d,SW-52,ys[5] if p>0.31 else ys[0],9,col=BLUE,w=4)
        if 0.25<p<0.35: finger(d,240,ys[5]+10,t)
    else:
        im.paste(WALL["b"],(0,0)); sbar(d,WHITE)
        for k in range(12):
            x=44+(k%4)*98; y=130+(k//4)*120
            d.rounded_rectangle((x,y,x+70,y+70),18,fill=lerp((255,255,255),[(90,200,250),(255,159,10),(191,160,255),(52,199,89)][k%4],0.75))
        for at in (0.62,0.68):
            q=P(p,at,at+0.07)
            if 0<q<1:
                r=int(30+150*q); d.ellipse((SW//2-r,560-r,SW//2+r,560+r),outline=WHITE,width=max(2,int(10*(1-q))))
        if 0.54<p<0.72:
            d.rounded_rectangle((60,700,SW-60,760),30,fill=(0,0,0)); d.text((SW//2,729),"Tap the back twice",font=fs(24),fill=WHITE,anchor="mm")
        if 0.72<=p<0.8: flash(im,1-P(p,0.72,0.8))
        if p>=0.74:
            d.rounded_rectangle((8,8,SW-8,SH-8),50,outline=WHITE,width=8)
            pill(d,"Screenshot taken",700,P(p,0.76,0.84))
def s_alarmvol(d,im,p,t,A):
    d.rectangle((0,0,SW,SH),fill=PAGE); sbar(d); nav(d,"Sounds & Haptics",back_="Settings")
    section(d,160,"RINGTONE AND ALERTS")
    d.rounded_rectangle((16,180,SW-16,256),20,fill=CARD); slider(d,60,SW-60,218,0.35)
    section(d,300,"ALARMS AND TIMERS")
    q=1-ease(P(p,0.38,0.46)); s=ease(P(p,0.5,0.58))
    hh=72+int(76*s)
    d.rounded_rectangle((16,320,SW-16,320+hh),20,fill=CARD)
    d.rounded_rectangle((16,320,SW-16,392),20,fill=YEL if 0.14<p<0.5 else CARD)
    d.text((36,356),"Match Ringtone Volume",font=fm(22),fill=INK,anchor="lm"); toggle(d,SW-102,336,q)
    if 0.26<p<0.44: finger(d,SW-66,366,t)
    val=0.35+0.55*ease(P(p,0.62,0.84))
    if s>0.6:
        xk=slider(d,60,SW-60,430,val,col=A if False else ORANGE)
        if 0.58<p<0.88: finger(d,xk+6,444,t,hold=True)
    d.rounded_rectangle((SW-150,286,SW-22,312),13,fill=ORANGE); d.text((SW-86,298),"NEW IN iOS 27",font=fb(15),fill=INK,anchor="mm")
    y0=330+hh+10
    section(d,y0+20,"RINGTONE"); card(d,y0+40,[("Ringtone","Reflection",None),("Text Tone","Note",None)])
    if p>0.6:
        d.rounded_rectangle((60,720,SW-60,850),26,fill=INK)
        d.text((SW//2,752),"Alarm",font=fm(20),fill=(180,180,190),anchor="mm")
        for k in range(12):
            on=k<int(12*val); d.rounded_rectangle((92+k*23,780,108+k*23,826),5,fill=ORANGE if on else (70,70,78))
def s_ccopy(d,im,p,t,A):
    calc(d,"115",expr="100 + 15%")
    if 0.12<p<0.44: finger(d,330,326,t,hold=True)
    if 0.28<p<0.6:
        a=back(P(p,0.28,0.36)); y=128+int((1-a)*20)
        d.rounded_rectangle((250,y,400,y+60),20,fill=YEL if p>0.44 else (248,248,251)); d.text((325,y+29),"Copy",font=fs(26),fill=INK,anchor="mm")
        d.polygon([(310,y+60),(340,y+60),(325,y+76)],fill=YEL if p>0.44 else (248,248,251))
        if 0.44<p<0.56: finger(d,340,y+40,t)
    if 0.52<p<0.68: pill(d,"Copied",120,P(p,0.52,0.58))
    a=ease(P(p,0.64,0.76))
    if a>0:
        y=SH-int(330*a)
        d.rounded_rectangle((0,y,SW,SH+40),36,fill=(255,251,235)); d.rounded_rectangle((SW//2-30,y+14,SW//2+30,y+20),3,fill=(200,196,180))
        d.text((30,y+70),"Dinner split",font=fb(32),fill=INK,anchor="lm")
        d.text((30,y+130),"Bill with tip:",font=fr(28),fill=INK,anchor="lm")
        if p>0.8:
            b=back(P(p,0.8,0.86)); x=30+tw("Bill with tip: ",fr(28))
            d.rounded_rectangle((x-6,y+108,x+70,y+152),10,fill=YEL); d.text((x,y+130),"115",font=fb(int(28*b)),fill=INK,anchor="lm")
        elif p>0.7:
            d.rounded_rectangle((200,y+170,320,y+226),18,fill=INK); d.text((260,y+197),"Paste",font=fs(24),fill=WHITE,anchor="mm"); finger(d,280,y+214,t)
def s_fullpage(d,im,p,t,A):
    if p<0.26:
        d.rectangle((0,0,SW,SH),fill=WHITE); sbar(d); webpage(d); safaribar(d)
        if 0.2<=p: flash(im,1-P(p,0.2,0.26))
        return
    d.rectangle((0,0,SW,SH),fill=(28,28,32)); sbar(d,WHITE)
    full=p>0.5
    d.text((24,98),"Done",font=fs(22),fill=BLUE,anchor="lm")
    d.rounded_rectangle((110,74,SW-60,122),24,fill=(58,58,64))
    mid=(110+SW-60)//2
    if full: d.rounded_rectangle((mid,78,SW-64,118),20,fill=A)
    else: d.rounded_rectangle((114,78,mid,118),20,fill=(110,110,118))
    d.text(((114+mid)//2,97),"Screen",font=fs(21),fill=WHITE,anchor="mm"); d.text(((mid+SW-64)//2,97),"Full Page",font=fs(21),fill=INK if full else WHITE,anchor="mm")
    if 0.38<p<0.5: finger(d,(mid+SW-64)//2+10,112,t)
    pg=Image.new("RGB",(SW,1500),WHITE); pd=ImageDraw.Draw(pg); webpage(pd,60)
    for j in range(30):
        wv=(SW-48)*(0.6+0.4*((j*53)%10)/10); pd.rounded_rectangle((24,760+j*24,24+wv,772+j*24),6,fill=(210,212,222))
    pw=300; ph=620
    if not full:
        v_=pg.crop((0,0,SW,int(SW*ph/pw))).resize((pw,ph),Image.LANCZOS); im.paste(v_,(40,170))
        d.rounded_rectangle((40,170,40+pw,170+ph),4,outline=(90,90,98),width=3)
    else:
        sc_=P(p,0.56,0.95); maxo=1500-int(SW*ph/pw); off=int(maxo*(0.5-0.5*math.cos(sc_*math.pi)))
        v_=pg.crop((0,off,SW,off+int(SW*ph/pw))).resize((pw,ph),Image.LANCZOS); im.paste(v_,(40,170))
        d.rounded_rectangle((40,170,40+pw,170+ph),4,outline=A,width=4)
        st=pg.resize((62,206),Image.LANCZOS); im.paste(st,(366,170)); d.rectangle((366,170,428,376),outline=(90,90,98),width=2)
        hy=170+206*off/1500; hh=206*(SW*ph/pw)/1500
        d.rounded_rectangle((362,hy,432,hy+hh),6,outline=A,width=5)
        d.text((397,400),"whole",font=fm(18),fill=(200,200,208),anchor="mm"); d.text((397,422),"page",font=fm(18),fill=(200,200,208),anchor="mm")
    d.rounded_rectangle((40,820,SW-40,880),30,fill=(58,58,64))
    for k in range(5): d.ellipse((80+k*70,836,108+k*70,864),fill=[(255,69,58),(255,214,10),(52,199,89),(10,132,255),(255,255,255)][k])
def s_snooze(d,im,p,t,A):
    d.rectangle((0,0,SW,SH),fill=PAGE); sbar(d); nav(d,"Edit Alarm",back_="Cancel",right="Done")
    d.text((SW//2,200),"7:00",font=fr(96),fill=INK,anchor="mm"); d.text((SW//2+140,214),"AM",font=fm(30),fill=GREY,anchor="mm")
    val="9 min" if p<0.72 else "5 min"
    ys=card(d,290,[("Repeat","Weekdays",None),("Label","Alarm",None),("Sound","Radar",None),("Snooze",None,1),("Snooze Duration",val,None)],hi=4 if p>0.34 else None)
    if 0.38<p<0.48: finger(d,230,ys[4]+10,t)
    if 0.48<p<0.8:
        a=ease(P(p,0.48,0.56)); y=640+int((1-a)*60)
        d.rounded_rectangle((60,y,SW-60,y+240),28,fill=CARD,outline=(210,210,220),width=2)
        d.rounded_rectangle((80,y+96,SW-80,y+144),14,fill=YEL)
        cur=9-4*ease(P(p,0.58,0.72))
        for n in range(1,16):
            yy=y+120+(n-cur)*46
            if y+20<yy<y+220:
                near=abs(n-cur)<0.5
                d.text((SW//2-10,yy),str(n),font=(fb if near else fr)(34 if near else 26),fill=INK if near else GREY,anchor="rm")
                if near: d.text((SW//2+4,yy),"min",font=fm(24),fill=INK,anchor="lm")
        if 0.56<p<0.74: finger(d,SW//2+90,y+120+int(40*math.sin(P(p,0.56,0.74)*math.pi)),t)
    pill(d,"Snooze: 5 minutes",720,P(p,0.82,0.9))
def s_clock(d,im,p,t,A):
    edit=p>0.38
    sc_=1+0.95*ease(P(p,0.54,0.8))
    box=lockscreen(d,im,"a",scale=sc_,date=not edit)
    if not edit:
        if 0.06<p<0.26: finger(d,SW//2,520,t,hold=True)
        if p>0.2:
            a=back(P(p,0.2,0.28)); y=800+int((1-a)*40)
            d.rounded_rectangle((SW//2-110,y,SW//2+110,y+60),30,fill=YEL if p>0.28 else WHITE); d.text((SW//2,y+29),"Customize",font=fs(25),fill=INK,anchor="mm")
            if 0.28<p<0.38: finger(d,SW//2+96,y+50,t)
        control(d,70,860,torch); control(d,SW-70,860,camglyph)
    else:
        x0,y0,x1,y1=box
        d.rounded_rectangle((x0-16,y0-12,x1+16,y1+12),18,outline=WHITE,width=3)
        d.ellipse((x1+16-15,y1+12-15,x1+16+15,y1+12+15),fill=WHITE,outline=A,width=5)
        if 0.46<p<0.82: finger(d,x1+22,y1+24,t,hold=True)
        d.rounded_rectangle((SW-112,76,SW-20,120),22,fill=YEL if p>0.84 else WHITE); d.text((SW-66,97),"Done",font=fs(22),fill=INK,anchor="mm")
        if 0.84<p<0.94: finger(d,SW-56,112,t)
        d.rounded_rectangle((60,820,SW-60,880),30,fill=(0,0,0)); d.text((SW//2,849),"Drag the corner down",font=fs(22),fill=WHITE,anchor="mm")
def s_cpct(d,im,p,t,A):
    seq=[("1",0.08),("0",0.14),("0",0.20),("+",0.32),("1",0.44),("5",0.50),("%",0.62),("=",0.76)]
    hi=None; n=0
    for k,(ch,a) in enumerate(seq):
        if p>=a: n=k+1
        if a-0.02<p<a+0.04: hi=ch
    disp=["0","1","10","100","100","1","15","15%","115"][n]
    expr=["","","","","100 +","100 +","100 +","100 + 15%","100 + 15%"][n]
    calc(d,disp,expr=expr if n>=4 else "",hi=hi)
    if hi: finger(d,KPOS[hi][0]+8,KPOS[hi][1]+12,t)
    pill(d,"Tip added: 115",140,P(p,0.8,0.88),col=ORANGE,fg=INK)
def s_scap(d,im,p,t,A):
    if p<0.52:
        d.rectangle((0,0,SW,SH),fill=PAGE); sbar(d); nav(d,"Screen Capture",back_="General")
        q=1-ease(P(p,0.34,0.42))
        ys=card(d,170,[("Full-Screen Previews",None,q)],hi=0 if p>0.1 else None,h=72)
        if 0.2<p<0.4: finger(d,SW-66,ys[0]+10,t)
        d.text((34,268),"When off, a screenshot appears as a",font=fr(19),fill=GREY,anchor="lm"); d.text((34,294),"small thumbnail in the corner.",font=fr(19),fill=GREY,anchor="lm")
        for k,on in enumerate((True,False)):
            x=60+k*186; sel=(q>0.5)==on
            d.rounded_rectangle((x,380,x+146,660),22,fill=CARD,outline=A if sel else LINE,width=5 if sel else 2)
            if on: d.rounded_rectangle((x+18,404,x+128,610),10,fill=(190,196,210))
            else: d.rounded_rectangle((x+14,560,x+58,636),6,fill=(190,196,210))
            d.text((x+73,700),"Full screen" if on else "Thumbnail",font=fs(20),fill=INK if sel else GREY,anchor="mm")
    else:
        d.rectangle((0,0,SW,SH),fill=WHITE); sbar(d); webpage(d,title=("Easy weeknight","pasta ideas")); safaribar(d)
        if 0.58<=p<0.66: flash(im,1-P(p,0.6,0.66))
        if p>=0.6:
            a=back(P(p,0.6,0.68)); out=ease(P(p,0.9,0.98)); x=20-int(200*out); y=SH-300
            w=int(118*a); h=int(240*a)
            if w>8:
                th=im.crop((0,0,SW,SH)).resize((w,h),Image.BILINEAR)
                d.rounded_rectangle((x-6,y-6+240-h,x+w+6,y+246),14,fill=WHITE,outline=(170,170,180),width=2); im.paste(th,(x,y+240-h))
            pill(d,"Small preview is back",250,P(p,0.7,0.78))
SOUNDS=["Radar","Apex","Beacon","Bulletin","Chimes","Circuit","Cosmic","Crystals","Hillside","Illuminate","Night Owl","Opening","Playtime","Stop Playing"]
def s_stopplay(d,im,p,t,A):
    d.rectangle((0,0,SW,SH),fill=PAGE); sbar(d)
    if p<0.3:
        nav(d,"Timers")
        for k,(a_,b_) in enumerate((("0","hours"),("30","min"),("00","sec"))):
            x=90+k*136; d.text((x,240),a_,font=fr(64),fill=INK,anchor="mm"); d.text((x,292),b_,font=fm(20),fill=GREY,anchor="mm")
        ys=card(d,360,[("Label","Timer",None),("When Timer Ends","Radar",None)],hi=1 if p>0.14 else None)
        d.ellipse((SW//2-60,560,SW//2+60,680),fill=(214,244,222)); d.text((SW//2,618),"Start",font=fs(26),fill=(30,140,60),anchor="mm")
        if 0.18<p<0.3: finger(d,250,ys[1]+10,t)
    elif p<0.64:
        nav(d,"When Timer Ends",back_="Cancel",right="Set")
        h=62; total=len(SOUNDS)*h; view=700; off=(total-view)*ease(P(p,0.36,0.5))
        lay=Image.new("RGB",(SW,total+20),PAGE); ld=ImageDraw.Draw(lay)
        ld.rounded_rectangle((16,0,SW-16,total),20,fill=CARD)
        sel=len(SOUNDS)-1
        for k,s in enumerate(SOUNDS):
            yy=k*h
            if k==sel and p>0.5: ld.rounded_rectangle((16,yy,SW-16,yy+h),20,fill=YEL)
            elif k: ld.line((36,yy,SW-16,yy),fill=LINE,width=2)
            ld.text((36,yy+h/2),s,font=(fs if k==sel else fm)(22),fill=INK,anchor="lm")
            if (k==sel and p>0.57) or (k==0 and p<=0.57): check(ld,SW-52,yy+h/2,9,col=BLUE,w=4)
        im.paste(lay.crop((0,int(off),SW,int(off)+view)),(0,150))
        if 0.36<p<0.5: finger(d,SW//2+60,600-int(260*P(p,0.36,0.5)),t)
        if 0.5<p<0.62: finger(d,240,150+sel*h-int(off)+h/2+10,t)
    else:
        d.rectangle((0,0,SW,SH),fill=(22,22,30)); sbar(d,WHITE)
        stop=p>0.86
        d.rounded_rectangle((76,150,SW-76,450),30,fill=(60,70,130)); d.ellipse((150,210,300,360),fill=(110,130,210)); d.ellipse((205,265,245,305),fill=(22,22,30))
        d.text((SW//2,500),"Rain on the window",font=fs(28),fill=WHITE,anchor="mm"); d.text((SW//2,538),"Sleep sounds",font=fr(22),fill=(170,170,184),anchor="mm")
        for k in range(15):
            hgt=8 if stop else 14+46*abs(math.sin(t*5+k*1.3))
            d.rounded_rectangle((84+k*20,640-hgt,96+k*20,640+hgt),5,fill=(120,120,132) if stop else A)
        left=max(0,int(4-4*P(p,0.64,0.86)+0.99))
        d.rounded_rectangle((110,720,SW-110,790),35,fill=(44,44,56)); d.text((SW//2,754),f"Timer  0:0{left}",font=fs(28),fill=WHITE,anchor="mm")
        pill(d,"Music stopped",820,P(p,0.86,0.93))
def s_count(d,im,p,t,A):
    d.rectangle((0,0,SW,SH),fill=PAGE); sbar(d); nav(d,"Notifications",back_="Settings")
    section(d,160,"DISPLAY AS")
    d.rounded_rectangle((16,180,SW-16,360),20,fill=CARD)
    sel=0 if p>0.32 else 1
    for k,l in enumerate(("Count","Stack","List")):
        x=40+k*130; on=k==sel
        d.rounded_rectangle((x,196,x+112,306),16,fill=(232,232,240),outline=FING if (k==0 and 0.14<p<=0.32) else (BLUE if on else None),width=4)
        if k==0: d.rounded_rectangle((x+26,276,x+86,290),7,fill=(150,150,164))
        if k==1:
            d.rounded_rectangle((x+24,268,x+88,290),6,fill=(170,170,184)); d.rounded_rectangle((x+18,254,x+94,280),6,fill=(150,150,164))
        if k==2:
            for j in range(3): d.rounded_rectangle((x+18,222+j*26,x+94,242+j*26),6,fill=(150,150,164))
        d.text((x+56,334),l,font=(fb if on else fm)(21),fill=BLUE if on else INK,anchor="mm")
    if 0.2<p<0.34: finger(d,106,270,t)
    x0,y0,x1,y1=96,400,SW-96,900
    d.rounded_rectangle((x0-8,y0-8,x1+8,y1+8),40,fill=INK)
    m=Image.new("L",(x1-x0,y1-y0),0); ImageDraw.Draw(m).rounded_rectangle((0,0,x1-x0-1,y1-y0-1),32,fill=255)
    im.paste(WALL["c"].resize((x1-x0,y1-y0)),(x0,y0),m)
    d.text((SW//2,y0+70),"9:41",font=fb(60),fill=WHITE,anchor="mm")
    q=ease(P(p,0.4,0.62))
    for k in range(5):
        yy=y0+130+k*62; ty=y1-74; y=yy+(ty-yy)*q; w=(x1-x0-36)*(1-0.5*q)
        if q<0.98:
            d.rounded_rectangle((SW/2-w/2,y,SW/2+w/2,y+52*(1-0.6*q)),14,fill=lerp((228,228,236),(120,120,140),q*0.6))
            if q<0.4:
                d.rounded_rectangle((SW/2-w/2+10,y+10,SW/2-w/2+42,y+42),8,fill=[(52,199,89),(10,132,255),(255,159,10),(255,69,58),(191,160,255)][k])
                d.rounded_rectangle((SW/2-w/2+52,y+14,SW/2+w/2-40,y+24),5,fill=(150,150,164)); d.rounded_rectangle((SW/2-w/2+52,y+30,SW/2+w/2-90,y+38),4,fill=(180,180,192))
    if q>0.8:
        a=back(P(p,0.6,0.68)); d.text((SW//2,y1-50),"5 Notifications",font=fs(int(24*a)+2),fill=WHITE,anchor="mm")
def s_flash(d,im,p,t,A):
    p=0.0 if p<0.25 else (p-0.25)/0.75*0.95   # the first sentence is the question, the demo starts after it
    edit=p>0.3
    lockscreen(d,im,"b")
    lx,rx,cy=70,SW-70,850
    if not edit:
        if 0.04<p<0.2: finger(d,SW//2,520,t,hold=True)
        if p>0.14:
            a=back(P(p,0.14,0.22)); y=720+int((1-a)*40)
            d.rounded_rectangle((SW//2-110,y,SW//2+110,y+60),30,fill=YEL if p>0.22 else WHITE); d.text((SW//2,y+29),"Customize",font=fs(25),fill=INK,anchor="mm")
            if 0.2<p<0.3: finger(d,SW//2+96,y+50,t)
        control(d,lx,cy,torch); control(d,rx,cy,camglyph); return
    control(d,rx,cy,camglyph); d.ellipse((rx+18,cy-52,rx+50,cy-20),fill=(200,200,208)); d.line((rx+26,cy-36,rx+42,cy-36),fill=INK,width=4)
    if p<0.46:
        control(d,lx,cy,torch); d.ellipse((lx-50,cy-52,lx-18,cy-20),fill=YEL if p>0.36 else (200,200,208),outline=FING if p>0.36 else None,width=3); d.line((lx-42,cy-36,lx-26,cy-36),fill=INK,width=4)
        if 0.36<p<0.46: finger(d,lx-26,cy-22,t)
        d.rounded_rectangle((120,720,SW-60,776),28,fill=(0,0,0)); d.text(((120+SW-60)//2,747),"Tap the Remove button",font=fs(21),fill=WHITE,anchor="mm")
    elif p<0.8:
        for k in range(12):
            a0=k*30+t*40; d.arc((lx-42,cy-42,lx+42,cy+42),a0,a0+16,fill=WHITE,width=4)
        d.line((lx-14,cy,lx+14,cy),fill=WHITE,width=5); d.line((lx,cy-14,lx,cy+14),fill=WHITE,width=5)
        if 0.54<p<0.64: finger(d,lx+14,cy+16,t)
        if p>0.63:
            a=ease(P(p,0.63,0.7)); y=430+int((1-a)*80)
            d.rounded_rectangle((30,y,SW-30,y+230),30,fill=(246,246,250))
            d.text((SW//2,y+34),"Add a control",font=fs(22),fill=INK,anchor="mm")
            for k,(g,l) in enumerate(((timerglyph,"Timer"),(calcglyph,"Calculator"),(camglyph,"Scan Code"))):
                x=104+k*122; control(d,x,y+110,g,col=ORANGE if k==1 else (60,60,70))
                if k==1 and p>0.7: d.ellipse((x-50,y+60,x+50,y+160),outline=FING,width=4)
                d.text((x,y+184),l,font=fm(19),fill=INK,anchor="mm")
            if 0.72<p<0.8: finger(d,104+122+12,y+126,t)
    else:
        a=back(P(p,0.8,0.88)); r=int(42*a)
        d.ellipse((lx-r,cy-r,lx+r,cy+r),fill=ORANGE)
        if a>0.7: calcglyph(d,lx,cy)
        pill(d,"Calculator, one tap away",720,P(p,0.84,0.92),col=ORANGE,fg=INK)
def s_cclock(d,im,p,t,A):
    if p<0.56:
        d.rectangle((0,0,SW,SH),fill=PAGE); sbar(d); nav(d,"Face ID & Passcode",back_="Settings")
        card(d,160,[("Change Passcode",None,None)])
        section(d,270,"ALLOW ACCESS WHEN LOCKED")
        q=1-ease(P(p,0.38,0.46))
        ys=card(d,290,[("Notification Center",None,1),("Control Center",None,q),("Lock Screen Widgets",None,1),("Wallet",None,1),("Return Missed Calls",None,1)],hi=1 if p>0.14 else None)
        if 0.26<p<0.44: finger(d,SW-66,ys[1]+10,t)
    else:
        lockscreen(d,im,"c")
        q=P(p,0.64,0.82); sw_=math.sin(q*math.pi) if 0<q<1 else 0
        if sw_>0:
            hgt=int(110*sw_*(1 if q<0.5 else 0.6))
            d.rounded_rectangle((SW-250,-30,SW-14,hgt),26,fill=(70,70,90))
            for k in range(3): d.ellipse((SW-230+k*70,hgt-70,SW-180+k*70,hgt-20),fill=(110,110,134))
            finger(d,SW-60,40+int(170*min(q,0.55)/0.55),t)
        control(d,70,860,torch); control(d,SW-70,860,camglyph)
        if p>0.8:
            a=back(P(p,0.8,0.88)); f=fs(22); w=tw("Stays shut while locked",f)+48; y=600+int((1-a)*24)
            d.rounded_rectangle((SW/2-w/2,y,SW/2+w/2,y+50),25,fill=A); d.text((SW/2,y+24),"Stays shut while locked",font=f,fill=INK,anchor="mm")
def s_cnotes(d,im,p,t,A):
    if p<0.36:
        calc(d,"0",hi="MODE" if 0.05<p<0.16 else None)
        if 0.05<p<0.14: finger(d,KPOS["MODE"][0]+8,KPOS["MODE"][1]+10,t)
        if p>0.12:
            menu(d,22,560,["Basic","Scientific","Math Notes","Convert"],2,P(p,0.12,0.2))
            if 0.22<p<0.34: finger(d,200,560+6+58*2+34,t)
        return
    d.rectangle((0,0,SW,SH),fill=(255,252,240)); sbar(d)
    if p<0.48:
        nav(d,"Math Notes",back_="Back")
        for k in range(2):
            d.rounded_rectangle((20,160+k*150,SW-20,290+k*150),20,fill=(250,244,220))
            d.text((40,196+k*150),("Trip budget","Paint for the room")[k],font=fs(24),fill=INK,anchor="lm")
            d.rounded_rectangle((40,226+k*150,300,238+k*150),6,fill=(220,212,180)); d.rounded_rectangle((40,250+k*150,220,262+k*150),6,fill=(220,212,180))
        d.ellipse((SW-110,SH-130,SW-30,SH-50),fill=YEL,outline=FING,width=4)
        d.rounded_rectangle((SW-88,SH-108,SW-56,SH-76),6,outline=INK,width=4); d.line((SW-62,SH-112,SW-48,SH-98),fill=INK,width=5)
        if 0.38<p<0.48: finger(d,SW-58,SH-76,t)
        return
    nav(d,"New Note",back_="Notes",right="Done")
    for k in range(14): d.line((0,170+k*54,SW,170+k*54),fill=(238,230,206),width=2)
    d.text((30,200),"Pizza night",font=fb(34),fill=INK,anchor="lm")
    full="(84 + 12) / 4 ="; n=int(P(p,0.52,0.76)*len(full)+0.5); s=full[:n]; f=fm(40)
    d.text((30,290),s,font=f,fill=INK,anchor="lm"); x=30+tw(s,f)
    if n<len(full) and int(t*3)%2: d.rectangle((x+3,266,x+6,314),fill=ORANGE)
    if p>0.8:
        a=back(P(p,0.8,0.87)); d.text((x+16,290),"24",font=fb(int(46*a)+2),fill=ORANGE,anchor="lm")
        d.text((30,352),"each",font=fr(26),fill=GREY,anchor="lm")
    if 0.5<p<0.78:
        d.rectangle((0,SH-280,SW,SH),fill=(214,216,224))
        for r in range(4):
            for c in range(10):
                d.rounded_rectangle((8+c*44,SH-266+r*64,46+c*44,SH-214+r*64),8,fill=WHITE)
        hk=n%10; d.rounded_rectangle((8+hk*44,SH-266+(n%3)*64,46+hk*44,SH-214+(n%3)*64),8,fill=YEL)
    pill(d,"Solved as you type",440,P(p,0.86,0.93),col=ORANGE,fg=INK)
SCREENS=dict(cdel=s_cdel,sdp=s_sdp,cconv=s_cconv,backtap=s_backtap,alarmvol=s_alarmvol,ccopy=s_ccopy,fullpage=s_fullpage,snooze=s_snooze,
             clock=s_clock,cpct=s_cpct,scap=s_scap,stopplay=s_stopplay,count=s_count,flash=s_flash,cclock=s_cclock,cnotes=s_cnotes)
PWD,PHT=SW+32,SH+32
_mask=Image.new("L",(SW,SH),0); ImageDraw.Draw(_mask).rounded_rectangle((0,0,SW-1,SH-1),54,fill=255)
def phone(im,tp,p,t,px,py):
    A=CATS[tp["cat"]]; d=ImageDraw.Draw(im)
    d.rounded_rectangle((px+12,py+18,px+PWD+12,py+PHT+18),70,fill=(10,10,12))
    d.rounded_rectangle((px-5,py-5,px+PWD+5,py+PHT+5),75,fill=lerp(GRAPH,A,0.7))
    d.rounded_rectangle((px,py,px+PWD,py+PHT),70,fill=(40,40,44))
    sc=Image.new("RGB",(SW,SH),WHITE); sd=ImageDraw.Draw(sc)
    SCREENS[tp["kind"]](sd,sc,p,t,A)
    im.paste(sc,(px+16,py+16),_mask)

# ---------- layout ----------
RX=700; RW=1130
def progress(d,i,p,A):
    d.text((RX,62),"TIP",font=fs(30),fill=SOFT,anchor="lm"); d.text((RX+64,62),f"{i+1:02d}",font=ab(34),fill=A,anchor="lm")
    d.text((RX+124,62),f"/ {N}",font=fs(30),fill=GREY,anchor="lm")
    x0=RX+RW-N*40
    for k in range(N):
        x=x0+k*40; C=CATS[TIPS[k]["cat"]]
        if k<i: d.ellipse((x,48,x+28,76),fill=lerp(GRAPH,C,0.8))
        elif k==i:
            d.ellipse((x-4,44,x+32,80),outline=A,width=3); d.pieslice((x,48,x+28,76),-90,-90+360*p,fill=A)
        else: d.ellipse((x,48,x+28,76),outline=(78,78,86),width=3)
    d.rectangle((0,H-8,W,H),fill=(40,40,45)); d.rectangle((0,H-8,int(W*(i+p)/N),H),fill=A)
def chips(d,path,x0,y0,maxw,stage,A,t):
    f=fs(32); hgt=60; x=x0; y=y0
    for k,s in enumerate(path):
        w=tw(s,f)+42
        if x+w>x0+maxw and x>x0: x=x0; y+=hgt+14
        last=k==len(path)-1; lit=k<=stage
        if last and lit:
            g=int(4+3*math.sin(t*5))
            d.rounded_rectangle((x-g,y-g,x+w+g,y+hgt+g),16+g,outline=lerp(GRAPH,A,0.6),width=3)
            d.rounded_rectangle((x,y,x+w,y+hgt),16,fill=A); d.text((x+w/2,y+hgt/2-1),s,font=f,fill=INK,anchor="mm")
        elif lit:
            d.rounded_rectangle((x,y,x+w,y+hgt),16,fill=(52,52,58),outline=A,width=3); d.text((x+w/2,y+hgt/2-1),s,font=f,fill=WHITE,anchor="mm")
        else:
            d.rounded_rectangle((x,y,x+w,y+hgt),16,fill=(36,36,41),outline=(78,78,86),width=2); d.text((x+w/2,y+hgt/2-1),s,font=f,fill=(150,150,160),anchor="mm")
        x+=w
        if not last:
            d.text((x+17,y+hgt/2-3),"›",font=fb(38),fill=A if lit else (96,96,106),anchor="mm"); x+=34
    return y+hgt
def caption(d,i,t,A):
    ws=WORDS[i]; cur=None
    for k,(a,b,g,w) in enumerate(ws):
        if a<=t: cur=k
    if cur is None: cur=0
    if t>ws[-1][1]+0.5: return
    g=ws[cur][2]; grp=[(k,w) for k,(a,b,gg,w) in enumerate(ws) if gg==g]
    size=44; f=fb(size); sp=tw(" ",f)+10; total=sum(tw(w,f) for _,w in grp)+sp*(len(grp)-1)
    while total>RW-60 and size>30:
        size-=2; f=fb(size); sp=tw(" ",f)+10; total=sum(tw(w,f) for _,w in grp)+sp*(len(grp)-1)
    x0=RX; y=968
    d.rounded_rectangle((x0,y-44,x0+total+56,y+44),18,fill=(10,10,12),outline=(70,70,78),width=2)
    d.rounded_rectangle((x0,y-44,x0+10,y+44),5,fill=A)
    x=x0+32
    for k,w in grp:
        wv=tw(w,f)
        if k==cur: d.rounded_rectangle((x-7,y-28,x+wv+7,y+28),10,fill=A)
        d.text((x,y-1),w,font=f,fill=INK if k==cur else (WHITE if k<cur else (170,170,180)),anchor="lm")
        x+=wv+sp
def tip_frame(i,lt,dur,t):
    tp=TIPS[i]; A=CATS[tp["cat"]]; p=lt/dur; im=bg(tp["cat"],t); d=ImageDraw.Draw(im)
    first=(i==0)
    a=1.0 if first else ease((lt-0.1)/0.45)
    oy=int((1-a)*40)
    progress(d,i,p,A)
    # number key + category + title
    kx,ky,kr=RX+84,236,84
    press=0 if first else max(0,1-lt/0.25); kr2=int(kr*(1-0.08*press))
    d.ellipse((kx-kr+6,ky-kr+10,kx+kr+6,ky+kr+10),fill=(10,10,12))
    d.ellipse((kx-kr2,ky-kr2,kx+kr2,ky+kr2),fill=A)
    d.text((kx,ky-4),str(i+1),font=fit(str(i+1),ab,104,124),fill=INK,anchor="mm")
    tx=RX+200
    cw=tw(tp["cat"].upper(),fb(24))+36
    d.rounded_rectangle((tx,128,tx+cw,172),12,outline=A,width=3); d.text((tx+cw/2,149),tp["cat"].upper(),font=fb(24),fill=A,anchor="mm")
    tf=fit(max(tp["title"],key=len),ab,84,RW-200)
    d.text((tx,222+oy),tp["title"][0],font=tf,fill=WHITE,anchor="lm")
    d.text((tx,316+oy),tp["title"][1],font=tf,fill=A,anchor="lm")
    np_=len(tp["path"]); stage=min(np_-1,int(p/0.62*np_)) if p<0.62 else np_-1
    d.text((RX,420),"WHERE TO TAP",font=fb(22),fill=GREY,anchor="lm")
    yb=chips(d,tp["path"],RX,446,RW,stage,A,t)
    wy=max(yb+64,690)
    wa=1.0 if first else ease((lt-0.35)/0.4)
    d.rounded_rectangle((RX,wy-30,RX+RW,wy+84),20,fill=(32,32,37),outline=(60,60,68),width=2)
    d.text((RX+28,wy+4),tp["why"],font=fit(tp["why"],fs,36,RW-56),fill=lerp((32,32,37),WHITE,wa),anchor="lm")
    d.text((RX+28,wy+52),tp["note"],font=fr(27),fill=lerp((32,32,37),GREY,wa),anchor="lm")
    caption(d,i,t,A)
    px=120; py=38+int(6*math.sin(t*1.2))+(0 if first else int((1-ease(lt/0.45))*70))
    phone(im,tp,p,t,px,py)
    d=ImageDraw.Draw(im)
    d.text((W-40,H-30),"Illustration. Menus can vary by iOS version and region.",font=fr(21),fill=(120,120,130),anchor="rm")
    if not first and lt<0.34:
        q=ease(lt/0.34); r=int((1-q)*2300)
        if r>kr: d.ellipse((kx-r,ky-r,kx+r,ky+r),fill=A)
    return im
def outro_frame(lt,dur,t):
    im=bg("Calculator",t); d=ImageDraw.Draw(im); A=ORANGE
    d.rectangle((0,H-8,W,H),fill=A)
    d.text((110,96),"All 16, at a glance",font=ab(60),fill=WHITE,anchor="lm")
    cwid=(W-220-3*22)/4
    for k,tp in enumerate(TIPS):
        a=ease((lt-0.15-k*0.04)/0.3)
        if a<=0: continue
        c=k//4; r=k%4; x=110+c*(cwid+22); y=160+r*86+int((1-a)*40); C=CATS[tp["cat"]]
        d.rounded_rectangle((x,y,x+cwid,y+72),18,fill=(34,34,39),outline=lerp(GRAPH,C,0.6),width=2)
        d.ellipse((x+10,y+8,x+66,y+64),fill=C); d.text((x+38,y+34),str(k+1),font=ab(26),fill=INK,anchor="mm")
        d.text((x+80,y+35),tp["short"],font=fit(tp["short"],fs,27,cwid-94),fill=WHITE,anchor="lm")
    b=back((lt-0.7)/0.45)
    if b>0.02:
        y=560+int((1-b)*60)
        d.text((W//2,y+40),"Which one did you not know?",font=ab(78),fill=WHITE,anchor="mm")
        cw=tw("Comment below",ab(56))+90; pul=int(5*math.sin(t*4))
        d.rounded_rectangle((W//2-cw/2-pul,y+112-pul,W//2+cw/2+pul,y+208+pul),24+pul,fill=A); d.text((W//2,y+158),"Comment below",font=ab(56),fill=INK,anchor="mm")
    u=ease((lt-1.1)/0.4)
    if u>0:
        y=880+int((1-u)*50); s="Full guides: kittenpawtutorials.com/en"
        wv=tw(s,fs(46))+80
        d.rounded_rectangle((W//2-wv/2,y,W//2+wv/2,y+90),20,fill=(10,10,12),outline=CATS["Screenshots"],width=3)
        d.text((W//2,y+44),s,font=fs(46),fill=WHITE,anchor="mm")
    if lt<0.34:
        q=ease(lt/0.34); r=int((1-q)*2300); d.ellipse((W//2-r,H//2-r,W//2+r,H//2+r),fill=A)
    return im
def frame(t):
    for k,(st,en) in enumerate(bounds):
        if t<en or k==len(bounds)-1: break
    lt=t-st; dur=en-st
    if k==N: return outro_frame(lt,dur,t)
    return tip_frame(k,lt,dur,t)
def thumb():
    big=bg("Calculator",2.0); phone(big,TIPS[15],0.9,0.3,120,38)
    im=big.resize((1280,720),Image.LANCZOS); d=ImageDraw.Draw(im)
    d.ellipse((470,60,790,380),fill=(10,10,12)); d.ellipse((460,48,780,368),fill=ORANGE); d.text((620,200),"16",font=ab(210),fill=INK,anchor="mm")
    d.text((820,150),"iPHONE",font=ab(104),fill=WHITE,anchor="lm"); d.text((820,270),"TRICKS",font=ab(104),fill=ORANGE,anchor="lm")
    d.text((470,470),"TIPS YOU MISSED",font=ab(76),fill=WHITE,anchor="lm")
    d.rounded_rectangle((470,540,790,640),22,fill=CATS["Screenshots"]); d.text((630,588),"iOS 27",font=ab(70),fill=INK,anchor="mm")
    d.text((820,590),"exact menu paths",font=fs(46),fill=SOFT,anchor="lm")
    return im

if len(sys.argv)>1 and sys.argv[1]=="preview":
    print("TOT",TOT,[round(b[0],2) for b in bounds])
    os.makedirs("prev",exist_ok=True)
    for k,(st,en) in enumerate(bounds):
        sheet=Image.new("RGB",(960*2,540*2))
        qs=(0.0,0.3,0.6,0.92) if k<N else (0.05,0.3,0.6,0.9)
        if len(sys.argv)>3: qs=tuple(float(x) for x in sys.argv[3].split(","))
        if len(sys.argv)>2 and sys.argv[2] not in ("all",str(k)): continue
        for j,q in enumerate(qs):
            sheet.paste(frame(st+(en-st)*q).resize((960,540)),(960*(j%2),540*(j//2)))
        sheet.save(f"prev/s{k:02d}.png")
    frame(0.0).save("prev/first.png"); thumb().save("thumb.jpg",quality=92); sys.exit()
if len(sys.argv)>1 and sys.argv[1]=="test":
    for fi in range(0,int(TOT*FPS),5): frame(fi/FPS)
    print("test ok"); sys.exit()
NF=int(TOT*FPS)
pr=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",f"{O}/mix.wav","-map","0:v","-map","1:a","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",f"{O}/out.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for fi in range(NF): pr.stdin.write(frame(fi/FPS).tobytes())
pr.stdin.close(); pr.wait()
thumb().save(f"{O}/thumb.jpg",quality=92)
print("TOT",TOT)
