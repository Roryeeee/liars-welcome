"""Finds the angle each head was drawn from, then paints the mesh from the picture. venv python: project.py name ..."""
import sys, numpy as np, cv2, trimesh, json
from concurrent.futures import ThreadPoolExecutor
def R(y, p, r=0):
    y, p, r = np.radians([y, p, r]); cy, sy, cp, sp, cr, sr = np.cos(y), np.sin(y), np.cos(p), np.sin(p), np.cos(r), np.sin(r)
    return np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
def view(P, y, p, r, k):   # k: a little perspective
    Q = P @ R(y, p, r).T; return np.column_stack([Q[:, :2] / (1 - k * Q[:, 2:]), Q[:, 2]])
def fit(xy, box):   # stretch-free match of the outline boxes
    lo, hi = xy.min(0), xy.max(0); s = np.mean([(box[2] - box[0]) / (hi[0] - lo[0]), (box[3] - box[1]) / (hi[1] - lo[1])]); c = (lo + hi) / 2; m = np.array([(box[0] + box[2]) / 2, (box[1] + box[3]) / 2]); return np.column_stack([m[0] + (xy[:, 0] - c[0]) * s, m[1] - (xy[:, 1] - c[1]) * s]), s
def one(n):
    m = trimesh.load(f'out/heads/{n}_1.glb', force='mesh', process=False); P = np.asarray(m.vertices, float); F = np.asarray(m.faces); N = np.asarray(m.vertex_normals); P = P - (P.min(0) + P.max(0)) / 2; im = cv2.imread(f'out/ref/{n}.png', -1); a = im[..., 3] > 128; S = 160; k0 = S / max(a.shape)
    A = cv2.resize(a.astype(np.uint8), None, fx=k0, fy=k0, interpolation=cv2.INTER_AREA) > 0; g = cv2.resize(cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32), (A.shape[1], A.shape[0]), interpolation=cv2.INTER_AREA); y, x = np.where(A); box = (x.min(), y.min(), x.max(), y.max()); rng = np.random.default_rng(0); I = rng.permutation(len(P))[:40000]; p, nn = P[I], N[I]; H, W = A.shape
    M0 = cv2.resize(a.astype(np.uint8), (W, H), interpolation=cv2.INTER_AREA); yy_, xx_ = np.mgrid[0:H, 0:W]; hp = lambda t, m, sg: (lambda bw: (t - cv2.GaussianBlur(t * m, (0, 0), sg) / bw) * m)(cv2.GaussianBlur(m, (0, 0), sg) + 1e-3)
    AF = A.astype(np.float32); G1 = [hp(g, AF, sg) for sg in (3., 7.)]
    def score(q, full=False):   # outline, plus how well a lit render of the sculpt matches the painting's light and dark
        v = view(p, *q); uv, s = fit(v[:, :2], box); u = np.clip(np.round(uv).astype(int), 0, [W - 1, H - 1]); o = np.argsort(v[:, 2]); z = np.full((H, W), -9., np.float32); z[u[o, 1], u[o, 0]] = v[o, 2]; Z = cv2.morphologyEx(z, cv2.MORPH_CLOSE, np.ones((3, 3))); M = Z > -8; iou = (M & A).sum() / (M | A).sum()
        nr = nn @ R(*q[:3]).T; nm = np.zeros((H, W, 3), np.float32); wt = np.zeros((H, W), np.float32); vis = v[:, 2] > Z[u[:, 1], u[:, 0]] - .05; np.add.at(nm, (u[vis, 1], u[vis, 0]), nr[vis]); np.add.at(wt, (u[vis, 1], u[vis, 0]), 1); nm = cv2.GaussianBlur(nm, (0, 0), .8) / (cv2.GaussianBlur(wt, (0, 0), .8)[..., None] + 1e-3); K = M & A; m = K.astype(np.float32); T = 0
        for sg, G_ in zip((3., 7.), G1): X = np.stack([hp(nm[..., i], m, sg)[K] for i in range(3)], 1); Y = G_[K]; w_, *_ = np.linalg.lstsq(X, Y, rcond=None); T += 1 - ((Y - X @ w_) ** 2).sum() / (Y ** 2).sum()
        return iou + 1.6 * T
    best = max((score((yy, pp, 0, .12)), (yy, pp, 0, .12)) for yy in range(-60, 61, 10) for pp in (-20, -10, 0, 10, 20))
    print(n, [(yy, round(float(max(score((yy, pp, 0, .12)) for pp in (-10, 0, 10))), 3)) for yy in range(-60, 61, 10)] if 'v' in sys.argv[-1:] else '')
    st = np.array([5, 5, 4, .08])
    for it in range(5):
        for ax in range(4):
            for d in (-1, 1): q = list(best[1]); q[ax] += d * st[ax]; q[3] = float(np.clip(q[3], 0, .5)); best = max(best, (score(q), tuple(q)))
        st = st * .6
    q = best[1]; v = view(P, *q); y, x = np.where(a); uv, s = fit(v[:, :2], (x.min(), y.min(), x.max(), y.max())); u = np.round(uv).astype(int); G = 3; h, w = a.shape[0] // G + 2, a.shape[1] // G + 2; z = np.full((h, w), -9., np.float32); c = np.clip(u // G, 0, [w - 1, h - 1]); o = np.argsort(v[:, 2]); z[c[o, 1], c[o, 0]] = v[o, 2]; z = cv2.dilate(z, np.ones((3, 3))); face = (N @ R(*q[:3]).T)[:, 2]
    c3 = im[..., :3].astype(np.float32); mk = cv2.erode(a.astype(np.uint8), np.ones((9, 9))); ok = (v[:, 2] > z[c[:, 1], c[:, 0]] - .035) & (face > .12) & (mk[np.clip(u[:, 1], 0, a.shape[0] - 1), np.clip(u[:, 0], 0, a.shape[1] - 1)] > 0); C = np.concatenate([cv2.remap(c3, q_[:, 0].astype(np.float32)[None], q_[:, 1].astype(np.float32)[None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[0] for q_ in np.array_split(uv, len(uv) // 30000 + 1)])
    from scipy.spatial import cKDTree
    src = np.where(ok)[0]; t = cKDTree(np.vstack([P[src], P[src] * [-1, 1, 1]])); bad = np.where(~ok)[0]; d, j = t.query(P[bad], k=6); wt = 1 / (d + 1e-3) ** 2; col = np.vstack([C[src]] * 2)[j]; C[bad] = (col * wt[..., None]).sum(1) / wt.sum(1)[:, None]
    np.savez_compressed(f'out/heads/{n}.npz', P=P.astype(np.float32), F=F.astype(np.int32), C=(C[:, ::-1] / 255).astype(np.float32), q=np.array(q), uv=uv.astype(np.float32), z=(v[:, 2] * s).astype(np.float32), front=ok); return n, round(best[0], 3), [round(float(e), 2) for e in q], round(ok.mean(), 2)
cv2.setNumThreads(1)
with ThreadPoolExecutor(3) as e: [print(*r, flush=True) for r in e.map(one, [a for a in sys.argv[1:] if a != 'v'])]
