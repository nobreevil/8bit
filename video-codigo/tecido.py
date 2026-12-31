"""Corte anatomico do braco e sarcomeros: 5 fases geradas por equacoes."""
from base import *
FC = [235,268,300,350,384,421]; FH = [15.6,14.6,14.2,15.2,15.2,17.2]
TE = [(120,235),(275,268),(140,300),(285,350),(75,384),(265,421)]
MU0, MU1 = 218, 440
xs_ = np.arange(W)

def wave(x): return 104+7.5*np.sin(x*2*np.pi/52+.6)+1.5*np.sin(x*.05)

def skin(c, red=0):
    c[:] = ramp(np.clip(Y/62*.5+noise(60, 30, 2, 5)*.3, 0, .99), [(4,14,18),(6,20,24),(9,27,30),(12,34,36)], .9)
    top = 62+1.6*np.sin(X*.05)+2.2*(noise(5, 40, 1, 8)-.5); wv = wave(X); fz = 164+wav(X, (1.5,.04,0))
    m = (Y >= top) & (Y < 85); cells(c, m, jit(0, W, 60, 88, 13, 4.6, .3, 2), 8.5, 3.6, SKIN[1:], .13, vary=.35, seed=3)
    c[(Y >= top) & (Y < top+1)] = SKIN[5]
    m = (Y >= 85) & (Y < wv); cells(c, m, jit(0, W, 87, 116, 10.5, 8.5, .22, 4), 6.2, 5.4, EPI, .14, nuc=((84,22,72),(230,150,190)), seed=5)
    m = (Y >= wv) & (Y < fz); n = noise(22, 5, 3, 9)*.55+noise(4, 3, 2, 10)*.3+.13
    c[m] = ramp(n-(Y-wv)/260, [(120,34,48),(164,60,66),(204,96,92),(230,134,120),(246,172,150)], .7)[m]
    if red: 
        g = ((Y > 85) & (Y < fz) & (noise(40, 14, 2, 77)+bay*.25 > .56)); c[g] = c[g]*.55+np.array([190,14,34])*.45
    p = Pen(c); r = np.random.default_rng(21)
    for k in range(26):                                             # colageno
        x0 = r.uniform(-20, W); y0 = r.uniform(122, 156); L = r.uniform(40, 110); q = np.linspace(0, L, 14)
        p.tube([(x0+t, y0+5*np.sin(t*.09+k)+r.uniform(-.5, .5)) for t in q], 2 if k % 3 else 3, [(150,88,72),(196,136,104),(228,176,140),(248,212,176),(255,232,204)], out=(140,48,56), hi=False)
    for k, xc in enumerate(np.arange(-6, W+30, 52)+4.6+13):          # alcas capilares em cada papila
        xc -= 26; yt = wave(xc)+6
        if k % 1 == 0:
            q = np.linspace(0, 1, 9)
            p.tube([(xc-5+1.5*np.sin(t*5), 148-t*(148-yt-3)) for t in q]+[(xc-2, yt), (xc+1, yt)], 2.6, BLOOD[1:], hi=False)
            p.tube([(xc+1, yt), (xc+4, yt+3)]+[(xc+6-1.5*np.sin(t*5), 150-t*(150-yt-4)) for t in q[::-1]], 2.6, VEIN, hi=False)
            for s in (-1, 1): p.tube([(xc+s*2, yt+10), (xc+s*9, yt+15), (xc+s*13, yt+24)], 1, BLOOD if s < 0 else VEIN, out=None)
    p.tube([(x, 141+3*np.sin(x*.035+1.3)) for x in range(-4, W+8, 6)], 3.4, VEIN)
    p.tube([(x, 151+3.2*np.sin(x*.026)) for x in range(-4, W+8, 6)], 8 if red else 6.5, BLOOD[1:])
    p.line([(x, wave(x)+1) for x in range(0, W)], (120,60,84), 2); p.line([(x, wave(x)) for x in range(0, W)], (252,238,240), 2)
    for hx, l in ((26, 22), (165, 9), (268, 16)):                    # pelos + foliculo
        if l > 10:
            for a, w_, co in ((0, 9, (236,184,84)), (0, 6, (124,58,34))): p.line([(hx-4, 113), (hx-1, 90), (hx+1, 66)], co, w_)
            for s in (-5, 5): p.d.ellipse((hx-6+s-3, 104, hx-6+s+3, 113), fill=(244,206,110), outline=(140,84,30))
        p.line([(hx-4+4*t+l*.5*t**3, 112-(46+l)*t) if l > 10 else (hx+4*t, 66-l*t) for t in np.linspace(0, 1, 12)], (44,18,18), 2)
        p.line([(hx-4+4*t+l*.5*t**3, 112-(46+l)*t) if l > 10 else (hx+4*t, 66-l*t) for t in np.linspace(.3, 1, 9)], (150,84,56), 1)
    gl = [(322, 64), (321, 76), (324, 88), (320, 100), (323, 112), (321, 122)]; p.tube(gl, 3, CREAM)
    p.tube([(321+7*np.cos(a)*(1-a/40), 129+5.5*np.sin(a*1.7)) for a in np.linspace(0, 16, 50)], 2.6, [(140,80,50),(196,140,84),(232,190,128),(250,222,170),(255,242,210)])
    p.end()
    m = (Y >= fz-1) & (Y < 200); c[m] = ramp(noise(9, 5, 2, 12), [(120,24,40),(168,44,52),(196,74,66)], .6)[m]
    r = np.random.default_rng(5); bl = []
    for row, y in enumerate((170, 181, 191)):
        x = -8.
        while x < W+12: R = r.uniform(6, 10.5) if row != 1 else r.uniform(8, 13.5); bl.append((x+R*.8, y+r.uniform(-2, 2), R)); x += R*1.62
    r.shuffle(bl)
    for x, y, R in sorted(bl, key=lambda b: b[2]): ball(c, x, y, R, R*r.uniform(.8, .95), FAT, r.uniform(-.4, .4), out=(110,52,18), clip=(Y > fz-2) & (Y < 201))
    p = Pen(c)
    for k in range(9): 
        x0 = 18+k*42; p.tube([(x0+7*np.sin(t*2.2+k), 162+t*13) for t in np.linspace(0, 3, 9)], 1.4, BLOOD[2:], out=None); p.tube([(x0+4, 178), (x0+15, 184), (x0+21, 193)], 1, BLOOD[2:], out=None)
    p.end()
    fa = 200+wav(X, (1.4,.06,1), (.8,.17,0)); m = (Y >= fa) & (Y < 219)
    c[m] = ramp(.34+.7*noise(26, 1.6, 2, 14)-.1*(Y-fa)/18, [(134,108,108),(178,156,150),(212,196,186),(236,226,216),(252,248,240)], .5)[m]
    p = Pen(c); ny = lambda x: 209+3.6*np.sin(x*.052)
    for k in range(10): x0 = 12+k*37; s = -1 if k % 2 else 1; p.tube([(x0+t*24, ny(x0)+(ny(x0+24)-ny(x0))*t*.6+s*5*t) for t in np.linspace(0, 1, 6)], 1.5, GOLD, out=(120,70,20))
    p.tube([(x, ny(x)) for x in range(-4, W+8, 4)], 4, GOLD, out=(110,58,14)); p.end()
    return c

def fibers(c, thick=1., bright=0., mode='ok'):
    m = (Y >= 218) & (Y < 441); base = {'inf': [(96,30,6),(158,66,10),(206,104,20),(238,150,48),(252,196,96)]}.get(mode, [(26,4,14),(42,6,18),(60,8,24),(84,14,30)])
    c[m] = ramp(noise(16, 6, 3, 31), base, .8)[m]
    if mode == 'inf':
        r = np.random.default_rng(8)
        for _ in range(420): ball(c, r.uniform(0, W), r.uniform(220, 439), r.uniform(1.2, 3.6), None, GOLD, out=(120,48,10), clip=m)
    yk = 325; hk = 9+(2 if mode == 'inf' else 0); v = (Y-yk-wav(X, (1.2,.045,.5)))/hk; mk = abs(v) < 1
    c[mk] = ramp(.62*abs(v)**1.6+.1+.12*noise(8, 4, 2, 6), BLOOD, .5)[mk]; e = mk & (abs(v) > .8); c[e] = np.where((v < 0)[..., None], (224,74,80), (120,18,34))[e]
    N1, N2 = noise(26, 2.4, 2, 41), noise(40, 12, 2, 42); n1d = np.interp(X, np.linspace(0, W, 40), np.random.default_rng(1).random(40))
    for k, (yc, h) in enumerate(zip(FC, FH)):
        cy = yc+wav(X, (1.3,.031+.004*k,k*1.7)); hh = h*thick*(1+.05*np.sin(X*.043+k*2)+.03*np.sin(X*.11+k)); v = (Y-cy)/hh; f = abs(v) < 1; z = np.sqrt(np.clip(1-v*v, 0, 1))
        I = .10+.40*z+.26*np.clip(-v*.8+z*.45, 0, 1)+.13*(N1-.5)+.16*(N2-.5)+bright
        ph = (X+3.2*v*v+1.6*np.sin(v*3+k))/4.; st = (ph % 1) < .34; I = I-.115*st*z
        I = I-.10*(((v*4.6+.5*np.sin(X*.05+k)+N1*.6) % 1) < .16)                      # miofibrilas
        I = I+.17*np.exp(-((v+.48)/.13)**2)*(((X+k*7) % 16) < 11)*((ph % 1) > .4)     # brilho segmentado
        col = ramp(I, MUS, .35); col[abs(v) > .92] = (54,8,24); c[f] = col[f]
    p = Pen(c); r = np.random.default_rng(4)
    for k, (yc, h) in enumerate(zip(FC, FH)):                       # endomisio, nucleos, capilares
        for s in (-1, 1): p.line([(x, yc+s*(h*thick+.8)+1.3*np.sin(x*(.031+.004*k)+k*1.7)+.8*np.sin(x*.2+s)) for x in range(0, W, 2)], (222,186,178) if mode != 'inf' else (226,150,90), 1)
        for j in range(9 if mode != 'heal' else 14):
            x = r.uniform(4, W-4); s = 1 if j % 2 else -1; y = yc+s*h*.86*thick+1.3*np.sin(x*(.031+.004*k)+k*1.7); p.d.ellipse((x-5, y-2, x+5, y+2), fill=(66,24,84), outline=(34,8,36)); p.d.line((x-2, y-1, x+1, y-1), fill=(162,104,176))
        for j in range({'heal': 7, 'inf': 6}.get(mode, 4)):
            x = 20+j*(330/({'heal': 7, 'inf': 6}.get(mode, 4)))+r.uniform(-12, 12); w_ = 3.2 if mode == 'inf' else 1.6
            p.tube([(x+7*np.sin(t*np.pi)+3*np.sin(t*9), yc-h*thick+2*h*thick*t) for t in np.linspace(0, 1, 12)], w_, BLOOD[2:], out=(76,4,20))
            if j % 2: p.tube([(x+6, yc), (x+15, yc+3), (x+22, yc-2), (x+31, yc+2)], 1.2, BLOOD[2:], out=(96,10,24))
    p.end()
    for i in range(34): rbc(c, i*11+r.uniform(-2, 2), 325+r.uniform(-3, 3), r.uniform(3, 4.6), r.uniform(-1, 1))
    return c

def tear(c, tx, ty, h, seed, amp=1.):
    r = np.random.default_rng(seed); dx, dy = (X-tx), (Y-ty); an = np.arctan2(dy/h, dx/30.)
    jag = 1+.30*np.sin(an*7+seed)+.18*np.sin(an*13+2*seed)+.25*(noise(5, 4, 1, seed)-.5); q = np.hypot(dx/(27*amp), dy/(h*1.02))/jag; m = q < 1
    c[m] = ramp(.5*q+.35*noise(6, 5, 2, seed+1)-.02, BLOOD[:3], .5)[m]; rim = (q >= 1) & (q < 1.13); c[rim] = (30,2,10)
    p = Pen(c)
    for s in (-1, 1):                                                # fios de miofibrila rompidos
        for j in range(9):
            y0 = ty+(j-4)*h*.21; x0 = tx+s*30*amp*(1-.25*abs(j-4)/4)*r.uniform(.95, 1.15); L = r.uniform(9, 19)*amp; cu = r.uniform(-1, 1)
            pts = [(x0-s*L*t, y0+cu*9*t*t+1.5*np.sin(t*7+j)) for t in np.linspace(0, 1, 9)]
            p.tube(pts, r.choice([1.6, 2.6, 3.4]), MUS[2:], out=(58,4,18), hi=False); a = pts[-1]; p.d.point(a, fill=(255,206,190)); p.d.point((a[0]+s, a[1]), fill=(255,206,190))
    for j in range(4):
        x = tx+r.uniform(-14, 14); L = r.uniform(8, 24)*amp; y0 = ty+h*.5; p.tube([(x+.8*np.sin(t*5), y0+L*t) for t in np.linspace(0, 1, 6)], 2.4, BLOOD[1:], out=(50,0,12)); p.d.ellipse((x-2, y0+L-2, x+2, y0+L+3), fill=BLOOD[3], outline=(50,0,12)); p.d.point((x-1, y0+L-1), fill=BLOOD[5])
    p.end()
    for j in range(11): rbc(c, tx+r.normal(0, 13*amp), ty+r.normal(0, h*.42), r.uniform(2.6, 4.6), r.uniform(-1, 1))
    for j in range(16): x, y = int(tx+r.normal(0, 26)), int(ty+r.normal(0, h*.8)); c[max(0, y):y+2, max(0, x):x+2] = MUS[int(r.integers(3, 6))]

def bone(c):
    m = (Y >= 440) & (Y < 516); c[m] = ramp(.55+.35*noise(7, 4, 3, 51)+.12*np.sin((Y-440)/76*np.pi), BONE, .6)[m]
    r = np.random.default_rng(52); pts = np.array(jit(0, W, 453, 503, 21, 12.5, .36, 53)); t = cKDTree(pts/[1.25, 1]); d, i = t.query(np.stack([X[m]/1.25, Y[m]], 1), k=2); e = d[:, 1]-d[:, 0]
    rad = r.uniform(3.4, 8.6, len(pts))[i[:, 0]]; hole = (e > 3.2) & (d[:, 0] < rad) & (Y[m] > 448) & (pts[i[:, 0], 1] > 449) & (Y[m] < 510)
    s = c[m]; n = ramp(.8*noise(5, 5, 2, 54)-.12, BLOOD[:4], .5)[m]; s[hole] = n[hole]; rim = ~hole & (e > 2) & (d[:, 0] < rad+1.6); s[rim] = BONE[1]
    up = hole & (d[:, 0] > rad-1.8) & (Y[m] < pts[i[:, 0], 1]); s[up] = (30,4,12); lo = ~hole & (d[:, 0] < rad+1.6) & (Y[m] > pts[i[:, 0], 1]+2); s[lo] = BONE[4]; c[m] = s
    clip = np.zeros((H, W), bool); clip[m] = hole
    for x, y in pts:
        for _ in range(4): ball(c, x+r.uniform(-5, 5), y+r.uniform(-1, 5), r.uniform(1.4, 2.8), None, GOLD, out=None, clip=clip)
    for y, col in ((440, BONE[1]), (441, BONE[4]), (442, BONE[4]), (513, BONE[1]), (514, BONE[0]), (515, OUT)): c[y] = col

def deep(c):
    m = Y >= 516; c[m] = ramp(noise(18, 8, 3, 61)*.8, [(24,3,12),(44,6,18),(70,10,26),(98,18,34)], .8)[m]
    r = np.random.default_rng(62); yy = Y
    for cx, cy, a, b, ro in ((292,552,44,28,.2),(350,556,38,36,-.3),(258,618,86,40,-.28),(150,652,58,30,.1),(345,622,46,40,.1),(18,660,40,24,0)):
        ca, sa = np.cos(ro), np.sin(ro); u = ((X-cx)*ca+(Y-cy)*sa)/a; v = (-(X-cx)*sa+(Y-cy)*ca)/b; q = u*u+v*v; mm = (q < 1) & m
        if mm.any(): cells(c, mm, jit(cx-a, cx+a, max(512, cy-b), cy+b, 9, 7, .35, int(a)), 6, 4.6, [(40,4,16),(70,8,24),(108,18,34),(146,34,46),(184,62,66)], .15, vary=.4, dome=.4)
        sh = mm & (u*.5+v*.8 > .45); c[sh] *= .72
        rg = m & (q >= 1) & (q < 1+5.5/min(a, b)); c[rg] = ramp(.75-.35*(u+v)/2, CREAM, .5)[rg]; rg = m & (q >= 1+5.5/min(a, b)) & (q < 1+7.5/min(a, b)); c[rg] = OUT
    p = Pen(c)
    for k in range(7): p.tube([(118+k*3+20*np.sin(t*1.2+k), 517+t*22) for t in np.linspace(0, 6, 16)], 2+k % 3, [GOLD, BLOOD[1:], VEIN][k % 3])
    p.tube([(-4, 530), (30, 519), (90, 518), (150, 526), (215, 519), (250, 530), (366, 520)], 4, GOLD); p.tube([(150, 517), (178, 524), (214, 540), (228, 570), (222, 640)], 4.5, BLOOD[1:]); p.end()
    q = np.hypot((X-168)/21, (Y-584)/54); s = (X-168)/21; mv = (q < 1) & m                    # veia com valvula
    c[mv] = ramp(.62-.4*s*.8+.12*noise(5, 9, 2, 63), VEIN, .5)[mv]; mi = (np.hypot((X-168)/14, (Y-586)/45) < 1) & m; c[mi] = ramp(.4*np.hypot((X-168)/14, (Y-586)/45)+.05, VEIN[:3], .5)[mi]
    c[m & (q >= 1) & (q < 1.09)] = OUT
    for x, y in ((165, 610), (172, 622), (163, 558), (173, 550), (168, 634)): rbc(c, x, y, 4.4, .5)
    p = Pen(c)
    for s_ in (-1, 1): p.tube([(168+s_*13, 566), (168+s_*9, 584), (168+s_*2, 598)], 3.6, CREAM)
    p.end()
    ball(c, 214, 562, 29, 24, [(150,92,24),(206,150,54),(240,200,110),(252,230,170)], .3, spec=False, out=(90,48,14))   # feixe nervoso
    for i in range(9): a = i*2.4; R = 0 if i == 0 else 15; ball(c, 214+R*np.cos(a)*1.05, 562+R*np.sin(a)*.8, 6.4, 5.4, GOLD, out=(134,76,20)); c[int(560+R*np.sin(a)*.8), int(212+R*np.cos(a)*1.05)] = (255,250,214)
    q = np.hypot(X-75, Y-575); a = np.arctan2(Y-575, X-75); w1 = 41+2.5*np.sin(a*9)+1.5*np.sin(a*17)                    # arteria braquial
    L = .5-.38*np.cos(a-.9)
    for r0, r1, co in ((60, 63.5, None), (54, 60, CREAM), (50, 54, GOLD), (0, 50, MUS[1:])):
        mm = (q >= r0) & (q < r1) & m; c[mm] = OUT if co is None else ramp(np.clip(L+.12*np.sin(q*2.3)*(r1 == 50)+.10*np.sin(a*46)*(r1 != 54), 0, .99), co, .5)[mm]
    mm = (q < w1+3) & m; c[mm] = (250,150,140); mm = q < w1; c[mm] = ramp(.12+.4*(q/w1)**2+.15*noise(7, 7, 2, 65), BLOOD, .5)[mm]; c[(q < w1) & (q > w1-1.6) & (Y < 575)] = (40,2,10)
    for i in range(24): a_ = i*2.4; R = 6.6*np.sqrt(i)*1.05; rbc(c, 75+R*np.cos(a_), 575+R*np.sin(a_), 6.2, i)

def inflame(c):
    r = np.random.default_rng(71); p = Pen(c)
    for x, y in [(40,235),(300,235),(60,268),(230,300),(120,350),(310,384),(190,384),(120,421),(320,421),(210,235)]:
        for _ in range(110): a, R = r.uniform(0, 6.28), abs(r.normal(0, 9)); X_, Y_ = x+R*np.cos(a)*1.5, y+R*np.sin(a)*.7; p.d.point((X_, Y_), fill=[(70,18,84),(104,30,110),(52,8,52)][int(r.integers(3))])
    for k, x0 in enumerate((70, 190, 330)):                         # nervos expostos
        y1 = [300, 350, 268][k]; pts = [(x0+6*np.sin(t*4+k), 210+(y1-210)*t) for t in np.linspace(0, 1, 14)]; p.tube(pts, 2.4, GOLD, out=(90,30,8))
        for j in range(7): a = -.9+j*.75; b = pts[-1]; e = (b[0]+17*np.cos(a), b[1]+10*np.sin(a)); p.tube([b, (b[0]+8*np.cos(a+.3), b[1]+5*np.sin(a+.3)), e], 1, GOLD, out=(110,40,8)); p.d.ellipse((e[0]-2, e[1]-2, e[0]+2, e[1]+2), fill=(255,236,130), outline=(236,140,30))
    p.end()
    for _ in range(46): ball(c, r.uniform(0, W), r.uniform(222, 436), r.uniform(2, 4.6), None, BLOOD[1:], out=(70,2,14))

def repair(c):
    zone = np.zeros((H, W), bool); r = np.random.default_rng(81); N = noise(9, 5, 2, 82)
    for k, (yc, h) in enumerate(zip(FC, FH)):
        cx = 180+[0,-14,18,-10,12,4][k]; w_ = 98+[0,14,-8,8,-6,10][k]; m = (abs(Y-yc-wav(X, (1.3,.031+.004*k,k*1.7))) < h*.92) & (abs(X-cx) < w_+10*(N-.5)*2); zone |= m
    c[zone] = ramp(noise(6, 4, 3, 83)*1.0-.06, [(48,20,12),(82,38,18),(118,60,28),(152,86,42)], .7)[zone]
    for k, (yc, h) in enumerate(zip(FC, FH)):
        cx = 180+[0,-14,18,-10,12,4][k]; p = Pen(c); nd = [(cx+s*r.uniform(38, 92), yc+r.uniform(-.75, .75)*h) for s in (-1, 1) for _ in range(9)]
        for a in range(len(nd)):
            for b in sorted(range(len(nd)), key=lambda j: np.hypot(nd[j][0]-nd[a][0], (nd[j][1]-nd[a][1])*1.5))[1:5]:
                mx = (nd[a][0]+nd[b][0])/2, (nd[a][1]+nd[b][1])/2+r.uniform(-3, 3); p.line([nd[a], mx, nd[b]], [(214,168,92),(244,214,150),(166,112,54)][int(r.integers(3))])
        for s in (-1, 1): p.tube([(cx+s*96, yc+3), (cx+s*80, yc-3), (cx+s*66, yc+4), (cx+s*48, yc-1)], 2.2, BLOOD[2:]); p.tube([(cx+s*80, yc-3), (cx+s*73, yc-9)], 1.4, BLOOD[2:]); p.tube([(cx+s*66, yc+4), (cx+s*57, yc+9)], 1.4, BLOOD[2:])
        for j in range(9):                                            # miofibrilas novas
            y = yc+(j-4)*h*.2; L = 36+r.uniform(-9, 14); q = np.arange(-L, L, 4); p.tube([(cx+t, y+1.2*np.sin(t*.1+j)) for t in q], 2.6, [(140,40,64),(204,88,108),(236,136,146),(252,182,180),(255,220,212)], out=(120,24,50))
            for t in q[::1]: p.d.point((cx+t, y), fill=(178,60,86))
            if j % 2 == 0: x = cx+r.uniform(-34, 34); p.d.ellipse((x-4, y-1.5, x+4, y+1.5), fill=(80,30,98), outline=(44,10,46))
        for x, y in nd:
            if r.random() < .55:
                R = r.uniform(4, 6.5)
                for a in np.arange(0, 6.28, .785): p.line([(x, y), (x+R*np.cos(a), y+R*np.sin(a)*.9)], (236,216,190))
                p.d.ellipse((x-2.4, y-2.4, x+2.4, y+2.4), fill=(255,248,232), outline=(178,140,112))
        p.end()

def up(c): return np.clip(c, 0, 255).astype(np.uint8).repeat(2, 0).repeat(2, 1)

def build():
    b = np.zeros((H, W, 3)); skin(b); low = b.copy(); bone(low); deep(low); A = {}
    ok = fibers(low.copy()); A['sec2'] = up(ok); t = ok.copy()
    for i, (x, y) in enumerate(TE): tear(t, x, y, FH[i], 90+i)
    A['torn2'] = up(t)
    q = np.zeros((H, W, 3)); skin(q, 1); q[440:] = low[440:]; fibers(q, .86, -.09, 'inf'); g = (Y > 219) & (Y < 439) & (noise(34, 9, 3, 78)+bay*.12 > .69); q[g] = q[g]*.35+ramp(noise(8, 5, 2, 79), [(150,60,10),(206,104,20),(244,160,56)], .8)[g]*.65
    for i, (x, y) in enumerate(TE): tear(q, x, y, FH[i]*.85, 90+i, .72)
    inflame(q); A['inf2'] = up(q); r = ok.copy(); repair(r); A['rep2'] = up(r); A['heal2'] = up(fibers(low.copy(), 1.09, .10, 'heal'))
    return A

# ------------------------------------------------ sarcomeros
def sarc(broken=False):
    c = ramp(noise(14, 10, 3, 101)*.8, [(18,2,12),(32,4,18),(48,6,24),(66,10,32)], .9).astype(float); r = np.random.default_rng(102); P = Pen(c); cx = 181; gone = lambda y: broken and 170 < y < 440
    for k in range(17):
        y = k*40.; g = gone(y); s_ = np.sin((y-170)/270*np.pi) if g else 0
        for off in (-20, -11, 11, 20 if False else 11.001):           # actina (contas)
            for s in (-1, 1):
                L = 122-(40*s_ if g else 0); x0 = cx+s*162
                for t in np.arange(0, L, 4.4):
                    x = x0-s*t; yy = y+off*(1-.12*np.sin(t*.03))+(s_*5*np.sin(t*.09+k) if g else 0)+.8*np.sin(t*.55)
                    P.d.ellipse((x-2.4, yy-2.4, x+2.4, yy+2.4), fill=(222,98,124) if int(t/4.4) % 2 else (184,58,90), outline=(84,12,40)); P.d.point((x-1, yy-1), fill=(255,196,200))
        for s in (-1, 1):                                             # titina (mola)
            P.tube([(cx+s*(84+t), y+4*np.sin(t*.62)) for t in np.arange(0, 78, 1.5)], 1.6, [(8,60,66),(20,116,116),(44,162,152),(120,220,200)], out=(6,28,36), hi=False)
        for s in (-1, 1):                                             # miosina
            x1 = cx+s*82; x0 = cx+s*(3 if not g else 3+44*s_); n = 18; dy = (s_*9*np.sin(k*2.1+s)) if g else 0; pts = [(x0+(x1-x0)*t, y+dy*(1-t)**1.5) for t in np.linspace(0, 1, n)]
            P.tube(pts, 13, MUS[1:]); 
            for o in (-2.5, 2): P.line([(a, b+o) for a, b in pts], (120,16,44))
            for j, (a, b) in enumerate(pts[2:]):
                for v in (-1, 1):
                    if (j+(v > 0)) % 2: hx, hy = a+s*3, b+v*11; P.d.line((a, b+v*4, hx, hy), fill=(196,110,50)); P.d.ellipse((hx-2.6, hy-2.6, hx+2.6, hy+2.6), fill=(246,188,66), outline=(110,52,14)); P.d.point((hx-1, hy-1), fill=(255,248,200))
            if g:
                for j in range(6): a, b = pts[0]; cu = r.uniform(-1, 1); Lq = r.uniform(12, 34); P.tube([(a-s*Lq*t, b+(j-2.5)*2+cu*20*t*t+2*np.sin(t*8+j)) for t in np.linspace(0, 1, 10)], 1.6, MUS[3:], out=(70,6,26))
    def zig(x, y0, y1, w=5, dx=0): 
        q = [(x+dx+(3.6 if i % 2 else -3.6), yy) for i, yy in enumerate(np.arange(y0, y1, 6))]; 
        if len(q) > 1: P.tube(q, w, CREAM, out=(70,28,40))
    for s in (-1, 1): zig(cx+s*162, -6, H+12, 6)
    if not broken: zig(cx, -6, H+12)
    else:
        zig(cx, -6, 172); zig(cx, 440, H+12)
        for i, y in enumerate(range(184, 436, 26)): zig(cx, y, y+20, 5, 11*np.sin(i*2.3))
    P.end()
    if broken:
        for i in range(90): ball(c, cx+r.normal(0, 26), r.uniform(180, 430), r.uniform(1.2, 3.4), None, [GOLD, MUS[2:], BLOOD[2:]][i % 3], out=(50,4,20))
    return up(c)

# ------------------------------------------------ sprites
def sprites():
    out = {}; n = 64
    def new(): return np.zeros((n, n, 3)), np.mgrid[0:n, 0:n].astype(float)-32
    b = np.tile(BAY, (16, 16))
    def fin(name, c, m, line=(28,8,18)):
        o = np.zeros((n, n), bool); 
        for dy, dx in ((0,1),(0,-1),(1,0),(-1,0)): o |= np.roll(m, (dy, dx), (0, 1))
        o &= ~m; c[o] = line; a = np.dstack([np.clip(c, 0, 255), (m | o)*255.]).astype(np.uint8); ys, xs = np.where(m | o); out[name] = Image.fromarray(a[ys.min():ys.max()+1, xs.min():xs.max()+1])
    def lit(u, v, z): return .2+.7*np.clip(-u*.45-v*.6+z*.6, 0, 1)
    def blob(f, cols, dots=None, nuc=()):
        c, (y, x) = new(); a = np.arctan2(y, x); q = np.hypot(x, y); R = f(a); m = q < R; k = q/R; z = np.sqrt(np.clip(1-k*k, 0, 1)); I = lit(k*np.cos(a), k*np.sin(a), z)+.16*(noise(7, 7, 2, 7, (n, n))-.5); c[:] = ramp(I, cols, .4, b)
        if dots: 
            r = np.random.default_rng(3)
            for _ in range(26): t, s = r.uniform(0, 6.28), r.uniform(5, 23); ball(c, 32+s*np.cos(t), 32+s*np.sin(t), r.uniform(1.4, 2.6), None, dots, out=None, clip=m)
        for ex, ey, rx, ry, ro, co in nuc: ball(c, 32+ex, 32+ey, rx, ry, co, ro)
        return c, m
    PUR = [(38,12,62),(66,26,100),(98,48,140),(138,86,178),(186,142,212)]; BR = [(44,14,12),(82,32,22),(122,54,34),(164,86,52)]
    fin('mac', *blob(lambda a: 23+4*np.sin(a*7+1)+3*np.sin(a*4)+1.6*np.sin(a*13), [(134,62,8),(190,100,14),(230,144,30),(250,186,66),(255,224,130)], BR[1:], [(3,2,9,8,.4,BR)]))
    fin('neu', *blob(lambda a: 22+2.2*np.sign(np.sin(a*15)), [(104,92,132),(152,142,178),(198,192,216),(230,228,240),(252,252,255)], PUR[2:], [(-6,-7,7,5.5,.5,PUR),(6,-2,6,5,-.6,PUR),(-1,8,7.5,5.5,.2,PUR)]))
    fin('pla', *blob(lambda a: 9+17*np.abs(np.cos(a*4))**5, CREAM))
    fin('ball', *blob(lambda a: 20+0*a, GOLD)); c, m = blob(lambda a: 22+0*a, BLOOD[1:]); y, x = np.mgrid[0:n, 0:n]-32.; m = np.hypot(x/24, y/17) < 1
    c = np.zeros((n, n, 3)); rbc(c, 32, 32, 24); c[c.sum(2) == 0] = (60,2,12); fin('rbc', c, m)
    c, (y, x) = new(); hw = 15*np.clip(1-(abs(x)/30)**1.5, 0, 1); yy = y-5*np.sin(x*.07); m = (abs(yy) < hw) & (abs(x) < 30); v = yy/np.maximum(hw, 1); c[:] = ramp(lit(0*x, v, np.sqrt(np.clip(1-v*v, 0, 1)))+.1*np.sin(x*.9+v*4)*.6, [(116,36,58),(168,66,84),(212,108,118),(240,154,154),(255,204,196)], .4, b); ball(c, 32, 32, 8, 5, BLOOD, .1); fin('sat', c, m)
    c, (y, x) = new(); m = (abs(y) < 13+0*x) & (x > -24+3*np.sin(y*.5)) & (x < 14+7*np.sin(y*1.1)); v = y/13; c[:] = ramp(.2+.6*np.sqrt(np.clip(1-v*v, 0, 1))-.13*((x % 6) < 2)-.1*((y % 5) < 1), MUS[1:], .4, b); fin('frag', c, m)
    im = Image.new('L', (n, n)); ImageDraw.Draw(im).polygon([(40,2),(16,33),(29,33),(20,62),(50,24),(36,25),(50,2)], fill=255); m = np.asarray(im) > 0; c, (y, x) = new(); c[:] = (255,222,60); im2 = Image.new('L', (n, n)); ImageDraw.Draw(im2).polygon([(40,6),(23,30),(33,30),(27,50),(43,27),(32,28),(45,6)], fill=255); c[np.asarray(im2) > 0] = (255,255,226); fin('bolt', c, m, (150,70,8))
    c, (y, x) = new(); R = np.where(y > 6, 17., 17*np.clip((y+28)/34, 0, 1)**.9); m = np.where(y > 6, np.hypot(x, y-6) < 17, abs(x) < R) & (y > -28); c[:] = ramp(.72-.012*x*1.4-.012*(y+4), [(16,66,130),(30,116,190),(70,170,232),(150,218,250),(228,248,255)], .4, b); c[(np.hypot(x+7, y-6) < 3.4)] = (255,255,255); fin('drop', c, m, (8,28,66))
    return out
if __name__ == '__main__':
    import sys; A = build(); A['sarc'] = sarc(); A['snap'] = sarc(True); o = np.concatenate([A[k][::2, ::2] for k in ('sec2','torn2','inf2')], 1); Image.fromarray(o).resize((2160, 1280), 0).save(sys.argv[1]+'/a1.png')
    o = np.concatenate([A[k][::2, ::2] for k in ('rep2','heal2','sarc','snap')], 1); Image.fromarray(o).save(sys.argv[1]+'/a2.png'); s = Image.new('RGB', (640, 70), (40, 60, 60)); x = 2
    for n_, i in sprites().items(): s.paste(i, (x, 2), i); x += 70
    s.resize((1920, 210), 0).save(sys.argv[1]+'/a3.png')
