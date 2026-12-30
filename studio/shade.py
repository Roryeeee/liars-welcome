"""Turns a line sketch into a softly shaded drawing, puffing up every closed area. python shade.py"""
import numpy as np, cv2
COL = {'coat': (110, 80, 120), 'handL': (130, 150, 100), 'handR': (130, 150, 100), 'fish': (60, 130, 240)}; out = []
for n, col in COL.items():
    g = cv2.imread(f'out/sk_{n}.png', 0); g = cv2.copyMakeBorder(g, 30, 30, 30, 30, cv2.BORDER_CONSTANT, value=255); H, W = g.shape; line = (g < 170).astype(np.uint8)
    if n.startswith('hand') or n == 'coat': b = line.copy(); y = H - (75 if n == 'coat' else 60); b[y - 3:y + 3, np.where(line[y - 12:y].any(0))[0].min():np.where(line[y - 12:y].any(0))[0].max()] = 1; b[y + 3:] = 0
    else: b = line.copy()
    f = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((13, 13))); m = np.zeros((H + 2, W + 2), np.uint8); q = f.copy(); cv2.floodFill(q, m, (0, 0), 2); body = (q != 2).astype(np.uint8)
    d0 = cv2.distanceTransform(body, cv2.DIST_L2, 5); d1 = cv2.distanceTransform((body & (1 - b)).astype(np.uint8), cv2.DIST_L2, 5)
    R0 = d0.max(); h = 1.0 * np.sqrt(np.maximum(0, 1 - (1 - np.minimum(d0, R0) / R0) ** 2)) * R0 * .8 + np.sqrt(np.maximum(0, 1 - (1 - np.minimum(d1, 46) / 46) ** 2)) * 30; h = cv2.GaussianBlur(h.astype(np.float32), (0, 0), 5)
    gy, gx = np.gradient(h); nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); nx, ny = -gx * nz, -gy * nz; L = np.array([-.45, -.6, .66]); s = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1); ao = np.clip(d1 / 14, 0, 1) * .35 + .65; v = (.28 + .85 * s) * ao
    im = np.clip(np.array(col)[None, None] * v[..., None] * 1.25, 0, 255); 
    if n == 'fish': ey = np.zeros((H, W), np.uint8); cv2.circle(ey, (420, 460), 74, 1, -1); im[ey > 0] = np.clip(np.array((225, 240, 245)) * v[ey > 0][:, None], 0, 255); cv2.circle(ey, (400, 465), 24, 2, -1); im[ey == 2] = 20
    r = np.dstack([im, cv2.GaussianBlur(body.astype(np.float32), (0, 0), 1) * 255]).astype(np.uint8); cv2.imwrite(f'out/sh_{n}.png', r); a = r[..., 3:] / 255; out.append(cv2.resize((r[..., :3] * a + 255 * (1 - a)).astype(np.uint8), (420, 420)))
cv2.imwrite('out/_sh.png', np.hstack(out))
