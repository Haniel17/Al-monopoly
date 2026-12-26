import test from 'node:test'; import assert from 'node:assert/strict';
import { BOARD, CARDS, GROUPS, groupOf, ownable } from '../shared/board.js';
import * as E from '../shared/engine.js';
const prng = n => () => { n |= 0; n = n + 0x6D2B79F5 | 0; let t = Math.imul(n ^ n >>> 15, 1 | n); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 2 ** 32; };
const dice = (...d) => { const q = d.map(n => (n - .5) / 6); return () => q.length ? q.shift() : .5; };
const game = (n = 3) => { const s = E.create('T'); 'abcdef'.slice(0, n).split('').forEach(c => E.join(s, c, c)); const order = [...s.players]; E.act(s, 'a', { type: 'start' }, prng(1)); s.players = order; s.turn = 0; return s; };
const own = (s, id, ...is) => is.forEach(i => { s.props[i] = { owner: id, houses: 0, mort: false }; });
const at = n => BOARD.findIndex(b => b.name === n);

test('board shape', () => {
  assert.equal(BOARD.length, 40);
  const n = t => BOARD.filter(b => b.type === t).length;
  assert.deepEqual([n('place'), n('school'), n('util'), n('card'), n('fee')], [22, 4, 2, 6, 2]);
  const where = f => BOARD.filter(f).map(b => b.i);
  assert.deepEqual(where(b => b.deck === 'chance'), [7, 22, 36]); assert.deepEqual(where(b => b.deck === 'chest'), [2, 17, 33]); assert.deepEqual(where(b => b.type === 'school'), [5, 15, 25, 35]); assert.deepEqual(where(b => b.type === 'util'), [12, 28]);
  assert.deepEqual(Object.keys(GROUPS).map(g => BOARD.filter(b => b.group === g).length), [2, 3, 3, 3, 3, 3, 3, 2]);
  assert.equal(BOARD.reduce((n, b) => n + (b.price || 0), 0), 5690);
  for (const b of BOARD) if (b.type === 'place') assert.ok(b.rent.every((r, i) => !i || r > b.rent[i - 1] * (i === 1 ? 2 : 1)), b.name);
  for (const d of Object.values(CARDS)) { assert.equal(d.length, 16); assert.equal(d.filter(c => c.free).length, 1); for (const c of d) if (c.to !== undefined) assert.ok(c.to >= 0); }
});
test('needs 3 to 6 players and the host', () => {
  const s = E.create('T'); E.join(s, 'a', 'A'); E.join(s, 'b', 'B');
  assert.throws(() => E.act(s, 'a', { type: 'start' }), /at least 3/); E.join(s, 'c', 'C'); assert.throws(() => E.act(s, 'b', { type: 'start' }), /host/);
  for (const x of 'def') E.join(s, x, x); assert.throws(() => E.join(s, 'g', 'g'), /full/);
});
test('buy, rent and doubled rent on a full region', () => {
  const s = game(); E.act(s, 'a', { type: 'roll' }, dice(2, 4)); assert.equal(s.stage, 'buy'); E.act(s, 'a', { type: 'buy' }); assert.equal(E.P(s, 'a').cash, 1400); E.act(s, 'a', { type: 'end' });
  E.act(s, 'b', { type: 'roll' }, dice(2, 4)); assert.equal(E.P(s, 'b').cash, 1494); own(s, 'a', 8, 9); assert.equal(E.rent(s, 6), 12); s.props[6].mort = true; assert.equal(E.rent(s, 6), 0);
});
test('school and utility rent', () => {
  const s = game(), sc = BOARD.filter(b => b.type === 'school').map(b => b.i); sc.forEach((i, k) => { own(s, 'a', i); assert.equal(E.rent(s, i), [25, 50, 100, 200][k]); });
  s.dice = [3, 4]; own(s, 'b', 12); assert.equal(E.rent(s, 12), 28); own(s, 'b', 28); assert.equal(E.rent(s, 12), 70);
});
test('the utility card rolls again and charges ten times that roll', () => {
  const s = game(); own(s, 'b', 12); s.decks.chance = [CARDS.chance.findIndex(c => c.near === 'util')]; const ev = E.act(s, 'a', { type: 'roll' }, dice(3, 4)); assert.equal(s.stage, 'draw'); assert.equal(s.players[0].cash, 1500); assert.throws(() => E.act(s, 'b', { type: 'draw' }), /not your turn/); ev.push(...E.act(s, 'a', { type: 'draw' }, dice(5, 6)));
  assert.equal(s.players[0].pos, 12); assert.equal(ev.filter(e => e.t === 'roll').length, 2); assert.equal(s.players[0].cash, 1500 - 110); assert.equal(s.players[1].cash, 1610);
});
test('building is open to owners between moves, not during an auction', () => {
  const s = game(); own(s, 'b', 1, 3); E.act(s, 'b', { type: 'build', i: 1 }); assert.equal(s.props[1].houses, 1);
  E.act(s, 'a', { type: 'roll' }, dice(2, 4)); E.act(s, 'a', { type: 'decline' }); assert.throws(() => E.act(s, 'b', { type: 'build', i: 3 }), /Wait/);
});
test('three spaces back from the last Chance lands on Community Chest and draws again', () => {
  const s = game(); s.players[0].pos = 33; s.decks.chance = [CARDS.chance.findIndex(c => c.back)]; s.decks.chest = [CARDS.chest.findIndex(c => c.cash === 200)];
  E.act(s, 'a', { type: 'roll' }, dice(1, 2)); E.act(s, 'a', { type: 'draw' }); assert.equal(s.stage, 'draw'); assert.equal(s.players[0].pos, 33); E.act(s, 'a', { type: 'draw' }); assert.equal(s.players[0].cash, 1700); assert.equal(s.stage, 'end');
});
test('a drawn card goes to the bottom and the shuffle differs between games', () => {
  const s = game(), top = s.decks.chance[0]; s.players[0].pos = 4; E.act(s, 'a', { type: 'roll' }, dice(1, 2)); E.act(s, 'a', { type: 'draw' });
  if (!CARDS.chance[top].free) assert.equal(s.decks.chance.at(-1), top);
  const start = n => { const g = E.create('T'); for (const x of 'abc') E.join(g, x, x); E.act(g, 'a', { type: 'start' }, prng(n)); return g.decks.chance.join(); }; assert.equal(new Set([1, 2, 3, 4, 5].map(start)).size, 5);
});
test('the bank\'s last house is auctioned when two players want it', () => {
  const s = game(); own(s, 'a', 1, 3); own(s, 'b', 37, 39); s.bank.houses = 1; E.act(s, 'a', { type: 'build', i: 1 }); assert.equal(s.stage, 'auction'); assert.deepEqual([s.auction.bid, s.auction.by, s.auction.in.length], [50, 'a', 2]);
  assert.throws(() => E.act(s, 'b', { type: 'mortgage', i: 37 }), /Wait/); assert.throws(() => E.act(s, 'c', { type: 'bid', amt: 90 }), /not in/);
  E.act(s, 'b', { type: 'bid', amt: 210, i: 39 }); E.act(s, 'a', { type: 'pass' }); assert.equal(s.props[39].houses, 1); assert.equal(s.props[1].houses, 0); assert.equal(s.players[1].cash, 1290); assert.equal(s.bank.houses, 0); assert.equal(s.stage, 'roll'); assert.equal(E.cur(s).id, 'a');
  const t = game(); own(t, 'a', 1, 3); t.bank.houses = 1; E.act(t, 'a', { type: 'build', i: 1 }); assert.equal(t.props[1].houses, 1);
  const u = game(); own(u, 'a', 1, 3); own(u, 'b', 37, 39); u.bank.houses = 1; E.act(u, 'a', { type: 'build', i: 1 }); E.act(u, 'a', { type: 'leave' }); assert.equal(u.props[1]?.houses ?? 0, 0); assert.equal(u.bank.houses, 1);
});
test('passing GO pays', () => { const s = game(); s.players[0].pos = 38; E.act(s, 'a', { type: 'roll' }, dice(1, 2)); assert.equal(s.players[0].cash, 1700); });
test('doubles roll again, third goes to jail', () => {
  const s = game(); own(s, 'a', ...BOARD.filter(ownable).map(b => b.i)); s.players[0].pos = 20;
  E.act(s, 'a', { type: 'roll' }, dice(2, 2)); assert.equal(s.stage, 'roll'); E.act(s, 'a', { type: 'roll' }, dice(1, 1)); assert.equal(s.stage, 'roll'); E.act(s, 'a', { type: 'roll' }, dice(1, 1));
  assert.equal(s.players[0].pos, 10); assert.equal(s.players[0].jail, 1); assert.equal(s.stage, 'end');
});
test('jail: doubles free without a bonus roll; third miss pays then moves', () => {
  let s = game(), p = s.players[0]; Object.assign(p, { pos: 10, jail: 1 }); E.act(s, 'a', { type: 'roll' }, dice(5, 5)); assert.equal(p.pos, 20); assert.equal(s.stage, 'end');
  s = game(); p = s.players[0]; Object.assign(p, { pos: 10, jail: 3 }); E.act(s, 'a', { type: 'roll' }, dice(4, 6)); assert.equal(p.cash, 1450); assert.equal(p.pos, 20); assert.equal(p.jail, 0);
  s = game(); p = s.players[0]; Object.assign(p, { pos: 10, jail: 3, cash: 10 }); own(s, 'a', 1, 3); E.act(s, 'a', { type: 'roll' }, dice(4, 6)); assert.equal(s.stage, 'debt'); assert.equal(p.pos, 10);
  E.act(s, 'a', { type: 'mortgage', i: 1 }); E.act(s, 'a', { type: 'mortgage', i: 3 }); assert.equal(p.pos, 20); assert.equal(p.cash, 20);
});
test('refusing opens an auction everyone can win', () => {
  const s = game(); E.act(s, 'a', { type: 'roll' }, dice(2, 3)); E.act(s, 'a', { type: 'decline' }); E.act(s, 'b', { type: 'bid', amt: 10 }); assert.throws(() => E.act(s, 'c', { type: 'bid', amt: 10 }), /more than/);
  assert.throws(() => E.act(s, 'c', { type: 'bid', amt: 10.5 })); E.act(s, 'a', { type: 'bid', amt: 11 }); E.act(s, 'c', { type: 'pass' }); E.act(s, 'b', { type: 'pass' }); assert.equal(s.props[5].owner, 'a'); assert.equal(s.players[0].cash, 1489); assert.equal(s.stage, 'end');
});
test('even building, stock and hotel exchange', () => {
  const s = game(); own(s, 'a', 1, 3); E.act(s, 'a', { type: 'build', i: 1 }); assert.throws(() => E.act(s, 'a', { type: 'build', i: 1 }), /evenly/); assert.throws(() => E.act(s, 'a', { type: 'mortgage', i: 3 }), /buildings/);
  for (let k = 0; k < 9; k++) E.act(s, 'a', { type: 'build', i: k % 2 ? 1 : 3 }); assert.deepEqual(s.bank, { houses: 32, hotels: 10 }); assert.throws(() => E.act(s, 'a', { type: 'build', i: 1 }), /hotel/);
  s.bank.houses = 3; assert.throws(() => E.act(s, 'a', { type: 'sell', i: 1 }), /whole region/); const c = s.players[0].cash; E.act(s, 'a', { type: 'sellregion', i: 1 }); assert.equal(s.players[0].cash, c + 250); assert.equal(s.bank.hotels, 12);
});
test('trade moves everything once and charges mortgage interest', () => {
  const s = game(); own(s, 'a', 1); own(s, 'b', 5); s.props[5].mort = true; const none = { cash: 0, cards: 0, props: [] };
  assert.throws(() => E.act(s, 'a', { type: 'offer', to: 'b', give: none, get: none }), /empty/); assert.throws(() => E.act(s, 'a', { type: 'offer', to: 'b', give: { ...none, cash: -5 }, get: none }), /not valid/); assert.throws(() => E.act(s, 'a', { type: 'offer', to: 'b', give: { ...none, props: [5] }, get: none }), /owns/);
  E.act(s, 'a', { type: 'offer', to: 'b', give: { cash: 100, cards: 0, props: [1] }, get: { ...none, props: [5] } }); assert.throws(() => E.act(s, 'c', { type: 'accept' })); E.act(s, 'b', { type: 'accept' });
  assert.equal(s.props[1].owner, 'b'); assert.equal(s.props[5].owner, 'a'); assert.equal(s.players[0].cash, 1500 - 100 - 10); assert.equal(s.players[1].cash, 1600);
});
test('bankruptcy to a player and to the bank', () => {
  let s = game(); own(s, 'b', 39); own(s, 'a', 1); s.players[0].pos = 34; s.players[0].cash = 1; s.players[0].free = ['chance']; own(s, 'c', 34);
  E.act(s, 'a', { type: 'roll' }, dice(2, 3)); assert.equal(s.stage, 'debt'); assert.equal(s.players[0].cash, 1); assert.throws(() => E.act(s, 'b', { type: 'bankrupt' }));
  assert.ok(E.canRaise(s, 'a') < s.debts[0].amt); E.act(s, 'a', { type: 'bankrupt' }); assert.equal(s.props[1].owner, 'b'); assert.deepEqual(s.players[1].free, ['chance']); assert.equal(E.cur(s).id, 'b');
  s = game(); own(s, 'a', 1, 3); E.act(s, 'a', { type: 'leave' }); assert.equal(s.stage, 'auction'); E.act(s, 'b', { type: 'pass' }); E.act(s, 'c', { type: 'bid', amt: 5 }); assert.equal(s.props[1].owner, 'c'); assert.equal(s.auction.i, 3);
  E.act(s, 'b', { type: 'pass' }); E.act(s, 'c', { type: 'pass' }); assert.equal(E.cur(s).id, 'b'); E.act(s, 'c', { type: 'leave' }); assert.equal(s.winner, 'b');
});
test('someone else leaving does not disturb the current decision', () => { const s = game(); own(s, 'c', 1); E.act(s, 'a', { type: 'roll' }, dice(2, 3)); E.act(s, 'c', { type: 'leave' }); assert.equal(s.stage, 'auction'); E.act(s, 'a', { type: 'pass' }); E.act(s, 'b', { type: 'pass' }); assert.equal(s.stage, 'buy'); E.act(s, 'a', { type: 'buy' }); assert.equal(s.props[5].owner, 'a'); });
test('every card resolves', () => { for (const deck of ['chance', 'chest']) CARDS[deck].forEach((c, n) => { const s = game(); s.decks[deck] = [n]; const i = deck === 'chance' ? 7 : 17; s.players[0].pos = i - 3; E.act(s, 'a', { type: 'roll' }, dice(1, 2)); E.act(s, 'a', { type: 'draw' }); assert.ok(['buy', 'draw', 'end', 'debt'].includes(s.stage), c.text); if (c.jail) assert.equal(s.players[0].jail, 1); if (c.each) assert.equal(s.players[0].cash, 1500 + 2 * c.each); }); });
test('deck order is never sent', () => assert.equal(E.view(game()).decks, undefined));

function bot(s, id, r) {
  const p = E.P(s, id), mine = E.owned(s, id);
  if (s.trade?.to === id) return { type: r() < .5 ? 'accept' : 'reject' };
  if (s.stage === 'buy') return { type: p.cash >= BOARD[p.pos].price && r() < .85 ? 'buy' : 'decline' };
  if (s.stage === 'auction') { const m = s.auction.bid + 1 + Math.floor(r() * 30); return m <= p.cash && m < BOARD[s.auction.i].price * 1.2 ? { type: 'bid', amt: m } : { type: 'pass' }; }
  if (['roll', 'end'].includes(s.stage)) {
    if (s.stage === 'roll' && p.jail && p.free.length) return { type: 'freecard' }; if (s.stage === 'roll' && p.jail && r() < .3 && p.cash >= 50) return { type: 'bail' };
    const b = mine.find(i => !E.buildError(s, id, i)); if (b !== undefined && r() < .7) return { type: 'build', i: b };
    const m = mine.find(i => s.props[i].mort && p.cash > 300 + E.liftCost(i)); if (m !== undefined) return { type: 'lift', i: m };
    if (r() < .25 && !s.trade) { const q = E.alive(s).filter(x => x !== p)[0], w = E.owned(s, q.id).filter(i => E.tradable(s, i)), g = mine.filter(i => E.tradable(s, i)); if (w.length && g.length) { const t = { type: 'offer', to: q.id, give: { cash: Math.floor(p.cash * r() * .3), cards: 0, props: [g[Math.floor(r() * g.length)]] }, get: { cash: 0, cards: 0, props: [w[Math.floor(r() * w.length)]] } }; if (!E.tradeError(s, { ...t, from: id })) return t; } }
  }
  return E.autoMove(s, id);
}
test('the opening roll sets a fixed order, highest first, and play goes round it', () => {
  const two = d => d[0] + d[1], start = (n, r) => { const s = E.create('T'); 'abcdef'.slice(0, n).split('').forEach(c => E.join(s, c, c)); return [s, E.act(s, 'a', { type: 'start' }, r)]; };
  const [s, ev] = start(4, dice(1, 2, 6, 5, 3, 3, 4, 4)); assert.deepEqual(s.players.map(p => p.id), ['b', 'd', 'c', 'a']); assert.deepEqual(ev.map(e => e.t), ['start', 'order', 'turn']); assert.equal(E.cur(s).id, 'b');
  const [t] = start(3, dice(2, 3, 6, 6, 1, 4, 1, 1, 5, 5)); assert.deepEqual(t.players.map(p => p.id), ['b', 'c', 'a']); // a and c tie on 5, so only they roll again
  for (let g = 0; g < 200; g++) { const [u, e] = start(3 + g % 4, prng(g)), l = e[1].list; assert.deepEqual(l.map(x => x.p), u.players.map(p => p.id)); for (let k = 1; k < l.length; k++) assert.ok(two(l[k - 1].d[0]) >= two(l[k].d[0])); }
  const seen = []; for (let k = 0; k < 9; k++) { seen.push(E.cur(s).id); s.stage = 'end'; E.act(s, E.cur(s).id, { type: 'end' }); } assert.equal(seen.join(''), 'bdcabdcab'); assert.equal(s.round, 3);
  s.stage = 'end'; E.act(s, 'a', { type: 'leave' }); while (s.stage === 'auction') E.expire(s); const id = E.cur(s).id; assert.equal(id, 'd'); s.stage = 'end'; E.act(s, 'd', { type: 'end' }); s.stage = 'end'; E.act(s, 'c', { type: 'end' }); assert.equal(E.cur(s).id, 'b'); // a player who is out is skipped
});
test('an owner can auction a place to the others, and the clock can end it', () => {
  const s = game(); own(s, 'a', 6); E.act(s, 'a', { type: 'putup', i: 6 }); assert.throws(() => E.act(s, 'a', { type: 'bid', amt: 60 }), /not in this auction/); assert.throws(() => E.act(s, 'b', { type: 'bid', amt: 49 }), /more than/); assert.throws(() => E.act(s, 'a', { type: 'mortgage', i: 6 }), /auctioned/);
  E.act(s, 'b', { type: 'bid', amt: 70 }); E.expire(s); assert.equal(s.props[6].owner, 'b'); assert.equal(s.players[0].cash, 1570); assert.equal(s.stage, 'roll');
  E.act(s, 'a', { type: 'emote', n: 2 }); own(s, 'a', 8); E.act(s, 'a', { type: 'putup', i: 8 }); E.expire(s); assert.equal(s.props[8].owner, 'a'); assert.equal(s.players[0].cash, 1570);
  assert.equal(E.vault(s), 20580 - 4500);
});
const putup = s => { const id = E.cur(s).id, i = E.owned(s, id).find(i => !E.putUpError(s, id, i)); return i === undefined ? null : { type: 'putup', i }; };
test('800 full random games keep every invariant', () => {
  let done = 0, turns = 0;
  for (let g = 0; g < 800; g++) {
    const r = prng(g + 5), s = game(3 + g % 4);
    for (let k = 0; k < 6000 && s.phase === 'play'; k++) {
      const id = s.trade ? s.trade.to : E.waitingOn(s)[0], a = r() < .0005 ? { type: 'leave' } : s.stage === 'end' && !s.trade && r() < .03 && putup(s) || bot(s, id, r); if (s.stage === 'auction' && r() < .05) E.expire(s, r); else E.act(s, a.by ?? id, a, r);
      const pr = Object.entries(s.props), h = pr.reduce((n, [, x]) => n + (x.houses < 5 ? x.houses : 0), 0), H = pr.filter(([, x]) => x.houses === 5).length;
      assert.equal(h + s.bank.houses, 32); assert.equal(H + s.bank.hotels, 12); assert.ok(s.bank.houses >= 0 && s.bank.hotels >= 0);
      for (const p of s.players) assert.ok(Number.isInteger(p.cash) && p.cash >= 0 && p.pos >= 0 && p.pos < 40, `${g} ${k} ${JSON.stringify(a)} ${p.id} ${p.cash}`);
      for (const [i, x] of pr) { assert.ok(!E.P(s, x.owner).bankrupt); if (x.houses) { assert.ok(E.ownsGroup(s, x.owner, +i)); const v = groupOf(+i).map(j => s.props[j].houses); assert.ok(Math.max(...v) - Math.min(...v) <= 1); } }
      if (s.phase === 'play') { assert.ok(['roll', 'buy', 'draw', 'auction', 'debt', 'end'].includes(s.stage), s.stage); assert.ok(!E.cur(s).bankrupt || ['auction', 'debt'].includes(s.stage)); }
      for (const d of ['chance', 'chest']) assert.equal(s.decks[d].length + s.players.reduce((n, p) => n + p.free.filter(x => x === d).length, 0), 16);
    }
    if (s.phase === 'over') { done++; turns += s.turnNo; assert.equal(E.alive(s).length, 1); }
  }
  console.log(`finished ${done}/800, average ${Math.round(turns / done)} turns`); assert.ok(done > 780);
});
test('every card has a picture', async () => { const { ICONS } = await import('../public/icons.js'); for (const c of [...CARDS.chance, ...CARDS.chest]) assert.ok(ICONS[c.art], c.text); });
