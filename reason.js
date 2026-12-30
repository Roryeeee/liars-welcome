// Solves a table the way a careful person would, without guessing, and remembers the order things became certain.
// Used to prove tables are fair, to rate them, and to give hints that explain themselves.
(function (root) {
  const keyOf = g => [g.s, g.c, g.k, +!!g.lie, g.w || 0].join();
  function setup(R, G, pins) {
    const types = [], idx = {}, typeOf = G.map(g => { const k = keyOf(g); if (idx[k] === undefined) { idx[k] = types.length; types.push({ s: g.s, c: g.c, k: g.k, lie: !!g.lie, w: g.w || 0, n: 0 }); } types[idx[k]].n++; return idx[k]; });
    types.forEach((t, i) => { t.mate = t.w ? types.findIndex((q, j) => j !== i && q.w === t.w) : -1; });
    const suits = [0, 0, 0, 0], mask = [0, 0, 0, 0]; types.forEach((t, i) => { suits[t.s] += t.n; mask[t.s] |= 1 << i; });
    const all = (1 << types.length) - 1, dom = G.map(() => all); pins.forEach(i => { dom[i] = 1 << typeOf[i]; });
    return { R, types, typeOf, suits, mask, dom, n: G.length };
  }
  const one = m => (m & (m - 1)) === 0;
  // Simple steps only. Returns the number of passes, or -1 if the seating is impossible.
  function simple(S, dom, log) {
    const { R, types, suits, mask, n } = S; let pass = 0, changed = true;
    while (changed) {
      changed = false; pass++;
      for (let i = 0; i < n; i++) for (let t = 0; t < types.length; t++) { // could this guest be happy here?
        if (!(dom[i] >> t & 1)) continue; const T = types[t], m = mask[T.c]; let lo = 0, hi = 0;
        for (const j of R.near[i]) { if (dom[j] & m) hi++; if (!(dom[j] & ~m)) lo++; }
        hi = Math.min(hi, suits[T.c] - (T.s === T.c)); if (T.lie ? lo === T.k && hi === T.k : lo > T.k || hi < T.k) { dom[i] &= ~(1 << t); changed = true; if (!dom[i]) return -1; if (log && one(dom[i])) log.push({ seat: i, how: 'seat' }); }
      }
      for (let t = 0; t < types.length; t++) if (types[t].mate >= 0) { // couples: wherever one sits, the other must fit beside them
        const b = 1 << t, m = 1 << types[t].mate; for (let i = 0; i < n; i++) {
          if (dom[i] & b && !R.near[i].some(j => dom[j] & m)) { dom[i] &= ~b; changed = true; if (!dom[i]) return -1; if (log && one(dom[i])) log.push({ seat: i, how: 'seat' }); }
          if (dom[i] === b) for (let j = 0; j < n; j++) if (dom[j] & m && !R.near[i].includes(j)) { dom[j] &= ~m; changed = true; if (!dom[j]) return -1; if (log && one(dom[j])) log.push({ seat: j, how: 'seat' }); }
        }
      }
      for (let t = 0; t < types.length; t++) {
        const b = 1 << t; let sure = 0, may = 0; for (let i = 0; i < n; i++) { if (dom[i] & b) { may++; if (dom[i] === b) sure++; } }
        if (sure > types[t].n || may < types[t].n) return -1;
        if (sure === types[t].n && may > sure) { for (let i = 0; i < n; i++) if (dom[i] & b && dom[i] !== b) { dom[i] &= ~b; changed = true; if (log && one(dom[i])) log.push({ seat: i, how: 'seat' }); } }
        else if (may === types[t].n && sure < may) for (let i = 0; i < n; i++) if (dom[i] & b && dom[i] !== b) { dom[i] = b; changed = true; if (log) log.push({ seat: i, how: 'guest' }); }
      }
    }
    return pass;
  }
  // Full solve. "what if" steps: seat a guest, follow the simple steps, and rule it out if somebody ends up unhappy.
  function reason(R, G, pins, maxIf = 60) {
    const S = setup(R, G, pins), dom = S.dom, log = []; let pass = simple(S, dom, log), ifs = 0, rate = Math.max(0, pass);
    if (pass < 0) return { ok: false, left: 999, rate: 0, ifs: 0 };
    while (dom.some(d => !one(d)) && ifs < maxIf) {
      let hit = false;
      const seats = dom.map((_, i) => i).filter(i => !one(dom[i])).sort((a, b) => bits(dom[a]) - bits(dom[b]));
      find: for (const i of seats) for (let t = 0; t < S.types.length; t++) if (dom[i] >> t & 1) {
        const d = dom.slice(); d[i] = 1 << t; if (simple(S, d) < 0) { dom[i] &= ~(1 << t); ifs++; hit = true; const from = log.length; if (one(dom[i])) log.push({ seat: i, how: 'seat' }); const p = simple(S, dom, log); if (p < 0) return { ok: false, left: 999, rate: 0, ifs }; rate += p; for (let q = from; q < log.length; q++) log[q].deep = true; break find; }
      }
      if (!hit) break;
    }
    const left = dom.reduce((n, d) => n + bits(d) - 1, 0);
    return { ok: left === 0, left, ifs, rate: rate + ifs * 4, order: log.map(l => ({ ...l, type: Math.log2(dom[l.seat]) })), typeOf: S.typeOf, dom };
  }
  function bits(x) { let n = 0; while (x) { x &= x - 1; n++; } return n; }
  const api = { reason, keyOf };
  if (typeof module !== 'undefined') module.exports = api; else root.Reason = api;
})(this);
