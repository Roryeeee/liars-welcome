"""Shared tools for the ball guests: TripoSG meshes coloured from the reference art, then dressed, posed and lit by hand."""
import sys, os; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from kit import *
import kit
def smoothstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def load_glb(path):   # points in our space (x right, y up, z to the viewer), centred
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = set(bpy.data.objects) - before; o = [x for x in new if x.type == 'MESH'][0]; me = o.data; n = len(me.vertices)
    q = np.empty(n * 3); me.vertices.foreach_get('co', q); q = q.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T; F = np.empty(len(me.polygons) * 3, int); me.polygons.foreach_get('vertices', F); [bpy.data.objects.remove(x) for x in new]; return np.column_stack([q[:, 0], q[:, 2], -q[:, 1]]), F.reshape(-1, 3)
def picture(path):
    im = bpy.data.images.load(path); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(h, w, 4)   # first row is the bottom
def colours(P, img):   # look straight through the mesh at the picture it was sculpted from
    a = img[..., 3] > .5; y, x = np.where(a); lo, hi = P.min(0), P.max(0); u = x.min() + (P[:, 0] - lo[0]) / (hi[0] - lo[0]) * (x.max() - x.min()); v = y.min() + (P[:, 1] - lo[1]) / (hi[1] - lo[1]) * (y.max() - y.min())
    c = img[..., :3] * img[..., 3:]; w = img[..., 3].copy(); c = c.copy()
    for _ in range(24):   # bleed the edge colours outward so no white shows on the sides
        cs = sum(np.roll(c, s, ax) for s in (1, -1) for ax in (0, 1)); ws = sum(np.roll(w, s, ax) for s in (1, -1) for ax in (0, 1)); e = (w < .9) & (ws > .2); c[e] = cs[e] / ws[e][:, None]; w[e] = 1
    H, W = w.shape; u0, v0 = np.clip(u, 0, W - 1.01), np.clip(v, 0, H - 1.01); i, j = v0.astype(int), u0.astype(int); fu, fv = (u0 - j)[:, None], (v0 - i)[:, None]; return c[i, j] * (1 - fu) * (1 - fv) + c[i, j + 1] * fu * (1 - fv) + c[i + 1, j] * (1 - fu) * fv + c[i + 1, j + 1] * fu * fv, u / W, v / H
def head(b, name, at_, size, turn=np.eye(3), kind='skin', keep=None, tint=None, seed=1):   # keep: which part to use, in head units (height 1, centre 0)
    z = np.load(f'{D}/out/heads/{name}.npz'); P, F, c = z['P'].astype(float), z['F'], z['C'].astype(float); lo, hi = P.min(0), P.max(0); L = (P - (lo + hi) / 2) / (hi[1] - lo[1])
    if keep is not None: k = keep(L); F = F[k[F].all(1)]
    c = lin(np.clip(c, 0, 1)); c = tint(L, c) if tint else c; b.B, b.neck = np.eye(3), V(0, 0, 0); return b.put((L * size) @ turn.T + at_, F, c, kind, False)
if __name__ == '__main__':   # a coloured look at every head: blender -b -P guest.py -- name name ...
    names = sys.argv[sys.argv.index('--') + 1:]; kit.setup(300 * len(names), 640, 24); b = Bust(turn=(0, 0, 0), body=(0, 0, 0), cam=((len(names) - 1) * 1.15, -1.2, 4.9))
    for i, n in enumerate(names): head(b, n, V(i * 2.3, 0, 0), 2.0); head(b, n, V(i * 2.3, -2.4, 0), 2.0, rot(0, 45, 0))
    kit.light((len(names) * 1.1 - 2, 4, 7), (len(names) * 1.1 - 1, -1, 0), 2.5, 900 * max(1, len(names) / 3), 'ffe8c8'); kit.shoot(b, f'{D}/out/_heads.png'); print('DONE', flush=True)
