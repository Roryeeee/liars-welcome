"""Cuts each guest's head and shoulders out of the user's reference pictures. python cutout.py <folder of pictures>"""
import sys, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
# picture number, name, head box (x0,y0,x1,y1) in the left half
R = [(1,'ram',(205,35,495,265)),(2,'hoot',(250,75,465,290)),(3,'dolly',(225,30,450,265)),(4,'grotte',(205,50,460,300)),(5,'briar',(240,30,510,290)),(6,'moon',(165,30,430,290)),(7,'gulper',(225,45,530,290)),(8,'heron',(225,25,465,225)),(10,'general',(275,55,415,225)),(11,'tallow',(265,20,455,310))]
def one(r):
    n, name, b = r; im = cv2.imread(f'{sys.argv[1]}/{n}.jpg'); h, w = im.shape[:2]; k = w / 1344; im = im[:, :w // 2 - 4]
    cv2.imwrite(f'ref/{name}.png', im); b = [int(v * k) for v in b]; p = int(25 * k); x0, y0, x1, y1 = max(0, b[0] - p), max(0, b[1] - p), min(im.shape[1], b[2] + p), min(h, b[3]); c = im[y0:y1, x0:x1]
    s = 900 / max(c.shape[:2]); c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); H, W = c.shape[:2]; m = np.full((H, W), cv2.GC_PR_BGD, np.uint8); q = int(p * s)
    m[q:, q:-q] = cv2.GC_PR_FGD; m[:q // 2] = m[:, :q // 2] = m[:, -q // 2:] = cv2.GC_BGD; cv2.ellipse(m, (W // 2, int(H * .58)), (int(W * .20), int(H * .26)), 0, 0, 360, cv2.GC_FGD, -1)
    cv2.grabCut(c, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 7, cv2.GC_INIT_WITH_MASK); a = np.isin(m, (1, 3)).astype(np.uint8); a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((7, 7))); a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((9, 9))); nn, l, st, _ = cv2.connectedComponentsWithStats(a); a = (l == 1 + st[1:, 4].argmax()).astype(np.float32); a = cv2.GaussianBlur(a, (0, 0), 1.5)
    cv2.imwrite(f'out/ref/{name}.png', np.dstack([c, (a * 255).astype(np.uint8)])); t = c * a[..., None] + 255 * (1 - a[..., None]); f = np.full((360, 360, 3), 255, np.uint8); z = 360 / max(H, W); t = cv2.resize(t.astype(np.uint8), None, fx=z, fy=z, interpolation=cv2.INTER_AREA); f[:t.shape[0], :t.shape[1]] = t; return f
cv2.setNumThreads(2)
with ThreadPoolExecutor(5) as e: o = list(e.map(one, R))
cv2.imwrite('out/_ref.png', np.vstack([np.hstack(o[:5]), np.hstack(o[5:])]))
