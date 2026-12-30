// Liars Welcome: the rules only, no drawing.
// A guest: { s: own suit 0-3, c: suit they talk about, k: how many of it sit beside them, lie: true if they must be WRONG }
// w: couple number, if any. The two guests with the same number must also sit side by side.
// seats[i] = guest index. A guest is happy when (claim is true) !== lie.
(function (root) {
  function rand(seed) { return () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function mix(a, r) { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
  // shape: rows of '#' (seat) and '.' (gap)
  function room(shape) {
    const cells = [], at = {}; shape.forEach((row, y) => [...row].forEach((ch, x) => { if (ch === '#') { at[x + ',' + y] = cells.length; cells.push({ x, y }); } }));
    const near = cells.map(p => [[0, -1], [-1, 0], [1, 0], [0, 1]].map(d => at[(p.x + d[0]) + ',' + (p.y + d[1])]).filter(i => i !== undefined));
    return { cells, near, w: shape[0].length, h: shape.length };
  }
  const count = (R, G, seats, i, c) => R.near[i].reduce((n, j) => n + (G[seats[j]].s === c), 0);
  const wed = (R, G, seats, i) => { const w = G[seats[i]].w; return !w || R.near[i].some(j => G[seats[j]].w === w); };
  const happy = (R, G, seats, i) => { const g = G[seats[i]]; return (count(R, G, seats, i, g.c) === g.k) !== !!g.lie && wed(R, G, seats, i); };
  const joy = (R, G, seats) => seats.reduce((n, _, i) => n + happy(R, G, seats, i), 0);

  // Counts different answers (guests that look the same are swappable). Stops at cap answers or maxNodes.
  function solve(R, G, pins = {}, cap = 100, maxNodes = 3e5) {
    const n = G.length, key = g => [g.s, g.c, g.k, +!!g.lie, g.w || 0].join(), types = {}, seats = Array(n).fill(-1); let nodes = 0, found = 0, first = null, full = true;
    const pinned = new Set(Object.values(pins)); G.forEach((g, i) => { if (!pinned.has(i)) (types[key(g)] = types[key(g)] || []).push(i); }); const T = Object.values(types);
    const ok = i => { const g = G[seats[i]]; let have = 0, open = 0; for (const j of R.near[i]) { if (seats[j] < 0) open++; else if (G[seats[j]].s === g.c) have++; } if (g.w && !open && !R.near[i].some(j => G[seats[j]].w === g.w)) return false; return g.lie ? open > 0 || have !== g.k : have <= g.k && have + open >= g.k; };
    for (const p in pins) seats[p] = pins[p];
    (function go(i) {
      if (found >= cap || nodes > maxNodes) { full = false; return; }
      while (i < n && pins[i] !== undefined) i++;
      if (i === n) { for (let j = 0; j < n; j++) if (!ok(j)) return; found++; first = first || seats.slice(); return; }
      for (const t of T) if (t.length) { nodes++; seats[i] = t.pop(); if (ok(i) && R.near[i].every(j => seats[j] < 0 || ok(j))) go(i + 1); t.push(seats[i]); seats[i] = -1; if (!full) return; }
    })(0);
    return { found, first, full };
  }
  // o: { shape, suits, liars, pins, tries }  Picks the candidate with the fewest answers.
  function make(o, seed) {
    const r = rand(seed), R = room(o.shape), n = R.cells.length; let best = null;
    for (let t = 0; t < (o.tries || 40); t++) {
      const suits = mix(Array.from({ length: n }, (_, i) => i % o.suits), r), G = suits.map(s => ({ s })), id = suits.map((_, i) => i), liars = new Set(mix(id, r).slice(0, o.liars));
      G.forEach((g, i) => { const real = c => count(R, G, id, i, c); g.c = Math.floor(r() * o.suits); if (r() < .6 && !real(g.c)) g.c = G[R.near[i][Math.floor(r() * R.near[i].length)]].s; const k = real(g.c);
        if (liars.has(i)) { g.lie = true; const w = [0, 1, 2].filter(v => v !== k && v <= R.near[i].length); g.k = w[Math.floor(r() * w.length)]; } else g.k = k; });
      const pins = {}; mix(id, r).slice(0, o.pins || 0).forEach(i => { pins[i] = i; });
      const S = solve(R, G, pins, best ? best.found + 1 : 400, o.nodes || 60000); if (!S.full && best) continue;
      if (!best || S.found < best.found) best = { G, pins, found: S.found, full: S.full };
    }
    const { G, pins } = best, free = G.map((_, i) => i).filter(i => pins[i] === undefined); let start = null, low = 1e9;
    for (let t = 0; t < 60; t++) { const m = mix(free, r), seats = G.map((_, i) => i); free.forEach((f, i) => { seats[f] = m[i]; }); const j = joy(R, G, seats); if (j < low) { low = j; start = seats; } }
    return { shape: o.shape, G, pins: Object.keys(pins).map(Number), start, answers: best.found, exact: best.full };
  }
  const api = { room, wed, happy, joy, count, solve, make, rand, mix };
  if (typeof module !== 'undefined') module.exports = api; else root.Core = api;
})(this);
