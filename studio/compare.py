"""Old Duke, new Duke and new liar side by side, then at real card size in colour and grey, then as a black shape."""
from PIL import Image, ImageDraw, ImageFont
H = 900; f = lambda s: ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf', s); old = Image.open('../cast/gulper.webp').convert('RGBA'); k = Image.new('RGBA', old.size, '#26413f'); k.alpha_composite(old); W = 616
new, lie = [Image.open(f'out/duke_big{x}.png').convert('RGBA').resize((W, H), Image.LANCZOS) for x in ('', '_lie')]; k = k.resize((W, round(W * k.height / k.width)), Image.LANCZOS); o = Image.new('RGBA', (W, H), '#26413f'); o.alpha_composite(k.crop((0, 0, W, min(H, k.height))), (0, max(0, H - k.height)))
s = Image.new('RGBA', (W * 3 + 100, H + 330), '#15121a'); d = ImageDraw.Draw(s)
for i, (im, t) in enumerate(((o, 'Before'), (new, 'After'), (lie, 'After, lying'))): x = 25 + i * (W + 25); s.alpha_composite(im, (x, 65)); d.text((x, 14), t, font=f(34), fill='#e9dcc0')
y = H + 95; c = Image.open('out/duke_big_cut.png').resize((136, 199)); sh = Image.new('RGBA', c.size, '#cfc6b0'); b = Image.new('RGBA', c.size, '#0c0a0e'); b.putalpha(c.getchannel('A')); sh.alpha_composite(b)
for i, (im, t) in enumerate(((o, 'before'), (new, 'after'), (lie, 'lying'), (new.convert('L').convert('RGBA'), 'in grey'), (sh, 'shape only'))): x = 25 + i * 190; s.alpha_composite(im.resize((136, 199), Image.LANCZOS), (x, y)); d.text((x + 145 - 145, y + 201), t, font=f(18), fill='#a89c88')
d.text((1010, y + 60), 'At phone card size', font=f(34), fill='#e9dcc0'); s.convert('RGB').save('../duke_before_after.png')
