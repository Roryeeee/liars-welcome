"""The painted finish: flat brush dabs, crisp edges, deeper shadows and a thin ink line."""
import numpy as np, cv2; from PIL import Image
def dabs(im, r):
    g = im[..., :3].mean(-1); best = low = None; k = (r + 1, r + 1)
    for oy in (0, r):
        for ox in (0, r):
            a = (ox, oy); m = cv2.boxFilter(im, -1, k, anchor=a, borderType=cv2.BORDER_REPLICATE); l = cv2.boxFilter(g, -1, k, anchor=a, borderType=cv2.BORDER_REPLICATE); v = cv2.boxFilter(g * g, -1, k, anchor=a, borderType=cv2.BORDER_REPLICATE) - l * l
            if best is None: best, low = m, v
            else: w = v < low; best = np.where(w[..., None], m, best); low = np.where(w, v, low)
    return best
def paint(path, w, fine=170):
    im = np.asarray(Image.open(path).convert('RGBA')).astype(np.float32) / 255; W = im.shape[1]; al = im[..., 3:]; c = np.concatenate([im[..., :3] * al, al], -1)
    c = dabs(c, max(2, round(W / fine))); a = np.clip(c[..., 3:], 0, 1); rgb = np.clip(c[..., :3] / np.maximum(a, 1e-3), 0, 1)
    rgb = np.clip(rgb * 1.10, 0, 1); rgb = rgb + (rgb * rgb * (3 - 2 * rgb) - rgb) * .30; l = rgb.mean(-1, keepdims=True); rgb = np.clip(l + (rgb - l) * 1.16, 0, 1)
    b = cv2.GaussianBlur(rgb, (0, 0), W / 300); rgb = np.clip(rgb + (rgb - b) * .8, 0, 1)
    n = max(3, round(W / 90) | 1); big = cv2.GaussianBlur(cv2.dilate(a[..., 0], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))), (0, 0), W / 700)[..., None]
    out = np.concatenate([rgb * (a / np.maximum(big, 1e-3)) + np.array([.05, .03, .07]) * (1 - a / np.maximum(big, 1e-3)), big], -1); i = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), 'RGBA'); return i.resize((w, round(w * im.shape[0] / W)), Image.LANCZOS)
