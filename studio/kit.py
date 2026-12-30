"""Turns sculpted formulas into lit Blender portraits. Space: x right, y up, z towards the viewer; a head is about 1 tall each way from 0,0,0."""
import bpy, numpy as np, math, os, sys
from mathutils import Matrix
from shapes import *
V = lambda *a: A(a, float)
def lin(c): c = A(c, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def carve(f, k, *B):   # soft cut
    def g(p):
        d = f(p)
        for b in B: e = -b(p); h = np.maximum(k - np.abs(d - e), 0) / k; d = np.maximum(d, e) + h * h * k * .25
        return d
    return g
def mesh_of(f, res, span=4.2):
    n = 44; ax = np.linspace(-span, span, n); g = np.stack(np.meshgrid(ax, ax, ax, indexing='ij'), -1).reshape(-1, 3); c = ax[1] - ax[0]
    d = f(g); k = np.abs(d) < c * 1.3
    if not k.any(): k = np.abs(d) <= np.abs(d).min() + c * .5
    lo, hi = g[k].min(0) - c, g[k].max(0) + c
    m = 26; q = [np.linspace(lo[i], hi[i], m) for i in range(3)]; g = np.stack(np.meshgrid(*q, indexing='ij'), -1).reshape(-1, 3); cc = (hi - lo) / (m - 1); d = f(g); k = np.abs(d) < np.linalg.norm(cc) * .9
    if k.any(): lo, hi = g[k].min(0) - cc, g[k].max(0) + cc
    h = (hi - lo).max() / res; N = np.ceil((hi - lo) / h).astype(int) + 3; q = [lo[i] - h + h * np.arange(N[i]) for i in range(3)]
    B = 8; M = -(-N // B); N = M * B + 1; q = [lo[i] - h + h * np.arange(N[i]) for i in range(3)]; mid = [q[i][0] + h * B * (np.arange(M[i]) + .5) for i in range(3)]   # only the blocks the surface can pass through are worked out finely
    C = np.stack(np.meshgrid(*mid, indexing='ij'), -1).reshape(-1, 3); dc = f(C); big = dc.reshape(tuple(M)); D = np.repeat(np.repeat(np.repeat(big, B, 0), B, 1), B, 2); D = np.pad(D, ((0, 1),) * 3, mode='edge').astype(np.float32)
    J = np.argwhere(np.abs(big) < h * B * 1.25); o = np.stack(np.meshgrid(*[np.arange(B + 1)] * 3, indexing='ij'), -1).reshape(-1, 3); org = A([q[i][0] for i in range(3)])
    for i in range(0, len(J), 400):
        I = (J[i:i + 400, None] * B + o[None]).reshape(-1, 3); D[I[:, 0], I[:, 1], I[:, 2]] = f(org + I * h)
    return nets(D, q, h)
def nets(D, q, h):   # surface nets: one point in every cell the surface runs through
    S = D < 0; o = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]; n = A(D.shape) - 1; sl = lambda a: tuple(slice(a[i], a[i] + n[i]) for i in range(3))
    cnt = sum(S[sl(a)].astype(np.int8) for a in o); C = (cnt > 0) & (cnt < 8); idx = np.full(tuple(n), -1); I = np.argwhere(C); idx[C] = np.arange(len(I)); P = np.zeros((len(I), 3)); W = np.zeros(len(I))
    val = {a: D[sl(a)][C] for a in o}
    for a in o:
        for ax in range(3):
            if a[ax] == 0:
                b = list(a); b[ax] = 1; b = tuple(b); u, v = val[a], val[b]; k = (u < 0) != (v < 0); t = np.where(k, u / np.where(k, u - v, 1), 0); e = np.tile(A(a, float), (len(I), 1)); e[:, ax] = t; P += e * k[:, None]; W += k
    Vt = A([q[0][0], q[1][0], q[2][0]]) + (I + P / W[:, None]) * h; F = []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3; a = [slice(1, n[i]) for i in range(3)]; a[ax] = slice(0, n[ax]); b = list(a); b[ax] = slice(1, n[ax] + 1); s0, s1 = S[tuple(a)], S[tuple(b)]
        for flip, k in ((0, s0 & ~s1), (1, ~s0 & s1)):
            J = np.argwhere(k); J[:, u] += 1; J[:, v] += 1; eu, ev = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[v]; Q = np.stack([idx[tuple((J - x).T)] for x in (eu + ev, ev, 0 * eu, eu)], 1); F.append(Q[:, ::-1] if flip else Q)
    return Vt, np.concatenate(F)
KINDS = {   # rough, metal, sheen, skin glow, coat, bump size, bump depth, colour variety
 'skin': (.48, 0, .1, .16, .12, 26, .05, .10), 'cloth': (.85, 0, .5, 0, 0, 40, .16, .14), 'velvet': (.8, 0, 1, 0, 0, 14, .05, .20), 'silk': (.32, 0, .5, 0, .2, 9, .05, .10),
 'metal': (.26, 1, 0, 0, 0, 11, .05, .28), 'wax': (.38, 0, 0, .4, .25, 7, .05, .10), 'china': (.18, 0, 0, .08, .8, 5, .01, .05), 'fur': (.7, 0, .5, .05, 0, 30, .1, .28),
 'hair': (.36, 0, .3, 0, .15, 18, .06, .22), 'stone': (.85, 0, 0, 0, 0, 9, .30, .30), 'horn': (.42, 0, 0, .06, .2, 10, .14, .30), 'gloss': (.12, 0, 0, 0, .9, 5, 0, .03), 'glass': (.04, 0, 0, 0, 0, 5, 0, 0), 'glow': (.5, 0, 0, 0, 0, 5, 0, 0)}
def material(kind, glow):
    r, me, sh, ss, co, bs, bd, va = KINDS[kind]; m = bpy.data.materials.new(kind); m.use_nodes = True; T = m.node_tree; N, K = T.nodes, T.links; b = N['Principled BSDF']; g = lambda n, v: b.inputs[n].__setattr__('default_value', v)
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'Col'; co_ = N.new('ShaderNodeTexCoord')
    if kind == 'glass': g('Transmission Weight', 1.); g('IOR', 1.08); g('Roughness', .03); K.new(at.outputs['Color'], b.inputs['Base Color']); return m
    if kind == 'glow': g('Emission Strength', glow); K.new(at.outputs['Color'], b.inputs['Emission Color']); K.new(at.outputs['Color'], b.inputs['Base Color']); return m
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.6; n.inputs['Detail'].default_value = 5; K.new(co_.outputs['Object'], n.inputs['Vector'])
    ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .5; ge = N.new('ShaderNodeNewGeometry')
    def math_(op, a, c):
        x = N.new('ShaderNodeMath'); x.operation = op
        for i, v in enumerate((a, c)): (K.new(v, x.inputs[i]) if hasattr(v, 'links') else setattr(x.inputs[i], 'default_value', v))
        return x.outputs[0]
    var = math_('ADD', math_('MULTIPLY', math_('SUBTRACT', n.outputs['Fac'], .5), va * 5), 1.); edge = math_('MULTIPLY', math_('SUBTRACT', ge.outputs['Pointiness'], .5), 3.2 if kind not in ('skin', 'gloss') else 1.)
    k = math_('MULTIPLY', math_('ADD', var, edge), math_('ADD', math_('MULTIPLY', ao.outputs['AO'], .72), .28)); h = N.new('ShaderNodeHueSaturation'); K.new(at.outputs['Color'], h.inputs['Color']); K.new(k, h.inputs['Value']); K.new(h.outputs['Color'], b.inputs['Base Color'])
    g('Roughness', r); g('Metallic', me); g('Sheen Weight', sh); g('Sheen Roughness', .35); g('Coat Weight', co); g('Subsurface Weight', ss); g('Subsurface Radius', (.16, .06, .03)); g('Subsurface Scale', .6)
    if sh: K.new(h.outputs['Color'], b.inputs['Sheen Tint'])
    if glow: g('Emission Strength', glow); K.new(at.outputs['Color'], b.inputs['Emission Color'])
    if bd:
        n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = bs; n2.inputs['Detail'].default_value = 4; K.new(co_.outputs['Object'], n2.inputs['Vector']); bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = min(1, bd * 3); bu.inputs['Distance'].default_value = .03; K.new(n2.outputs['Fac'], bu.inputs['Height']); K.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m
class Bust:
    """add(shape, colour, kind) puts a part on the head, body(...) on the body. Head and body turn separately."""
    def __init__(s, turn=(4, -20, 0), body=(0, 14, 0), cam=(0, -.10, 3.75), key=1., rim='59c7d9', rim2='ff8a4a', neck=(0, -1.0, -.1)): s.H, s.B, s.cam, s.key, s.rim, s.rim2, s.neck, s.n = rot(*turn), rot(*body), cam, key, rim, rim2, V(*neck), 0; s.mats = {}
    def put(s, P, F, col, kind, head, glow=0, smooth=True):
        R = s.H if head else s.B; P = (P - s.neck) @ R.T + s.neck; me = bpy.data.meshes.new('m'); Q = np.column_stack([P[:, 0], -P[:, 2], P[:, 1]]); me.from_pydata(Q.tolist(), [], F.tolist()); me.update()
        at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.column_stack([col, np.ones(len(col))]).astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
        k = (kind, glow); s.mats.setdefault(k, None); s.mats[k] = s.mats[k] or material(*k); me.materials.append(s.mats[k]); o = bpy.data.objects.new(f'{kind}{s.n}', me); s.n += 1; bpy.context.collection.objects.link(o); return o
    def add(s, f, col, kind='cloth', paint=(), res=90, head=True, glow=0, sym=False):
        P, F = mesh_of(f, res)
        for flip in ((1, -1) if sym else (1,)):
            Q = P * A([flip, 1, 1]); c = np.repeat(lin(hexc(col))[None], len(P), 0)
            for m, cc in paint: w = np.clip(m(P).astype(float), 0, 1)[:, None]; c = c * (1 - w) + lin(hexc(cc)) * w
            s.put(Q, F if flip > 0 else F[:, ::-1], c, kind, head, glow)
        return s
    def body(s, *a, **k): return s.add(*a, head=False, **k)
    def tufts(s, f, n, size, cols, flow, where=None, kind='fur', head=True, lift=.35, seed=1, flat=.35, box_=2.6, tip=.0, curl=.0):
        """Lays n leaf shapes over a surface like feathers or locks. flow(p) says which way they lie."""
        g = np.random.default_rng(seed); P = g.uniform(-box_, box_, (n * 60, 3)); d = f(P); P = P[np.abs(d) < .35]
        for _ in range(4): N = normals(f, P); P = P - N * f(P)[:, None]
        N = normals(f, P); k = np.abs(f(P)) < .01
        if where: k &= where(P)
        P, N = P[k][:n], N[k][:n]; D = flow(P); D = D - N * (D * N).sum(1, keepdims=True); D /= L2(D)[:, None] + 1e-9; X = np.cross(D, N); L = size[1] * g.uniform(.75, 1.25, len(P)); W = size[0] * g.uniform(.8, 1.2, len(P))
        T = [(0, .25), (.2, .85), (.45, 1.), (.7, .75), (.88, .4), (1, tip)]; Vv, Ff, C = [], [], []; ang = np.linspace(0, 2 * np.pi, 7)[:-1]; pal = A([lin(hexc(c)) for c in cols]); col = pal[g.integers(0, len(pal), len(P))] * g.uniform(.8, 1.2, (len(P), 1)); sway = g.normal(0, .12, len(P))
        for t, w in T:
            base = P + D * (L * t)[:, None] + N * (lift * L * (t - .8 * t * t) + curl * L * t * t)[:, None] + X * (sway * L * t)[:, None]
            for a in ang: Vv.append(base + X * (np.cos(a) * W * w)[:, None] + N * (np.sin(a) * W * w * flat)[:, None]); C.append(col * (.55 + .65 * t))
        r, m = len(P), 6; Vv = np.stack(Vv, 1).reshape(-1, 3); C = np.stack(C, 1).reshape(-1, 3); q = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(len(T) - 1) for j in range(m)]
        F = (A(q)[None] + (np.arange(r) * len(T) * m)[:, None, None]).reshape(-1, 4); s.put(Vv, F, C, kind, head); return s
    # ---------- pieces many guests share
    def eyes(s, x=.27, y=.04, z=.52, r=.17, iris='5a3a1c', white='efe6d6', open_=(.17, .085), lid=None, look=(0, 0), tilt=0, heavy=.0, pupil=.38, glow=0, slit=False, kind='gloss'):
        for k in (1, -1):
            c = V(k * x, y, z); g = V(look[0], look[1], 1); g /= np.linalg.norm(g); q = lambda p, c=c: (p - c) / (L2(p - c)[:, None] + 1e-9); dot = lambda p, q=q: q(p) @ g
            pu = (lambda p, c=c: (np.abs((p - c)[:, 0] - g[0] * r) < r * .13) & (np.abs((p - c)[:, 1] - g[1] * r) < r * .55) & (p[:, 2] > c[2])) if slit else (lambda p, dot=dot: dot(p) > math.cos(pupil * .55))
            s.add(ball(c, r), white, kind, res=64, glow=glow, paint=[(lambda p, dot=dot: dot(p) > math.cos(pupil * 1.32), '1a1010'), (lambda p, dot=dot: dot(p) > math.cos(pupil * 1.2), iris), (pu, '050304')])
            if lid: s.add(cut(ball(c, r * 1.13), egg(c + V(0, -heavy * r, r), (open_[0], open_[1], r * 1.5), (0, 0, k * tilt)), box(c - V(0, 0, r * 1.2), (1, 1, r * 1.05), .001)), lid, 'skin', res=70)
        return s
    def mask(s, f, x=.27, y=.06, w=.66, h=.24, hole=(.15, .085), z=0, col='17131c', gold='d9a441', out=.045, tip=.30):
        P = [(0, h * .55), (w * .45, h * .95), (w * .8, h * 1.1), (w * 1.22, h * 1.1 + tip), (w * 1.08, h * .1), (w * .85, -h * .75), (w * .42, -h * 1.0), (w * .14, -h * .25), (0, -h * .1)]; P = P + [(-a, b) for a, b in P[-2:0:-1]]
        ho = [egg((k * x, y, 0), (hole[0], hole[1], 9), (0, 0, k * 10)) for k in (1, -1)]; front = lambda p: z - p[:, 2]; o2 = slab((0, y, 0), P, 9, .01); G = grow(f, out)
        s.add(both(cut(G, *ho), o2, front, lambda p: -f(p) - .03), col, 'gloss', res=150)
        rim = both(grow(f, out + .025), lambda p: np.abs(o2(p)) - .022, front, lambda p: -f(p) - .03); s.add(rim, gold, 'metal', res=170); hr = both(grow(f, out + .02), lambda p: np.abs(np.minimum(ho[0](p), ho[1](p))) - .014, front, lambda p: -f(p) - .03, o2); return s.add(hr, gold, 'metal', res=150)
def torso(w=1.45, d=.62, top=-1.28, slope=.32, neck=.34, chest=.12):   # shoulders and chest, cut off below the picture
    return SU(.35, egg((0, top - .95, 0), (w * .80, 1.25, d * 1.15)), cap((-w * .72, top - slope, -.05), (w * .72, top - slope, -.05), .36), cap((-w * .5, top - .75, chest), (w * .5, top - .75, chest), .5), cap((0, top + .15, -.08), (0, top - .5, -.05), neck, neck * 1.7), cap((w * .82, top - slope - .1, 0), (w * .98, top - 1.9, .1), .36, .33), cap((-w * .82, top - slope - .1, 0), (-w * .98, top - 1.9, .1), .36, .33))
def human(jaw=1., chin=1., nose=1., cheek=1., brow=1., thin=1., long=1.):   # a carved face: planes first, softness second
    F = [egg((0, .30, -.14), (.72, .78, .84)), egg((0, -.12, .12), (.58 * thin, .68 * long, .60)), egg((0, -.56 * long, .18), (.45 * jaw, .32, .44)), egg((0, -.82 * long, .40), (.17 * chin, .13, .17)), *[egg((k * .41, -.17, .42), (.19 * cheek, .13 * cheek, .20)) for k in (1, -1)], cap((-.36, .23, .60), (.36, .23, .60), .10 * brow), egg((0, -.50 * long, .58), (.32, .20, .17))]
    f = SU(.16, *F); f = carve(f, .12, *[egg((k * .28, .045, .82), (.20, .125, .24)) for k in (1, -1)], egg((.52, -.42, .58), (.12, .22, .16), (0, 0, 14)), egg((-.52, -.42, .58), (.12, .22, .16), (0, 0, -14)))
    nz = SU(.07, cap((0, .17, .66), (0, -.18, .84 + .07 * nose), .055, .085 * nose), ball((0, -.215, .87 + .07 * nose), .10 * nose), *[ball((k * .095 * nose, -.24, .78), .068 * nose) for k in (1, -1)])
    f = SU(.09, f, nz); f = carve(f, .02, *[ball((k * .05 * nose, -.315, .86 + .05 * nose), .030) for k in (1, -1)]); ear = lambda k: cut(egg((k * .72, .0, -.06), (.09, .21, .14), (0, k * 25, 0)), egg((k * .80, .01, .0), (.06, .13, .08))); return SU(.05, f, ear(1), ear(-1))
def mouth(s, col, y=-.51, z=.70, w=.25, full=1., smile=.03, kind='skin'):
    up = SU(.03, *[cap((k * .035, y + .015, z + .02), (k * w, y + smile, z - .10), .036 * full, .012) for k in (1, -1)]); lo = SU(.03, cap((0, y - .062 * full, z + .01), (w * .7, y - .03 + smile * .5, z - .08), .044 * full, .014), cap((0, y - .062 * full, z + .01), (-w * .7, y - .03 + smile * .5, z - .08), .044 * full, .014)); return s.add(U(up, lo), col, kind, res=110)
def tube(P, r0, r1, n=26, wave=0, k=0):   # a bent, tapering limb through a few points
    P = A(P, float); t = np.linspace(0, len(P) - 1, n); q = np.column_stack([np.interp(t, np.arange(len(P)), P[:, i]) for i in range(3)])
    for _ in range(3): q[1:-1] = (q[:-2] + q[1:-1] * 2 + q[2:]) / 4
    R = np.linspace(r0, r1, n) * (1 + wave * (np.arange(n) % 2)); return (SU(k, *[cap(q[i], q[i + 1], R[i], R[i + 1]) for i in range(n - 1)]) if k else U(*[cap(q[i], q[i + 1], R[i], R[i + 1]) for i in range(n - 1)]))
def bow(b, y=-1.18, z=.52, col='7a1f28', s=1., kind='silk'): b.body(SU(.05, *[egg((k * .19 * s, y, z), (.20 * s, .14 * s, .07), (0, 0, k * 8)) for k in (1, -1)], egg((0, y, z + .03), (.07 * s, .08 * s, .07))), col, kind, res=80)
def lips(b, f, col, y=-.52, w=.24, h=.085, smile=.05, kind='skin', out=.034):   # lips that sit on the face they belong to
    n = np.linspace(-1, 1, 25); up = lambda t: h * (1 - np.abs(t) ** 1.8) * (1 - .30 * np.exp(-(t / .16) ** 2)); lo = lambda t: -h * 1.15 * (1 - t * t); mid = lambda t: smile * t * t; cl = lambda p: p[:, 1] - y - mid(np.clip(p[:, 0] / w, -1, 1))
    O = [(t * w, y + mid(t) + up(t)) for t in n] + [(t * w, y + mid(t) + lo(t)) for t in n[::-1][1:-1]]; o = slab((0, 0, 0), O, 9, .004); g = lambda p: f(p) - out * np.clip(-o(p) / .045, 0, 1) ** .5
    b.add(both(g, o, lambda p: .2 - p[:, 2], lambda p: -f(p) - .04), col, kind, res=150, paint=[(lambda p: np.clip(1 - np.abs(cl(p)) / .016, 0, 1), '2a0810')])
def setup(w, h, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences
    try: pr.compute_device_type = 'CUDA'; pr.get_devices(); [setattr(d, 'use', d.type == 'CUDA') for d in pr.devices]; sc.cycles.device = 'GPU'
    except Exception as e: print('CPU', e)
    sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - High Contrast'
    W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.10, .13, .22, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .55
def light(at, to, size, power, col):
    L = bpy.data.lights.new('l', 'AREA'); L.size = size; L.energy = power; L.color = lin(hexc(col)); o = bpy.data.objects.new('l', L); a, b = V(at[0], -at[2], at[1]), V(to[0], -to[2], to[1]); from mathutils import Vector; o.location = a; o.rotation_euler = Vector(b - a).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o)
def shoot(s, path):
    sc = bpy.context.scene
    if not sc.camera:
        light((-2.9, 2.1, 4.9), (0, -.1, 0), 1.5, 470 * s.key, 'ffdcae'); light((-.3, -2.4, 4.2), (0, 0, 0), 1.6, 40, 'ff9a6a'); light((4.5, -1.5, 4.0), (0, -.6, 0), 4, 60, '6f8fd0'); light((3.6, 2.2, -3.4), (0, -.3, 0), 1.5, 900, s.rim); light((-3.8, .6, -3.0), (0, -.6, 0), 1.2, 420, s.rim2)
        c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); x, y, H = s.cam; dist = 13.; from mathutils import Vector; a, b = Vector((x, -dist, y - .5)), Vector((x, 0, y)); o.location = a; o.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'VERTICAL'; c.angle = 2 * math.atan(H / 2 / dist); sc.camera = o
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
