// The level plan, easy to hard.
const S = { row3: ['###'], sq2: ['##', '##'], r23: ['###', '###'], plus: ['.#.', '###', '.#.'], sq3: ['###', '###', '###'], ring: ['###', '#.#', '###'], L: ['##.', '##.', '###', '.##'], r34: ['###', '###', '###', '###'], H: ['#.#', '###', '###', '#.#'], z: ['###.', '####', '.###'], r44: ['####', '####', '####', '####'] };
module.exports = [
  { shape: S.row3, suits: 2, liars: 0 }, { shape: S.sq2, suits: 2, liars: 0 }, { shape: S.sq2, suits: 2, liars: 1 }, { shape: S.r23, suits: 2, liars: 1 },
  { shape: S.plus, suits: 3, liars: 1 }, { shape: S.r23, suits: 3, liars: 2 }, { shape: S.ring, suits: 3, liars: 2 }, { shape: S.sq3, suits: 3, liars: 2 },
  { shape: S.sq3, suits: 3, liars: 3, pins: 1 }, { shape: S.H, suits: 3, liars: 3, pins: 1 }, { shape: S.sq3, suits: 4, liars: 4, pins: 1 }, { shape: S.z, suits: 4, liars: 3, pins: 1 },
  { shape: S.r34, suits: 3, liars: 4, pins: 2 }, { shape: S.r34, suits: 4, liars: 5, pins: 2 }, { shape: S.r44, suits: 4, liars: 5, pins: 3, nodes: 200000 }
];
