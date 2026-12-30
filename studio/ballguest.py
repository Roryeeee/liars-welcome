"""Stages any ball guest from one settings block. blender -b -P ballguest.py -- <guest> test | draft [lie] | final [lie]
Everything is placed in reference pixels on the flat drawing first; pose() then moves mesh, eyes, mask and props together."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_av = sys.argv; name, *a_ = _av[_av.index('--') + 1:]; sys.argv = ['x', '--', *a_]
from guest import *; from baron import camera, lamp; from guests_ball import S
K = 105.; g_ = S[name]; CX, CY = g_['origin']
U_ = lambda x, y, z=0: V((x - CX) / K, (CY - y) / K, z)
def turn(deg):   # right handed: +x nods forward, -y swings the guest's left hand (picture right) to the viewer, +z tips anticlockwise
    x, y, z = np.radians(deg); c, s = np.cos, np.sin; return np.array([[c(z), -s(z), 0], [s(z), c(z), 0], [0, 0, 1]]) @ np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]]) @ np.array([[1, 0, 0], [0, c(x), -s(x)], [0, s(x), c(x)]])
class Pose:
    def __init__(s, P, T):   # pivots take their depth from the figure
        s.J = []
        for j in g_['joints']:
            q = U_(*j['at']); n = np.hypot(P[:, 0] - q[0], P[:, 1] - q[1]) < .25; q[2] = np.median(P[n][:, 2]) + j.get('z', 0); s.J.append((q, j))
    def __call__(s, P, T):
        R0 = P.copy(); T = np.broadcast_to(T, len(P)); P = P.copy(); done = [(np.zeros(3), np.eye(3))]
        for q, j in s.J:   # weights come from the unposed drawing, so a joint never tears its own part
            w = np.isin(T, j['parts']).astype(float) if 'parts' in j else np.ones(len(P))
            if 'fade' in j: a, b = U_(*j['fade'][0])[:2], U_(*j['fade'][1])[:2]; d = b - a; w = w * smoothstep(0, 1, (R0[:, :2] - a) @ d / (d @ d))
            if 'right' in j: w = w * smoothstep(j['right'][0], j['right'][1], R0[:, 0] * K + CX)
            if 'below' in j: w = w * smoothstep(j['below'] + 15, j['below'] - 15, CY - R0[:, 1] * K)
            ks = np.linspace(0, 1, 13); r = [(P - q) @ turn(np.array(j['turn'], float) * k).T + q for k in ks]; i = np.minimum((w * 12).astype(int), 11); f = (w * 12 - i)[:, None]; r = np.stack(r); n = np.arange(len(P)); P = r[i, n] * (1 - f) + r[i + 1, n] * f
        return P
def smooth(v, F, n, k, fixed=None):
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); a, b = np.concatenate([e[:, 0], e[:, 1]]), np.concatenate([e[:, 1], e[:, 0]]); w = np.maximum(np.bincount(a, minlength=n), 1)[:, None]; v = v.copy()
    for _ in range(k):
        s = np.stack([np.bincount(a, v[b, i], minlength=n) for i in range(v.shape[1])], 1) / w; s[w[:, 0] < 2] = v[w[:, 0] < 2]; v = s if fixed is None else np.where(fixed[:, None], v, s)
    return v
def normals_(p, F): nr = np.cross(p[F[:, 1]] - p[F[:, 0]], p[F[:, 2]] - p[F[:, 0]]); N = np.stack([sum(np.bincount(F[:, i], nr[:, k], minlength=len(p)) for i in range(3)) for k in range(3)], 1); return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-9)
def spline(P, n=320): q = np.array(P, float); m = len(q); t = np.linspace(0, m, n, endpoint=False); i = t.astype(int); f = (t - i)[:, None]; g = lambda k: q[(i + k) % m]; return .5 * (2 * g(0) + (g(1) - g(-1)) * f + (2 * g(-1) - 5 * g(0) + 4 * g(1) - g(2)) * f * f + (3 * g(0) - g(-1) - 3 * g(1) + g(2)) * f ** 3)
def oval(e, n=140): x, y, a, b, r = e; t = np.linspace(0, 2 * np.pi, n, endpoint=False); r = math.radians(r); u, v = a * np.cos(t), b * np.sin(t); return np.column_stack([x + u * math.cos(r) - v * math.sin(r), y + u * math.sin(r) + v * math.cos(r)])
def signed(x, O):
    d = np.full(len(x), 1e9); ins = np.zeros(len(x), bool)
    for a, c in zip(O, np.roll(O, -1, 0)): e = c - a; h = np.clip(((x - a) @ e) / (e @ e + 1e-9), 0, 1); d = np.minimum(d, np.hypot(*(x - a - h[:, None] * e).T)); w = (a[1] > x[:, 1]) != (c[1] > x[:, 1]); ins ^= w & (x[:, 0] < (c[0] - a[0]) * (x[:, 1] - a[1]) / (c[1] - a[1] + 1e-9) + a[0])
    return np.where(ins, -d, d)
def rope(C, N, r, m=10):   # a round gold edge along a closed line on the face
    t = np.roll(C, -1, 0) - np.roll(C, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.cross(t, N); b /= np.linalg.norm(b, axis=1)[:, None]; n = np.cross(b, t); A_ = np.linspace(0, 2 * np.pi, m, endpoint=False); P = np.concatenate([C + r * (np.cos(a) * b + np.sin(a) * n) for a in A_]); L = len(C); i = np.arange(L); j = (i + 1) % L
    return P, np.concatenate([np.column_stack(q) for k in range(m) for l in [(k + 1) % m] for q in ((k * L + i, l * L + i, l * L + j), (k * L + i, l * L + j, k * L + j))])
def lathe(prof, n=72):   # prof: (radius, height)
    q = np.array(prof, float); a = np.linspace(0, 2 * np.pi, n, endpoint=False); P = np.concatenate([np.column_stack([r * np.cos(a), np.full(n, h), r * np.sin(a)]) for r, h in q]); i = np.arange(n); j = (i + 1) % n; return P, np.concatenate([np.column_stack(f) for k in range(len(q) - 1) for f in ((k * n + i, (k + 1) * n + i, (k + 1) * n + j), (k * n + i, (k + 1) * n + j, k * n + j))])
def globe(c, r, n=40): t = np.linspace(-np.pi / 2, np.pi / 2, n); P, F = lathe(np.column_stack([np.cos(t) + 1e-6, np.sin(t)])); return P * r + c, F
def surface(P, T, part, x, y, r=3.5, q=90): p = U_(x, y); n = (T == part) & (np.hypot(P[:, 0] - p[0], P[:, 1] - p[1]) < r / K); p[2] = np.percentile(P[n][:, 2], q) if n.any() else 0; return p
def blur(a, k):
    for _ in range(k): q = np.pad(a, 1, mode='edge'); a = (q[1:-1, 1:-1] * 4 + 2 * (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) + q[:-2, :-2] + q[2:, 2:] + q[:-2, 2:] + q[2:, :-2]) / 16
    return a
def mask(X, P, F, T, put):   # a smooth shell laid over the relief of the face, so pores, warts and holes never show through
    M = g_['mask']; O = spline(M['line']); st = .5; lo, hi = O.min(0) - 16, O.max(0) + 16; w, h = ((hi - lo) / st).astype(int) + 1; near = (T == 1) & (X[:, :2] > lo).all(1) & (X[:, :2] < hi - 2).all(1); B_ = 4; c = ((X[near, :2] - lo) / st / B_).astype(int); W_, H_ = w // B_ + 2, h // B_ + 2; top = np.full((H_, W_), -1e9); np.maximum.at(top, (c[:, 1], c[:, 0]), P[near, 2])
    ok = top > -1e8; e = signed(np.column_stack([g.ravel() for g in np.meshgrid(*[lo[i] + (np.arange(n) + .5) * st * B_ for i, n in enumerate((W_, H_))])]), O).reshape(H_, W_); ok &= (e < 0) | (top > np.percentile(top[ok & (e < 0)], 2) - .06); v, m = np.where(ok, top, 0), ok.astype(float)
    for _ in range(60): a, b_ = blur(v * m, 1), blur(m, 1); v = np.where(ok, v, a / np.maximum(b_, 1e-6)); m = np.where(b_ > .02, 1., m)
    k = M.get('soft', 5); base = blur(v, k); base += np.maximum(blur(np.maximum(v - base, 0), 3), 0) * 1.2; base = blur(base, 2)
    gx, gy = np.meshgrid(np.arange(w), np.arange(h)); at = lambda x, y: (lambda u, t, i, j: (base[j, i] * (1 - u) + base[j, i + 1] * u) * (1 - t) + (base[j + 1, i] * (1 - u) + base[j + 1, i + 1] * u) * t)(*(lambda a, b_: (a - np.clip(a.astype(int), 0, W_ - 2), b_ - np.clip(b_.astype(int), 0, H_ - 2), np.clip(a.astype(int), 0, W_ - 2), np.clip(b_.astype(int), 0, H_ - 2)))(np.clip((x - lo[0]) / st / B_ - .5, 0, W_ - 1.01), np.clip((y - lo[1]) / st / B_ - .5, 0, H_ - 1.01)))
    x = np.column_stack([gx.ravel() * st + lo[0], gy.ravel() * st + lo[1]]); I = np.arange(w * h).reshape(h, w); q = lambda a: a.ravel(); f = np.concatenate([np.column_stack([q(I[:-1, :-1]), q(I[1:, :-1]), q(I[1:, 1:])]), np.column_stack([q(I[:-1, :-1]), q(I[1:, 1:]), q(I[:-1, 1:])])]); lift = M.get('lift', .045)
    raw = lambda s_: np.column_stack([(s_[:, 0] - CX) / K, (CY - s_[:, 1]) / K, at(s_[:, 0], s_[:, 1])]); e1, e2 = np.array([.8, 0]), np.array([0, .8]); nrm = lambda s_: (lambda n: n / np.linalg.norm(n, axis=1)[:, None])(np.cross(raw(s_ + e1) - raw(s_ - e1), raw(s_ - e2) - raw(s_ + e2))); shell = lambda s_: raw(s_) + nrm(s_) * lift
    holes = [oval(e) for e in M['eyes']]; d = signed(x, O)
    for h_ in holes: d = np.maximum(d, -signed(x, h_))
    put(shell(x), f[(d[f] < .3).all(1)], 'b01a1c', 'gloss', 1)
    for L in [O] + holes: put(*rope(shell(L), nrm(L), .0175), 'd9a441', 'metal', 1)
def lining(P, X, T, put):   # closes holes in a sculpt: a painted skin just underneath, wherever the relief has a small gap
    M = g_['lining']; x0, y0, x1, y1 = M['box']; w, h = x1 - x0, y1 - y0; n = (T == 1) & box_(X, x0, y0, x1, y1); c = (X[n, :2] - (x0, y0)).astype(int); z = np.full((h, w), -9.); np.maximum.at(z, (c[:, 1], c[:, 0]), P[n, 2]); r = M['gap']
    def spread(a, f):
        for ax in (0, 1): q = np.pad(a, [(r, r) if i == ax else (0, 0) for i in (0, 1)], mode='edge'); a = f(np.stack([np.take(q, np.arange(a.shape[ax]) + k, ax) for k in range(2 * r + 1)]), 0)
        return a
    z = spread(spread(z, np.max), np.min); x, y = np.meshgrid(np.arange(w) + x0 + .5, np.arange(h) + y0 + .5); p = np.column_stack([x.ravel(), y.ravel()]); ok = (z > -8).ravel()
    for q in M['skip']: ok &= signed(p, spline(q)) > 0
    z = blur(np.where(z > -8, z, np.median(z[z > -8])), 2); im = picture(f'{D}/ref/{name}.png')[::-1, :, :3]; col = lin(im[p[:, 1].astype(int), p[:, 0].astype(int)])
    I = np.arange(w * h).reshape(h, w); q = lambda a: a.ravel(); f = np.concatenate([np.column_stack([q(I[:-1, :-1]), q(I[1:, :-1]), q(I[1:, 1:])]), np.column_stack([q(I[:-1, :-1]), q(I[1:, 1:]), q(I[:-1, 1:])])]); Z = z.ravel(); f = f[ok[f].all(1) & (np.ptp(Z[f], axis=1) < .13)]
    put(np.column_stack([(p[:, 0] - CX) / K, (CY - p[:, 1]) / K, Z - M['under']]), f, col, 'skin', 1)
def box_(X, a, b, c, d): return (X[:, 0] > a) & (X[:, 0] < c) & (X[:, 1] > b) & (X[:, 1] < d)
def figure(b, lie):
    z = np.load(f'{D}/out/heads/{name}_all.npz'); X, T, F, C, O = z['X'].astype(float), z['T'], z['F'], z['C'].astype(float), z['O']; P = np.column_stack([(X[:, 0] - CX) / K, (CY - X[:, 1]) / K, X[:, 2] / K]); mid = np.median(P[:, 2]); P[:, 2] -= mid; n = len(P)
    C = smooth(C, F, n, 25, O)   # hidden places take calm colour from their neighbours instead of flecks
    for (x0, y0, x1, y1), k in g_.get('iron', []): r = (T == 0) & (X[:, 0] > x0) & (X[:, 0] < x1) & (X[:, 1] > y0) & (X[:, 1] < y1); P = smooth(P, F, n, k, ~r)
    if 'press' in g_: x0, y0, k = g_['press']; q = (T == 0) & (X[:, 1] < y0); w = smoothstep(x0 - 14, x0 + 6, X[:, 0]) * q; P[:, 1] -= w * (y0 - X[:, 1]) * (1 - k) / K   # settles a shoulder that stands too high
    C = np.clip(g_['colour'](X, C, T, O), 0, 1); pose = Pose(P, T); b.B, b.neck = np.eye(3), V(0, 0, 0)
    def put(p, f, col, kind, part, glow=0): col = lin(hexc(col)) if isinstance(col, str) else col; col = np.repeat(np.atleast_2d(col), len(p), 0) if np.ndim(col) == 1 else col; return b.put(pose(p, part), f, col, kind, False, glow)
    b.put(pose(P, T), F, lin(C), 'skin', False)
    for part, x, y, dz, rad, col in g_.get('fill', []): c, f = globe(V(0, 0, 0), 1.); q = U_(x, y); s = (T == part) & (np.hypot(P[:, 0] - q[0], P[:, 1] - q[1]) < .3); q[2] = np.median(P[s][:, 2]) + dz; put(c * np.array(rad) / K + q, f, col, 'cloth', part)
    for x, y, r, col, glow in g_.get('eyes', []): c = surface(P, T, 1, x, y); c[2] -= r / K * .72; put(*globe(c, r / K), col, 'gloss', 1, glow)
    if 'lining' in g_: lining(P, X, T, put)
    W = {}
    if 'props' in g_: g_['props'](sys.modules[__name__], P, T, put, pose, W)
    red = []
    if lie: mask(X, P, F, T, lambda *a: red.append(put(*a)))
    return W, red
def glow_at(p, power, col, size=.12): L = bpy.data.lights.new('p', 'POINT'); L.energy = power; L.color = lin(hexc(col)); L.shadow_soft_size = size; o = bpy.data.objects.new('p', L); o.location = (p[0], -p[2], p[1]); bpy.context.collection.objects.link(o)
def clear(o):   # thin crystal: see-through face on, bright at the rim
    m = o.data.materials[0]; T = m.node_tree; N, L = T.nodes, T.links; N.clear(); t, g, w, x, u = [N.new('ShaderNode' + k) for k in ('BsdfTransparent', 'BsdfGlossy', 'LayerWeight', 'MixShader', 'OutputMaterial')]; g.inputs['Roughness'].default_value = .06; w.inputs['Blend'].default_value = .28; L.new(w.outputs['Facing'], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); L.new(x.outputs[0], u.inputs[0])
def stage(W, cam):
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type in ('LIGHT', 'CAMERA')]; camera(*cam); [lamp(cam[0] + l[0], *l[1:]) for l in g_['lamps']]; [glow_at(W[k], *v) for k, v in g_.get('glows', {}).items()]
if __name__ == '__main__':
    mode = a_[0]; lie = 'lie' in a_; kit.setup(*{'test': (248, 362, 16), 'draft': (620, 905, 48), 'final': (1240, 1810, 160)}[mode]); sc = bpy.context.scene; sc.cycles.film_transparent_glass = True; b = Bust(); W, red = figure(b, lie or 'both' in a_ or mode == 'test')
    if mode == 'test':
        for i, c in enumerate(g_['tries']): stage(W, c); [setattr(o, 'hide_render', i == 0) for o in red]; sc.render.filepath = f'{D}/out/test_{name}_{i}.png'; bpy.ops.render.render(write_still=True)
    else:
        stage(W, g_['cam'])
        for l in ((0, 1) if 'both' in a_ else (int(lie),)): [setattr(o, 'hide_render', not l) for o in red]; sc.render.filepath = f'{D}/out/{name}_{mode}2{"_lie" if l else ""}.png'; bpy.ops.render.render(write_still=True)   # same scene, so only the mask can differ
    print('DONE', flush=True)
