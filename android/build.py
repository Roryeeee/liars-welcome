"""Packs the game into an Android app:  python android/build.py          (add  debug  to look inside it from this PC)
Needs Android Studio on Windows, or ANDROID_HOME and JAVA_HOME anywhere else (GitHub uses that). Then:  adb install -r android/out/LiarsWelcome.apk"""
import os, shutil, subprocess, sys, zipfile
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
import math
R = Path(__file__).resolve().parent; SRC = R.parent; OUT = R / 'out'; GAME = OUT / 'www'; DEBUG = 'debug' in sys.argv
WIN = os.name == 'nt'; EXE = '.exe' if WIN else ''
SDK = Path(os.environ['LOCALAPPDATA']) / 'Android/Sdk' if WIN else Path(os.environ['ANDROID_HOME']); JBR = Path('C:/Program Files/Android/Android Studio/jbr') if WIN else Path(os.environ['JAVA_HOME'])
T = SDK / 'build-tools/37.0.0'; JAR = SDK / 'platforms/android-37.0/android.jar'; ENV = {**os.environ, 'JAVA_HOME': str(JBR), 'PATH': str(JBR / 'bin') + os.pathsep + os.environ['PATH']}
VERSION = 13
def run(*a):
    r = subprocess.run([str(x) for x in a], env=ENV, capture_output=True, text=True)
    if r.returncode: sys.exit(f'{Path(str(a[0])).name} failed:\n{r.stdout}\n{r.stderr}')
    return r.stdout
def icon():   # the liar's card from the title: black, masked, with honest cards behind it
    n = 432; k = 4; N = n * k; c = N / 2; back = Image.new('RGB', (N, N), (122, 24, 48)); d = ImageDraw.Draw(back)
    for i in range(0, 20, 2): a, b = i * math.pi / 10, (i + 1) * math.pi / 10; d.polygon([(c, c), (c + 1200 * k * math.cos(a), c + 1200 * k * math.sin(a)), (c + 1200 * k * math.cos(b), c + 1200 * k * math.sin(b))], fill=(150, 34, 58))
    def bez(t):   # "x y" start, then cubic curves
        q = [float(v) for v in t.split()]; pts = [(q[0], q[1])]
        for m in range(2, len(q), 6):
            (x0, y0), (x1, y1, x2, y2, x3, y3) = pts[-1], q[m:m + 6]; pts += [((1-u)**3*x0 + 3*(1-u)**2*u*x1 + 3*(1-u)*u*u*x2 + u**3*x3, (1-u)**3*y0 + 3*(1-u)**2*u*y1 + 3*(1-u)*u*u*y2 + u**3*y3) for u in [v / 24 for v in range(1, 25)]]
        return pts
    front = Image.new('RGBA', (N, N))
    def put(layer, deg, dx, dy):
        layer = layer.rotate(deg, Image.BICUBIC); sh = Image.new('RGBA', layer.size); sh.putalpha(layer.getchannel('A').point(lambda v: v * 120 // 255)); sh = sh.filter(ImageFilter.GaussianBlur(5 * k))
        front.alpha_composite(ImageChops.offset(sh, round(dx * k), round((dy + 6) * k))); front.alpha_composite(ImageChops.offset(layer, round(dx * k), round(dy * k)))
    def blank(fill, edge, w):
        L = Image.new('RGBA', (N, N)); ImageDraw.Draw(L).rounded_rectangle([c - 74 * k, c - 104 * k, c + 74 * k, c + 104 * k], 17 * k, fill=fill, outline=edge, width=w * k); return L
    for deg, dx in ((17, -38), (-17, 38)): put(blank('#fff6e2', '#33241f', 3), deg, dx, 10)
    L = blank('#17111f', '#e6b04a', 6); D = ImageDraw.Draw(L); f = ImageFont.truetype(str(SRC / 'fonts/gloock.ttf'), 168 * k); D.text((c, c + 88 * k), 'R', font=f, fill='#ffcf6b', anchor='ms'); put(L, 0, 0, 10)
    M = Image.new('RGBA', (N, N)); D = ImageDraw.Draw(M); z = 3.05 * k; at = lambda pts: [(c + x * z, c + y * z) for x, y in pts]
    D_ = lambda t, fill, w: (D.polygon(at(bez(t)), fill=fill), D.line(at(bez(t)) + at(bez(t))[:2], fill='#ffd071', width=round(w * z), joint='curve'))
    D_('0 -6 8 -13 24 -14 31 -8 31 3 23 11 13 10 7 9 4 4 0 4 -4 4 -7 9 -13 10 -23 11 -31 3 -31 -8 -24 -14 -8 -13 0 -6', '#d11a2e', 2); D_('-22 -2 -17 -8 -10 -6 -8 -1 -12 4 -19 4 -22 -2', '#1a0509', 1.2); D_('22 -2 17 -8 10 -6 8 -1 12 4 19 4 22 -2', '#1a0509', 1.2); put(M, 0, 0, -78)
    Image.alpha_composite(back.convert('RGBA'), front).crop((72 * k, 72 * k, 360 * k, 360 * k)).resize((1024, 1024), Image.LANCZOS).convert('RGB').save(SRC / 'ios/icon.png')   # the iPhone icon
    back = back.resize((n, n), Image.LANCZOS); front = front.resize((n, n), Image.LANCZOS); back.save(R / 'res/drawable-nodpi/icon_back.png'); front.save(R / 'res/drawable-nodpi/icon_front.png'); Image.alpha_composite(back.convert('RGBA'), front).crop((72, 72, 360, 360)).save(OUT / 'icon_preview.png')
def gather():   # only the files the game needs
    for f in ('index.html', 'core.js', 'reason.js', 'art.js', 'tables.js', 'secrets.js', 'sound.js'): shutil.copy(SRC / f, GAME / f)
    shutil.copytree(SRC / 'cast', GAME / 'cast'); shutil.copytree(SRC / 'fonts', GAME / 'fonts')
shutil.rmtree(OUT, ignore_errors=True); (OUT / 'classes').mkdir(parents=True); GAME.mkdir(); gather(); icon()
run(T / f'aapt2{EXE}', 'compile', '--dir', R / 'res', '-o', OUT / 'res.zip')
run(T / f'aapt2{EXE}', 'link', '-o', OUT / 'raw.apk', '-I', JAR, '--manifest', R / 'AndroidManifest.xml', '-A', GAME, '--min-sdk-version', 30, '--target-sdk-version', 37, '--version-code', VERSION, '--version-name', f'1.{VERSION}', *(['--debug-mode'] if DEBUG else []), OUT / 'res.zip')
run(JBR / f'bin/javac{EXE}', '-source', 17, '-target', 17, '-Xlint:-options', '-classpath', JAR, '-d', OUT / 'classes', *R.glob('src/**/*.java'))
run(JBR / f'bin/java{EXE}', '-cp', T / 'lib/d8.jar', 'com.android.tools.r8.D8', '--release', '--min-api', 30, '--lib', JAR, '--output', OUT, *(OUT / 'classes').rglob('*.class'))
with zipfile.ZipFile(OUT / 'raw.apk', 'a', zipfile.ZIP_DEFLATED) as z: z.write(OUT / 'classes.dex', 'classes.dex')
run(T / f'zipalign{EXE}', '-f', '-P', 16, 4, OUT / 'raw.apk', OUT / 'aligned.apk')
# A test key, so the app is signed the same way on any computer. The lineage lets it update copies signed with this PC's old key.
# The Play Store needs a private key instead, which must never be put in this folder.
run(JBR / f'bin/java{EXE}', '-jar', T / 'lib/apksigner.jar', 'sign', '--v1-signing-enabled', 'false', '--v2-signing-enabled', 'false', '--lineage', R / 'test.lineage', '--rotation-min-sdk-version', 28, '--ks', R / 'test.keystore', '--ks-pass', 'pass:android', '--ks-key-alias', 'liars-test', '--out', OUT / 'LiarsWelcome.apk', OUT / 'aligned.apk')
print(run(JBR / f'bin/java{EXE}', '-jar', T / 'lib/apksigner.jar', 'verify', '--verbose', OUT / 'LiarsWelcome.apk').splitlines()[0])
for f in ('raw.apk', 'aligned.apk', 'res.zip', 'classes.dex', 'LiarsWelcome.apk.idsig'): (OUT / f).unlink(missing_ok=True)
shutil.rmtree(OUT / 'classes'); shutil.rmtree(GAME); print(OUT / 'LiarsWelcome.apk', round((OUT / 'LiarsWelcome.apk').stat().st_size / 1048576, 1), 'MB', 'debug' if DEBUG else '')
