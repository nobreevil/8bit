"""Personagem articulado e cenarios desenhados por codigo."""
from base import *
from functools import lru_cache
from scipy.ndimage import distance_transform_edt, gaussian_filter, binary_dilation
LX, LY, LZ = .62, -.46, .63
ck = (X.astype(int)+Y.astype(int)) % 2 == 0
LINE = (62,22,28)

def spline(p, n=10):
    p = np.array(p, float); k = len(p); o = []
    for i in range(k):
        a, b, c, d = p[i-1], p[i], p[(i+1) % k], p[(i+2) % k]
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return [tuple(q) for q in o]
def pmask(p, smooth=True):
    im = Image.new('L', (W, H)); ImageDraw.Draw(im).polygon(spline(p) if smooth else [tuple(q) for q in p], fill=255); return np.asarray(im) > 0
def bump(cx, cy, rx, ry, rot, h):
    a, b = np.cos(rot), np.sin(rot); u = ((X-cx)*a+(Y-cy)*b)/rx; v = (-(X-cx)*b+(Y-cy)*a)/ry; q = u*u+v*v; return h*np.sqrt(np.clip(1-q, 0, 1))
def groove(p, w, h):
    d = np.full((H, W), 1e9)
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        t = np.clip(((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2+1e-9), 0, 1); d = np.minimum(d, np.hypot(X-x0-t*(x1-x0), Y-y0-t*(y1-y0)))
    return -h*np.exp(-(d/w)**2)
def relief(mask, H0, R, sm=2.2):
    d = distance_transform_edt(mask); h = R*np.sqrt(np.clip(1-(1-np.clip(d/R, 0, 1))**2, 0, 1))+H0; h = gaussian_filter(h, sm); gy, gx = np.gradient(h); n = np.sqrt(gx*gx+gy*gy+1)
    return np.clip((-gx*LX-gy*LY+LZ)/n, 0, 1)
SN = noise(30, 18, 2, 200)-.5
def skin_paint(c, m, I):
    c[m] = ramp(.03+.99*np.clip(I, 0, 1)**1.12+.05*SN, SKIN, .0)[m]
def outline(c, m, col=LINE):
    o = binary_dilation(m, iterations=1) & ~m; c[o] = col

# ---------------------------------------------------------------- corpo
TOR = [(60,126),(34,150),(16,186),(10,226),(15,280),(28,330),(42,385),(46,446),(168,446),(166,400),(165,352),(168,316),(175,288),(178,262),(172,232),(158,204),(146,182),(137,152),(120,130),(90,120)]
NECK = [(64,84),(60,112),(46,138),(34,158),(80,190),(126,186),(131,160),(132,140),(133,122),(110,96)]
HEAD = [(108,3),(132,5),(151,15),(162,31),(165,45),(163,55),(167,64),(173,78),(172,83),(165,86),(166,93),(169,98),(166,102),(168,107),(165,111),(166,119),(161,127),(148,129),(131,124),(112,119),(94,110),(76,100),(63,84),(56,62),(57,40),(68,20),(86,7)]
@lru_cache(None)
def torso():
    c = np.zeros((H, W, 3)); m = pmask(TOR); n = pmask(NECK); h = bump(140,238,44,46,-.15,17)+bump(158,258,24,26,0,5)+bump(58,176,46,40,.3,9)+bump(34,270,30,70,-.15,7)
    for y, a in ((318, 13), (350, 12.5), (383, 12), (418, 12)): h += bump(151, y, 21, a+3, -.1, 7)
    for i in range(4): h += bump(116-i*2, 302+i*20, 20, 9, .55, 5)
    h += bump(108,400,34,44,.2,6)+groove([(176,284),(158,291),(132,286),(108,268)], 4, 9)+groove([(130,300),(128,350),(134,400),(146,440)], 3.5, 5)+groove([(150,186),(118,200),(84,196)], 3, 5)+bump(118,192,36,7,.12,4)
    I = relief(m, h, 46); skin_paint(c, m, I); c[(np.hypot((X-165)/5.5, (Y-268)/4.6) < 1) & m] = SKIN[1]; c[(np.hypot((X-166)/2.6, (Y-267)/2.2) < 1) & m] = SKIN[0]
    hn = bump(84,150,30,40,.4,8)+groove([(94,112),(112,146),(134,176)], 4, -6)+groove([(112,118),(126,150),(140,172)], 3, 5)+groove([(84,110),(96,150),(110,180)], 3.5, 5)
    I2 = relief(n, hn, 34); I2 = I2-.30*np.clip((132-Y+(X-100)*.18)/26, 0, 1); k = np.clip((Y-150)/28+(noise(9, 9, 2, 5)-.5)*.5, 0, 1); out = m | n
    k = np.clip((Y-140-.12*abs(X-100))/40, 0, 1); I3 = np.where(n & m, I2*(1-k)+I*k, np.where(n, I2, I)); skin_paint(c, out, np.clip(I3, 0, 1)); outline(c, out)
    c[(np.hypot((X-165)/5.5, (Y-268)/4.6) < 1) & m] = SKIN[1]; c[(np.hypot((X-166)/2.6, (Y-267)/2.2) < 1) & m] = SKIN[0]
    return c, binary_dilation(out)
SH = [(38,436),(100,446),(170,440),(178,500),(184,570),(190,660),(16,660),(14,600),(22,520),(30,470)]
@lru_cache(None)
def shorts():
    c = np.zeros((H, W, 3)); m = pmask(SH); h = sum(groove(p, 5, 7) for p in ([(150,452),(120,500),(96,560)],[(170,470),(150,530),(146,600)],[(60,470),(44,540),(50,620)],[(112,520),(120,580),(108,640)],[(166,560),(160,610),(168,640)]))
    I = relief(m, h, 50, 2); c[m] = ramp(I*.95+.08*SN, [(14,16,26),(24,27,40),(38,42,58),(56,61,80),(80,86,108)], 0)[m]
    s = m & (abs(X-86-3*np.sin(Y*.02)+(Y-440)*.03) < 3.5) & (Y > 456); c[s] = ramp(I, [(70,72,86),(112,114,128),(156,160,172),(198,202,212)], 0)[s]
    w = m & (Y < 457+4*np.sin(X*.024)); c[w] = ramp(I+.1*((X % 6) < 2)-.05, [(20,22,34),(32,36,52),(52,57,76),(76,82,104)], 0)[w]; outline(c, m, (8,9,16)); return c, binary_dilation(m)
@lru_cache(None)
def head(face):
    """neutro | foco | forca | grito | medo | triste | dor | feliz | rindo"""
    c = np.zeros((H, W, 3)); hurt = face in ('forca', 'dor', 'grito'); jaw = {'grito': 9, 'medo': 3, 'rindo': 4, 'dor': 2}.get(face, 0)
    m = pmask([(x-(jaw*.35 if y > 104 and x > 120 else 0), y+(jaw if y > 104 and x > 120 else jaw*.5 if y > 104 else 0)) for x, y in HEAD])
    h = bump(112,42,52,40,0,5)+bump(143,84,22,13,.25,6 if face in ('feliz', 'rindo') or hurt else 3)+bump(126,108+jaw*.6,36,17,.3,5)+groove([(170,87),(163,84),(159,78)], 2.5, 4)+bump(160,51,10,5,.25,4)+bump(160,120+jaw,9,8,0,3)+groove([(118,92),(134,108),(150,118+jaw)], 5, 2)
    if hurt: h += groove([(152,82),(145,92),(146,106+jaw)], 2.5, 7)
    I = relief(m, h, 40, 2.6); I = .13+.90*I+.08*np.exp(-(((X-132)/22)**2+((Y-24)/13)**2))-.10*(X < 84)*((84-X)/30)-.13*np.exp(-(((X-152)/13)**2+((Y-61)/6)**2)); skin_paint(c, m, np.clip(I, 0, 1))
    if hurt or face == 'rindo':
        g = m & (np.hypot((X-141)/15, (Y-84)/9) < 1) & ck; c[g] = c[g]*.55+np.array([226,52,52])*.45
    outline(c, m); p = Pen(c); d = p.d; DK = (40,14,20); WH = (252,246,238)
    L = lambda q, col=LINE, w=1: d.line([tuple(a) for a in q], fill=col, width=w); P = lambda q, f, o=None: d.polygon([tuple(a) for a in q], fill=f, outline=o)
    d.polygon(spline([(90,60),(98,55),(107,60),(108,71),(103,82),(97,90),(91,88),(89,76)]), fill=SKIN[3], outline=LINE); L([(94,64),(99,60),(104,64),(104,73),(99,80),(97,84)], SKIN[1], 2); L([(96,70),(100,68),(100,75),(96,78)], SKIN[0], 2); L([(92,62),(98,57),(105,61)], SKIN[5])
    # sobrancelha
    BR = {'neutro': [(134,49),(147,42),(163,46),(165,51),(148,48),(136,54)], 'foco': [(133,43),(148,46),(165,54),(165,59),(148,52),(134,49)], 'forca': [(132,42),(148,47),(166,57),(165,62),(148,54),(133,49)], 'grito': [(134,48),(147,45),(165,53),(165,58),(148,51),(136,54)],
          'dor': [(133,52),(148,46),(165,45),(166,50),(149,52),(136,58)], 'medo': [(134,48),(148,38),(163,36),(165,41),(150,44),(137,53)], 'triste': [(133,53),(147,44),(163,40),(165,45),(150,50),(136,58)], 'feliz': [(134,46),(147,37),(162,41),(164,46),(148,43),(136,51)], 'rindo': [(134,45),(147,36),(162,40),(164,45),(148,42),(136,50)]}[face]
    P(BR, (44,20,24)); L([BR[0], BR[1], BR[2]], (92,44,42))
    # olho
    def eye(top, bot, ix, iy, r, wide=False):
        P(top+bot[::-1], WH); d.ellipse((ix-r, iy-r, ix+r, iy+r), fill=(56,96,60)); d.ellipse((ix-r+2, iy-r+2, ix+r-1, iy+r-1), fill=(12,12,14)); d.rectangle((ix+1, iy-r+1, ix+2, iy-r+2), fill='white'); L(top, DK, 3); L(bot, SKIN[1])
    if face == 'neutro': eye([(140,60),(148,54),(162,56)], [(143,65),(152,67),(162,65)], 157, 60, 4)
    elif face == 'foco': eye([(140,58),(150,58),(163,61)], [(143,65),(152,67),(162,66)], 157, 63, 3)
    elif face == 'medo': eye([(139,59),(148,49),(162,52)], [(141,66),(151,70),(162,67)], 158, 61, 3); L([(142,73),(152,75),(160,73)], SKIN[2])
    elif face == 'triste': eye([(139,63),(149,57),(162,56)], [(143,67),(152,69),(162,66)], 155, 63, 4); L([(143,72),(155,73)], SKIN[1])
    elif face == 'feliz': eye([(140,59),(148,53),(162,55)], [(143,64),(152,63),(162,64)], 157, 59, 4); L([(136,60),(131,57)], SKIN[1]); L([(136,63),(131,64)], SKIN[1])
    elif face == 'rindo': L([(140,63),(146,57),(154,56),(163,61)], DK, 3); L([(136,60),(130,57)], SKIN[1]); L([(136,64),(130,65)], SKIN[1])
    else: L([(140,57),(150,63),(163,62)], DK, 3); L([(140,68),(150,64),(162,66)], DK, 2); [L([(138,q0),(129,q1)], SKIN[1]) for q0, q1 in ((58,54),(62,62),(67,70))]; L([(158,54),(164,52)], SKIN[1], 2); L([(156,74),(163,71),(168,74)], SKIN[1])
    L([(162,85),(166,82),(170,84)], (92,30,34), 2); L([(158,79),(160,85)], SKIN[2])
    # boca
    LP = (132,42,46)
    if face in ('forca', 'dor'):
        P([(140,97),(150,92),(168,93),(171,97),(168,108),(152,110),(142,106)], (70,12,20), DK); P([(143,97),(151,94),(168,95),(169,100),(144,101)], WH); P([(144,103),(169,102),(166,107),(152,108)], (232,226,216)); [L([(x,95),(x,107)], (170,152,146)) for x in (149,154,159,164)]; L([(136,90),(134,101),(139,112)], SKIN[1], 2)
    elif face == 'grito':
        P([(143,95),(152,90),(168,92),(170,97),(166,118),(154,123),(144,113)], (58,8,18), DK); P([(147,95),(153,92),(168,94),(168,99),(148,100)], WH); d.ellipse((149,109,163,120), fill=(206,72,84), outline=(120,26,40)); L([(149,112),(156,118)], (232,226,216), 2); L([(138,88),(136,102),(140,116)], SKIN[1], 2)
    elif face == 'medo': P([(151,99),(158,95),(168,97),(167,106),(154,107)], (70,12,20), DK); P([(153,99),(159,97),(167,98),(167,100),(154,101)], WH)
    elif face == 'triste': L([(170,102),(160,100),(149,107)], LP, 3); L([(155,112),(164,111)], SKIN[1])
    elif face == 'feliz': P([(141,93),(150,99),(170,97),(166,106),(153,107),(144,101)], WH, DK); L([(143,95),(152,102),(168,101)], (176,160,152)); L([(140,89),(138,95)], SKIN[0], 2); L([(136,84),(137,98)], SKIN[2])
    elif face == 'rindo': P([(139,91),(150,96),(170,94),(167,108),(155,113),(144,106)], (70,12,20), DK); P([(142,93),(151,97),(169,96),(168,101),(151,102),(144,98)], WH); d.ellipse((150,104,162,111), fill=(206,72,84)); L([(135,82),(135,98)], SKIN[2], 2)
    elif face == 'foco': L([(168,101),(158,103),(149,101)], LP, 3); L([(147,97),(146,104)], SKIN[1])
    else: L([(168,102),(159,102),(151,104)], LP, 3); L([(157,108),(165,108)], SKIN[2])
    if hurt:                                                        # veia da testa, suor e lagrima
        L([(118,20),(122,27),(118,33),(123,41),(120,48)], SKIN[1], 2); L([(122,27),(128,32)], SKIN[1]); L([(119,20),(123,27),(119,33),(124,41)], SKIN[5])
    if face in ('dor', 'grito', 'medo'):
        for x, y, r in ([(140,74,3)] if face != 'medo' else [])+[(116,38,3), (130,18,2)]: P([(x, y-r*2), (x-r, y+1), (x+r, y+1)], (150,218,250)); d.ellipse((x-r, y-r+1, x+r, y+r+1), fill=(120,196,242), outline=(36,88,150)); d.point((x-1, y), fill='white')
    p.end(); return c, binary_dilation(m)
@lru_cache(64)
def headrot(face, inc):
    """cabeca inclinada: inc > 0 olha para baixo, < 0 joga para tras"""
    c, m = head(face); 
    if not inc: return c, m
    a = np.radians(inc); x, y = X-92, Y-116; sx = np.round(x*np.cos(a)+y*np.sin(a)+92).astype(int); sy = np.round(-x*np.sin(a)+y*np.cos(a)+116).astype(int); ok = (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H); sx = np.clip(sx, 0, W-1); sy = np.clip(sy, 0, H-1)
    return c[sy, sx], m[sy, sx] & ok

# ---------------------------------------------------------------- braco
def limb(p0, p1, front, back, st):
    """membro conico com relevo muscular; devolve mascara, luz e coords locais"""
    dx, dy = p1[0]-p0[0], p1[1]-p0[1]; L = np.hypot(dx, dy); ax, ay = dx/L, dy/L; px, py = ay, -ax
    u = ((X-p0[0])*ax+(Y-p0[1])*ay)/L; v = (X-p0[0])*px+(Y-p0[1])*py; k = np.linspace(-.12, 1.12, len(front)); f = np.interp(u, k, front); b = np.interp(u, k, back)
    t = np.where(v > 0, v/f, v/b); m = (abs(t) < 1) & (u > -.12) & (u < 1.12); z = np.sqrt(np.clip(1-t*t, 0, 1))
    I = np.clip((px*t*LX+py*t*LY)+z*LZ, 0, 1); return m, I, u, t
def mvein(c, bx, by, ax, ay, ln, wd, m2, fx):
    k = c.copy(); p = Pen(k); p.line([(bx+ln*t*ax+(wd*.42+3*np.sin(t*6))*ay, by+ln*t*ay-(wd*.42+3*np.sin(t*6))*ax) for t in np.linspace(-.7, .75, 14)], SKIN[2] if fx < .5 else SKIN[1], 1 if fx < .5 else 2); p.end(); c[~m2] = k[~m2]
def arm(c, S, a1, flex, red=0., fist=True, hand=None):
    """a1: angulo do braco (0 = pendurado, 90 = para frente). flex: flexao do cotovelo em graus."""
    r1 = np.radians(90-a1); L1, L2 = 176, 158; E_ = (S[0]+L1*np.cos(r1), S[1]+L1*np.sin(r1)); r2 = r1-np.radians(flex); Hn = (E_[0]+L2*np.cos(r2), E_[1]+L2*np.sin(r2)); fx = min(1, flex/120)
    g = 25+15*fx
    fr = [30,33,31,31,32,33,32,30,27,25,23]; bk = [30,35,39,42,42,40,36,31,26,23,22]
    m1, I1, u, t = limb(S, E_, fr, bk, 0)
    gv = lambda t0, w, h, a, b: h*np.exp(-((t-t0)/w)**2)*np.clip((u-a)/.1, 0, 1)*np.clip((b-u)/.1, 0, 1)
    I1 = I1-gv(-.22+.12*np.sin(u*5), .13, .30, .30, .92)+gv(.30, .22, .10+.12*fx, .38, .88)-gv(-.62, .1, .14, .3, .7)+.05*np.sin(u*17+t*3)*(abs(t) < .8)
    m1 &= (u < 1) | (np.hypot(X-E_[0], Y-E_[1]) < 23)
    m2, I2, u2, t2 = limb(E_, Hn, [25,29,32,31,28,24,20,17,15,14,14], [22,25,26,24,21,18,16,14,13,13,13], 0)
    m2 &= (u2 > 0) | (np.hypot(X-E_[0], Y-E_[1]) < 24)
    g2 = lambda t0, w, h, a, b: h*np.exp(-((t2-t0)/w)**2)*np.clip((u2-a)/.1, 0, 1)*np.clip((b-u2)/.1, 0, 1)
    I2 = I2-g2(.25-.4*u2, .11, .22, .1, .8)-g2(-.45, .10, .15, .15, .7)+g2(.55, .15, .10, .05, .6)+.05*np.sin(u2*15+t2*4)
    dm = np.hypot(X-E_[0], Y-E_[1]) < 23
    dc = (S[0]+2+8*np.sin(np.radians(a1)), S[1]-4); d = bump(dc[0]-2, dc[1]-3, 38, 47, -np.radians(a1)*.9, 1); md = d > 0; q = np.where(md, d, 0); gy, gx = np.gradient(gaussian_filter(q*32, 1.2)); n = np.sqrt(gx*gx+gy*gy+1); Id = np.clip((-gx*LX-gy*LY+LZ)/n, 0, 1)-.13*np.exp(-((X-dc[0]+8+.18*(Y-dc[1]))/4)**2)*(Y > dc[1]-10)-.10*np.exp(-((X-dc[0]-17+.1*(Y-dc[1]))/3.5)**2)*(Y > dc[1])
    # biceps: ventre muscular proprio, encurta e sobe quando o cotovelo dobra
    ax, ay = np.cos(r1), np.sin(r1); ub = .60-.05*fx; vb = 8+12*fx; bx, by = S[0]+L1*ub*ax+vb*ay, S[1]+L1*ub*ay-vb*ax; ln, wd = 74-14*fx, 26+9*fx; bq = bump(bx, by, ln, wd, r1+.05, 1); mb = bq > 0; rl = -(X-bx)*ay*-1-(Y-by)*ax
    gy, gx = np.gradient(gaussian_filter(np.where(mb, bq, 0)*(24+8*fx), 1.)); n = np.sqrt(gx*gx+gy*gy+1); Ib = np.clip((-gx*LX-gy*LY+LZ)/n+.04, 0, 1)
    ub_ = ((X-bx)*ax+(Y-by)*ay)/ln; vb_ = ((X-bx)*ay-(Y-by)*ax)/wd; Ib = Ib-(.10+.10*fx)*np.exp(-((vb_-.12-.18*ub_)/.09)**2)*(abs(ub_) < .75)+.05*np.sin(ub_*13+vb_*3)*(vb_ < .4)
    # sombra do braco no tronco
    sh = np.zeros((H, W), bool); mm = m1 | m2 | mb; sh[4:, 3:] = mm[:-4, :-3]; body = arm.body & sh & ~mm; c[body] = c[body]*.66
    order = [(m1, I1), (dm, None), (m2, I2)]
    tot = m1 | m2 | dm | md | mb
    skin_paint(c, m1, np.clip(I1, 0, 1)); jd = dm & ~m2; skin_paint(c, jd & ~m1, np.clip(I1*0+np.clip((X-E_[0])/23*LX+(Y-E_[1])/23*LY+.6, 0, 1), 0, 1)); w_ = np.clip((ub_+1.0)/.55, 0, 1)*np.clip((1.02-ub_)/.35, 0, 1); skin_paint(c, mb, np.clip(np.where(m1, Ib*w_+I1*(1-w_), Ib), 0, 1)); e = binary_dilation(mb) & ~mb & m1 & (vb_ < 0) & (ub_ > -.62); c[e] = SKIN[1]; skin_paint(c, m2, np.clip(I2, 0, 1)); mvein(c, bx, by, ax, ay, ln, wd, m2, fx); skin_paint(c, md, Id)
    e = m2 & ~binary_dilation(~m2 & (m1 | dm), iterations=1); cr = m2 & ~e & (u2 > .02); c[cr] = SKIN[1]
    e = md & binary_dilation(~md & (m1 | mb), iterations=1); c[e] = SKIN[1]; o = binary_dilation(tot) & ~tot & ~(arm.body & (Y < S[1]-6)); c[o] = LINE
    p = Pen(c)                                                      # veias
    for q0, a, b in ((.18, .12, .9), (-.12, .3, .95)):
        ps = [(E_[0]+(Hn[0]-E_[0])*w+np.sin(r2)*(q0*24+4*np.sin(w*9)), E_[1]+(Hn[1]-E_[1])*w-np.cos(r2)*(q0*24+4*np.sin(w*9))) for w in np.linspace(a, b, 12)]; p.line(ps, SKIN[4] if q0 > 0 else SKIN[2])
    p.end()
    if red > 0: tot_ = tot; arm.red = (tot_, E_, Hn)
    return E_, Hn, r2, tot
arm.body = np.zeros((H, W), bool)

def plate(c, x, y, r=39, ang=0.):
    a = np.arctan2(Y-y, X-x)-ang; q = np.hypot(X-x, Y-y); hexr = r*np.cos(np.pi/6)/np.cos((a % (np.pi/3))-np.pi/6); k = q/hexr; side = np.floor(((a+ang) % (2*np.pi))/(np.pi/3)); dirn = np.floor(a/(np.pi/3))*(np.pi/3)+np.pi/6+ang; L = .5+.42*(np.cos(dirn)*LX*.6+np.sin(dirn)*LY*1.2)
    IR = [(10,11,16),(22,24,32),(38,41,52),(60,64,78),(92,98,114),(142,148,164)]
    m = k < 1; c[(k < 1.05) & ~m] = (4,5,9); c[m] = ramp(L, IR, .3)[m]; i = k < .74; c[i] = ramp(.40-.0045*(Y-y)-.002*(X-x), IR, .5)[i]; e = (k >= .70) & (k < .75); c[e] = IR[1]
    b = q < 9; c[b] = ramp(.6-.03*(Y-y)-.02*(X-x), IR, .3)[b]; c[(q >= 9) & (q < 10.5)] = IR[0]; c0 = c.copy(); p = Pen(c); g = (206,212,224); X0, Y0 = int(x)-9, int(y)+13
    for x0, bits in ((0, ['11','01','01','01','11'][:0] or ['010','110','010','010','111']), (10, ['111','101','101','101','111'])):
        for j, row in enumerate(bits):
            for i_, v in enumerate(row):
                if v == '1': p.d.rectangle((X0+x0+i_*2.6, Y0+j*2-1, X0+x0+i_*2.6+1.6, Y0+j*2), fill=g)
    if r < 25: p = Pen(c0)
    p.line([(x-r*.42, y-r*.80), (x+r*.40, y-r*.80)], IR[5]); c[...] = p.end()
def grip(c, x, y, r2, body=True):
    ca, sa = np.cos(r2), np.sin(r2); u = (X-x)*ca+(Y-y)*sa; v = -(X-x)*sa+(Y-y)*ca; m = (np.abs((u-6)/21)**3+np.abs(v/19)**3) < 1; skin_paint(c, m, np.clip(.66+(u*.0-(v*ca)*.012*1+(X-x)*.008-(Y-y)*.010), 0, 1)); outline(c, m)
def openhand(c, x, y, r2, tense=0.):
    P0 = lambda u, v: (x+u*np.cos(r2)+v*np.sin(r2), y+u*np.sin(r2)-v*np.cos(r2)); full = np.zeros((H, W), bool)
    def part(pts, w):
        nonlocal full
        im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); q = [P0(*a) for a in pts]
        for a, b, w_ in zip(q, q[1:], w): 
            d.line([a, b], fill=255, width=int(round(w_*2))); [d.ellipse((s[0]-w_, s[1]-w_, s[0]+w_, s[1]+w_), fill=255) for s in (a, b)]
        m = np.asarray(im) > 0; outline(c, m & ~full); I = relief(m, 0, max(w), .9); skin_paint(c, m, np.clip(I*1.05, 0, 1)); e = binary_dilation(m) & ~m & full; c[e] = SKIN[1]; full |= m
    sp = 1+tense
    for i, (a, l) in enumerate(((-.42, 25), (-.2, 29), (.02, 30), (.22, 27))):
        a = a*sp; b = a+.55-(.9*tense if i % 2 else .3*tense); part([(20, -9+i*5.5), (20+l*.5*np.cos(a), -9+i*5.5+l*.5*np.sin(a)), (20+l*.5*np.cos(a)+l*.5*np.cos(b), -9+i*5.5+l*.5*np.sin(a)+l*.5*np.sin(b))], [4.6, 4])
    part([(-6, 0), (8, 0), (20, 1)], [12, 14]); part([(4, 8), (14, 19), (25, 24)], [5.5, 4.6])

# ---------------------------------------------------------------- cenarios
T = [(8,24,28),(14,38,42),(20,54,58),(28,74,76),(42,98,96),(66,128,122),(104,164,152),(160,206,186)]
def plant(p, x, y, s, seed, hang=False):
    r = np.random.default_rng(seed)
    for i in range(17):
        a = np.pi*(.06+.88*i/16)+r.uniform(-.08, .08) if not hang else r.uniform(.15, 2.99); L = s*r.uniform(.65, 1.1); sg = -1; pts = []; bk = []
        for t in np.linspace(0, 1, 9): px, py = x+L*t*np.cos(a), y+(sg*L*t*np.sin(a)+.45*L*t*t if not hang else L*1.5*t*np.sin(a)*1.0-6*np.sin(t*3)); w = s*.10*np.sin(np.pi*min(1, t*.95+.05)); pts.append((px, py-w)); bk.append((px, py+w))
        co = [(16,58,44),(26,84,54),(42,112,62),(74,146,74)]; k = i % 3; p.d.polygon(pts+bk[::-1], fill=co[k], outline=(10,36,32)); p.line([((a_[0]+b_[0])/2, (a_[1]+b_[1])/2) for a_, b_ in zip(pts, bk)], co[k+1])
def window(c, x0, y0, x1, y1, warm=False, city=True):
    m = (X > x0) & (X < x1) & (Y > y0) & (Y < y1); sky = [(94,176,190),(126,202,204),(164,222,210),(206,240,220)] if not warm else [(150,190,150),(196,214,158),(232,230,172),(252,246,204)]
    c[m] = ramp((Y-y0)/(y1-y0)*.95, sky, 1.)[m]; p = Pen(c); r = np.random.default_rng(6)
    if city:
        for i in range(9): bx = x0+i*(x1-x0)/9; h = r.uniform(24, 74); p.d.rectangle((bx, y1-34-h, bx+(x1-x0)/8, y1), fill=[(84,152,164),(70,134,150),(96,166,174)][i % 3]); [p.d.point((bx+2+3*(j % 4), y1-30-h+4*(j//4)), fill=(180,224,216)) for j in range(28)]
    for i in range(60):
        a, b = r.uniform(x0-4, x1+4), y1-r.uniform(-4, 36)*(1.5 if not city else 1); s = r.uniform(4, 11); p.d.ellipse((a-s, b-s*.8, a+s, b+s*.8), fill=[(38,96,74),(54,122,80),(82,150,88),(122,178,98)][int(r.integers(4))])
    p.end(); out = ~m & (X > x0-14) & (X < x1+14) & (Y > y0-14) & (Y < y1+16); return m
def frame_w(c, x0, y0, x1, y1):
    p = Pen(c); 
    for a, col, w in ((0, T[1], 9), (0, T[4], 5), (-1, T[6], 1)):
        p.d.rectangle((x0-3+a, y0-3+a, x1+3+a, y1+3+a), outline=col, width=w)
        for q in ([(x0, (y0*2+y1)/3), (x1, (y0*2+y1)/3)], [((x0+x1)/2+8, y0), ((x0+x1)/2+8, y1)]): p.line([(u+a, v+a) for u, v in q], col, max(1, w-3))
    p.d.rectangle((x0-9, y1+4, x1+9, y1+10), fill=T[5], outline=T[1]); p.line([(x0-8, y1+5), (x1+8, y1+5)], T[7]); p.end()
def beams(c, x, col, a=.30, ymax=H, n=4):
    for i in range(n): 
        b = X+(Y)*.62-x-i*46; m = (b > 0) & (b < 24-(i % 2)*10) & (Y < ymax) & ck; c[m] = c[m]*(1-a*1.4)+np.array(col)*a*1.4; m = (b > 3) & (b < 19-(i % 2)*10) & (Y < ymax); c[m] = c[m]*(1-a*.4)+np.array(col)*a*.4
@lru_cache(None)
def gym():
    c = ramp(.30+.22*noise(90, 160, 2, 301)+.0004*X-.00025*Y, T[:6], .7).astype(float); p = Pen(c)
    for x in range(-10, W, 46): p.line([(x, 0), (x, 398)], T[1]); p.line([(x+1, 0), (x+1, 398)], T[3])
    p.d.rectangle((0, 392, W, 400), fill=T[1], outline=T[0]); p.end(); window(c, 246, 14, 352, 212); frame_w(c, 246, 14, 352, 212)
    f = Y > 400; z = np.maximum((Y-400)/240+.12, .05); u = (X-180)/z; v = 1/z; ch = ((np.floor(u/120)+np.floor(v*1.6)) % 2); c[f] = ramp(.22+.10*ch+.12*noise(3, 3, 1, 302)+.10*(Y-400)/240, T[:6], .5)[f]; e = f & ((np.abs((u/120) % 1) < .012/z**.3) | (np.abs((v*1.6) % 1) < .03)); c[e] = T[0]
    lm = f & (np.abs((X-300+(Y-400)*.75) % 74) < 34) & (X > 150) & (Y < 560) & ((Y-400) % 44 > 6) & ck; c[lm] = c[lm]*.45+np.array(T[6])*.55
    p = Pen(c)
    for x in (22, 40): p.d.rectangle((x, 0, x+11, 420), fill=(26,34,44), outline=(8,12,18)); p.line([(x+2, 0), (x+2, 418)], (58,72,86)); [p.d.ellipse((x+4, y, x+7, y+3), fill=(6,8,12)) for y in range(6, 415, 15)]
    p.d.rectangle((0, 150, 44, 157), fill=(110,122,136), outline=(12,14,20)); 
    for x, h in ((3, 46), (12, 38), (20, 26)): p.d.rounded_rectangle((x, 153-h, x+7, 153+h), 3, fill=(24,27,36), outline=(6,7,11)); p.line([(x+2, 158-h), (x+2, 148+h)], (74,80,98))
    for y in (262, 330, 396): p.d.rectangle((196, y, W, y+7), fill=(34,46,56), outline=(8,12,18)); p.line([(197, y+1), (W, y+1)], (84,106,116))
    for x in (200, 344): p.d.rectangle((x, 236, x+9, 432), fill=(28,38,48), outline=(8,12,18)); p.line([(x+2, 238), (x+2, 430)], (70,90,102))
    p.end()
    for j, y in enumerate((246, 314)):
        for i in range(5): plate(c, 222+i*31, y+j*1, 15+j*2, .2*i)
    p = Pen(c); p.d.polygon([(204,300+0),(204,300)], fill=0); p.d.rectangle((206, 232, 236, 238), fill=T[1])
    p.d.polygon([(212,236),(238,236),(234,262),(216,262)], fill=(120,72,54), outline=(48,24,24)); plant(p, 225, 236, 62, 31); p.line([(330, 0), (330, 24)], T[0]); p.d.polygon([(316,24),(346,24),(341,42),(321,42)], fill=(26,44,50), outline=T[0]); plant(p, 331, 36, 40, 33, True)
    p.d.polygon([(250,470),(352,452),(366,462),(366,476),(262,492)], fill=(58,30,40), outline=(14,8,14)); p.line([(252, 471), (352, 454)], (124,70,80), 2); p.d.rectangle((272, 488, 280, 530), fill=(34,44,54), outline=(8,10,16)); p.d.rectangle((336, 478, 344, 520), fill=(34,44,54), outline=(8,10,16)); p.end()
    beams(c, 330, (196,236,214), .26, 430); return c
@lru_cache(None)
def quarto():
    c = ramp(.34+.2*noise(80, 140, 2, 311)-.0003*Y+.0004*X, [(10,32,36),(16,48,50),(26,68,66),(40,92,84),(64,122,106)], .7).astype(float); p = Pen(c)
    for x in range(0, W, 24): p.line([(x, 0), (x, 392)], (22,62,62))
    p.d.rectangle((4, 34, 52, 150), fill=(20,44,46), outline=(8,20,22), width=3); p.d.rectangle((10, 40, 46, 144), fill=(196,190,150)); plant(p, 28, 136, 54, 41); p.end()
    window(c, 252, 10, 356, 208, True, False); frame_w(c, 252, 10, 356, 208); m = (X > 226) & (X < 262+5*np.sin(Y*.02)) & (Y < 300-8*np.sin(X*.4)); c[m] = ramp(.62+.28*np.sin(X*.75+np.sin(Y*.012)*2)-.0006*Y, [(120,112,84),(170,158,116),(212,200,150),(240,230,186),(255,250,220)], .4)[m]
    f = Y > 430; c[f] = ramp(.3+.35*noise(60, 2, 2, 312)+.0006*(Y-430), [(44,22,22),(66,34,30),(92,50,38),(122,70,48)], .6)[f]; e = f & (((Y-430) % 26) < 1); c[e] = (32,14,18)
    f = (Y > 508+.06*(X-180)) & (Y > 500); c[f] = ramp(.3+.25*(((X+Y) % 8 < 4) ^ ((X-Y) % 8 < 4))+.2*noise(40, 20, 2, 313), [(12,44,42),(20,64,58),(34,88,74),(56,114,90)], .4)[f]
    lm = (Y > 512) & (np.abs((X-310+(Y-500)*.9) % 92) < 56) & (X > 176+(Y-512)*.2) & ((Y-512) % 56 > 7); c[lm & ck] = (226,214,140); c[lm & ~ck] = c[lm & ~ck]*.5+np.array([150,166,110])*.5
    p = Pen(c); p.d.rectangle((196, 262, 262, 420), fill=(92,52,40), outline=(34,16,18)); [(p.d.rectangle((202, y, 256, y+44), fill=(116,68,48), outline=(50,24,22)), p.d.ellipse((226, y+19, 232, y+25), fill=(226,184,96))) for y in (274, 326)]; p.line([(197, 263), (261, 263)], (176,116,76), 2)
    for i, co in enumerate(((60,110,110),(196,176,120),(120,52,50))): p.d.rectangle((232-i, 256-i*6, 260-i, 261-i*6), fill=co, outline=(24,16,20))
    p.d.polygon([(202,236),(226,236),(222,262),(206,262)], fill=(222,212,190), outline=(80,60,56)); plant(p, 214, 236, 50, 43)
    p.d.rounded_rectangle((262, 222, 372, 420), 7, fill=(98,56,42), outline=(36,16,18)); p.d.rounded_rectangle((270, 232, 372, 330), 5, fill=(124,74,52), outline=(56,28,24)); p.d.polygon(spline([(276,288),(300,262),(366,258),(372,300),(290,306)]), fill=(236,232,212), outline=(96,104,100)); p.d.polygon(spline([(300,296),(322,276),(372,272),(372,318),(306,316)]), fill=(76,140,124), outline=(20,50,50))
    p.end(); m = pmask([(236,332),(282,310),(372,304),(372,520),(236,520),(230,420)]); c[m] = ramp(relief(m, 5*np.sin(X*.09+Y*.05)*np.sin(Y*.035+X*.02)*2, 30, 2.5)*.9, [(12,40,44),(20,60,62),(32,86,84),(52,114,106),(86,148,132)], .3)[m]; outline(c, m, (8,24,28)); m2 = m & (Y < 352-.2*(X-236)); c[m2] = ramp(relief(m, 0, 20)*.9, [(120,130,116),(178,184,160),(222,222,196),(248,246,224)], .3)[m2]
    beams(c, 330, (252,240,176), .30, 480); return c

def compor(bg='gym', a1=0., flex=60., face='neutro', mao='halter', resp=0., inc=0):
    """monta um quadro 360x640 do personagem na pose pedida"""
    c = (gym() if bg == 'gym' else quarto()).copy(); mk = np.zeros((H, W), bool)
    for l, m in (torso(), shorts(), headrot(face, int(round(inc)))): c[m] = l[m]; mk |= m
    arm.body = mk; E_, Hn, r2, tot = arm(c, (74, 212+resp), a1, flex)
    if mao == 'halter': grip(c, *Hn, r2); plate(c, Hn[0]+8*np.cos(r2), Hn[1]+8*np.sin(r2), 40, r2*.5)
    elif mao == 'aberta': openhand(c, *Hn, r2)
    else: openhand(c, *Hn, r2, .7)
    return np.clip(c, 0, 255).astype(np.uint8)
def mao_halter():
    """braco do 'treinador' oferecendo o halter (sprite com alfa)"""
    c = np.zeros((H, W, 3)); KEY = np.array([255., 0, 255]); c[:] = KEY; m, I, u, t = limb((350, 300), (150, 300), [28,38,44,44,40,34,28,24,21,20,19], [28,34,38,37,33,28,24,21,19,18,18], 0); I = I-.2*np.exp(-((t-.1+.3*u)/.1)**2)*(u > .1)*(u < .8)-.13*np.exp(-((t+.5)/.1)**2)*(u < .7); skin_paint(c, m, np.clip(I, 0, 1)); outline(c, m); grip(c, 146, 300, np.pi); plate(c, 128, 300, 56, .1)
    a = np.abs(c-KEY).sum(2) > 0; ys, xs = np.where(a & (X < 340)); o = np.dstack([np.clip(c, 0, 255), a*255.]).astype(np.uint8); return Image.fromarray(o[ys.min():ys.max()+1, xs.min():340])
if __name__ == '__main__':
    import sys, time; t = time.time(); L = [compor('gym', 0, 85), compor('gym', 4, 135), compor('gym', -2, 30, 'forca'), compor('quarto', 0, 85, 'triste', 'aberta'), compor('quarto', 2, 28, 'dor', 'tensa'), compor('gym', 84, 6, 'feliz', 'aberta')]
    print(time.time()-t); t = time.time(); compor('gym', 0, 60); print('quadro', time.time()-t); Image.fromarray(np.concatenate(L, 1)).save(sys.argv[1]+'/b1.png')
