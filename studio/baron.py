"""Baron Ramshorn at the ball. blender -b -P baron.py -- test | draft [lie] | final [lie]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guest import *
from mathutils import Vector
K = 105.; a_ = sys.argv[sys.argv.index('--') + 1:]; mode = a_[0]
HEAD = (4, -17, 6)
MASK = [(296, 118), (312, 106), (332, 108), (352, 119), (366, 124), (381, 119), (396, 110), (412, 108), (414, 130), (411, 148), (399, 157), (384, 152), (369, 141), (355, 146), (340, 157), (318, 156), (301, 143), (294, 130)]
def mask(b, X, P, F, T):   # lifted straight off his own face, smoothed, so it can only fit
    q = np.array(MASK, float); n = len(q); t = np.linspace(0, n, 400, endpoint=False); i = t.astype(int); f = (t - i)[:, None]; g = lambda k: q[(i + k) % n]; O = .5 * (2 * g(0) + (g(1) - g(-1)) * f + (2 * g(-1) - 5 * g(0) + 4 * g(1) - g(2)) * f * f + (3 * g(0) - g(-1) - 3 * g(1) + g(2)) * f ** 3)
    def sd(x):   # signed distance to the outline, in drawing pixels
        d = np.full(len(x), 1e9); ins = np.zeros(len(x), bool)
        for a, c in zip(O, np.roll(O, -1, 0)): e = c - a; h = np.clip(((x - a) @ e) / (e @ e + 1e-9), 0, 1); d = np.minimum(d, np.hypot(*(x - a - h[:, None] * e).T)); w = (a[1] > x[:, 1]) != (c[1] > x[:, 1]); ins ^= w & (x[:, 0] < (c[0] - a[0]) * (x[:, 1] - a[1]) / (c[1] - a[1] + 1e-9) + a[0])
        return np.where(ins, -d, d)
    near = (T == 1) & (X[:, 0] > 285) & (X[:, 0] < 422) & (X[:, 1] > 98) & (X[:, 1] < 165) & (X[:, 2] > np.percentile(X[T == 1][:, 2], 45)); I = np.where(near)[0]; m = np.full(len(X), -1); m[I] = np.arange(len(I)); f = m[F]; f = f[(f >= 0).all(1)]; x, p = X[I], P[I].copy(); out = sd(x[:, :2]); eye = np.minimum(np.hypot((x[:, 0] - 331) / 13.5, (x[:, 1] - 133.5) / 8.) - 1, np.hypot((x[:, 0] - 396) / 9., (x[:, 1] - 139) / 7.5) - 1) * 8.5; edge_ = np.maximum(out, -eye)
    def smooth(v, k):
        for _ in range(k): s_ = np.zeros_like(v); w = np.zeros(len(v)); [(np.add.at(s_, f[:, i], v[f[:, j]]), np.add.at(w, f[:, i], 1)) for i, j in ((0, 1), (1, 2), (2, 0), (1, 0), (2, 1), (0, 2))]; v = np.where(w[:, None] > 0, s_ / np.maximum(w, 1)[:, None], v)
        return v
    p = smooth(p, 60); nr = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); N = np.zeros_like(p); [np.add.at(N, f[:, i], nr) for i in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; N = smooth(N, 20); lift = np.maximum(.050, .035 + ((P[I] - p) * N).sum(1)); lift = smooth(lift[:, None], 25)[:, 0]; rim = smoothstep(-2.6, -1.6, edge_); p = p + N * (lift + .018 * rim)[:, None]
    f = f[(edge_[f] < 0).all(1)]; g1 = rim[f].mean(1) > .5; b.B, b.neck = np.eye(3), V(0, 0, 0); b.put(p, f[~g1], np.repeat(lin(hexc('b01a1c'))[None], len(p), 0), 'gloss', False); b.put(p + N * .004, f[g1], np.repeat(lin(hexc('d9a441'))[None], len(p), 0), 'metal', False)
WATCH = -34
def figure(b, colour=None):
    z = np.load(f'{D}/out/heads/ram_all.npz'); X = z['X'].astype(float); P = np.column_stack([(X[:, 0] - 340) / K, (250 - X[:, 1]) / K, X[:, 2] / K]); P[:, 2] -= np.median(P[:, 2]); T = z['T']
    lum = z['C'].mean(1); blue = (z['C'][:, 2] > z['C'][:, 0] * .96) & (T > 0); z = dict(z); z['C'] = np.where(blue[:, None], lum[:, None] * np.array([1.18, .98, .74]), z['C'])   # sky that leaked in from the drawing
    C_ = z['C'].copy(); L_ = C_.mean(1); R_, G_, B_ = C_.T; smear = (T == 0) & (X[:, 0] > 95) & (X[:, 0] < 262) & (X[:, 1] > 205) & ((B_ > G_ * 1.04) & (B_ > R_ * .50) | ((L_ > .42) & (B_ > R_ * .62) & (X[:, 1] > 335) & (X[:, 0] > 135))); gold_ = (T == 3) & (L_ > .40) & (X[:, 0] < 566) & (X[:, 1] < 300)
    C_[smear] = np.clip(L_[smear], .10, .24)[:, None] * np.array([1.62, .46, .62]); C_[gold_] = L_[gold_][:, None] * np.array([1.5, 1.08, .42]); z['C'] = np.clip(C_, 0, 1); P0 = P.copy(); wr = T == 3; pw = P[wr][P[wr][:, 1].argsort()[:2000]].mean(0); P[wr] = (P[wr] - pw) @ rot(0, WATCH, 0).T + pw
    piv = V(.05, .35, float(np.median(P[(T == 1) & (P[:, 1] < .55)][:, 2])) - .2); w = np.where(T == 1, 1., 0.); P = np.where(w[:, None] > 0, (P - piv) @ rot(HEAD[0], HEAD[1], HEAD[2]).T + piv, P); c = z['C'].astype(float)
    for ex, ey_, rx in ((331, 133.5, 7.2), (396, 139, 5.2)):   # glossy amber eyes with a ram's sideways pupil
        q = V((ex - 340) / K, (250 - ey_) / K, 0); near = (T == 1) & (np.hypot(P0[:, 0] - q[0], P0[:, 1] - q[1]) < .035); q[2] = np.percentile(P0[near][:, 2], 90); R_ = rx / K; M = rot(*HEAD); ctr = lambda o: (q + o - piv) @ M.T + piv; g = rot(0, 14, 0) @ V(0, 0, 1); b.B, b.neck = np.eye(3), V(0, 0, 0)
        ball_c = ctr(-g * R_ * .72); f_ = M @ g; b.body(ball(tuple(ball_c), R_), 'e8a21c', 'gloss', res=60, glow=.35, paint=[(lambda p, c0=ball_c, f_=f_, R_=R_: smoothstep(.80, .70, ((p - c0) / R_) @ f_), '3a2008'), (lambda p, c0=ball_c, R_=R_, U_=M @ V(1, 0, 0), W_=M @ V(0, 1, 0): ((np.abs((p - c0) @ W_) < R_ * .15) & (np.abs((p - c0) @ U_) < R_ * .46)).astype(float), '080504')])
    b.B, b.neck = np.eye(3), V(0, 0, 0); b.body(SU(.12, egg(tuple(piv + V(.0, -.42, -.02)), (.40, .46, .40)), egg(tuple(piv + V(.10, -.62, .22)), (.24, .26, .22))), 'a8957a', 'fur', res=70)
    if 'lie' in a_: mask(b, X, P, z['F'], T)
    c = colour(P, c, z['T']) if colour else c; b.B, b.neck = np.eye(3), V(0, 0, 0); return b.put(P, z['F'], lin(np.clip(c, 0, 1)), 'skin', False), P
def camera(yaw, pitch, dist, at_, fov):   # orbit: yaw to his right, pitch below the eye line
    sc = bpy.context.scene; c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o); y, p = math.radians(yaw), math.radians(pitch); d = V(math.sin(y) * math.cos(p), math.sin(p), math.cos(y) * math.cos(p)) * dist; q = V(*at_) + d; f = lambda v: Vector((v[0], -v[2], v[1])); o.location = f(q); o.rotation_euler = (f(V(*at_)) - o.location).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'VERTICAL'; c.angle = math.radians(fov); sc.camera = o; return q
def lamp(yaw, h, dist, to, size, power, col): y = math.radians(yaw); kit.light((to[0] + math.sin(y) * dist, to[1] + h, to[2] + math.cos(y) * dist), to, size, power, col)
def lights(cy): lamp(cy - 48, 3.2, 4.5, (0, .8, 0), .7, 620, 'ffdca8'); lamp(cy + 60, .5, 5, (0, 0, 0), 4, 70, '5f86a0'); lamp(cy + 150, 2.2, 4, (0, .6, 0), 1.2, 700, 'ffb765'); lamp(cy - 150, 1.5, 4.5, (0, .4, 0), 1.2, 420, '58b8a0')
if __name__ == '__main__':
    if mode == 'test':
        kit.setup(310, 452, 20); b = Bust(); figure(b); sc = bpy.context.scene
        for i, (y, p, d, t, f) in enumerate([(-38, -12, 6.2, (-.35, .15, 0), 44), (-52, -20, 5.4, (-.5, .1, .1), 50), (-25, -22, 5.6, (-.3, .25, 0), 48), (22, -14, 6., (.35, .2, 0), 46)]):
            [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type in ('LIGHT', 'CAMERA')]; lights(y); camera(y, p, d, t, f); sc.render.filepath = f'{D}/out/t{i}.png'; bpy.ops.render.render(write_still=True)
        print('DONE', flush=True)
    else:
        big = mode == 'final'; kit.setup(*((1240, 1810, 160) if big else (620, 905, 48))); b = Bust(); figure(b); Y = -37; T_ = (-.09, .43, .2)
        lamp(Y - 40, 2.6, 4.6, (0, 1.2, .3), .55, 470, 'ffdcae'); lamp(Y + 35, .2, 4.5, (0, .9, .2), 2.5, 110, 'a8b8c8'); lamp(Y + 155, 2.6, 4, (0, 1., 0), 1., 1100, 'ffb45c'); lamp(Y - 140, 1.8, 4.5, (0, .6, 0), 1.2, 150, '7fb8a8'); lamp(Y - 8, -1.6, 4.2, (-.6, -.6, .6), 1.5, 60, 'ffb878')
        camera(Y, -12, 5.65, T_, 45); lamp(Y + 10, 1.2, 2.6, (1.75, -.1, 1.0), .5, 55, 'ffd9a0'); bpy.context.scene.render.filepath = f'{D}/out/baron_{mode}{"_lie" if "lie" in a_ else ""}.png'; bpy.ops.render.render(write_still=True); print('DONE', flush=True)
