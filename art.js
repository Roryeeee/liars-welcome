// The guests. Face centre is (50,74) on a 100 x 132 card.
(function (root) {
  const SUIT = [
    { n: 'heart', many: 'hearts', c: '#d81e3f', on: '#ff6b82', d: 'M0 9C-14-1-10-11-4.5-10-1.5-9.5 0-6 0-6S1.5-9.5 4.5-10C10-11 14-1 0 9z' },
    { n: 'spade', many: 'spades', c: '#2b2140', on: '#cdbdf0', d: 'M0-11C12-1 11 5 6 6 3 6.5 1.5 4.5 1.5 4.5L4 10H-4L-1.5 4.5S-3 6.5-6 6C-11 5-12-1 0-11z' },
    { n: 'club', many: 'clubs', c: '#137a55', on: '#45d3a0', d: 'M0-10.5A4.8 4.8 0 0 1 4-3.2 4.8 4.8 0 1 1 1.6 4.2L4 10H-4L-1.6 4.2A4.8 4.8 0 1 1-4-3.2 4.8 4.8 0 0 1 0-10.5z' },
    { n: 'diamond', many: 'diamonds', c: '#1f62d0', on: '#7fb0ff', d: 'M0-11L8.5 0 0 11-8.5 0z' }];
  const p = (d, f, x = '') => `<path d="${d}" fill="${f}" ${x}/>`, line = (d, s, w = 2) => `<path d="${d}" fill="none" stroke="${s}" stroke-width="${w}" stroke-linecap="round"/>`;
  // Every guest is painted twice, bare-faced and masked. guest_art/fit.py crops the pictures for the cards. [picture, name, what they say at the end]
  const CAST = [['tallow', 'Madame Tallow', 'I never melt under questioning.'], ['general', 'General Bluster', 'I won that chair in battle.'], ['heron', 'Mr Heron', 'I counted the spoons. Twice.'], ['gulper', 'Duke Gulper', 'I have already eaten. Probably.'],
    ['moon', 'Uncle Moon', 'Same time next month?'], ['briar', 'Lady Briar', 'Do lean in, darling.'], ['grotte', 'Bishop Grotte', 'I came down off a roof for this.'], ['dolly', 'Dolly Mend', 'Dropped twice. Still here.'],
    ['hoot', 'Professor Hoot', 'It’s whom, not who.'], ['ram', 'Baron Ramshorn', 'I did not back down. I sat down.'], ['cobra', 'Contessa Viper', 'I would never raise my voice.'], ['bell', 'Captain Bell', 'There is nobody in here.'],
    ['marrow', 'Mr Marrow', 'I’ll pay you back in this life.'], ['ruby', 'Velvet Ruby', 'I heard everything. Encore?'], ['soot', 'Madame Soot', 'I knew you would solve it.'], ['inkwell', 'Aunt Inkwell', 'I have an alibi for each arm.']];
  const ROOM = [['#a52439', '#430b1b'], ['#514c7e', '#1b1935'], ['#1e7a55', '#09301f'], ['#2a61ad', '#0c264f']], src = (who, lie) => `cast/${CAST[who % CAST.length][0]}${lie ? '_lie' : ''}.webp`, face = who => `cast/${CAST[who % CAST.length][0]}_face.webp`, full = who => `cast/${CAST[who % CAST.length][0]}_full.webp`;
  const suit = (i, x, y, s, f) => `<path d="${SUIT[i].d}" transform="translate(${x} ${y}) scale(${s})" fill="${f || SUIT[i].c}"/>`; let id = 0;
  // what they want beside them is the hand they hold: pale cards for the honest, black ones for liars
  function hand(g) {
    const k = Math.max(1, g.k), S = SUIT[g.c]; let o = '';
    for (let n = 0; n < k; n++) {
      const u = n - (k - 1) / 2, face = g.lie ? '#17111f' : '#efe4cd';
      o += `<g transform="translate(${50 + u * (k > 2 ? 23 : 25)} ${123.5 + Math.abs(u) * 1.600}) rotate(${u * 8})${g.k ? '' : ' translate(0 -2) scale(1.16)'}"><g class="mini"><rect class="face_" x="-13" y="-17" width="26" height="35" rx="3.500" fill="${face}" stroke="${g.lie ? '#c9963a' : '#33241f'}" stroke-width="1.400"/>${suit(g.c, 0, .5, g.k ? .95 : 1.1, g.lie ? S.on : '')}${g.k ? '' : line('M-10 14.500L10-13.500', face, 4.200) + line('M-10 14.500L10-13.500', g.lie ? '#fff' : '#1d1526', 2)}</g></g>`;
    }
    return `<g class="hand${g.lie ? ' lies' : ''}">${o}</g>`;
  }
  // couples share a ribbon across the corner, with a ring each. Side by side, the rings link.
  const TIE = [['#fff1d6', '#c9a15a'], ['#ff9ec4', '#a83266'], ['#74dfe0', '#1c7480']];
  function ribbon(w, n) {
    const [a, b] = TIE[(w - 1) % 3], ring = (x, c) => `<circle cx="${x}" cy="0" r="6" fill="none" stroke="#1a0b12" stroke-width="5.200"/><circle cx="${x}" cy="0" r="6" fill="none" stroke="${c}" stroke-width="3"/>`;
    return `<g clip-path="url(#k${n})"><path d="M56-2L102 44V20L80-2z" fill="${a}" stroke="#1a0b12" stroke-width="1.400"/>${w === 1 ? '' : w === 2 ? line('M68-2L102 32', b, 3) : line('M68-2L102 32', b, 3.500).replace('/>', ' stroke-dasharray="0.1 7"/>')}</g><g class="rings" transform="translate(82 18)"><g class="r1">${ring(0, '#ffcf5a')}</g><g class="r2">${ring(0, '#ffe9ad')}</g></g>`;
  }
  function card(g, who, lock) {
    const [hi, lo] = ROOM[g.s], n = ++id, own = SUIT[g.s].d;
    return `<svg viewBox="0 0 100 146" aria-hidden="true"><defs><clipPath id="k${n}"><rect width="100" height="146" rx="10"/></clipPath><radialGradient id="r${n}" cx=".5" cy=".4" r=".8"><stop stop-color="${hi}"/><stop offset="1" stop-color="${lo}"/></radialGradient><linearGradient id="v${n}" x1="0" x2="0" y1="0" y2="1"><stop offset=".62" stop-color="${lo}" stop-opacity="0"/><stop offset=".95" stop-color="${lo}"/></linearGradient></defs>
<rect y="4" width="100" height="146" rx="10" fill="#0007"/><g clip-path="url(#k${n})"><rect width="100" height="146" fill="url(#r${n})"/><image href="${src(who, g.lie)}" width="100" height="146" preserveAspectRatio="xMidYMid slice"/><rect width="100" height="146" fill="url(#v${n})"/><rect class="shade" width="100" height="146"/><g class="tab" clip-path="url(#k${n})"><path d="M-2-2H35V27Q35 39 23 39H-2z" fill="url(#r${n})" stroke="#e9b54a" stroke-width="1.600"/></g></g>
<rect class="frame" x="1.500" y="1.500" width="97" height="143" rx="8.500"/><path d="${own}" transform="translate(17.500 20) scale(1.15)" fill="#fff1d6" stroke="${lo}" stroke-width="3.500" paint-order="stroke" stroke-linejoin="round"/>${hand(g)}${g.w ? ribbon(g.w, n) : ''}
${lock ? (g.w ? '<g transform="translate(0 29)"><g class="lock">' : '<g><g class="lock">') + '<circle cx="86" cy="15" r="9.500" fill="#17111fcc"/>' + line('M82.500 14v-3a3.500 3.500 0 0 1 7 0v3', '#ffc94d', 2) + '<rect x="81" y="14" width="10" height="7" rx="1.500" fill="#ffc94d"/></g></g>' : ''}<rect class="ring" fill="none" x="1" y="1" width="98" height="144" rx="9"/></svg>`;
  }
  root.Art = { SUIT, TIE, card, suit, src, face, full, count: CAST.length, name: i => CAST[i % CAST.length][1], line: i => CAST[i % CAST.length][2] };
})(this);
