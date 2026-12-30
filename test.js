// node test.js <LEVELS|DAILY|ENDLESS> <part> <parts> : each table is solvable by reasoning, has one answer by brute force, and hints cover every seat
const C = require('./core.js'), { reason } = require('./reason.js'), fs = require('fs'), [, , set, p = 0, of = 1] = process.argv;
const T = new Function(fs.readFileSync('tables.js', 'utf8') + `;return ${set}`)(); let ok = 0; const seen = new Set();
T.forEach((t, i) => {
  const key = t.g + t.r + t.p; if (seen.has(key)) throw Error(`${set} ${i} is a repeat`); seen.add(key); if (i % of != p) return;
  const G = t.g.split(' ').map(x => ({ s: +x[0], c: +x[1], k: +x[2], lie: x[3] === '1', w: +x[4] || 0 })), R = C.room(t.r.split('/')), n = G.length, bad = m => { throw Error(`${set} ${i + 1}: ${m}`); };
  if (R.cells.length !== n || t.s.slice().sort((a, b) => a - b).some((v, j) => v !== j)) bad('seats broken'); if (t.p.some(q => t.s[q] !== q)) bad('locked guest moved'); if (C.joy(R, G, t.s) === n) bad('starts solved'); for (const w of new Set(G.map(g => g.w).filter(Boolean))) if (G.filter(g => g.w === w).length !== 2) bad('broken couple');
  const v = reason(R, G, t.p); if (!v.ok) bad('cannot be reasoned out'); if (new Set(v.order.map(o => o.seat)).size !== n - t.p.length) bad('hints miss a seat'); if (v.order.some(o => v.typeOf[o.seat] !== o.type)) bad('hint is wrong');
  const b = C.solve(R, G, Object.fromEntries(t.p.map(q => [q, q])), 3, 2e7); if (!b.full || b.found !== 1) bad('answers: ' + b.found); ok++;
});
console.log(set, 'part', p, ok, 'tables ok');
