// node gen.js <config> <seconds> : makes fair tables for one kind of room. Prints one JSON table per line.
const C = require('./core.js'), { reason } = require('./reason.js');
const S = { row3: ['###'], sq2: ['##', '##'], r23: ['###', '###'], plus: ['.#.', '###', '.#.'], ring: ['###', '#.#', '###'], sq3: ['###', '###', '###'], L: ['##.', '##.', '###', '.##'], H: ['#.#', '###', '###', '#.#'], z: ['###.', '####', '.###'], r34: ['###', '###', '###', '###'], r44: ['####', '####', '####', '####'], bow: ['##.##', '.###.', '##.##'].map(r => r.slice(0, 5)) };
Object.assign(S, { steps: ['##..', '###.', '.###', '..##'], cross: ['.##.', '####', '####', '.##.'], hall: ['####', '#..#', '####'], tee: ['###', '###', '.#.', '.#.'], cup: ['#.#', '#.#', '###', '###'] });
const CFG = [['row3', 2, 0, 0], ['sq2', 2, 0, 1], ['sq2', 2, 1, 1], ['r23', 2, 1, 1], ['plus', 3, 1, 2], ['r23', 3, 2, 1], ['ring', 3, 2, 2], ['sq3', 3, 2, 2], ['L', 3, 2, 1], ['sq3', 3, 3, 2], ['H', 3, 3, 1], ['z', 4, 3, 1], ['sq3', 4, 4, 2], ['r34', 3, 4, 3], ['r34', 4, 4, 3], ['r44', 4, 5, 5],
  // the fifth number is couples
  ['r23', 2, 1, 1, 1], ['ring', 3, 2, 2, 1], ['sq3', 3, 2, 2, 1], ['L', 3, 2, 1, 1], ['sq3', 3, 3, 2, 2], ['H', 3, 3, 2, 2], ['z', 4, 3, 2, 2], ['r34', 4, 4, 3, 2], ['r44', 4, 5, 5, 3], ['r23', 2, 1, 2], ['plus', 3, 1, 2, 1], ['r34', 4, 4, 4],
  // rooms for the year of daily tables
  ['L', 3, 2, 2], ['H', 3, 2, 2], ['steps', 3, 2, 2], ['hall', 3, 2, 2], ['cross', 4, 3, 3], ['tee', 3, 2, 2], ['cup', 3, 3, 2], ['z', 3, 2, 2]];
if (require.main === module) {
  const id = +process.argv[2], secs = +process.argv[3], [sh, suits, liars, pinN, pairs = 0] = CFG[id], shape = S[sh], R = C.room(shape), n = R.cells.length, r = C.rand(id * 1e6 + 17), pick = a => a[Math.floor(r() * a.length)], seen = new Set(), end = Date.now() + secs * 1000; let out = 0;
  while (Date.now() < end && out < 260) {
    const G = C.mix(Array.from({ length: n }, (_, i) => ({ s: i % suits })), r), id0 = G.map((_, i) => i); C.mix(id0, r).slice(0, liars).forEach(i => { G[i].lie = true; }); const pins = C.mix(id0, r).slice(0, pinN).sort((a, b) => a - b);
    const talk = i => { const g = G[i], c = r() < .75 ? G[pick(R.near[i])].s : Math.floor(r() * suits), k = C.count(R, G, id0, i, c); if (k > 3) return talk(i); if (g.lie) { const w = [0, 1, 2, 3].filter(v => v !== k && v <= R.near[i].length && !(v === 0 && r() < .5)); if (!w.length) return talk(i); return { c, k: pick(w) }; } return { c, k }; };
    G.forEach((g, i) => Object.assign(g, talk(i)));
    for (let w = 1, t = 0; w <= pairs && t < 200; t++) { const a = Math.floor(r() * n), b = pick(R.near[a]); if (G[a].w || G[b].w || pins.includes(a) && pins.includes(b)) continue; G[a].w = G[b].w = w++; }
    const twins = () => G.some((g, i) => g.w && G.some((h, j) => j > i && h.w === g.w && h.s === g.s && h.c === g.c && h.k === g.k && !h.lie === !g.lie)); if (G.filter(g => g.w).length !== pairs * 2 || twins()) continue;
    let v = reason(R, G, pins); // nudge one guest's words at a time until everything can be worked out
    for (let t = 0; t < 70 && !v.ok && Date.now() < end; t++) { const i = Math.floor(r() * n), old = { c: G[i].c, k: G[i].k }; Object.assign(G[i], talk(i)); const w = twins() ? { left: 1e9 } : reason(R, G, pins); if (w.left <= v.left) v = w; else Object.assign(G[i], old); }
    if (!v.ok) continue; const key = JSON.stringify([G, pins]); if (seen.has(key)) continue; seen.add(key);
    const free = id0.filter(i => !pins.includes(i)); let start = null, low = 1e9; for (let t = 0; t < 40; t++) { const m = C.mix(free, r), q = id0.slice(); free.forEach((f, i) => { q[f] = m[i]; }); const j = C.joy(R, G, q); if (j < low) { low = j; start = q; } }
    if (low > n * .45) continue;
    const B = C.solve(R, G, Object.fromEntries(pins.map(i => [i, i])), 3, 3e6); if (!B.full && B.found < 2) continue; if (B.found !== 1) throw Error('solver and brute force disagree: ' + B.found);
    out++; console.log(JSON.stringify({ shape, G, pins, start, rate: v.rate, ifs: v.ifs, cfg: id }));
  }
}
module.exports = { CFG };
