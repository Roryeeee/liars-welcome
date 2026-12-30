// node year.js : picks 364 daily tables from pool/ and replaces only DAILY in tables.js.
// DAILY[weekday * 52 + week]: Mondays are gentle, Sundays are the hardest, and no room shape comes up two days running.
const fs = require('fs'), { CFG } = require('./gen.js'), C = require('./core.js'), r = C.rand(2027);
const pack = t => ({ r: t.shape.join('/'), g: t.G.map(g => '' + g.s + g.c + g.k + (g.lie ? 1 : '')).join(' '), p: t.pins, s: t.start, d: t.ifs });
const perms = [0, 1, 2, 3].flatMap(a => [0, 1, 2, 3].flatMap(b => [0, 1, 2, 3].flatMap(c => [0, 1, 2, 3].map(d => [a, b, c, d])))).filter(p => new Set(p).size === 4);
const face = t => perms.map(m => t.g.split(' ').map(x => '' + m[x[0]] + m[x[1]] + x[2] + (x[3] === '1' ? 1 : 0)).join(' ')).sort()[0] + t.r; // the same table in other suits counts as the same
const src = fs.readFileSync('tables.js', 'utf8'), [L, E] = new Function(src + ';return [LEVELS, ENDLESS]')(), used = new Set([...L, ...E].map(face));
const pool = {}; CFG.forEach((c, i) => { if (c[4]) return; for (const l of fs.readFileSync(`pool/${i}.txt`, 'utf8').trim().split('\n')) if (l.endsWith('}')) { const t = JSON.parse(l); if (t.G.length >= 8 && t.G.length <= 12) (pool[t.shape.join('/')] ??= []).push(pack(t)); } });
const BAND = [[4, 6], [6, 8], [8, 10], [10, 12], [12, 14], [14, 16], [17, 20]], D = Array(364), uses = {}; let last = '', before = '';
for (let w = 0; w < 52; w++) for (let d = 0; d < 7; d++) {
  const [lo, hi] = BAND[d], can = Object.keys(pool).filter(s => s !== last).map(s => [s, pool[s].filter(t => t.d >= lo && t.d <= hi && !used.has(face(t)))]).filter(x => x[1].length);
  if (!can.length) throw Error('ran out on weekday ' + d); // take the shape seen least on this weekday, then least overall
  const sc = ([s]) => (uses[d + s] || 0) * 3 + (uses[s] || 0) * .5 + (s === before ? 4 : 0) + r(); const [s, ts] = can.map(x => [sc(x), x]).sort((a, b) => a[0] - b[0])[0][1], t = ts[Math.floor(r() * ts.length)];
  D[d * 52 + w] = t; used.add(face(t)); uses[d + s] = (uses[d + s] || 0) + 1; uses[s] = (uses[s] || 0) + 1; before = last; last = s;
}
fs.writeFileSync('tables.js', src.replace(/var DAILY = \[[\s\S]*?\n\];/, () => `var DAILY = [\n${D.map(t => JSON.stringify(t)).join(',\n')}\n];`));
console.log(D.length, 'tables', new Set(D.map(face)).size, 'different'); BAND.forEach((_, d) => console.log('day', d, 'what-ifs', Math.min(...D.slice(d * 52, d * 52 + 52).map(t => t.d)), Math.max(...D.slice(d * 52, d * 52 + 52).map(t => t.d)))); Object.keys(pool).forEach(s => console.log(s, uses[s] || 0)); console.log('KB', fs.statSync('tables.js').size / 1024 | 0);
