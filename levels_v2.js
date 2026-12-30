// node levels_v2.js : picks the 30 levels from pool/ and replaces only LEVELS in tables.js. Daily and endless tables stay as they are.
const fs = require('fs'), { CFG } = require('./gen.js'), C = require('./core.js'), { reason } = require('./reason.js');
const pool = CFG.map((_, i) => fs.readFileSync(`pool/${i}.txt`, 'utf8').trim().split('\n').filter(l => l.endsWith('}')).map(JSON.parse));
const none = t => t.G.some(g => !g.k), calm = t => !none(t), has = t => t.G.some(g => !g.k && !g.lie);
// [kind of room, what-ifs wanted, extra wish]
const PLAN = [[0, 0, calm], [1, 0, calm], [2, 0, calm], [4, 0, calm], [25, 0, has], [3, 0], [4, 1], [3, 1], [5, 2], [6, 2], [6, 3], [7, 4], [7, 5], [9, 6], [27, 8],
  [16, 0, calm], [17, 2], [18, 4], [19, 5], [17, 6], [20, 6], [21, 7], [18, 8], [22, 9], [20, 10], [21, 11], [23, 12], [22, 13], [23, 15], [24, 18]];
const pack = t => ({ r: t.shape.join('/'), g: t.G.map(g => '' + g.s + g.c + g.k + (g.lie ? 1 : g.w ? 0 : '') + (g.w || '')).join(' '), p: t.pins, s: t.start, d: t.ifs }), key = t => t.g + t.r + t.p;
const src = fs.readFileSync('tables.js', 'utf8'), [D, E] = new Function(src + ';return [DAILY, ENDLESS]')(), used = new Set([...D, ...E].map(key));
const levels = PLAN.map(([c, want, wish]) => { let b = null, bs = 1e9; for (const t of pool[c]) { if (wish && !wish(t) || used.has(key(pack(t)))) continue; const q = Math.abs(t.ifs - want) * 100 + Math.abs(t.rate - want * 5); if (q < bs) { b = t; bs = q; } } used.add(key(pack(b))); return b; });
fs.writeFileSync('tables.js', src.replace(/var LEVELS = \[[\s\S]*?\n\];/, () => `var LEVELS = [\n${levels.map(t => JSON.stringify(pack(t))).join(',\n')}\n];`));
levels.forEach((t, i) => console.log(i + 1, 'guests', t.G.length, 'liars', t.G.filter(g => g.lie).length, 'suits', new Set(t.G.map(g => g.s)).size, 'couples', t.G.filter(g => g.w).length / 2, 'locks', t.pins.length, 'whatifs', t.ifs, 'rate', t.rate));
