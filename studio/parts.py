"""Cuts body parts from a reference: python parts.py  (boxes and sure-foreground strokes are in reference pixels)"""
import cv2, numpy as np
J = {'ram_body': ('ram', (60, 30, 660, 475), [((270, 300), (370, 440)), ((210, 260), (150, 370)), ((420, 260), (540, 320)), ((340, 100), (340, 200)), ((230, 90), (270, 60)), ((430, 80), (460, 170)), ((560, 270), (545, 330)), ((120, 420), (150, 440)), ((210, 210), (200, 260)), ((130, 480), (135, 470)), ((250, 450), (400, 460))]),
     'ram_cane': ('ram', (55, 370, 205, 575), [((90, 420), (150, 415)), ((130, 470), (160, 430)), ((132, 500), (140, 560)), ((180, 380), (120, 390))]),
     'ram_watch': ('ram', (495, 225, 610, 385), [((540, 280), (575, 270)), ((550, 330), (560, 300)), ((520, 350), (560, 360))])}
o = []
for n, (src, b, st) in J.items():
    im = cv2.imread(f'ref/{src}.png'); x0, y0, x1, y1 = b; c = im[y0:y1, x0:x1]; s = 1000 / max(c.shape[:2]); c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); H, W = c.shape[:2]; m = np.full((H, W), cv2.GC_PR_BGD, np.uint8); t = int(16 * s)
    for a, e in st: a, e = [(int((p[0] - x0) * s), int((p[1] - y0) * s)) for p in (a, e)]; cv2.line(m, a, e, cv2.GC_PR_FGD, t * 4); 
    for a, e in st: a, e = [(int((p[0] - x0) * s), int((p[1] - y0) * s)) for p in (a, e)]; cv2.line(m, a, e, cv2.GC_FGD, max(3, t // 3))
    m[:3] = np.where(m[:3] == 1, 1, 0); m[:, :3] = 0
    cv2.grabCut(c, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK); a = np.isin(m, (1, 3)).astype(np.uint8); a = cv2.morphologyEx(cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((9, 9))), cv2.MORPH_OPEN, np.ones((7, 7))); k, l, q, _ = cv2.connectedComponentsWithStats(a); a = cv2.GaussianBlur((l == 1 + q[1:, 4].argmax()).astype(np.float32), (0, 0), 1.5)
    cv2.imwrite(f'out/ref/{n}.png', np.dstack([c, (a * 255).astype(np.uint8)])); v = (c * a[..., None] + 255 * (1 - a[..., None])).astype(np.uint8); f = np.full((560, 560, 3), 255, np.uint8); z = 560 / max(H, W); v = cv2.resize(v, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); f[:v.shape[0], :v.shape[1]] = v; o.append(f)
cv2.imwrite('out/_parts.png', np.hstack(o))
