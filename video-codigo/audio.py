"""Trilha chiptune e efeitos sintetizados com numpy."""
import numpy as np,re
from tl import *
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=44100; D=END; N=int(D*SR); rng=np.random.default_rng(3)
L=np.zeros(N+SR*3); R=L.copy(); MUS=np.zeros((2,N+SR*3))
def f(m): return 440*2**((m-69)/12)
def env(n,a=.004,d=.2):
    t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def add(x,t,g=1,pan=0,mus=False):
    i=int(t*SR); j=min(i+len(x),N+SR*3); x=x[:j-i]*g
    if i<0: return
    a,b=((MUS[0],MUS[1]) if mus else (L,R)); a[i:j]+=x*min(1,1-pan); b[i:j]+=x*min(1,1+pan)
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,c): return sosfilt(butter(2,c,fs=SR,output='sos'),x)
def pulse(fr,d,w=.25,dec=.2):
    n=int(d*SR); p=(np.arange(n)*fr/SR)%1; return lp(np.where(p<w,1.,-1.)-(2*w-1),5000)*env(n,d=dec)
def tri(fr,d,dec=.4):
    n=int(d*SR); p=(np.arange(n)*fr/SR)%1; return (4*abs(p-.5)-1)*env(n,d=dec)
def sweep(f0,f1,d,dec=None,shape='sin'):
    n=int(d*SR); fr=f0*(f1/f0)**(np.arange(n)/n); ph=np.cumsum(fr)/SR
    x=np.sin(2*np.pi*ph) if shape=='sin' else np.sign(np.sin(2*np.pi*ph))
    return x*env(n,d=dec or d/2)
def noise(d,lo,hi,dec=None,rise=False):
    n=int(d*SR); x=bp(rng.standard_normal(n),lo,hi)
    if rise: return x*np.sin(np.pi*np.arange(n)/n)**2
    return x*env(n,d=dec or d/3)

def crush(x,l=16): return np.round(x*l)/l
def pul(m,d,w=.25,vib=0,dec=.5):
    n=int(d*SR); t=np.arange(n)/SR; fr=f(m)*(1+vib*.012*np.sin(2*np.pi*6.5*t)*np.minimum(t/.12,1)); p=np.cumsum(fr)/SR%1
    e=np.round(np.minimum(1,(n-np.arange(n))/(.008*SR))*(.35+.65*np.exp(-t/dec))*15)/15; return (np.where(p<w,1.,-1.)-(2*w-1))*e
def tr(m,d):
    n=int(d*SR); p=(np.arange(n)*f(m)/SR)%1; return np.round((4*abs(p-.5)-1)*8)/8*np.minimum(1,(n-np.arange(n))/(.006*SR))
def mix(a,b):
    o=np.zeros(max(len(a),len(b))); o[:len(a)]+=a; o[:len(b)]+=b; return o
def kickd(): return mix(crush(sweep(260,44,.17,.07)),.3*noise(.02,1500,8000,.006))
def snare(): return mix(noise(.16,900,11000,.05)*1.1,sweep(330,150,.09,.035)*.8)
def hat(o=0): return noise(.12 if o else .035,7000,16000,.05 if o else .012)
S=BT/4; mu=lambda x,t,g,p=0: add(x,t,g,p,mus=True)
Em,C,Dd,B,G,Am=(40,[64,67,71]),(36,[60,64,67]),(38,[62,66,69]),(35,[59,63,66]),(43,[67,71,74]),(45,[69,72,76])
# 25 compassos de 1.5 s
prog=[Em,Em,C,Dd, Em,Em,C,B, Em,C,Dd,B, Em,Em,C,B, Em,C,Dd,Em, B,G,Dd,Em,C]
_=None
riff={0:[76,_,76,79,_,76,83,_,81,79,_,76,74,_,76,_],1:[76,_,76,79,_,83,88,_,86,83,_,81,83,_,79,_],
 2:[72,_,76,79,_,76,84,_,83,79,_,76,79,_,76,_],3:[74,_,78,81,_,78,86,_,84,81,_,78,81,83,84,86],
 4:[88,_,87,88,_,83,79,_,76,79,83,88,_,86,83,_],7:[75,78,83,_,78,83,87,_,83,87,90,_,87,90,95,_],
 'G':[79,_,83,86,_,83,91,_,90,86,_,83,86,_,83,_],'D':[78,_,81,86,_,81,90,_,88,86,_,81,86,88,90,_],
 'E':[88,_,91,95,_,91,88,_,86,88,_,91,88,86,83,_],'C':[84,88,91,96,91,88,84,88,91,96,91,88,95,93,91,90]}
mel=[0,1,2,3, 4,1,2,7, 0,2,3,_, 4,4,2,7, 1,2,3,4, 7,'G','D','E','C']
for b in range(25):
    root,ch=prog[b]; t0=b*1.5; big=b>=21
    for i in range(16):
        t=t0+i*S; quiet=17.2<t<18.74
        if t>=END: break
        # galloping bass
        if not quiet:
            if i%4!=1: mu(tr(root+(12 if i%4==3 else 0),S*.9),t,.42)
        elif i%8==0: mu(tr(root,S*6),t,.4)
        # fast arpeggio
        mu(pul(ch[i%3]+(12 if (i//3)%2 else 0),S*.9,.125,dec=.06),t,.10 if not quiet else .07,-.45 if i%2 else .45)
        # drums
        if quiet:
            if t>=18: mu(snare(),t,.12+.05*(t-18)/S)
        else:
            if i in(0,6,8,10) or(big and i in(3,14)): mu(kickd(),t,.75)
            if i in(4,12): mu(snare(),t,.55)
            if b%4==3 and i>=12: mu(snare(),t,.3+.08*(i-12))
            mu(hat(i%4==2),t,.17 if i%2==0 else .10,.25)
        if (b in(0,5,21) and i==0) or abs(t-18.75)<.01: mu(noise(1.1,3500,15000,.35),t,.30)
        # lead + echo + harmony
        k=mel[b]
        if k is not _:
            n=riff[k][i]
            if n:
                L_=1
                while i+L_<16 and riff[k][i+L_] is _: L_+=1
                x=pul(n,S*L_*.96,.5 if big else .25,vib=1 if L_>1 else 0,dec=.35); mu(x,t,.19,-.08); mu(pul(n,S*L_*.8,.125,dec=.15),t+S*3,.05,.6)
                if big: mu(pul(n-(5 if k in('G','D') else 12),S*L_*.9,.25,dec=.3),t,.08,.3)
# last-bar rush
for i in range(8): mu(pul(76+i*2,S*.45,.5,dec=.1),END-.75+i*S,.08)
MUS*=.95
# reuse the sfx code, mapped to the new timeline
sfx=r'''# ---- sfx, aligned with timeline in render.py
def whoosh(t,g=.35,lo=300,hi=3500,d=.45): add(noise(d,lo,hi,rise=True),t,g)
def pop(t,m=72,g=.12): add(pulse(f(m),.06,.5,.03),t,g); add(pulse(f(m+7),.09,.5,.04),t+.05,g)
def thud(t,g=.6): add(sweep(180,38,.4,.15),t,g); add(noise(.12,80,900,.04),t,g*.6)
def zap(t,g=.22):
    n=int(.22*SR); x=sweep(1800,300,.22,.1,'sq')*(rng.random(n)>.35); add(lp(x,6000),t,g*.7); add(noise(.2,2500,9000,.06),t,g)
def rip(t,g=.5):
    for i in range(7): add(noise(.05,700,6000,.018),t+i*.022*(1+rng.random()*.4),g*(1-.08*i),rng.uniform(-.4,.4))
    add(sweep(500,90,.25,.09,'sq'),t,.12)
def blub(t,g=.12,a=None): 
    a=a or rng.uniform(250,600); add(sweep(a,a*1.9,.09,.04),t,g,rng.uniform(-.6,.6))
def sparkle(t,b=84,g=.07):
    for i,m in enumerate([0,4,7,12,16]): add(pulse(f(b+m),.18,.5,.07),t+i*.055,g,(-1)**i*.4)
for x in (0.05,1.1): whoosh(x,.25,200,1800,.5)
thud(.62,.4); thud(1.75,.7)
add(sweep(300,900,.5,.4),2.25,.1); whoosh(2.4,.45,300,5000,.7); pop(2.3,79)
for x in (3.75,10.0,13.0,15.0,20.45,23.0,26.9,29.3): pop(x)
pop(6.0);  pop(8.3)
add(sweep(70,230,2.1,3,'sq'),5.9,.035); add(sweep(90,320,2.1,3),5.9,.14)     # tension
whoosh(5.2,.35); 
rip(7.98,.8); thud(7.98,.7)
for x in (8.3,8.62,9.0): rip(x,.35)
whoosh(9.35,.35)
for x in np.arange(9.8,12.4,.13): blub(x,.06)
whoosh(12.35,.3,200,2000,.6)
for x in np.arange(12.7,16.9,.17): blub(x,.10)
add(sweep(60,140,3.5,5),12.9,.12)
whoosh(16.75,.4)
add(sweep(160,420,1.0,2),18.0,.13); zap(18.95,.35); thud(18.95,.6); zap(19.2,.25)
whoosh(19.55,.4)
for x in (20.3,21.0,21.7): zap(x,.24)
whoosh(22.2,.35)
for x in np.arange(22.6,25.9,.21): blub(x,.13,rng.uniform(140,300)); 
for x in np.arange(23,25.9,.42): add(noise(.07,500,2500,.02),x,.2)
whoosh(25.9,.3)
for i,x in enumerate(np.arange(26.5,30.2,.3)): add(pulse(f(72+[0,2,4,7,9,12][i%6]),.12,.5,.05),x,.06,(-1)**i*.4)
sparkle(28.0,76,.1); sparkle(30.0,79,.09); whoosh(30.65,.45); sparkle(32.0,84,.09)
whoosh(33.9,.4,150,1500,.6); pop(34.3,60,.14); thud(35.75,.8)
'''
sfx=re.sub(r'whoosh\(33\.9.*','',sfx)
_a=add
def add(x,t,g=1,pan=0,mus=False): _a(x,inv(t) if t<=35.75 else t-2.0,g*.62,pan)
exec(sfx)
add=_a
for u in (3,5.25,9,11.25,17.25,19.5,22.5,26.25,31.5): thud(u,.30); whoosh(u-.28,.3,400,6000,.4)
for u in (0,.375,.75,1.125): whoosh(u,.2,400,3000,.25)
for u in (7.5,18.75,33.75): thud(u,.8); add(noise(.9,300,7000,.22),u,.4)
x=33.75
for d in (.75,.75,.375,.375,.1875,.1875,.1875,.1875): whoosh(x,.25,500,4000,d*.6); add(noise(.04,2000,7000,.01),x+d*.72,.4); x+=d
for u in [q[0] for q in FICHAS]:                                   # ficha aparece
    for i,m in enumerate((76,83,88)): add(pulse(f(m),.09,.25,.05),u+i*.045,.16)
for u in CHEGA: whoosh(u-.1,.22,700,6000,.22); add(sweep(700,240,.09,.04,'sq'),u+.33,.10); thud(u+.33,.16)
for u in MORDIDA: add(noise(.05,500,3500,.02),u-.09,.45); add(noise(.09,300,2200,.03),u,.7); add(sweep(420,120,.12,.05,'sq'),u,.16)
for i,u in enumerate(GRUDA): whoosh(u-.2,.25,500,5000,.25); thud(u,.35); add(pulse(f(72+[0,4,7,12,16,19][i]),.16,.5,.07),u,.16)
for u in np.arange(29.625,31.4,.75): add(sweep(130,330,.3,.15),u,.25)
out=np.stack([MUS[0]+L,MUS[1]+R],1)[:N]; out=np.tanh(out/np.percentile(abs(out),99.5)*1.05)
out[-int(.03*SR):]*=np.linspace(1,0,int(.03*SR))[:,None]
wavfile.write('audio2.wav',SR,(out*.84*32767).astype(np.int16))
for a in range(0,36,6): print(a,round(float(np.sqrt((MUS[:,a*SR:(a+6)*SR]**2).mean())),3),round(float(np.sqrt((L[a*SR:(a+6)*SR]**2).mean())),3))
