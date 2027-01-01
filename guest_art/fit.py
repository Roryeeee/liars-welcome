"""Fits the guest pictures to the game. Only crops and resizes: the pictures are never repainted.
python guest_art/fit.py   reads guest_art/<name>.jpeg and <name>_lie.jpeg, writes cast/
  cast/<name>.webp, _lie   the card, close on the face      cast/<name>_face.webp   the small round portrait
  cast/<name>_full.webp    the whole picture, for the guest's own page"""
import cv2, numpy as np; from PIL import Image; from pathlib import Path
D = Path(__file__).parent; OUT = D.parent / 'cast'; K = 832 / 238
# left, top, width of the card crop (height follows the card, 100 x 146); centre x, y and size of the round portrait. In 238ths of the picture's width.
G = dict(general=(52, 18, 145, 125, 86, 100), cobra=(42, 18, 130, 115, 80, 95), bell=(60, 46, 114, 117, 104, 100), marrow=(45, 30, 140, 112, 100, 112), ruby=(50, 18, 112, 106, 78, 78), soot=(52, 38, 135, 119, 115, 120),
  heron=(50, 8, 138, 118, 75, 105), gulper=(25, 12, 175, 112, 100, 140), moon=(72, 32, 150, 142, 115, 130), briar=(57, 12, 135, 120, 85, 115), grotte=(42, 28, 140, 112, 100, 118), dolly=(50, 20, 135, 117, 95, 110),
  hoot=(60, 28, 135, 127, 98, 108), ram=(72, 28, 145, 144, 92, 112), tallow=(50, 14, 140, 119, 88, 110), inkwell=(55, 48, 125, 116, 108, 108))
PAPER = {'ruby', 'soot'}   # these two came with a paper border round them
def shift(a, b):   # where the masked twin sits compared with the bare one
    a, b = [cv2.cvtColor(np.asarray(i), cv2.COLOR_RGB2GRAY) for i in (a, b)]; o = cv2.ORB_create(4000); (p, d), (q, e) = o.detectAndCompute(a, None), o.detectAndCompute(b, None); m = cv2.BFMatcher(cv2.NORM_HAMMING, True).match(d, e)
    return cv2.estimateAffinePartial2D(np.float32([p[x.queryIdx].pt for x in m]), np.float32([q[x.trainIdx].pt for x in m]), ransacReprojThreshold=4)[0]
def cut(im, x, y, w, h, size, path): x = min(max(x, 0), im.width - w); y = min(max(y, 0), im.height - h); im.resize(size, Image.LANCZOS, box=(x, y, x + w, y + h)).save(path, quality=86, method=6)
if __name__ == '__main__':
    for f in OUT.glob('*.webp'): f.unlink()
    for n, (x, y, w, cx, cy, s) in G.items():
        a, b = [Image.open(D / f'{n}{e}.jpeg').convert('RGB') for e in ('', '_lie')]; M = shift(a, b); z = float(np.hypot(M[0, 0], M[0, 1])); x, y, w, cx, cy, s = [v * K for v in (x, y, w, cx, cy, s)]; h = w * 1.46
        cut(a, x, y, w, h, (480, 701), OUT / f'{n}.webp'); q = M @ [x, y, 1]; cut(b, q[0], q[1], w * z, h * z, (480, 701), OUT / f'{n}_lie.webp')
        cut(a, cx - s / 2, cy - s / 2, s, s, (240, 240), OUT / f'{n}_face.webp'); e = 30 if n in PAPER else 0; cut(a, e, e, a.width - 2 * e, a.height - 2 * e, (640, 934), OUT / f'{n}_full.webp'); print(n, 'twin moved', [round(float(v)) for v in M[:, 2]], 'scale', round(z, 3))
