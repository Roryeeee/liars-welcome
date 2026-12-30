"""The ballroom behind every guest, painted flat and kept quiet. room(w,h,wall,shift) -> RGB image"""
import numpy as np, cv2
def hx(c): return np.array([int(c[i:i + 2], 16) for i in (4, 2, 0)], np.float32) / 255
def room(W, H, wall='173029', warm='e8a850', shift=0., seed=2):
    S = 2; w, h = W // S, H // S; g = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = x / w + shift, y / h; im = np.ones((h, w, 3), np.float32) * hx(wall) * (1.05 - .55 * v[..., None])
    def blob(cx, cy, r, c, k, hard=0): nonlocal im; d = np.hypot((u - cx) * w, (v - cy) * h) / (r * w); a = (np.clip((1.05 - d) / .12, 0, 1) if hard else np.exp(-d * d * 2)) * k; im = im + hx(c) * a[..., None]
    def shape(pts, c, k=1., soft=2.): nonlocal im; m = np.zeros((h, w), np.float32); cv2.fillPoly(m, [np.round(np.array([((a - shift) * w, b * h) for a, b in pts]) * 8).astype(np.int32)], 1., cv2.LINE_AA, 3); m = cv2.GaussianBlur(m, (0, 0), soft * w / 600)[..., None] * k; im = im * (1 - m) + hx(c) * m
    for cx in (.16, .84):   # tall arched mirrors holding the warm room
        t = np.linspace(0, np.pi, 40); arch = lambda r, top: [(cx - r, .86)] + [(cx - r * np.cos(a), top - r * .75 * np.sin(a)) for a in t] + [(cx + r, .86)]; shape(arch(.150, .24), '6d5227', 1, 1.5); shape(arch(.132, .245), '39301d', 1, 1.5); shape(arch(.126, .25), '4a3a20', .8, 14)
    for cx, s, f in ((.10, .9, 1), (.80, .95, -1), (.93, .72, 1), (.24, .66, -1)):   # faint waltzing couples
        P = lambda q: [(cx + f * a * .115 * s, .84 - b * .36 * s) for a, b in q]; col = '161e1a'; shape(P([(-.55, 0), (-.42, .35), (-.28, .52), (-.38, .74), (-.24, .84), (-.02, .74), (.05, .5), (.3, .18), (.62, 0)]), col, .8, 4); shape(P([(.0, 0), (.06, .55), (.02, .78), (.22, .84), (.36, .74), (.36, .4), (.42, 0)]), col, .8, 4); [shape(P([(a + .11 * np.cos(t), b + .075 * np.sin(t)) for t in np.linspace(0, 6.28, 20)]), col, .8, 4) for a, b in ((-.2, .91), (.2, .94))]; shape(P([(.3, .72), (.85, .82), (.86, .76), (.34, .62)]), col, .7, 4)
    fold = (.5 + .5 * np.sin(u * 95 + 2.2 * np.sin(v * 2.2) + 1.3 * np.sin(u * 31))) ** 1.6   # curtain swept to the sides
    for sg in (-1, 1): e = .5 + sg * (.40 - .20 * np.clip(1 - v / .62, 0, 1) ** 1.7); m = np.clip((sg * (u - e)) / .02, 0, 1)[..., None]; im = im * (1 - m) + (hx('0d211b') + hx('2f5b49') * (fold * (1.0 - .55 * v))[..., None]) * m
    blob(.5, .02, .42, warm, .30); blob(.5, .10, .16, 'ffd890', .30)
    for _ in range(34): a = g.uniform(-1, 1); r = g.uniform(.006, .017); blob(.5 + a * .25, .055 + .055 * (1 - abs(a)) * g.uniform(.2, 1.6), r, 'ffcf80', g.uniform(.25, .75), 1)
    for _ in range(16): blob(g.uniform(0, 1), g.uniform(.30, .72), g.uniform(.008, .022), warm, g.uniform(.06, .18), 1)
    im = cv2.resize(np.clip(im, 0, 1), (W, H), interpolation=cv2.INTER_CUBIC); k = max(3, W // 110) | 1
    for a in (20, 110): K = np.zeros((k, k), np.float32); c, s_ = np.cos(np.radians(a)), np.sin(np.radians(a)); [K.__setitem__((int(round(k // 2 + s_ * t)), int(round(k // 2 + c * t))), 1) for t in np.linspace(-(k // 2), k // 2, 3 * k)]; st = cv2.filter2D(g.normal(0, 1, (H, W)).astype(np.float32), -1, K / K.sum()); im = im * (1 + st[..., None] * .10)
    Y, X = np.mgrid[0:H, 0:W]; vg = 1 - .55 * np.clip(np.hypot((X / W - .5) * 1.1, Y / H - .42) * 1.5 - .35, 0, 1); return np.clip(im * vg[..., None], 0, 1)
if __name__ == '__main__': cv2.imwrite('out/_room.png', (room(620, 905) * 255).astype(np.uint8))
