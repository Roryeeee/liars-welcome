"""python cast.py    paints every full-size render and saves the pictures the game uses"""
import sys; from pathlib import Path; from finish import paint; from multiprocessing import Pool
R = Path(__file__).resolve().parent; O = R.parent / 'cast'; N = 'tallow general heron gulper moon briar grotte dolly hoot ram cobra bell marrow ruby soot inkwell'.split()
def one(x): paint(R / f'out/{x}.png', 400).save(O / f'{x}.webp', quality=82, method=6, alpha_quality=85); return (O / f'{x}.webp').stat().st_size
if __name__ == '__main__':
    O.mkdir(exist_ok=True)
    with Pool(6) as P: s = P.map(one, [n + m for n in N for m in ('', '_lie')])
    print(len(s), 'pictures', sum(s) // 1024, 'KB')
