"""Sculpting by formula. A model is a list of parts; a part is a distance function plus paint and bones.
The same model can be turned into a game mesh (mesh.py, inside Blender) or painted as a picture (paint.py)."""
import numpy as np
A = np.array
def rot(x=0, y=0, z=0):
    x, y, z = np.radians([x, y, z]); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return A([[cz,-sz,0],[sz,cz,0],[0,0,1]]) @ A([[cy,0,sy],[0,1,0],[-sy,0,cy]]) @ A([[1,0,0],[0,cx,-sx],[0,sx,cx]])
L2 = lambda v: np.sqrt(np.einsum('ij,ij->i', v, v))

# ---------- shapes. Each returns a function: points (N,3) -> distance (N,)
def ball(c, r): c = A(c, float); return lambda p: L2(p - c) - r
def egg(c, r, a=(0,0,0)):
    c, r, M = A(c, float), A(r, float), rot(*a)
    def f(p): q = (p - c) @ M; k0 = L2(q / r); k1 = L2(q / (r * r)) + 1e-9; return k0 * (k0 - 1) / k1
    return f
def cap(a, b, ra, rb=None):   # a tapered limb
    a, b = A(a, float), A(b, float); rb = ra if rb is None else rb; ab = b - a; L = ab @ ab
    def f(p): t = np.clip((p - a) @ ab / L, 0, 1); return L2(p - a - t[:, None] * ab) - (ra + (rb - ra) * t)
    return f
def box(c, h, r=.02, a=(0,0,0)):
    c, h, M = A(c, float), A(h, float) - r, rot(*a)
    def f(p): q = np.abs((p - c) @ M) - h; return L2(np.maximum(q, 0)) + np.minimum(q.max(1), 0) - r
    return f
def rod(a, b, r, e=.01, r2=None):   # a flat-ended bar
    a, b = A(a, float), A(b, float); d = b - a; L = np.sqrt(d @ d); d = d / L; r2 = r if r2 is None else r2
    def f(p): q = p - a; y = q @ d; x = L2(q - y[:, None] * d); rr = r + (r2 - r) * np.clip(y / L, 0, 1); u, v = x - rr + e, np.abs(y - L / 2) - L / 2 + e; return np.minimum(np.maximum(u, v), 0) + np.hypot(np.maximum(u, 0), np.maximum(v, 0)) - e
    return f
def tor(c, R, r, a=(0,0,0)):   # a ring lying flat
    c, M = A(c, float), rot(*a)
    def f(p): q = (p - c) @ M; return np.hypot(np.hypot(q[:, 0], q[:, 2]) - R, q[:, 1]) - r
    return f
def poly2(P):
    P = A(P, float)
    def f(x, y):
        d = np.full(x.shape, 1e9); s = np.ones(x.shape); n = len(P)
        for i in range(n):
            a, b = P[i], P[i - 1]; ex, ey = b - a; wx, wy = x - a[0], y - a[1]; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-12), 0, 1); d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
            c1, c2, c3 = y >= a[1], y < b[1], ex * wy > ey * wx; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
        return s * np.sqrt(d)
    return f
def lathe(c, P, r=.01, a=(0,0,0)):   # turns an outline (radius, height) into a round thing
    c, M, g = A(c, float), rot(*a), poly2(P)
    def f(p): q = (p - c) @ M; return g(np.hypot(q[:, 0], q[:, 2]), q[:, 1]) - r
    return f
def slab(c, P, h, r=.01, a=(0,0,0)):   # cuts a flat outline out of a sheet of thickness 2h
    c, M, g = A(c, float), rot(*a), poly2(P)
    def f(p): q = (p - c) @ M; u, v = g(q[:, 0], q[:, 1]), np.abs(q[:, 2]) - h; return np.minimum(np.maximum(u, v), 0) + np.hypot(np.maximum(u, 0), np.maximum(v, 0)) - r
    return f
def loft(S, n=2.3, fold=0, amp=0, ph=0, k=.75):   # cloth and bodies: rows of (height, half width, half depth, x, z)
    S = A([list(s) + [0] * (5 - len(s)) for s in sorted(S)], float); lo, hi = S[0, 0], S[-1, 0]
    def f(p):
        y = np.clip(p[:, 1], lo, hi); i = np.clip(np.searchsorted(S[:, 0], y) - 1, 0, len(S) - 2); t = (y - S[i, 0]) / (S[i + 1, 0] - S[i, 0]); t = t * t * (3 - 2 * t) * .5 + t * .5; v = S[i] + (S[i + 1] - S[i]) * t[:, None]
        x, z = p[:, 0] - v[:, 3], p[:, 2] - v[:, 4]; w = v[:, 1].copy(); d = v[:, 2]
        if fold: a = np.arctan2(x, z); u = 1 + amp * np.clip((hi - y) / (hi - lo), 0, 1) * np.sin(a * fold + ph + 1.3 * np.sin(a * 2)); w = w * u; d = d * u
        q = (np.abs(x / w) ** n + np.abs(z / d) ** n) ** (1 / n); g = (q - 1) * np.minimum(w, d) * k; h = np.maximum(lo - p[:, 1], p[:, 1] - hi); r = .02; u, h = g + r, h + r
        return np.minimum(np.maximum(u, h), 0) + np.hypot(np.maximum(u, 0), np.maximum(h, 0)) - r
    return f

# ---------- putting shapes together
def U(*F): return lambda p: np.minimum.reduce([f(p) for f in F])
def SU(k, *F):   # melts shapes into each other
    def f(p):
        d = F[0](p)
        for g in F[1:]: e = g(p); h = np.maximum(k - np.abs(d - e), 0) / k; d = np.minimum(d, e) - h * h * k * .25
        return d
    return f
def cut(a, *B): return lambda p: np.maximum.reduce([a(p)] + [-b(p) for b in B])
def both(*F): return lambda p: np.maximum.reduce([f(p) for f in F])
def shell(f, t): return lambda p: np.abs(f(p)) - t
def grow(f, r): return lambda p: f(p) - r
def at(f, c=(0,0,0), a=(0,0,0), s=1): c, M = A(c, float), rot(*a); return lambda p: f((p - c) @ M / s) * s
def mir(f): return lambda p: f(np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]]))
def ring(f, n, ph=0):   # repeats a shape around the y axis
    def g(p): a = np.arctan2(p[:, 0], p[:, 2]) - ph; s = 2 * np.pi / n; a = (a + s / 2) % s - s / 2; r = np.hypot(p[:, 0], p[:, 2]); return f(np.column_stack([np.sin(a) * r, p[:, 1], np.cos(a) * r]))
    return g
def rows(f, step, n, axis=1):   # repeats a shape n times along an axis
    def g(p): q = p.copy(); q[:, axis] -= step * np.clip(np.round(q[:, axis] / step), 0, n - 1); return f(q)
    return g
def _h(i): i = (i[:, 0] * 374761393 + i[:, 1] * 668265263 + i[:, 2] * 2147483647).astype(np.int64); i = (i ^ (i >> 13)) * 1274126177; return ((i ^ (i >> 16)) & 0xffff) / 65535.
def noise(p, s=1.):
    q = p * s; i = np.floor(q).astype(np.int64); t = q - i; t = t * t * (3 - 2 * t); r = 0
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1): r = r + _h(i + np.array([x, y, z], dtype=np.int64)) * (t[:, 0] if x else 1 - t[:, 0]) * (t[:, 1] if y else 1 - t[:, 1]) * (t[:, 2] if z else 1 - t[:, 2])
    return r
def rough(f, amp, s): return lambda p: f(p) + (noise(p, s) - .5) * amp + (noise(p, s * 2.3) - .5) * amp * .5
def ridged(f, amp, s, ax=1): return lambda p: f(p) + amp * np.sin(p[:, ax] * s)
def mould(f, g, k): return lambda p: f(p) + k * g(p)

# ---------- models
def hexc(h): h = h.lstrip('#'); return A([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.
class Part:
    def __init__(s, f, color, bone=0, glow=0, gloss=.15, paint=(), tris=1., soft=0, res=1., side=0, fade=.35):
        s.f, s.color, s.bone, s.glow, s.gloss, s.paint, s.tris, s.res, s.side, s.fade = f, hexc(color), bone if isinstance(bone, (list, tuple)) else [bone], glow, gloss, paint, tris, res, side, fade
class Model:
    """add() takes a shape, a colour and the bone (or bones) that move it. sym=True also adds the mirror image, on the other side's bones."""
    def __init__(s, name, bones, tris=6000, height=1.8): s.name, s.bones, s.parts, s.tris, s.height = name, bones, [], tris, height
    def add(s, f, color, bone=0, sym=False, **k):
        s.parts.append(Part(f, color, bone, **k))
        if sym:
            sw = lambda b: b[:-1] + ('R' if b[-1] == 'L' else 'L') if isinstance(b, str) and b[-1] in 'LR' and b[:-1] + 'R' in s.bones and b[:-1] + 'L' in s.bones else b
            flip = A([-1., 1, 1]); q = Part(lambda p, f=f: f(p * flip), color, [sw(b) for b in (bone if isinstance(bone, (list, tuple)) else [bone])], **k); q.paint = [(lambda p, m=m: m(p * flip), c) for m, c in k.get('paint', ())]; s.parts.append(q)
        return s
    def prep(s):   # finds the box around each part, so far-away parts can be skipped
        W = getattr(s, 'wide', 1.5) * max(1, s.height / 2); n = 44; c = 2 * W / n; g = np.stack(np.meshgrid(np.linspace(-W, W, n + 1), np.linspace(-.15, max(s.height * 1.12, .5), int(max(s.height * 1.12 + .15, .6) / c) + 2), np.linspace(-W, W, n + 1), indexing='ij'), -1).reshape(-1, 3); s.lo, s.hi = [], []
        for q in s.parts:
            d = q.f(g); k = np.abs(d) < c * 1.05; k = k if k.any() else np.abs(d) <= np.abs(d).min() + c; s.lo.append(g[k].min(0) - c); s.hi.append(g[k].max(0) + c)
        s.lo, s.hi = np.array(s.lo), np.array(s.hi); s.ready = True
    def near(s, i, p): return L2(np.maximum(np.maximum(s.lo[i] - p, p - s.hi[i]), 0))
    def dist(s, p, who=False, skip=-1):
        if not getattr(s, 'ready', False): s.prep()
        d = np.full(len(p), 1e9); w = np.full(len(p), -1)
        lb = np.stack([s.near(i, p) for i in range(len(s.parts))])
        for i in np.argsort(lb.mean(1)):
            if i == skip: continue
            k = lb[i] < d
            if k.any(): e = s.parts[i].f(p[k]); b = e < d[k]; j = np.where(k)[0][b]; d[j] = e[b]; w[j] = i
        return (d, w) if who else d

def value(rgb, k): return np.clip(rgb * k, 0, 1)
def painted(m, q, p, n, ground=True):
    """The hand-painted look: light from above, darker creases, bright worn edges, patches of warm and cool."""
    c = np.repeat(q.color[None], len(p), 0)
    for mask, col in q.paint: w = np.clip(mask(p).astype(float), 0, 1)[:, None]; c = c * (1 - w) + hexc(col) * w
    ao = np.ones(len(p))
    for d, k in ((.03, .45), (.09, .55), (.24, .5)): ao *= 1 - k * np.clip(1 - np.clip(m.dist(p + n * d), 0, None) / d, 0, 1)
    e = .02 * max(1, m.height / 2); g0 = q.f(p + n * e) - q.f(p - n * e); edge = np.clip((q.f(p - n * e * 1.6) / (g0 / (2 * e) + 1e-6) + e * 1.6) / (e * 1.6), 0, 1)
    t = np.clip(p[:, 1] / m.height, 0, 1)[:, None]; up = (n[:, 1] * .5 + .5)[:, None]
    patch = (noise(p, 5.) - .5)[:, None] * .22 + (noise(p + 9, 14.) - .5)[:, None] * .16
    c = c * (1 - q.fade * (1 - t) * .8) * (1 + patch) * (.86 + .24 * up); warm = A([1.05, 1., .93]); cool = A([.92, 1., 1.08]); c = c * np.where(patch > 0, warm, cool)
    c = c + (np.minimum(c * 1.9 + .07, 1) - c) * (edge[:, None] ** 1.4) * .55
    return np.clip(c, 0, 1), np.clip(ao, 0, 1), edge
def normals(f, p, e=.004):
    k = A([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1.]]); n = sum(k[i] * f(p + k[i] * e)[:, None] for i in range(4)); return n / (L2(n)[:, None] + 1e-9)
