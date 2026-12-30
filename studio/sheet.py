"""python sheet.py names...   paints the renders and puts them side by side on a dark ground"""
import sys, os; from PIL import Image; from finish import paint
L = [paint(f'out/{n}{x}.png', 330) for n in sys.argv[1:] for x in (('', '_lie') if len(sys.argv) < 5 else ('',))]
w, h = L[0].size; k = min(4 if len(L) > 6 else 6, len(L)); S = Image.new('RGBA', (w * k, h * -(-len(L) // k)), '#2b3440')
for j, i in enumerate(L): S.alpha_composite(i, (j % k * w, j // k * h))
S.convert('RGB').save('out/_sheet.png')
