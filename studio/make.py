"""blender -b -P make.py -- <guest names>      sculpts each guest and renders them plain and masked into out/"""
import sys, os, time; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import kit, guests
a = sys.argv[sys.argv.index('--') + 1:]; fast = 'fast' in a
for n in [x for x in a if x != 'fast']:
    t = time.time(); kit.setup(*((330, 436, 48) if fast else (620, 819, 96))); b, mask = getattr(guests, n)(); print('SCULPTED', n, round(time.time() - t, 1), flush=True); kit.shoot(b, f'{D}/out/{n}.png'); m = time.time() - t; mask(b); kit.shoot(b, f'{D}/out/{n}_lie.png'); print('DONE', n, round(m, 1), round(time.time() - t, 1), flush=True)
