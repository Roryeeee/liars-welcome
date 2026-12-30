"""Locks the parts of one guest together, using the reference drawing as the map. python join.py ram"""
import sys, numpy as np, cv2
sys.path.insert(0, '.')
G = {'ram': dict(base=('ram_body', 60, 30, 1000 / 600), parts=[
        ('ram', None, [(200, 35), (498, 35), (498, 200), (440, 206), (410, 206), (398, 236), (380, 252), (356, 240), (326, 202), (296, 182), (270, 197), (200, 197)]),
        ('ram_cane', (55, 370, 1000 / 205), [(50, 392), (182, 392), (205, 430), (205, 600), (50, 600)]),
        ('ram_watch', (495, 225, 1000 / 160), [(508, 230), (608, 230), (608, 332), (560, 350), (505, 330)])]),
     'gulper': dict(base=('gulper_body', 55, 40, 1000 / 595), parts=[
        ('gulper', None, [(215, 35), (535, 35), (535, 200), (463, 200), (463, 250), (452, 275), (430, 288), (350, 288), (322, 268), (300, 245), (275, 232), (215, 200)])]),
     'moon': dict(base=('moon_body', 135, 25, 1000 / 585), parts=[
        ('moon', None, [(155, 25), (432, 25), (440, 190), (445, 225), (428, 254), (396, 272), (355, 280), (325, 281), (293, 281), (254, 273), (224, 250), (205, 222), (200, 205), (155, 200)]),
        ('moon_hand', (465, 270, 1000 / 105), [(488, 268), (566, 268), (566, 350), (520, 354), (492, 346)])]),
     'grotte': dict(base=('grotte_body', 172, 45, 1000 / 565), parts=[
        ('grotteb', None, [(195, 45), (258, 45), (266, 88), (295, 90), (318, 108), (330, 121), (350, 120), (372, 126), (378, 112), (366, 90), (370, 45), (470, 45), (458, 165), (427, 215), (404, 222), (400, 262), (390, 281), (365, 291), (340, 288), (315, 273), (300, 252), (285, 237), (245, 222), (195, 168)]),
        ('grotte_hand', (520, 155, 1000 / 155), [(518, 150), (628, 150), (628, 300), (540, 264), (518, 240)])])}
HEAD = {'ram': (205, 35, 495, 265), 'gulper': (225, 45, 530, 290), 'moon': (165, 30, 430, 290), 'grotte': (205, 50, 460, 300)}
CUT = {'gulper': [(215, 35), (535, 35), (535, 200), (463, 200), (460, 235), (450, 252), (430, 268), (350, 266), (322, 250), (300, 232), (275, 226), (215, 198)]}   # where the body stops, when that should sit higher than the chin
def frame(n, m):   # to reference pixels; depth in the same unit
    z = np.load(f'out/heads/{n}.npz'); x0, y0, s = m; return np.column_stack([z['uv'][:, 0] / s + x0, z['uv'][:, 1] / s + y0, z['z'] / s]).astype(float), z['F'], z['C'], z['front']
def inside(X, poly, grow=0):
    c = np.array(poly, np.float32).reshape(-1, 1, 2); m = np.zeros((900, 800), np.uint8); cv2.fillPoly(m, [np.int32(c)], 1); 
    if grow: k = np.ones((2 * abs(grow) + 1,) * 2, np.uint8); m = cv2.dilate(m, k) if grow > 0 else cv2.erode(m, k)
    u = np.clip(np.round(X[:, :2]).astype(int), 0, [799, 899]); return m[u[:, 1], u[:, 0]] > 0
def depth(X, f): d = np.full((900, 800), np.nan, np.float32); u = np.clip(np.round(X[f, :2]).astype(int), 0, [799, 899]); o = np.argsort(X[f, 2]); d[u[o, 1], u[o, 0]] = X[f, 2][o]; return d
def crumbs(F, n):   # drops loose flakes left by the cuts
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    l = cc(coo_matrix((np.ones(2 * len(F)), (F[:, [0, 1]].T.ravel(), F[:, [1, 2]].T.ravel())), (n, n)), directed=False)[1]; return F[np.bincount(l)[l[F[:, 0]]] > 900]
def run(g):
    n, *m = G[g]['base']; B, BF, BC, bf = frame(n, m); db = depth(B, bf); keep = np.ones(len(B), bool); V, F, C, T, O = [], [], [], [], [bf]; k = 0; out = []
    for i, (n, m, poly) in enumerate(G[g]['parts']):
        if m is None: b = HEAD[g]; p = 25; x0, y0 = max(0, b[0] - p), max(0, b[1] - p); x1, y1 = b[2] + p, b[3]; m = (x0, y0, 900 / max(x1 - x0, y1 - y0))
        X, Fx, Cx, f = frame(n, m); I = inside(X, poly); d = depth(X, f & I) - db; dz = np.nanmedian(d); print(n, 'depth shift', round(float(dz), 1), 'spread', round(float(np.nanpercentile(np.abs(d - dz), 60)), 1), 'overlap', int(np.isfinite(d).sum())); X[:, 2] -= dz; O.append(f); keep &= ~inside(B, CUT.get(g, poly) if i == 0 else poly, {'ram_watch': 14}.get(n, -3)); out.append((X, Fx[I[Fx].all(1)], Cx, i + 1))
    for X, Fx, Cx, t in [(B, BF[keep[BF].all(1)], BC, 0)] + out: V.append(X); F.append(Fx + k); C.append(Cx); T.append(np.full(len(X), t)); k += len(X)
    V, F, C, T = map(np.concatenate, (V, F, C, T)); F = F if g == 'ram' else crumbs(F, len(V)); u = np.unique(F); r = np.full(len(V), -1); r[u] = np.arange(len(u)); np.savez_compressed(f'out/heads/{g}_all.npz', X=V[u].astype(np.float32), F=r[F], C=C[u], T=T[u], O=np.concatenate(O)[u]); print(g, len(u), 'points')
if __name__ == '__main__': run(sys.argv[1])
