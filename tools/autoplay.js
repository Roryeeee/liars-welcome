// Only added to the virtual iPhone copy (ios/build.sh sim). Plays the game through its own buttons and reports what happened.
{
  const say = t => webkit.messageHandlers.test.postMessage(t), $ = s => document.querySelector(s), nap = ms => new Promise(r => setTimeout(r, ms)), room = $('#room');
  addEventListener('error', e => say('error ' + (e.message || (e.target && (e.target.src || e.target.href)))), true); addEventListener('unhandledrejection', e => say('error ' + e.reason));
  const at = i => { const b = room.getBoundingClientRect(), s = game.s, p = s.pos[i]; return [b.left + p.x + s.cw / 2, b.top + p.y + s.ch / 2]; };
  const send = (k, [x, y]) => room.dispatchEvent(new PointerEvent(k, { bubbles: true, pointerId: 7, clientX: x, clientY: y }));
  async function drag(a, b) { const p = at(a), q = at(b); send('pointerdown', p); for (let i = 1; i <= 12; i++) { send('pointermove', p.map((v, k) => v + (q[k] - v) * i / 12)); await nap(16); } send('pointerup', q); }
  const tap = i => { send('pointerdown', at(i)); send('pointerup', at(i)); };
  function solve() { if (!$('#guide').hidden) $('#g-skip').click(); for (let k = 0; k < 60 && !game.s.won; k++) { $('#hint').click(); $('#hint').click(); const els = [...room.querySelectorAll('.g')], t = els.filter(e => e.classList.contains('tip')); if (t.length !== 2) return false; t.map(e => game.s.seats.indexOf(els.indexOf(e))).forEach(tap); } return game.s.won; }
  const inside = () => [...document.querySelectorAll('#room .g')].every(e => { const r = e.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth + 1 && r.bottom <= innerHeight; });
  (async () => {
    await nap(4000); if (game.save.open) return say(`saved ${game.save.open} tables, host ${game.save.host}`);
    await document.fonts.ready; say(`fonts ${document.fonts.check('20px Gloock') && document.fonts.check('500 20px Figtree') && [...document.fonts].filter(f => f.status === 'loaded').length > 1}`);
    let bad = 0; for (let i = 0; i < Art.count; i++) for (const f of [Art.src(i, 0), Art.src(i, 1), Art.face(i), Art.full(i)]) { const im = new Image(); im.src = f; await im.decode().catch(() => bad++); } say(`pictures missing ${bad}`);
    const ac = new AudioContext(); await nap(600); say(`sound ${ac.state}`); ac.close(); say(`vibration ${navigator.vibrate([10, 60, 25])}`);
    say(`screen ${innerWidth}x${innerHeight} buttons fit ${[...document.querySelectorAll('#home button')].every(b => b.getBoundingClientRect().bottom <= innerHeight)}`);
    await nap(6000); $('#play').click(); await nap(1500); say('table'); await nap(5000);
    $('#g-next').click(); await nap(600); $('#g-next').click(); await nap(600); say(`guide hands over ${$('#g-next').hidden && !!$('#hand')}`);
    await drag(1, 2); await nap(3000); say(`table 1 ${$('#next').textContent}`); await nap(5000);
    const lost = []; let fit = true; for (let l = 1; l < 30; l++) { game.load('levels', l); fit = fit && inside(); if (!solve()) lost.push(l + 1); } await nap(3000); say(`all tables, unsolved ${lost.length}, fit ${fit}, then ${$('#next').textContent}`);
    game.load('daily'); say(`daily ${solve()}`); game.load('endless'); say(`endless ${solve()}`);
    game.ending(); for (let i = 0; i < 6; i++) { await nap(500); $('#ends button').click(); } await nap(1500); say('mirror'); await nap(5000);
    $('#ends button').click(); await nap(500); document.querySelectorAll('#ends button')[1].click(); await nap(500); $('#ends button').click(); await nap(1200); say(`ending ${$('#words h2').textContent}`); await nap(5000);
    say('done');
  })().catch(e => say('error ' + e));
}
