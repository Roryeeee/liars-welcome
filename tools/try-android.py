"""Plays table 1 with a real drag on whatever Android phone (real or virtual) is plugged in, checks progress is saved, and takes pictures.
It clears the game's progress first, so it refuses to run on a real phone.   python tools/try-android.py LiarsWelcome.apk pictures"""
import re, subprocess, sys, time
from pathlib import Path
APP = 'com.liarswelcome.game'; apk, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
def adb(*a, raw=False, check=True):
    r = subprocess.run(['adb', *a], capture_output=True, timeout=180)
    if check and r.returncode: raise SystemExit(f'adb {a} failed: {r.stderr.decode(errors="replace")}{r.stdout.decode(errors="replace")[-800:]}')
    return r.stdout if raw else r.stdout.decode(errors='replace')
def picture(name): (out / f'{name}.png').write_bytes(adb('exec-out', 'screencap', '-p', raw=True))
def on_screen():   # every text and spoken label, with where it is
    adb('shell', 'uiautomator', 'dump', '/sdcard/w.xml', check=False); xml = adb('shell', 'cat', '/sdcard/w.xml', check=False); got = []
    for node in re.findall(r'<node [^>]*>', xml):
        b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', node)
        for k in ('text', 'content-desc'):
            t = re.search(rf' {k}="([^"]+)"', node)
            if t and b: got.append((t[1], tuple(map(int, b.groups()))))
    return got
def find(text, seconds=60):
    end = time.time() + seconds
    while time.time() < end:
        for t, b in on_screen():
            if t.startswith(text): return b
        time.sleep(1)
    picture('stuck'); raise SystemExit(f'never saw "{text}". On screen: {[t for t, _ in on_screen()]}')
mid = lambda b: (str((b[0] + b[2]) // 2), str((b[1] + b[3]) // 2))
def press(text, then):   # a slow phone can miss a tap
    for _ in range(4):
        adb('shell', 'input', 'tap', *mid(find(text))); end = time.time() + 12
        while time.time() < end:
            if any(t.startswith(then) for t, _ in on_screen()): return
            time.sleep(1)
    picture('stuck'); raise SystemExit(f'pressed "{text}" four times but never saw "{then}"')
def launch():
    for _ in range(5):
        if 'Status: ok' in adb('shell', 'am', 'start', '-W', '-n', f'{APP}/.MainActivity', check=False): return
        time.sleep(5)
if adb('shell', 'getprop', 'ro.kernel.qemu').strip() != '1' and adb('shell', 'getprop', 'ro.boot.qemu').strip() != '1': raise SystemExit('this is a real phone: stopping, so nobody loses their progress')
adb('install', '-r', apk); adb('shell', 'pm', 'clear', APP); adb('logcat', '-c')
launch(); find('Play', 120); time.sleep(3); picture('1-home')
press('Play', 'This is'); time.sleep(1); picture('2-guide'); press('Next', 'Their cards'); press('Next', 'Only 1'); time.sleep(1); picture('3-your-turn')
for _ in range(4):
    adb('shell', 'input', 'swipe', *mid(find('Seat 2')), *mid(find('Seat 3')), '900'); time.sleep(4)   # table 1 is one swap away
    if any(t.startswith('Next table') for t, _ in on_screen()): break
else: picture('stuck'); raise SystemExit(f'table 1 was not solved: {[t for t, _ in on_screen()]}')
time.sleep(2); picture('4-solved')
adb('shell', 'am', 'force-stop', APP); launch(); find('Play table 2'); picture('5-saved'); print('progress is still there after closing the app')
crash = adb('logcat', '-d', '-b', 'crash'); errors = [l for l in adb('logcat', '-d').splitlines() if 'chromium' in l and 'CONSOLE' in l and 'Uncaught' in l]
if APP in crash or errors: raise SystemExit(f'the app reported errors:\n{crash}\n' + '\n'.join(errors))
print('solved table 1 with a real drag')
