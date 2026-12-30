// node assemble.js : picks tables from pool/ and writes tables.js
const fs = require('fs'), { CFG } = require('./gen.js'), used = new Set();
const pool = CFG.map((_, i) => fs.readFileSync(`pool/${i}.txt`, 'utf8').trim().split('\n').filter(l => l.endsWith('}')).map(JSON.parse));
const PLAN = [[0, 0], [1, 0], [2, 0], [4, 0], [3, 1], [3, 3], [4, 2], [5, 3], [6, 2], [7, 3], [5, 6], [6, 5], [7, 6], [9, 6], [14, 5],
  [5, 5], [6, 7], [8, 7], [12, 6], [10, 7], [7, 9], [9, 9], [8, 11], [12, 10], [6, 13], [9, 12], [13, 14], [11, 15], [14, 17], [15, 19]];
const id = t => JSON.stringify([t.G, t.pins]);
function take(cfg, want) { let b = null; for (const t of pool[cfg]) if (!used.has(id(t)) && (!b || Math.abs(t.ifs - want) < Math.abs(b.ifs - want))) b = t; used.add(id(b)); return b; }
const pack = t => ({ r: t.shape.join('/'), g: t.G.map(g => '' + g.s + g.c + g.k + (g.lie ? 1 : 0)).join(' '), p: t.pins, s: t.start, d: t.ifs });
const levels = PLAN.map(([c, w]) => take(c, w));
const rest = pool.flatMap((p, c) => c < 5 ? [] : p).filter(t => !used.has(id(t)) && t.G.length >= 6).sort((a, b) => a.ifs - b.ifs || a.rate - b.rate);
const every = (a, n) => Array.from({ length: n }, (_, i) => a[Math.floor(i * a.length / n)]);
const daily = every(rest.filter(t => t.ifs >= 4 && t.ifs <= 20 && t.G.length >= 8), 7 * 13); daily.forEach(t => used.add(id(t))); // 13 easy Mondays ... 13 hard Sundays
const endless = every(rest.filter(t => !used.has(id(t)) && t.ifs >= 2 && t.ifs <= 22), 150);
const w = (n, a) => `var ${n} = [\n${a.map(t => JSON.stringify(pack(t))).join(',\n')}\n];\n`;
fs.writeFileSync('tables.js', '// Made by gen.js and assemble.js. Each guest is four digits: own suit, suit they talk about, how many, liar.\n' + w('LEVELS', levels) + w('DAILY', daily) + w('ENDLESS', endless));
console.log('levels', levels.map(t => t.ifs).join(' '), '| daily', daily.length, daily[0].ifs, daily[90].ifs, '| endless', endless.length, endless[0].ifs, endless[149].ifs, '| bytes', fs.statSync('tables.js').size);
