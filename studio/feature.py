"""Puts a rendered guest in the ballroom and gives both the painted finish. python feature.py render.png out.png width"""
import sys, numpy as np; from PIL import Image; from finish import paint; from ballroom import room
src, dst, w = sys.argv[1], sys.argv[2], int(sys.argv[3]); p = paint(src, w, 520 if w > 900 else 330); p.save(dst.replace('.png', '_cut.png')); a = np.asarray(p).astype(np.float32) / 255; r = room(*p.size)[..., ::-1]; y = np.linspace(0, 1, p.size[1])[:, None, None]
o = r * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]; o = o * (1 - .45 * np.clip((y - .72) / .28, 0, 1)); g = np.random.default_rng(1).normal(0, .012, o.shape[:2])[..., None]; Image.fromarray((np.clip(o + g, 0, 1) * 255).astype(np.uint8)).save(dst)
