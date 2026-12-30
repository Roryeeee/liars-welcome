// Every sound is made here: cards, wood, glasses and a small late-night band. Nothing is a plain beep.
(function (root) {
  function make(ac, out) {
    const master = ac.createGain(), comp = ac.createDynamicsCompressor(), fx = ac.createGain(), band = ac.createGain(), wet = ac.createGain(), room = ac.createConvolver();
    comp.threshold.value = -16; comp.ratio.value = 5; comp.attack.value = .004; comp.release.value = .18; master.gain.value = 1.15; master.connect(comp).connect(out);
    const noise = ac.createBuffer(1, ac.sampleRate, ac.sampleRate); { const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
    const ir = ac.createBuffer(2, Math.floor(ac.sampleRate * 1.3), ac.sampleRate); for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); let y = 0; for (let i = 0; i < d.length; i++) { const t = i / d.length; y += ((Math.random() * 2 - 1) - y) * (.55 - .4 * t); d[i] = y * Math.pow(1 - t, 3.2); } }
    room.buffer = ir; wet.gain.value = .32; wet.connect(room).connect(master); fx.gain.value = 2.1; fx.connect(master); fx.connect(wet); band.connect(master); band.connect(wet); band.gain.value = 0;
    const env = (g, t, v, a, d) => { g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(.0001, t + a + d); };
    function tone(to, t, f, v, d, a = .002, type = 'sine', f2) { const o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + d * .7); env(g, t, v, a, d); o.connect(g).connect(to); o.start(t); o.stop(t + a + d + .03); }
    function air(to, t, f, q, v, d, a = .003, f2, type = 'bandpass') { const s = ac.createBufferSource(), b = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = noise; s.loop = true; b.type = type; b.frequency.setValueAtTime(f, t); if (f2) b.frequency.exponentialRampToValueAtTime(f2, t + d); b.Q.value = q; env(g, t, v, a, d); s.connect(b).connect(g).connect(to); s.start(t, Math.random() * .7); s.stop(t + a + d + .03); }
    const now = () => ac.currentTime + .004, r = (a, b) => a + Math.random() * (b - a);
    const wood = (t, f, v) => { tone(fx, t, f, v, .075); tone(fx, t, f * 2.74, v * .35, .04); tone(fx, t, f * 5.2, v * .14, .022); air(fx, t, 2400, .7, v * .3, .018, .001); };
    const glass = (t, f, v) => { for (const [k, a, d] of [[1, 1, .85], [2.32, .5, .5], [4.25, .24, .26], [6.63, .1, .12]]) tone(fx, t, f * k * r(.998, 1.002), v * a, d, .001); air(fx, t, 6500, 1.2, v * .5, .012, .001); };
    const clinkAt = (t, step, v = .075) => { const f = 1180 * Math.pow(2, [0, 2, 4, 7, 9, 12, 14, 16, 19, 21][Math.min(step, 9)] / 12); glass(t, f, v); glass(t + .028, f * 1.19, v * .6); };
    const api = {
      tap: () => wood(now(), r(300, 325), .16),
      lift: () => { const t = now(); air(fx, t, 1500, .7, .16, .1, .012, 4200); wood(t, 520, .04); },
      set: () => { const t = now(); tone(fx, t, r(150, 165), .42, .1, .002, 'sine', 78); wood(t + .004, r(235, 260), .2); air(fx, t, 900, .6, .14, .05); },
      clink: (step, after = 0) => clinkAt(now() + after, step),
      sour: after => { const t = now() + after; tone(fx, t, 196, .1, .16, .01, 'triangle', 165); },
      no: () => { const t = now(); wood(t, 170, .26); wood(t + .09, 150, .2); },
      pour: (i, after) => { const t = now() + after; air(fx, t, 700, 3, .14, .22, .03, 1500 + i * 350); clinkAt(t + .2, 3 + i * 2, .085); },
      secret: () => { const t = now(); air(fx, t, 700, .8, .1, .5, .16, 2600); [0, 3, 7, 10, 14].forEach((s, i) => key(fx, t + .1 + i * .075, 62 + s, .07, 1.3)); },
      win: n => { const t = now(); for (let i = 0; i < n; i++) clinkAt(t + .3 + i * .055, i, .05); [50, 57, 62, 65, 69, 76].forEach((m, i) => key(fx, t + .34 + n * .055 + i * .018, m, .1, 1.9)); },
      note: () => { /* the band, below */ }
    };
    // ---- the band: bass, then brushes, then keys, then vibes, as the guests cheer up ----
    const hz = m => 440 * Math.pow(2, (m - 69) / 12);
    function key(to, t, m, v, d) { const c = ac.createOscillator(), x = ac.createOscillator(), xg = ac.createGain(), g = ac.createGain(), f = hz(m); c.frequency.value = f; x.frequency.value = f; xg.gain.setValueAtTime(f * 1.1, t); xg.gain.exponentialRampToValueAtTime(f * .08, t + d * .5); x.connect(xg).connect(c.frequency); env(g, t, v, .006, d); c.connect(g).connect(to); c.start(t); x.start(t); c.stop(t + d + .05); x.stop(t + d + .05); }
    const part = [0, 1, 2, 3].map(() => { const g = ac.createGain(); g.gain.value = 0; g.connect(band); return g; }), BEAT = 60 / 88;
    const BAR = [[38, [60, 65, 69, 76]], [43, [58, 62, 65, 69]], [40, [58, 62, 67, 74]], [45, [55, 61, 67, 70]], [38, [60, 65, 69, 76]], [46, [57, 62, 65, 69]], [40, [58, 62, 67, 74]], [45, [55, 61, 64, 70]]];
    const FIFTH = [7, 7, 6, 7, 7, 7, 6, 7], THIRD = [3, 3, 3, 4, 3, 4, 3, 4]; let beat = 0, next = 0, timer = 0, on = false;
    function bass(t, m, v) { const o = ac.createOscillator(), f = ac.createBiquadFilter(), g = ac.createGain(); o.type = 'triangle'; o.frequency.setValueAtTime(hz(m) * 1.02, t); o.frequency.exponentialRampToValueAtTime(hz(m), t + .04); f.type = 'lowpass'; f.frequency.setValueAtTime(900, t); f.frequency.exponentialRampToValueAtTime(420, t + .35); env(g, t, v, .008, .62); o.connect(f).connect(g).connect(part[0]); o.start(t); o.stop(t + .7); tone(part[0], t, hz(m), v * .5, .5, .006); air(part[0], t, 1100, 1, v * .12, .02); }
    function play(b, t) {
      const i = Math.floor(b / 4) % 8, q = b % 4, [root_, ch] = BAR[i], to = BAR[(i + 1) % 8][0], h = () => r(-.008, .008), off = t + BEAT * .64;
      bass(t + h(), [root_, root_ + THIRD[i], root_ + FIFTH[i], to + (Math.random() < .5 ? 1 : -1)][q], q ? .3 : .36);
      air(part[1], t + h(), 5200, .5, q % 2 ? .1 : .045, q % 2 ? .13 : .3, q % 2 ? .004 : .08); if (q % 2) air(part[1], off, 7000, .7, .035, .06);
      if (q === 0 || q === 2 && Math.random() < .45) ch.forEach((m, k) => key(part[2], (q ? off : t) + k * .008, m, .055, q ? .5 : 1.7));
      if (Math.random() < .5) key(part[3], (Math.random() < .5 ? t : off) + h(), ch[Math.floor(Math.random() * 4)] + 12, .05, 1.1);
    }
    function schedule(end) { while (next < end) { play(beat++, next); next += BEAT; } }
    const ease = (p, v, s) => { p.cancelScheduledValues(ac.currentTime); p.setTargetAtTime(v, ac.currentTime, s); };
    api.level = x => part.forEach((g, i) => ease(g.gain, i === 0 ? .75 + .25 * x : i === 1 ? Math.min(1, .3 + x) : i === 2 ? Math.max(0, Math.min(1, x * 1.8 - .25)) : Math.max(0, Math.min(1, x * 2.4 - 1.2)), .5));
    api.start = () => { if (on) return; on = true; beat = 0; next = ac.currentTime + .15; ease(band.gain, .42, .5); schedule(next + .5); timer = setInterval(() => { if (next < ac.currentTime) next = ac.currentTime + .05; schedule(ac.currentTime + 1.3); }, 350); };
    api.stop = () => { if (!on) return; on = false; clearInterval(timer); ease(band.gain, 0, .18); };
    api.test = secs => { band.gain.value = .42; next = .05; schedule(secs); };
    return api;
  }
  root.Sound = { make };
})(this);
