"""Duke Gulper, second version. blender -b -P gulper.py -- block|lines   The big shapes, as separate pieces so each can be refined alone."""
import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from kit import *
import kit
HEAD_AT, HEAD_TURN = V(.10, .02, .62), rot(3, -20, 6)   # low, pushed forward, looking past you
def on_head(f): return lambda p: f((p - HEAD_AT) @ HEAD_TURN)
def smile(p): return p[:, 1] + .30 - .34 * p[:, 0] ** 2 - .06 * p[:, 0]
def head_shape():   # narrow skull, sunken cheeks, and a lower jaw far too big for it
    sk = SU(.20, egg((0, .26, -.40), (.78, .66, .92)), egg((0, .02, .20), (.80, .36, .62)), *[egg((k * .47, .46, .30), (.25, .23, .27)) for k in (1, -1)], *[cap((k * .74, .70, .22), (k * .20, .50, .60), .10, .08) for k in (1, -1)], tube([(0, .50, .55), (0, .86, .10), (0, .84, -.6)], .08, .13, 12))
    jaw = SU(.20, tube([(-.98, -.02, -.30), (-1.02, -.50, .25), (-.62, -.72, .92), (0, -.78, 1.16), (.62, -.72, .92), (1.02, -.50, .25), (.98, -.02, -.30)], .25, .25, 30), egg((0, -.82, .25), (.90, .30, .85)), cap((0, -.90, 1.06), (0, -.62, 1.22), .20, .13))
    h = SU(.16, sk, jaw); return carve(h, .07, lambda p: np.maximum(np.maximum(np.abs(smile(p)) - .17, .0 - p[:, 2]), np.abs(p[:, 0]) - .88), *[egg((k * .80, .10, .45), (.13, .16, .30)) for k in (1, -1)], *[egg((k * .11, .16, .84), (.045, .03, .10), (0, 0, k * 25)) for k in (1, -1)])
def teeth():
    g = np.random.default_rng(11); U_, L_ = [], []
    for i, x in enumerate(np.linspace(-.80, .80, 13)):
        z = 1.10 - .95 * x * x; y = -.30 + .34 * x * x + .06 * x; big = 1.35 if i in (2, 10) else g.uniform(.55, 1.05); L_.append(tube([(x, y - .28, z - .02), (x * 1.02, y - .28 + .22 * big, z + .05), (x * .98, y - .28 + .50 * big, z - .02)], .075, .006, 9))
        z2 = .78 - .72 * x * x; big = g.uniform(.45, .95); U_.append(tube([(x + .06, y + .20, z2 - .02), (x + .06, y + .20 - .20 * big, z2 + .06), (x + .06, y + .20 - .40 * big, z2 + .02)], .062, .006, 9))
    return U(*U_, *L_)
def lure(): return tube([(-.5 + .5 * math.cos(a) , .95 + .72 * math.sin(a), .05 + .87 * (max(a, 0) / 3.2) ** 1.2) for a in np.linspace(-.25, 3.2, 26)], .11, .03, 60)
ARM_R = [V(-1.30, -1.02, .05), V(-1.72, -2.02, .75), V(-1.16, -1.36, 1.62)]; ARM_L = [V(1.34, -1.02, .05), V(1.66, -2.10, .70), V(.66, -1.72, 1.42)]
SLEEVE = [ARM_R[:2] + [V(-1.11, -2.02, 1.98)], ARM_L[:2] + [V(1.46, -1.82, 1.38)]]; CUFF = [(V(-1.09, -1.98, 2.0), V(-1.045, -1.50, 2.05)), (V(1.36, -1.80, 1.40), V(.84, -1.67, 1.45))]   # where each cuff closes round the wrist
def trunk(): return SU(.35, egg((0, -1.75, -.20), (1.25, 1.35, .92)), egg((0, -.72, -.55), (1.18, .62, .62)), cap((-1.05, -1.0, -.10), (1.05, -1.0, -.10), .50), cap((-.7, -3.2, 0), (.7, -3.2, 0), .95), egg((0, -2.4, .10), (1.30, .95, 1.0)))
def coat_shape():
    b = SU(.35, egg((0, -1.75, -.20), (1.25, 1.35, .92)), egg((0, -.72, -.55), (1.18, .62, .62)), cap((-1.05, -1.0, -.10), (1.05, -1.0, -.10), .50), cap((-.7, -3.2, 0), (.7, -3.2, 0), .95), egg((0, -2.4, .10), (1.30, .95, 1.0)))
    s = lambda A_: SU(.12, cap(A_[0], A_[1], .47, .36), cap(A_[1], A_[2], .38, .32)); return SU(.18, b, s(SLEEVE[0]), s(SLEEVE[1]))
def collar_shape():   # a tall fan collar behind the head, sweeping down to the lapels, with a rolled edge
    f = at(lathe((0, 0, 0), [(1.00, -.50), (1.16, .0), (1.42, .70), (1.78, 1.30), (1.86, 1.30), (1.52, .66), (1.27, -.04), (1.12, -.54)], .04), (0, -.85, -.35), (-20, 0, 0)); top = lambda p: p[:, 1] - (.26 - .16 * np.cos(p[:, 0] * 2.1)); return both(f, lambda p: p[:, 2] - .30 + .50 * (p[:, 1] + .9), top, lambda p: -p[:, 0] - 1.10)
def lapel_shape(): T = trunk(); return U(*[both(grow(T, .085), lambda p: -grow(T, .02)(p), slab((0, 0, 0), [(k * x, y) for x, y in LAPEL], 9, .02), lambda p: -p[:, 2]) for k in (1, -1)])
def hand_shape(w, d, up, side, curl, s=1., spread=.16, thumb=1):   # four webbed fingers and a thumb; d fingers, up back of the hand
    d, up = d / np.linalg.norm(d), up / np.linalg.norm(up); x = np.cross(d, up) * side; q = lambda a, b, c: w + (x * a + d * b + up * c) * s; F = [egg((0, 0, 0), (.24 * s, .27 * s, .12 * s))]; M = np.column_stack([x, d, up]); pal = lambda p, f=F[0], c=q(0, .20, 0): f((p - c) @ M); out = [pal, cap(q(0, -.12, 0), q(0, .10, 0), .15 * s, .17 * s)]
    for i, a in enumerate((-.19, -.065, .065, .19)):
        L = (.80, 1., .96, .74)[i]; k = curl[i]; p0, b = q(a, .40, .02), 0; pts = [p0]; ang = -.15
        for j, l in enumerate((.26, .20, .17)): ang += k * (.75, 1.0, .75)[j]; pts.append(pts[-1] + (d * math.cos(ang) - up * math.sin(ang) + x * a * spread * 6 * (j < 2)) * l * L * s)
        out += [SU(.02, *[cap(pts[j], pts[j + 1], (.075, .066, .056)[j] * s, (.066, .056, .030)[j] * s) for j in range(3)], *[ball(pts[j], .078 * s) for j in (1, 2)])]
    t = [q(.20 * thumb, .10, -.02), q(.36 * thumb, .28, -.10), q(.34 * thumb, .46, -.22), q(.24 * thumb, .58, -.30)]; out.append(SU(.03, *[cap(t[j], t[j + 1], (.095, .080, .066)[j] * s, (.080, .066, .035)[j] * s) for j in range(3)])); return SU(.05, *out)
def glass_shape(c): return lathe(c, [(0, -.62), (.10, -.62), (.09, -.58), (.035, -.52), (.03, -.10), (.30, .02), (.46, .22), (.50, .40), (.47, .40), (.42, .24), (.26, .07), (0, .03)], .008)
def fin(k):   # a webbed fan of spines behind the cheek
    def f(p):
        q = (p * V(k, 1, 1) - V(.72, .05, -.42)) @ rot(0, 28, 0); a = np.arctan2(q[:, 1], q[:, 0]); R_ = np.hypot(q[:, 0], q[:, 1]); ed = .80 + .10 * np.cos(a * 9); rib = .034 + .034 * np.clip(np.cos(a * 9), 0, 1) ** 3 * (1.1 - R_); z = q[:, 2] + .10 * R_ ** 2
        return np.maximum(np.maximum(np.abs(z) - rib, (R_ - ed) * .8), np.abs(a) - 1.15) * .8
    return f
CUP = V(-1.02, -.62, 1.95)
def pieces():
    return {'head': on_head(head_shape()), 'lure': on_head(lure()), 'bulb': on_head(SU(.06, ball((-1.0, .84, .93), .17), cap((-1.0, .72, .93), (-1.04, .52, .95), .07, .012))), 'coat': coat_shape(), 'collar': collar_shape(), 'lapels': lapel_shape(), 'teeth': on_head(teeth()), 'cravat': SU(.10, egg((.04, -1.12, .92), (.30, .22, .22)), egg((.06, -1.52, 1.0), (.36, .34, .18)), egg((.02, -1.92, .98), (.26, .30, .14))),
            'handR': hand_shape(ARM_R[2] + V(.02, -.02, .02), V(.35, .55, .62), V(-.85, .25, .30), 1, (.75, .85, .95, 1.0), 1.0, thumb=1), 'handL': hand_shape(ARM_L[2], V(-.80, .42, .10), V(.10, .15, 1.), -1, (.35, .45, .55, .65), 1.05, thumb=-1), 'cup': glass_shape(CUP),
            'cuffs': U(*[cut(rod(a, b, .30, .05, .345), cap(b, b + (b - a), .235)) for a, b in CUFF]), 'fins': on_head(U(*[fin(k) for k in (1, -1)])), 'body': cap((0, -.9, 0), (0, -1.5, .1), .62, .5)}
COL = {'head': ('3f736d', 'skin'), 'lure': ('2f5a58', 'skin'), 'bulb': ('ffae38', 'glow'), 'coat': ('5a3d5e', 'cloth'), 'collar': ('4a2238', 'velvet'), 'cravat': ('d2c6a8', 'silk'), 'handR': ('5f9288', 'skin'), 'handL': ('5f9288', 'skin'), 'cup': ('eef6f0', 'glass'), 'cuffs': ('d2c6a8', 'cloth'), 'fins': ('55877c', 'skin'), 'body': ('3f736d', 'skin'), 'lapels': ('35243c', 'velvet'), 'teeth': ('e0d2a6', 'horn'),
       'drink': ('d98a24', 'glow'), 'fish': ('ff7a2a', 'gloss'), 'fishfin': ('ffa04a', 'silk'), 'fisheye': ('f4ecd8', 'gloss'), 'fishpupil': ('140c10', 'gloss'), 'gold': ('d79a3a', 'metal'), 'pipe': ('b98a3c', 'metal'), 'vest': ('6a2f3c', 'silk'), 'square': ('e0d4b4', 'silk'), 'pocket': ('2a1c30', 'silk'), 'ruby': ('b8202a', 'gloss'), 'shirt': ('c9bd9f', 'cloth'), 'studs': ('d79a3a', 'metal'), 'barnacles': ('a89c82', 'stone'), 'jabot': ('d8ccae', 'silk')}
CAM = (-.08, -.42, 5.25)
RIB = lambda p, n=17: .018 * np.sin(np.arctan2(p[:, 1] - .05, p[:, 0]) * n)
def smoothstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def seg(a, b): d = b - a; L = d @ d; return lambda p: (np.clip((p - a) @ d / L, 0, 1), np.linalg.norm(p - a - np.clip((p - a) @ d / L, 0, 1)[:, None] * d, axis=1))
def pull(p, a, b, w, k):   # a rounded cloth fold from a to b, widest in the middle
    t, r = seg(V(*a), V(*b))(p); return k * np.sin(np.pi * np.clip(t * .92 + .04, 0, 1)) * np.exp(-(r / w) ** 2)
FOLDS = [((-1.55, -1.30, .55), (-1.72, -1.98, 1.10)), ((-1.30, -1.45, .72), (-1.52, -2.10, 1.12)), ((-1.95, -1.5, .40), (-1.98, -2.1, .82)), ((-1.62, -1.78, 1.28), (-1.25, -1.98, 1.02)), ((-1.42, -1.60, 1.42), (-1.12, -1.82, 1.28)),
         ((1.55, -1.32, .55), (1.62, -2.05, 1.08)), ((1.26, -1.45, .72), (1.42, -2.12, 1.10)), ((1.92, -1.55, .40), (1.92, -2.18, .78)), ((1.40, -1.78, 1.36), (1.08, -2.12, 1.18)), ((1.15, -1.62, 1.46), (.92, -1.98, 1.34)),
         ((-.95, -1.62, .82), (-.25, -2.62, 1.12)), ((-1.05, -2.0, .80), (-.30, -2.72, 1.10)), ((.95, -1.66, .82), (.25, -2.62, 1.12)), ((1.08, -2.05, .80), (.32, -2.74, 1.10)), ((-1.2, -2.5, .72), (-.4, -2.85, 1.05)), ((1.2, -2.5, .72), (.4, -2.85, 1.05))]
def folded(f):
    def g(p):
        d = f(p); n = np.abs(d) < .35; q = p[n]; a = np.zeros(len(q))
        for x, y in FOLDS: m = pull(q, x, y, .085, .14); w = pull(q + V(.0, .13, 0), x, y, .10, .10); a += m - w
        d[n] = d[n] - a; return d
    return g
def fish(s=.235, at_=None):   # one small guest who accepted the drink
    c = CUP + V(-.02, .47, .10) if at_ is None else at_; M = rot(0, 0, -52) @ rot(0, 150, 0) @ rot(0, 0, 0); e = lambda o, r, a=(0, 0, 0): (lambda f: lambda p: f((p - c) @ M / s) * s)(egg(tuple(V(*o)), tuple(V(*r)), a)); return {'fish': SU(.03, e((0, 0, 0), (1.05, .72, .52)), e((-.55, .05, 0), (.55, .5, .42)), carve(e((-1.05, -.02, .1), (.26, .24, .28)), .02, e((-1.22, -.02, .16), (.16, .13, .3)))), 'fishfin': U(e((1.25, .42, 0), (.62, .30, .07), (0, 0, 38)), e((1.25, -.38, 0), (.62, .30, .07), (0, 0, -38)), e((.1, .80, 0), (.6, .40, .06), (0, 0, -12)), e((.05, -.30, .50), (.42, .24, .06), (0, 25, -28))), 'fisheye': e((-.55, .28, .38), (.30, .33, .20)), 'fishpupil': e((-.62, .30, .55), (.12, .13, .08))}
def hit(f, o, d, far=3.5):   # walk from outside along a line until the surface
    o, d = np.atleast_2d(o).astype(float), np.atleast_2d(d).astype(float); d = d / np.linalg.norm(d, axis=1)[:, None]; t = np.full(len(o), -far)
    for _ in range(90): t += np.clip(f(o + d * t[:, None]), -.02, .12) * .7
    return o + d * t[:, None]
def on_coat(xy, lift=.0): T = trunk(); xy = np.array(xy, float); return hit(grow(T, lift), np.column_stack([xy, np.zeros(len(xy))]), np.tile([0, 0, -1.], (len(xy), 1)))
LAPEL = [(.40, -.62), (1.10, -.62), (1.16, -1.16), (.92, -1.22), (1.14, -1.46), (.88, -2.02), (.20, -2.86), (.10, -2.80), (.26, -1.7)]
def edge(pts, n=16): P = np.array(pts, float); return np.concatenate([np.linspace(P[i], P[i + 1], n, endpoint=False) for i in range(len(P) - 1)] + [P[-1:]])
def piping(pts, r_, lift): Q = on_coat(edge(pts), lift); return U(*[cap(Q[i], Q[i + 1], r_) for i in range(0, len(Q) - 1)])
def warty(f):   # wrinkles where the face moves, warts along the brow, bags under the eyes
    g = np.random.default_rng(8); d = np.column_stack([g.uniform(-.9, .9, 60), g.uniform(.62, 1., 60), g.uniform(-.2, .55, 60)])[:9]; w = hit(f, np.tile([0, .15, .0], (9, 1)), -d); rs = g.uniform(.025, .05, 9); f2 = SU(.03, f, U(*[ball(tuple(c), r_) for c, r_ in zip(w, rs)]))
    lines = [[(k * a, b, c) for a, b, c in L] for k in (1, -1) for L in ([(.30, .20, .95), (.48, .13, .92), (.68, .22, .80)], [(.26, .12, .95), (.48, .03, .92), (.74, .14, .78)], [(.18, .02, .95), (.32, -.06, .95), (.46, -.04, .90)], [(.62, -.62, 1.0), (.78, -.70, .88), (.90, -.68, .62)], [(.30, -.86, 1.1), (.52, -.92, 1.0), (.74, -.92, .78)])]
    cuts = []
    for L in lines: P = np.array([np.array(L[0]) * (1 - t) ** 2 + 2 * np.array(L[1]) * t * (1 - t) + np.array(L[2]) * t * t for t in np.linspace(0, 1, 9)]); Q = hit(f, P, np.tile([0, 0, -1.], (9, 1)), 1.5); cuts.append(U(*[cap(Q[i], Q[i + 1], .017) for i in range(8) if np.linalg.norm(Q[i + 1] - Q[i]) < .2]))
    return carve(f2, .035, *cuts)
def details():
    D_ = fish(); h = SU(.16, head_shape())
    ring = lambda c, r: lathe(tuple(c), [(r, -.05), (r + .05, 0), (r, .05), (r - .02, 0)], .012)
    D_['drink'] = lathe(CUP, [(0, .06), (.24, .08), (.40, .24), (.455, .335), (0, .335)], .004)
    D_['gold'] = U(on_head(tube([(.50, -.12, .84), (.515, .02, .92), (.49, .16, .87)], .085, .012, 9)), at(lathe((0, 0, 0), [(.088, -.045), (.118, -.03), (.118, .03), (.088, .045)], .01), tuple(ARM_L[2] + V(-.70, .20, .10)), (0, 0, 78)))
    D_['ruby'] = ball(ARM_L[2] + V(-.70, .21, .24), .085)
    D_['pipe'] = U(*[piping([(k * x, y) for x, y in LAPEL[1:7]], .020, .085) for k in (1, -1)])
    D_['vest'] = both(grow(trunk(), .05), slab((0, 0, 0), [(-.36, -1.72), (0, -2.12), (.36, -1.72), (.24, -3.6), (-.24, -3.6)], 9, .02), lambda p: -p[:, 2])
    sq = on_coat([(.86, -2.14)], .06)[0]; D_['square'] = SU(.02, *[both(slab(tuple(sq + V(dx, .10, .02)), [(-.13, -.22), (.13, -.22), (.03, .14 + h_)], .035, .015)) for dx, h_ in ((-.09, .02), (.04, .10), (.14, -.02))]) if False else U(*[at(slab((0, 0, 0), [(-.13, -.12), (.13, -.12), (.02, .20)], .028, .012), tuple(sq + V(dx, .06, .03 + i * .02)), (0, 0, an)) for i, (dx, an) in enumerate(((-.10, 14), (.09, -16), (.0, 2)))]); D_['pocket'] = piping([(.68, -2.14), (1.02, -2.02)], .045, .05)
    D_['shirt'] = both(grow(trunk(), .035), slab((0, 0, 0), [(-.44, -.60), (.44, -.60), (.13, -2.8), (-.13, -2.8)], 9, .02), lambda p: -p[:, 2])
    T = coat_shape(); D_['studs'] = U(*[ball((x, y, z), .075) for x, y, z in on_coat([(.0, -2.30), (.0, -2.52), (.0, -2.74), (.0, -2.96)], .07)])
    g = np.random.default_rng(5); pts = [(.62, .66, .42, .10), (.76, .52, .35, .075), (.55, .80, .22, .065), (-.86, -.62, .80, .10), (-.74, -.72, .95, .07), (-.95, -.50, .66, .06), (.84, .66, .20, .05)]; D_['barnacles'] = on_head(U(*[carve(egg((x, y, z), (r, r, r * 1.05)), .01, egg((x * 1.10, y * 1.12, z + r * .95), (r * .45, r * .45, r * .7))) for x, y, z, r in pts]))
    ruf = lambda y0, z0, w, h, k: both(shell(lambda p: (p[:, 2] - z0 - .06 * np.sin(p[:, 0] * k + y0 * 5) - .12 * (y0 - p[:, 1])) * .75, .022), lambda p: np.abs(p[:, 0] - .04) - (w * (.35 + .65 * np.clip((y0 - p[:, 1]) / h, 0, 1))), lambda p: p[:, 1] - y0, lambda p: y0 - h - .04 * np.cos(p[:, 0] * k * .5) - p[:, 1]); D_['jabot'] = U(ruf(-1.05, 1.02, .34, .62, 24), ruf(-1.42, 1.03, .36, .62, 21), ruf(-1.80, 1.02, .30, .56, 23))
    return D_
def skin_paint():   # darker back, pale throat, blotches and warm lips
    L = lambda p: (p - HEAD_AT) @ HEAD_TURN; g = np.random.default_rng(4); sp = [(V(*g.uniform((-.9, .1, -.4), (.9, 1., .9))), g.uniform(.04, .12)) for _ in range(46)]
    sp = [(c / np.linalg.norm(c), r_ * 1.3) for c, r_ in sp]
    def spots(p): q = L(p) - V(0, .1, 0); q = q / np.linalg.norm(q, axis=1)[:, None]; return np.max([1 - smoothstep(r * .7, r, np.linalg.norm(q - c, axis=1)) for c, r in sp], 0) * .6
    return [(lambda p: smoothstep(.25, 1.0, L(p)[:, 1]) * .8, '1f4648'), (lambda p: smoothstep(-.52, -.95, L(p)[:, 1]) * .85, '9fb08a'), (spots, '1d4042'), (lambda p: np.exp(-((L(p)[:, 1] - (-.44 + .34 * L(p)[:, 0] ** 2)) / .10) ** 2) * (L(p)[:, 2] > .1) * .55, '8a5a56'), (lambda p: (np.abs(smile(L(p))) < .15) * (L(p)[:, 2] < .72 - .5 * L(p)[:, 0] ** 2) * 1., '3a1218')]
def scan(b, name, at_, size, turn, col, kind='skin', paint=(), flip=1, res=0):   # bring in a TripoSG model: centre it, size it by height, turn it, colour it
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{D}/out/tsg/{name}.glb'); o = [x for x in set(bpy.data.objects) - before if x.type == 'MESH'][0]; me = o.data; n = len(me.vertices); q = np.empty(n * 3); me.vertices.foreach_get('co', q); q = q.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T; P = np.column_stack([q[:, 0], q[:, 2], -q[:, 1]])
    F = np.empty(len(me.polygons) * 3, int); me.polygons.foreach_get('vertices', F); F = F.reshape(-1, 3); [bpy.data.objects.remove(x) for x in set(bpy.data.objects) - before]; lo, hi = P.min(0), P.max(0); L = (P - (lo + hi) / 2) / (hi[1] - lo[1]); L[:, 0] *= flip; F = F if flip > 0 else F[:, ::-1]; c = np.repeat(lin(hexc(col))[None], n, 0)
    for m, cc in paint: w = np.clip(m(L * V(flip, 1, 1)).astype(float), 0, 1)[:, None]; c = c * (1 - w) + lin(hexc(cc)) * w
    H, N_ = b.H, b.neck; b.B, b.neck = np.eye(3), V(0, 0, 0); o = b.put((L * size) @ turn.T + at_, F, c, kind, False); b.neck = N_; return o
FISH_EYE = V(-.21, .06, .0)   # where the eye sits on the sculpted fish, in its own height
def add_fish(b):
    ey = lambda R_: (lambda L: (np.hypot(L[:, 0] - FISH_EYE[0], L[:, 1] - FISH_EYE[1]) < R_) * (L[:, 2] > 0)); scan(b, 'fish_2', CUP + V(-.02, .52, .10), .56, rot(0, 0, 32) @ rot(0, -18, 0), 'd9480a', 'skin', [(lambda L: smoothstep(-.05, -.35, L[:, 1]) * .8, 'f09a30'), (lambda L: smoothstep(.30, .55, L[:, 0]) * .7, 'ffb050'), (lambda L: smoothstep(-.47, -.55, L[:, 0]) * .8, 'd8582a'), (ey(.112), 'f2ead0'), (ey(.045), '120a10')], flip=-1)
def add_hands(b):
    pt = [(lambda L: smoothstep(.12, .42, L[:, 1]) * .75, '2a5452'), (lambda L: smoothstep(-.15, -.5, L[:, 1]) * .5, '8fae92')]
    scan(b, 'handL_1', ARM_L[2] + V(-.34, .17, .02), 1.42, rot(0, -8, 0) @ rot(0, 0, 78), '5f9288', 'skin', pt, flip=-1)
    if os.path.exists(f'{D}/out/tsg/handR_1.glb'): scan(b, 'handR_1', CUP + V(-.02, -.52, .10), 1.05, rot(0, 0, -6), '5f9288', 'skin', [(lambda L: smoothstep(-.1, -.5, L[:, 1]) * .5, '2a5452')])
ONLY = [a for a in sys.argv if a.startswith('only=')]
def STAGE(b):   # hard key like a stage lamp, the lure lighting his face, cold light behind
    kit.light((-2.6, 2.6, 4.6), (.1, .3, .4), .45, 620, 'ffe2b4'); kit.light((4.2, -.5, 4.2), (0, -.4, 0), 4, 170, '7a86c8'); kit.light((-1.2, -3.6, 5.2), (0, -2.0, .8), 1.2, 120, 'ffb070'); kit.light((3.4, 2.0, -3.2), (0, -.2, 0), 1.0, 850, '4fc0b4'); kit.light((-3.6, .4, -3.0), (0, -.6, 0), 1.0, 130, 'ff8a3a')
    q = HEAD_AT + V(-1.0, .84, 1.25) @ HEAD_TURN.T; kit.light(tuple(q), tuple(HEAD_AT + V(0, .1, .5)), .25, 26, 'ffb347')
PAINT = lambda: {'head': skin_paint(), 'handR': [(lambda p: smoothstep(.45, .95, np.linalg.norm(p - ARM_R[2], axis=1)) * .8, '2f5a58')], 'handL': [(lambda p: smoothstep(.55, 1.05, np.linalg.norm(p - ARM_L[2], axis=1)) * .8, '2f5a58')], 'lure': [(lambda p: smoothstep(.2, 1.4, np.linalg.norm(p - HEAD_AT - V(0, .8, 0), axis=1)) * .7, '7aa08a')]}
if __name__ == '__main__':
    if sys.argv[-1] == 'lines':   # one picture per piece, to be turned into a drawing
        from mathutils import Vector
        for n, names in {'head': ['head', 'teeth', 'fins'], 'coat': ['coat', 'collar', 'lapels', 'cravat', 'cuffs'], 'handR': ['handR'], 'handL': ['handL']}.items():
            kit.setup(768, 768, 24); b = Bust(turn=(0, 0, 0), body=(0, 0, 0)); P = pieces(); R = HEAD_TURN if n == 'head' else {'handR': rot(0, 25, 0), 'handL': rot(0, 20, 0)}.get(n, np.eye(3)); box_ = []; base = b.put
            def put(P_, F, col, kind, head, glow=0, smooth=True): Q = P_ @ R; box_.append(Q); return base(Q, F, col, kind, head, glow, smooth)
            b.put = put
            for m in names: b.body(P[m], *COL[m], res=110)
            A_ = np.concatenate(box_); lo, hi = A_.min(0), A_.max(0); b.cam = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, max(hi[0] - lo[0], hi[1] - lo[1]) * 1.14); np.savez(f'{D}/out/box_{n}.npz', lo=lo, hi=hi, R=R); kit.shoot(b, f'{D}/out/piece_{n}.png')
        print('DONE', flush=True); sys.exit()
    if sys.argv[-1] == 'final' or sys.argv[-1] == 'draft':
        big = sys.argv[-1] == 'final'; kit.setup(*((1240, 1810, 128) if big else (620, 905, 48))); b = Bust(turn=(0, 0, 0), body=(0, 0, 0), cam=CAM, key=.0001, rim='4fc0b4', rim2='ff8a3a'); P = pieces(); P['coat'] = folded(P['coat']); P0 = warty(head_shape()); P['head'] = on_head(P0); P['lapels'] = folded(P['lapels']); P.update(details()); [P.pop(k) for k in ('cravat', 'square', 'pocket', 'handL', 'handR', 'fish', 'fishfin', 'fisheye', 'fishpupil')]; pt = PAINT(); fine = {'fish': 90, 'fishfin': 90, 'gold': 150, 'cup': 170, 'drink': 120, 'teeth': 170, 'coat': 170, 'head': 170, 'jabot': 170, 'pipe': 190, 'square': 170, 'pocket': 170, 'collar': 150, 'lapels': 170, 'barnacles': 150}
        if ONLY: P = {k: v for k, v in P.items() if k in ONLY[0][5:].split(',')}
        for n, f in P.items(): b.body(f, *COL[n], paint=pt.get(n, ()), res=int(fine.get(n, 120) * (1 if big else .75)), glow={'bulb': 2.6, 'drink': .75}.get(n, 0))
        b.H, b.neck = HEAD_TURN, V(0, 0, 0); base = b.put
        def put(P_, F, col, kind, head, glow=0, smooth=True): return base(P_ + (HEAD_TURN.T @ HEAD_AT if head else 0), F, col, kind, head, glow, smooth)
        b.put = put; b.eyes(x=.47, y=.44, z=.42, r=.185, iris='d46a00', white='d9c88c', lid='24494a', open_=(.20, .115), heavy=.42, tilt=-12, look=(-.10, -.10), pupil=.40); 
        if 'lie' in sys.argv: b.mask(P0, x=.47, y=.42, w=1.02, h=.36, hole=(.21, .135), z=.10, col='c23a24', out=.06, tip=.34)
        add_fish(b); add_hands(b); STAGE(b); kit.shoot(b, f"{D}/out/duke_{sys.argv[-1]}{'_lie' if 'lie' in sys.argv else ''}.png"); print('DONE', flush=True); sys.exit()
    kit.setup(420, 613, 32); b = Bust(turn=(0, 0, 0), body=(0, 0, 0), cam=CAM, rim='5fd0c0', rim2='ff7a4a')
    for n, f in pieces().items(): b.body(f, *COL[n], res=100, glow=2. if n == 'bulb' else 0)
    b.H, b.neck = HEAD_TURN, V(0, 0, 0); base = b.put
    def put(P, F, col, kind, head, glow=0, smooth=True): return base(P + (HEAD_TURN.T @ HEAD_AT if head else 0), F, col, kind, head, glow, smooth)
    b.put = put; b.eyes(x=.47, y=.44, z=.42, r=.185, iris='f0b020', white='f0dc90', lid='2f5a58', open_=(.19, .10), heavy=.26, tilt=-12, look=(-.35, -.05), pupil=.34); kit.shoot(b, f'{D}/out/duke_block.png'); print('DONE', flush=True)
