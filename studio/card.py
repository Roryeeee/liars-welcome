"""The finished picture: painted Duke on a backdrop of torn paper shapes in his own colours. python card.py render out.png [width]"""
import sys, numpy as np, cv2; from PIL import Image, ImageDraw; from finish import paint
def torn(d, pts, col, g, k): 
    out = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n = max(2, int(np.hypot(b[0] - a[0], b[1] - a[1]) / (k * 1.4)))
        for t in np.linspace(0, 1, n, endpoint=False): j = g.normal(0, k * .16, 2); out.append((a[0] + (b[0] - a[0]) * t + j[0], a[1] + (b[1] - a[1]) * t + j[1]))
    d.polygon(out, fill=col)
def backdrop(W, H):
    g = np.random.default_rng(3); im = Image.new('RGB', (W, H), '#1d3a3c'); d = ImageDraw.Draw(im); P = lambda *q: [(x * W, y * H) for x, y in q]; k = W / 40
    torn(d, P((-.1, -.1), (.62, -.1), (.40, .34), (.72, .62), (-.1, .95)), '#2f6460', g, k); torn(d, P((.78, -.1), (1.1, -.1), (1.1, .50), (.88, .36)), '#142a2f', g, k)
    torn(d, P((-.1, .02), (.20, -.08), (.44, .10), (.40, .30), (.20, .42), (-.1, .36)), '#c98a3a', g, k); torn(d, P((.02, .06), (.20, .0), (.35, .12), (.32, .27), (.17, .34), (.0, .28)), '#e9b85c', g, k); torn(d, P((-.1, .74), (.3, .60), (1.1, .78), (1.1, 1.1), (-.1, 1.1)), '#1c1522', g, k)
    a = np.asarray(im).astype(np.float32); n = cv2.resize(g.normal(0, 1, (H // 6, W // 6)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) + g.normal(0, .7, (H, W)); y, x = np.mgrid[0:H, 0:W]; v = 1 - .38 * np.clip(np.hypot(x / W - .5, (y / H - .42) * 1.1) * 1.4 - .35, 0, 1); return Image.fromarray(np.clip(a * v[..., None] + n[..., None] * 3.5, 0, 255).astype(np.uint8)).convert('RGBA')
if __name__ == '__main__':
    w = int(sys.argv[3]) if len(sys.argv) > 3 else 620; p = paint(sys.argv[1], w, 250); b = backdrop(*p.size); p.save(sys.argv[2].replace('.png', '_cut.png')); b.alpha_composite(p); b.convert('RGB').save(sys.argv[2])
