// node test_days.js <part> <parts> : plays the calendar forward and checks what players would really get, disguises included
const fs = require('fs'), C = require('./core.js'), { reason } = require('./reason.js'), [, , p = 0, of = 1] = process.argv, src = fs.readFileSync('index.html', 'utf8');
const a = src.indexOf('function unpack'), b = src.indexOf('const day = () =>'), daily = new Function('Core', fs.readFileSync('tables.js', 'utf8') + src.slice(a, b) + ';return daily')(C);
const today = 20816, YEARS = 8, look = new Map(); let ok = 0, near = 1e9, last = '', twice = 0;
for (let d = today; d < today + 364 * YEARS; d++) {
  const t = daily(d), k = JSON.stringify([t.shape, t.G, t.pins]); if (look.has(k)) near = Math.min(near, d - look.get(k)); look.set(k, d); if (t.shape.join() === last) twice++; last = t.shape.join();
  if (d % of != p) continue; const R = C.room(t.shape), n = t.G.length, bad = m => { throw Error(`day ${d}: ${m}`); };
  if (R.cells.length !== n || t.start.slice().sort((x, y) => x - y).some((v, i) => v !== i) || t.pins.some(i => t.start[i] !== i)) bad('seats broken'); if (C.joy(R, t.G, t.G.map((_, i) => i)) !== n) bad('answer is wrong'); if (C.joy(R, t.G, t.start) === n) bad('starts solved');
  const v = reason(R, t.G, t.pins); if (!v.ok) bad('cannot be reasoned out'); if (d < today + 364 * 2) { const s = C.solve(R, t.G, Object.fromEntries(t.pins.map(i => [i, i])), 3, 2e7); if (!s.full || s.found !== 1) bad('answers ' + s.found); } ok++;
}
console.log('part', p, ok, 'days ok | closest exact repeat', near === 1e9 ? 'none in ' + YEARS + ' years' : near + ' days', '| same room two days running', twice);
