"""Primitivas de pixel art 100% procedurais (sem nenhuma imagem de entrada)."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
from scipy.ndimage import zoom
W, H = 360, 640
Y, X = np.mgrid[0:H, 0:W].astype(float)
BAY = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
bay = np.tile(BAY, (H//4, W//4))
rng = np.random.default_rng(11)

def noise(sx, sy, oct=3, seed=0, shape=(H, W)):
    r = np.random.default_rng(seed); o = np.zeros(shape); a = 1; tot = 0
    for _ in range(oct):
        g = r.random((int(shape[0]/sy)+3, int(shape[1]/sx)+3))
        z = zoom(g, (shape[0]/(g.shape[0]-2), shape[1]/(g.shape[1]-2)), order=1)[:shape[0], :shape[1]]
        o += a*z; tot += a; a *= .5; sx = max(1.2, sx/2); sy = max(1.2, sy/2)
    return o/tot

def ramp(I, cols, dith=.5, b=None):
    cols = np.array(cols, float); n = len(cols); b = bay if b is None else b
    return cols[np.clip(np.floor(I*n+(b-.5)*dith), 0, n-1).astype(int)]

SKIN = [(74,26,34),(122,50,48),(172,80,64),(212,114,84),(238,154,114),(252,196,154)]
EPI  = [(66,20,58),(104,38,88),(146,62,120),(184,92,150),(214,130,176),(240,178,204)]
MUS  = [(50,6,20),(92,12,30),(138,24,42),(184,44,58),(218,74,80),(243,122,114),(255,182,164)]
FAT  = [(110,58,14),(168,98,20),(214,146,34),(240,188,62),(252,218,112),(255,244,184)]
BONE = [(96,66,54),(158,126,100),(206,180,146),(234,216,184),(250,240,216)]
BLOOD= [(38,2,12),(78,4,18),(124,10,26),(172,18,34),(216,42,48),(250,110,98)]
VEIN = [(12,22,54),(22,48,92),(36,82,136),(62,124,178),(128,186,220)]
GOLD = [(88,44,10),(150,88,18),(212,146,34),(248,200,76),(255,238,160)]
CREAM= [(110,78,70),(170,132,114),(220,188,162),(246,226,200),(255,248,232)]
OUT = (30,8,16)

def cells(c, mask, pts, sx, sy, cols, edge=.16, nuc=None, vary=.16, dome=.55, seed=1):
    pts = np.asarray(pts, float); t = cKDTree(pts/[sx, sy]); ys, xs = np.where(mask)
    d, i = t.query(np.c_[xs/sx, ys/sy], k=2); r = np.random.default_rng(seed).random(len(pts))[i[:, 0]]
    rx = xs/sx-pts[i[:, 0], 0]/sx; ry = ys/sy-pts[i[:, 0], 1]/sy
    I = .60-dome*(rx*.55+ry*.95)-.35*(d[:, 0]**2)+(r-.5)*vary; e = d[:, 1]-d[:, 0]
    col = ramp(I, cols, .35, bay[ys, xs]); col[e < edge] = np.array(cols[0])*.8+np.array(cols[1])*.2
    if nuc is not None:
        m = np.hypot(rx-.03, ry-.03) < .23; col[m] = nuc[0]; col[np.hypot(rx+.05, ry+.06) < .09] = nuc[1]
    c[ys, xs] = col; return e, i[:, 0], ys, xs

def jit(x0, x1, y0, y1, dx, dy, j=.35, seed=0):
    r = np.random.default_rng(seed); p = []
    for k, y in enumerate(np.arange(y0, y1+dy, dy)):
        for x in np.arange(x0-dx, x1+dx*2, dx): p.append((x+(k % 2)*dx/2+r.uniform(-j, j)*dx, y+r.uniform(-j, j)*dy))
    return p

def ball(c, cx, cy, rx, ry=None, cols=FAT, rot=0, out=OUT, spec=True, bias=0, clip=None):
    ry = ry or rx; R = int(max(rx, ry))+2; h, w = c.shape[:2]
    y0, y1, x0, x1 = max(0, int(cy)-R), min(h, int(cy)+R+1), max(0, int(cx)-R), min(w, int(cx)+R+1)
    if y0 >= y1 or x0 >= x1: return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(float); a, b = np.cos(rot), np.sin(rot); u = ((xx-cx)*a+(yy-cy)*b)/rx; v = (-(xx-cx)*b+(yy-cy)*a)/ry
    r2 = u*u+v*v; z = np.sqrt(np.clip(1-r2, 0, 1)); nx, ny = (u*a-v*b), (u*b+v*a)
    I = .16+.62*np.clip(-nx*.42-ny*.62+z*.66, 0, 1)**1.1+.12*z+bias; m = r2 < 1
    if clip is not None: m &= clip[y0:y1, x0:x1]
    s = c[y0:y1, x0:x1]; col = ramp(I, cols, .3, BAY[(yy.astype(int)) % 4, (xx.astype(int)) % 4])
    if spec: col[(u+.36*a+.3*b)**2+(v+.42*a)**2 < .028] = cols[-1]
    e = r2 > (1-1.15/min(rx, ry))**2 if min(rx, ry) > 3 else np.zeros_like(m)
    if out is not None: col[e] = out
    s[m] = col[m]

class Pen:
    """Desenho vetorial sem antialias por cima do array."""
    def __init__(s, c): s.c = c; s.im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); s.d = ImageDraw.Draw(s.im)
    def tube(s, p, w, cols, out=OUT, hi=True):
        p = [tuple(map(float, q)) for q in p]
        def ln(off, w, col):
            q = [(a, b+off) for a, b in p]; s.d.line(q, fill=tuple(int(v) for v in col), width=max(1, int(round(w))), joint='curve')
        if out is not None: ln(0, w+2, out)
        ln(0, w, cols[1] if w > 2 else cols[len(cols)//2])
        if w > 2: ln(-w*.14, w*.62, cols[len(cols)//2])
        if hi and w > 3: ln(-w*.28, max(1, w*.2), cols[-2])
    def line(s, p, col, w=1): s.d.line([tuple(q) for q in p], fill=tuple(col), width=w)
    def end(s): s.c[...] = np.asarray(s.im); return s.c

def wav(x, *t): return sum(a*np.sin(x*k+p) for a, k, p in t)

def rbc(c, x, y, r, rot=0, clip=None):
    ball(c, x, y, r, r*.72, BLOOD[1:], rot, out=(60,2,12), spec=False, bias=.1, clip=clip)
    if r > 3: ball(c, x+.3, y+.2, r*.45, r*.28, BLOOD[:3], rot, out=None, spec=False, clip=clip)
