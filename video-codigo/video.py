"""Dor muscular tardia no biceps: video 100% gerado por codigo (python video.py)."""
from tl import *
U=0.
def pun():
    p=(U/BT)%1; b=int(U/BT)%4==0
    return 1+(.085 if b else .045)*np.exp(-p*4.5)
def kick():
    q=min([U-x for x in (3,4.5,6,7.5,9,12,13.5,14.25,16.5,18.75,21.75,24) if U>=x] or [9]); return q
import tecido,cena
import sys,subprocess,unicodedata,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=360,640; FPS=30; D=END
A=tecido.build(); A['sarc']=tecido.sarc(); A['snap']=tecido.sarc(True)
rng=np.random.default_rng(7)
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
bay=np.tile(BAY,(H//4,W//4))
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
def ss(t,a,b):
    x=min(1,max(0,(t-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,x): return a+(b-a)*x
def keys(t,ks):
    if t<=ks[0][0]: return ks[0][1:]
    for p,q in zip(ks,ks[1:]):
        if t<=q[0]:
            x=ss(t,p[0],q[0]); return tuple(lerp(u,v,x) for u,v in zip(p[1:],q[1:]))
    return ks[-1][1:]
# ---- sprites
SP=tecido.sprites(); SP['hand']=cena.mao_halter()
cache={}
def spr(n,size,ang=0,sq=1.0):
    size=max(2,int(round(size))); ang=int(round(ang/15))*15%360; sq=round(sq,1); k=(n,size,ang,sq)
    if k not in cache:
        s=SP[n]; r=size/max(s.size); im=s.resize((max(1,int(s.width*r*sq)),max(1,int(s.height*r/sq))),Image.NEAREST if size>60 else Image.BOX)
        if ang: im=im.rotate(ang,Image.NEAREST,expand=True)
        a=np.array(im); a[...,3]=(a[...,3]>120)*255; cache[k]=Image.fromarray(a)
    return cache[k]
def put(im,n,x,y,size,ang=0,sq=1.0):
    s=spr(n,size,ang,sq); im.paste(s,(int(x-s.width/2),int(y-s.height/2)),s)
# ---- text
F=ImageFont.truetype('f_px.ttf',12)
ACC={'\u0301':[(2,0),(1,1)],'\u0302':[(1,0),(0,1),(2,1)],'\u0303':[(0,1),(1,0),(2,1),(3,0)]}
def text(d,x,y,s):
    for ch in unicodedata.normalize('NFD',s):
        if ch in ACC: 
            for ax,ay in ACC[ch]: d.point((lx+1+ax,y+ay-1),'white')
        elif ch=='\u0327': d.point([(lx+3,y+12),(lx+2,y+13)],'white')
        else: d.text((x,y),ch,font=F,fill='white'); lx=x; x+=max(3,round(F.getlength(ch)))
    return x
def tw(s): return sum(max(3,round(F.getlength(ch))) for ch in unicodedata.normalize('NFD',s) if not unicodedata.combining(ch))
def box(im,x0,y0,x1,y1):
    r=im.crop((x0,y0,x1,y1)); im.paste(Image.blend(r,Image.new('RGB',r.size,(8,10,12)),.68),(x0,y0))
def busy(im,b): return np.asarray(im.crop(b)).mean()>38
def tag(im,s,n,t0,t):
    w=tw(s); b=(11,43,20+n*8+w+4,59)
    if busy(im,b): box(im,*b)
    d=ImageDraw.Draw(im); d.fontmode='1'
    for i in range(n): d.polygon([(15+i*8,46),(15+i*8,55),(21+i*8,50.5)],fill='white')
    text(d,17+n*8,44,s[:max(1,int((t-t0)*28))])
def label(im,s,x,tx,ty,t0,t1,t):
    if not t0<=t<t1: return
    tx=min(345,max(14,tx)); ty=min(620,max(96,ty)); w=tw(s); b=(x-4,69,x+w+4,86)
    if busy(im,b): box(im,*b)
    d=ImageDraw.Draw(im); d.fontmode='1'
    text(d,x,71,s[:int((t-t0)*30)+1])
    k=ss(t,t0+.1,t0+.4); sx=x+w if tx>x+w/2 else x; sx=min(max(tx,x),x+w) if abs(tx-(x+w/2))<w/2 else sx; sy=85
    ex,ey=lerp(sx,tx,k),lerp(sy,ty,k); d.line((sx+1,sy+1,ex+1,ey+1),fill=(15,10,14)); d.line((sx,sy,ex,ey),fill='white')
    if k>=1: d.rectangle((tx-2,ty-2,tx+2,ty+2),fill=(15,10,14),outline='white')
# ---- section
M0,M1=436,880
TE=[(240,470),(550,540),(280,602),(570,684),(150,772),(530,842),(420,560)]
wy,wx=np.mgrid[0:1280,0:720].astype(np.float32)
small=rng.random((160,90)); NOI=np.array(Image.fromarray((small*255).astype(np.uint8)).resize((720,1280),Image.BICUBIC))/255.
DI=np.stack([np.hypot((wx-x)/90,(wy-y-8)/46)+NOI*.45 for x,y in TE])
HEAT=np.max([np.exp(-(((wx-x)/130)**2+((wy-y)/60)**2)) for x,y in TE],0)
sa=A['sec2'].astype(int); NERVE=(sa[...,0]>190)&(sa[...,1]>130)&(sa[...,2]<120)&(wy>394)&(wy<436)
REP=[27.4,28.0,28.6,27.8,28.9,29.3,28.4]
def openness(t):
    if t<19: 
        return [min(1,ss(t,9.4+i*.12,9.9+i*.12)+.0) for i in range(7)]
    return [1-ss(t,r,r+.75) for r in REP]
ZAPS=[20.2,20.75,21.3,21.75,22.05]
def cam(t):
    return keys(t,[(2.8,360,640,.5),(3.6,360,640,.5),(5.0,330,640,.56),(5.6,300,600,1.7),
      (9.59,300,600,1.7),(9.6,214,520,1.7),(10.5,300,600,.82),(12.4,380,660,.72),(13.2,380,640,.62),(15.2,330,640,.62),(17.0,400,600,.8),
      (19.6,300,540,.62),(20.4,320,560,.72),(22.3,330,560,.72),(23.0,300,690,.80),(25.6,430,700,.80),(26.4,360,690,.74),(29.4,360,690,.74),(30.9,360,640,.5)])
def state(t):
    h=1+.05*np.sin(t*2*np.pi/1.2)*.12
    s=1.0
    if t<9: s=1+.16*(.5-.5*np.cos(U*2*np.pi/(2*BT)))
    if 9.4<t<19: h+=.13*ss(t,12.8,16)
    if 19<t<26.5: h+=.13*(1-ss(t,23.5,26.3))
    if t>26.3: h+=.075*ss(t,28,30.2)+.05*ss(t,29,30)*np.exp(-((U/BT)%1)*4)
    if 19.5<t<22.4: s=1+.09*ss(t,19.8,20.2)+.05*np.sin((t-20.2)*2*np.pi/.6)*ss(t,20.1,20.4)
    inf=ss(t,12.6,15.5) if t<19 else 1-ss(t,24,28)
    return h,s,inf
def section(t):
    cx,cy,z=cam(t); h,s,inf=state(t)
    q=kick(); z*=pun()*(1+.55*np.exp(-q*7)); cx+=62*np.sin(U*2.1)+45*np.sin(U*.9); cy+=20*np.sin(U*2.9)
    e_=9*np.exp(-q*6)+3*np.exp(-((U/BT)%2)*5); shx=int(e_*np.sin(U*88)); shy=int(e_*np.cos(U*71))
    if 19.5<t<22.4:
        for q in ZAPS:
            if 0<=t-q<.18: shx=int(8*np.sin(U*90)); shy=int(6*np.cos(U*70))
    x=(XX-W/2+shx)/z+cx; y=(YY-H/2+shy)/z+cy
    top=M1-(M1-M0)*h
    ym=np.where(y>=M1,y,np.where(y>=top,M1-(M1-y)/h,y+(M0-top)))
    inm=(ym>M0)&(ym<M1); e=np.clip(np.minimum(ym-M0,M1-ym)/60,0,1)*inm
    amp=2.6+3*(s-1)*10
    ym2=ym+e*amp*np.sin(x*.011+t*5+ym*.012)*(1+1.3*np.exp(-((U/BT)%1)*4))+np.where(ym<M0,1.6*np.sin(x*.009+t*1.7),0)
    x2=np.where(inm,360+(x-360)/s,x)+np.where(ym>1030,35*np.sin(U*1.7),0)
    # brachial artery pulses on the beat
    pu=.13*np.exp(-((U/BT)%2)*3); rr=np.hypot(x2-150,ym2-1150); f_=np.where((rr<190)&(ym2>1034),1-pu*np.clip(1-rr/190,0,1)*1.6,1.); x2=150+(x2-150)*f_; ym2=np.where(ym2>1034,1150+(ym2-1150)*f_,ym2)
    fold=lambda v,lo,hi:lo+np.where((np.floor(v)-lo)%(2*(hi-lo))>=(hi-lo),2*(hi-lo)-1-(np.floor(v)-lo)%(2*(hi-lo)),(np.floor(v)-lo)%(2*(hi-lo)))
    ix=np.where(inm,fold(x2,46,674),fold(x2,0,720)).astype(int); iy=np.clip(np.floor(ym2),0,1279).astype(int)
    G=lambda n:A[n][iy,ix].astype(np.float32); n_=NOI[iy,ix]; hz=abs(ix-360)/360
    def tran(c,n,a,b,bias,glow):
        k=ss(t,a,b)
        if k<=0: return c
        v=n_*.55+bias*.45; th=k*1.12-.06; c=np.where((v<th)[...,None],G(n),c); e=(abs(v-th)<.022)&(k<1)&(bay>.35)&inm; c[e]=glow; return c
    c=G('sec2')
    if 9<t<15.5:
        o=openness(t); mk=np.zeros((H,W),bool)
        for i in range(6):
            if o[i]>0: mk|=DI[i][iy,ix]<o[i]*2.0
        mk&=ym2<900; c[mk]=G('torn2')[mk]
        c=tran(c,'inf2',12.4,15,1-HEAT[iy,ix],(255,190,80))
    elif t>=15.5:
        c=G('inf2') if t<25.8 else G('rep2')
        if t<25.8: c=tran(c,'rep2',23.2,25.7,hz,(255,226,150))
        else: c=tran(c,'heal2',27.2,29.5,hz,(255,214,214))
    if 12.6<t<24: g=HEAT[iy,ix]*np.exp(-((U/BT)%1)*3)*.30; g=np.floor(g*6+bay)/6*inm; c=c*(1-g[...,None])+np.array([255,70,40])*g[...,None]
    # nerve signal
    nz=NERVE[iy,ix]&(ym<M0+2)&(t<23)
    if 19.5<t<22.4 or 15<t<17.2:
        for q in (ZAPS if t>19 else [15.2,15.8,16.4]):
            d=(t-q)*1500
            if d>0:
                for x0 in(214,549,279): 
                    p=nz&(abs(abs(x-x0)-d)<45); c[p]=(255,255,240)
    im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)); P=lambda X,Y:((X-cx)*z+W/2-shx,(((M1-(M1-Y)*h) if M0<=Y<=M1 else (Y-(M0-top) if Y<M0 else Y))-cy)*z+H/2-shy)
    dr=ImageDraw.Draw(im)
    # nerve branches
    nb=ss(t,14.4,15.4) if t<19 else 1-ss(t,25,27)
    if nb>0:
        for i in(0,1,2):
            X,Y=TE[i]; pts=[(X+14*np.sin(k*1.1+i)*(1-k/12),lerp(416,Y,k/12)) for k in range(int(12*nb)+1)]
            pp=[P(*p) for p in pts]
            if len(pp)>1:
                dr.line(pp,fill=(70,30,12),width=4); dr.line(pp,fill=(250,200,60),width=2)
                for q in (ZAPS if t>19 else [15.0,15.6,16.2]):
                    k=12-(t-q)*60
                    if 0<k<len(pp): a=pp[int(k)]; dr.ellipse((a[0]-4,a[1]-4,a[0]+4,a[1]+4),fill=(255,255,235))
    S=z
    # circulating red cells
    yc=650 if t<28.4 else 843
    for i in range(16):
        px,py=P((i*61+U*420)%980-130,yc+5*np.sin(U*7+i*2)); put(im,'rbc',px,py,24*S,i*40+U*200)
    for i in range(7):
        an=U*2.2+i*.9; R=(26+(i%3)*22); px,py=P(142+np.cos(an)*R-35*np.sin(U*1.7)*0,1150+np.sin(an)*R*.9); put(im,'rbc',px,py,34*S,i*50+U*90)
    # blood spurts on the beat
    if 9.6<t<14 or 19.6<t<22.4:
        for i in range(6):
            X,Y=TE[i]; q=(U/BT+i*.5)%2*BT
            for k in range(9):
                a_=-1.57+(k-4)*.24+.2*np.sin(i*5+k); v=330+90*np.sin(k*7+i); px,py=P(X+np.cos(a_)*v*q,Y+np.sin(a_)*v*q+620*q*q); w_=1+(k%3)
                if q<.62: dr.rectangle((px-w_,py-w_,px+w_,py+w_),fill=[(214,20,34),(150,8,22),(255,70,70)][k%3])
    # molecules from tears
    if 9.8<t<27:
        vis=ss(t,9.8,11) if t<19 else 1-ss(t,23,26.3)
        for i in range(int(84*vis)):
            X,Y=TE[i%7]; ph=(t*(.16+.1*(i*37%10)/10)+i*.618)%1; a=i*2.4
            px,py=P(X+np.cos(a)*ph*150+6*np.sin(t*3+i),min(868,max(446,Y+np.sin(a)*ph*60)))
            put(im,'ball' if i%3 else 'rbc',px,py,(11+(i%4)*3)*S*(1-.4*ph))
    # torn fragments (eaten by macrophages)
    if 9.8<t<25.6:
        for i in range(14):
            X,Y=TE[i%7]; sz=ss(t,9.6,10.2) if t<19 else 1-ss(t,22.9+i*.17,23.3+i*.17)
            if sz>0: px,py=P(X+(-1)**i*(26+i*4)+5*np.sin(t*1.3+i),min(864,Y+14*np.sin(i*3+t*.9))); put(im,'frag',px,py,30*S*sz,i*50+t*12)
    if 13.0<t<26:
        v=ss(t,13,15) if t<19 else 1-ss(t,22.6,25)
        for i in range(int(26*v)):
            X=(i*173)%860-70; ph=(t*.13+i*.37)%1; px,py=P(X+30*np.sin(t*2+i),446+((ph*3)%1)*415); put(im,'drop',px,py,(20+i%3*6)*S,0,1+.1*np.sin(t*5+i))
    if 12.7<t<26.5:
        for i in range(16):
            X,Y=TE[i%7]; u=ss(t,12.7+i*.17,14.6+i*.17) if t<19 else 1; out=0 if t<19 else ss(t,23+i*.12,25+i*.12)
            sx=X+((i*97)%240-120); ex=X+46*np.cos(i*2.1+t*.5); ey=Y+24*np.sin(i*2.1+t*.6)
            if u>0 and out<1: px,py=P(lerp(sx,ex,u),lerp(650,min(862,max(470,ey)),u)+out*0); put(im,'neu',px,py,44*S*min(1,u*3)*(1-out),t*40+i*30,1+.1*np.sin(t*6+i))
    if 22.4<t<27.6:
        for i in range(7):
            X,Y=TE[i]; side=-1 if i%2 else 1; u=ss(t,22.4+i*.12,23.7+i*.2); out=ss(t,26.1+i*.1,27.1+i*.1)
            px,py=P(X+side*(lerp(330,18,u)+out*420)+26*np.sin(t*1.7+i),Y+8*np.sin(t*2.3+i)); put(im,'mac',px,py,92*S,20*np.sin(t*2+i),1+.14*np.sin(t*5+i*2))
    if 26.2<t<31:
        for i in range(21):
            j=i%7; X,Y=TE[j]; r=REP[j]; u=ss(t,26.2+(i//7)*.15,r); out=ss(t,r+.1,r+.8)
            ox=[-300,300,-190][i//7]; px,py=P(X+lerp(ox,[-34,34,0][i//7],u),lerp(Y+[-26,26,-28][i//7],Y+[-5,8,0][i//7],u)+3*np.sin(t*3+i))
            if out<1: put(im,'sat',px,py,74*S*(1-out*.8),8*np.sin(t*2+i))
        for j in range(7):
            q=t-REP[j]-.35
            if 0<q<.5:
                px,py=P(*TE[j]); 
                for k in range(8): a=k*np.pi/4; R=(8+q*70)*S; x0,y0=px+np.cos(a)*R*1.6,py+np.sin(a)*R; dr.rectangle((x0-1,y0-1,x0+1,y0+1),fill=(255,240,170))
    if t>29.6:
        for i in range(18):
            q=(t*1.3+i*.37)%1; px,py=P((i*151)%720,450+(i*83)%410); r=int(4*np.sin(q*np.pi))
            if r>0: dr.line((px-r,py,px+r,py),fill=(255,244,190)); dr.line((px,py-r,px,py+r),fill=(255,244,190))
    if 19.5<t<22.4:
        for q in ZAPS:
            if 0<=t-q<.22:
                for i in(0,1,2,3): px,py=P(*TE[i]); put(im,'bolt',px+(-1)**i*10,py-14,(70+30*np.sin(t*60+i))*S,i*30)
    return im,P
# ---- sarcomere
def sarc(t):
    pre=ss(t,5.5,7.9); post=t>8.0; q=t-8.0
    st=1+.30*pre+(0 if not post else -.14*ss(t,8,8.2)); z=keys(t,[(5.5,.66),(6.4,.56),(7.9,.60),(8.1,.74),(9.6,.66)])[0]*pun()*(1+.4*np.exp(-kick()*7)); jy0=55*np.sin(U*2.0)
    jx=(1.2*np.sin(t*80)*pre if not post else 7*np.exp(-q*5)*np.sin(t*95)); jy=1*np.cos(t*67)*pre*(not post)+(5*np.exp(-q*5)*np.cos(t*83) if post else 0)
    x=(XX-W/2+jx)/z; y=(YY-H/2+jy)/z+640+(jy0 if not post else 0)
    # only actin/titin zone elongates; myosin keeps length
    a=np.abs(x); my=165.; zd=325.; gap=(zd-my)*(1.0+.75*(st-1)/.3); per=2*(my+gap)
    b=np.mod(a+0,per); b=np.where(b>per/2,per-b,b); src=np.where(b<my,b,my+(b-my)*(zd-my)/gap)
    sg=np.sign(np.mod(x+per/2,per)-per/2); ctr=np.floor((x+per/2)/per)==0
    y=y+3*np.sin(x*.02+t*4)*(1+pre)
    ix=np.clip(362+sg*src,0,719).astype(int); iy=np.mod(np.floor(y),1280).astype(int)
    c=A['sarc'][iy,ix].copy()
    if post:
        r=np.hypot(x/330,(y-600)/290)+NOI[iy,ix]*.3; m=(r<ss(t,7.98,8.35)*1.5)&ctr; c[m]=A['snap'][iy,ix][m]
    im=Image.fromarray(c); 
    if post:
        for i in range(46):
            an=i*2.399; sp=60+(i*53%100); d=sp*(1-np.exp(-q*2.2)); px=W/2+np.cos(an)*d*1.3-jx; py=300+np.sin(an)*d*1.3+q*q*18
            put(im,['frag','ball','rbc'][i%3],px,py,[26,9,13][i%3]*max(.3,1-q*.25),i*40+t*90)
        if q<.10: im=Image.blend(im,Image.new('RGB',(W,H),(255,236,220)),.75)
    return im
# ---- man scenes
def man(pose,cx=360,cy=640,z=.5,jx=0,jy=0):
    k=pun(); q=kick(); z*=k*(1+.35*np.exp(-q*8)); cy+=10*np.sin(U*2*np.pi/BT); cx+=14*np.sin(U*4.1); jx+=12*np.exp(-q*7)*np.sin(U*95)
    x=np.clip((XX-W/2)/z+cx+jx,0,719).astype(int)//2; y=np.clip((YY-H/2)/z+cy+jy,0,1279).astype(int)//2; return cena.compor(**pose)[y,x]
CURL=[(0,0,80),(.30,4,136),(.42,4,134),(.80,-3,26),(.88,-3,28),(1,0,80)]
def curl(p): return keys(p%1,CURL)
def heat(a,k,cx,cy,z,X,Y,R):
    x=(XX-W/2)/z+cx; y=(YY-H/2)/z+cy; g=np.exp(-(((x-X)/R)**2+((y-Y)/(R*1.5))**2))*k; skin=(a[...,0]>a[...,2]*1.35)&(a[...,0]>110)
    lv=np.floor(np.clip(g,0,1)*4+bay)/4*skin; return (a*(1-lv[...,None]*.6)+np.array([235,30,40])*lv[...,None]*.6).astype(np.uint8)
def gym(t):
    cx,cy,z=keys(t,[(0,360,640,.5),(1.75,360,640,.5),(2.7,250,560,1.05)])
    j=3*np.sin(t*85)*(ss(t,1.2,1.7) if t<2 else np.exp(-(t-2)*4))
    a1,fl=curl(t/.8) if t<1.6 else keys(t,[(1.6,0,80),(1.85,-3,24),(3.2,-3,20)])
    a=man(dict(a1=a1,flex=fl,face='neutro' if t<.4 else 'forca'),cx=cx,cy=cy,z=z,jx=j,jy=2*np.sin(t*10)); return heat(a,ss(t,1.6,2.3)*(.8+.2*np.sin(t*20)),cx,cy,z,192,600,58)
def motes(im,sweat=0):
    d=ImageDraw.Draw(im)
    for i in range(34):
        x=(i*97+U*(14+i%5*6))%W; y=(i*53-U*(10+i%4*7))%H; d.point((x,y),fill=(214,240,200) if i%2 else (150,205,185))
    if sweat:
        for i in range(12):
            q=((U/BT)*.5+i*.083)%1; a_=-2.6+i*.42; x=118+np.cos(a_)*(26+q*120); y=95+np.sin(a_)*(20+q*70)+q*q*130; d.line((x,y,x+np.cos(a_)*3,y+3),fill=(190,238,255)); d.point((x,y),fill='white')
    return im
def brackets(im,t,t0,X,Y):
    k=ss(t,t0,t0+.25); r=int(lerp(90,34,k)); d=ImageDraw.Draw(im)
    if t<t0 or int(t*20)%4==3: return
    for sx in(-1,1):
        for sy in(-1,1): x,y=X+sx*r,Y+sy*r; d.line((x,y,x-sx*12,y),fill=(170,255,225),width=2); d.line((x,y,x,y-sy*12),fill=(170,255,225),width=2)
def bedroom(t):
    cx,cy,z=keys(t,[(17,360,640,.5),(18,360,640,.5),(18.95,300,560,.62),(19.7,215,540,1.0)])
    q=t-18.95; j=8*np.exp(-q*4)*np.sin(t*90) if q>0 else 1.2*np.sin(t*70)*ss(t,18,18.9)
    a1,fl=keys(t,[(17.2,0,96),(18.2,0,88),(18.4,0,58),(18.62,0,84),(18.8,0,80),(18.95,1,24),(19.2,1,30),(19.7,1,26)]); hu=18.32<t<18.6 or t>18.86
    a=man(dict(bg='quarto',a1=a1,flex=fl+(3*np.sin(t*60) if hu else 0),face='dor' if hu else 'triste',mao='tensa' if hu else 'aberta'),cx=cx,cy=cy,z=z,jx=j,jy=2*np.sin(t*3))
    a=heat(a,(.35+.3*np.sin(t*9))*ss(t,17.4,18)+.4*ss(t,18.8,19),cx,cy,z,192,600,76); im=motes(Image.fromarray(a))
    if q>0:
        d=ImageDraw.Draw(im); X,Y=(192-cx)*z+W/2,(600-cy)*z+H/2
        for i in range(6):
            an=i*np.pi/3+.4; R=48+10*np.sin(t*40+i*2); put(im,'bolt',X+np.cos(an)*R,Y+np.sin(an)*R,30+8*np.sin(t*50+i),-an*57+90)
        if q<.07: im=Image.blend(im,Image.new('RGB',(W,H),(255,230,210)),.6)
    return im
def final(t):
    cx,cy,z=keys(t,[(30.8,430,480,.8),(32.2,360,640,.5)]); q=t-35.75
    j=7*np.exp(-q*6)*np.sin(t*90) if q>0 else 0
    a1,fl=keys(t,[(30.7,10,100),(31.7,44,6),(32.4,40,40),(32.9,46,3),(33.6,42,14),(34.4,45,4)])
    a=man(dict(a1=a1,flex=fl,face='feliz',mao='aberta'),cx=cx,cy=cy,z=z,jx=j,jy=2.5*np.sin(t*2.4)); im=motes(Image.fromarray(a)); d=ImageDraw.Draw(im)
    if 31.6<t<33.8:
        for i in range(9):
            r=int(6*np.sin(((t*1.1+i*.31)%1)*np.pi)); x,y=130+(i*71)%200,170+(i*47)%110; d.line((x-r,y,x+r,y),fill=(255,250,200)); d.line((x,y-r,x,y+r),fill=(255,250,200))
    u=ss(t,33.2,34.6)*.55+ss(t,35.2,35.75)*.45
    if u>0: put(im,'hand',lerp(600,392,u)-j,436+3*np.sin(t*3),SP['hand'].width)
    return im
def endreps(t):
    q=U-24; x=0.; ph=0.
    for d in (.75,.75,.375,.375,.1875,.1875,.1875,.1875):
        if x<=q<x+d: ph=(q-x)/d
        x+=d
    a1,fl=curl(ph); e=ss(U,24,26.6)
    a=man(dict(a1=a1,flex=fl,face='forca' if .1<ph<.6 or e>.6 else 'feliz'),cx=lerp(360,330,e),cy=lerp(640,560,e),z=lerp(.5,.64,e),jx=5*e*np.sin(U*92),jy=0)
    a=heat(a,.25+.5*e,lerp(360,330,e),lerp(640,560,e),lerp(.5,.64,e),192,600,58); im=motes(Image.fromarray(a),1); d=ImageDraw.Draw(im)
    for i in range(int(6+22*e)):
        an=i*2.399+int(U*15)*.7; r0=235+30*np.sin(i*7.); d.line((W/2+np.cos(an)*r0,H/2+np.sin(an)*r0*1.5,W/2+np.cos(an)*430,H/2+np.sin(an)*640),fill=(214,255,240),width=1+i%2)
    if q<.07: im=Image.blend(im,Image.new('RGB',(W,H),(255,240,225)),.7)
    return im
def wipe(a,b,t,t0,d=.3):
    k=ss(t,t0,t0+d)
    if k<=0: return a
    if k>=1: return b
    m=np.asarray(a).copy(); r=int(k*H/2)+1; y0,y1=H//2-r,H//2+r; m[max(0,y0):y1]=np.asarray(b)[max(0,y0):y1]
    for y in(y0,y1-1):
        if 0<=y<H-1: m[y:y+2]=(120,235,205)
    return Image.fromarray(m)
def frame(u):
    global U
    U=u; t=warp(u)
    if u>=24:
        im=endreps(t); tag(im,'PRÓXIMO TREINO',1,34.2,t); return im
    if t<3.2:
        im=motes(Image.fromarray(gym(t)),t<2); brackets(im,t,2.2,*( (192-keys(t,[(0,360,640,.5),(1.75,360,640,.5),(2.7,250,560,1.05)])[0])*1+W/2,H/2+20))
        if t>2.75: im=wipe(im,section(t)[0],t,2.75)
        elif t>.15: tag(im,'PRIMEIRO DIA DE VOLTA',1,.15,t)
        return im
    if t<9.75:
        if t<5.95:
            im,P=section(t)
            if t>5.5: im=wipe(im,sarc(t),t,5.5)
        else: 
            im=sarc(t)
            if t>9.35: im=wipe(im,section(max(t,9.6))[0],t,9.35)
        tag(im,'DEVAGAR',1,3.2,t)
        if t<5.5: label(im,'SEU BÍCEPS',30,*P(420,570),3.75,5.45,t)
        label(im,'SARCÔMEROS ESTICANDO',34,250,300,6.0,7.95,t); label(im,'MICROLESÃO',215,184,300,8.3,9.35,t); return im
    if t<17.15:
        im,P=section(t); 
        if t>16.75: im=wipe(im,bedroom(17.0),t,16.75)
        tag(im,'MINUTOS' if t<12.4 else 'HORAS',2,9.75 if t<12.4 else 12.4,t)
        label(im,'MICROLESÕES',30,*P(279,603),10.0,12.3,t); label(im,'INFLAMAÇÃO E INCHAÇO',34,*P(440,690),13.0,14.9,t); label(im,'NERVOS SENSÍVEIS',150,*P(470,500),15.0,16.75,t); return im
    if t<20.0:
        im=bedroom(t); brackets(im,t,19.25,W/2,H/2+30)
        if t>19.55: im=wipe(im,section(t)[0],t,19.55)
        tag(im,'DIA SEGUINTE',2,17.15,t); return im
    if t<31.1:
        im,P=section(t)
        if t>30.65: im=wipe(im,final(30.8),t,30.65)
        s,n,q=('ESTICANDO O BRAÇO',1,20.0) if t<22.4 else ('DIAS',2,22.4) if t<30.65 else ('DIAS DEPOIS',2,30.65)
        tag(im,s,n,q,t)
        label(im,'ESTICOU = DOR',200,*P(279,560),20.45,22.3,t); label(im,'LIMPEZA IMUNE',40,*P(279,603),23.0,25.7,t)
        label(im,'CÉLULAS SATÉLITE',180,*P(420,690),26.9,28.9,t); label(im,'FIBRA MAIS FORTE',36,*P(300,600),29.3,30.65,t); return im
    im=final(t); tag(im,'DIAS DEPOIS' if t<34.2 else 'PRÓXIMO TREINO',2 if t<34.2 else 1,30.65 if t<34.2 else 34.2,t); return im
if __name__=='__main__':
    if sys.argv[1]=='s':
        ts=[float(v) for v in sys.argv[3:]]; o=Image.new('RGB',(W*len(ts),H))
        for i,t in enumerate(ts): o.paste(frame(t),(W*i,0))
        o.save(sys.argv[2])
    else:
        k,n=int(sys.argv[2]),int(sys.argv[3]); N=int(D*FPS); a,b=N*k//n,N*(k+1)//n
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=1080:1920:flags=neighbor','-c:v','libx264','-threads','1','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',f'{sys.argv[4]}/p{k}.mp4'],stdin=subprocess.PIPE)
        for f in range(a,b): p.stdin.write(frame(f/FPS).tobytes())
        p.stdin.close(); p.wait()
