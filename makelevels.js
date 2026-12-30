// node makelevels.js <n>  -> best of several seeds for level n, plus how hard a swap-anything robot finds it
const C = require('./core.js'), P = require('./plan.js'), n = +process.argv[2], o = { ...P[n], tries: 60 };
const t0 = Date.now(); let best = null;
for (let s = 1; s < 400 && Date.now() - t0 < 14000; s++) { const L = C.make(o, n * 1000 + s); if (!L.exact || L.answers < 1) continue; const free = L.G.length - L.pins.length; const sc = L.answers + (C.joy(C.room(L.shape), L.G, L.start) > L.G.length * .5 ? 50 : 0) + (free < 2 ? 99 : 0); if (!best || sc < best.sc) best = { sc, L, s }; if (sc === 1) break; }
const L = best.L, R = C.room(L.shape), r = C.rand(7), pins = new Set(L.pins), free = L.G.map((_, i) => i).filter(i => !pins.has(i)); let swaps = [];
for (let run = 0; run < 40; run++) { let q = L.start.slice(), c = 0; while (C.joy(R, L.G, q) < q.length && c < 4000) { // greedy swaps, random kick when stuck
  const now = C.joy(R, L.G, q); let b = [], m = now; for (const i of free) for (const j of free) if (i < j) { [q[i], q[j]] = [q[j], q[i]]; const v = C.joy(R, L.G, q); [q[i], q[j]] = [q[j], q[i]]; if (v > m) { m = v; b = [[i, j]]; } else if (v === m && v > now) b.push([i, j]); }
  const p = b.length ? b[Math.floor(r() * b.length)] : [free[Math.floor(r() * free.length)], free[Math.floor(r() * free.length)]]; [q[p[0]], q[p[1]]] = [q[p[1]], q[p[0]]]; c++; } swaps.push(c); }
swaps.sort((a, b) => a - b);
console.error('level', String(n + 1).padStart(2), 'guests', L.G.length, 'liars', L.G.filter(g => g.lie).length, 'pinned', L.pins.length, 'answers', L.answers, 'start happy', C.joy(R, L.G, L.start), 'robot swaps median', swaps[20], 'worst', swaps[39]);
const sol = C.solve(R, L.G, Object.fromEntries(L.pins.map(i => [i, i])), 1, 1e7).first; if (C.joy(R, L.G, sol) !== sol.length) throw Error('bad answer');
console.log(JSON.stringify({ shape: L.shape, G: L.G, pins: L.pins, start: L.start, sol }));
