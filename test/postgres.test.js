import test from 'node:test'; import assert from 'node:assert/strict'; import { start, client, until } from './helpers.mjs';
// Needs a real database: TEST_DATABASE_URL=postgres://… npm test
const url = process.env.TEST_DATABASE_URL;
test('two servers share one game through Postgres', { skip: !url && 'set TEST_DATABASE_URL' }, async t => {
  const env = { AUCTION_MS: '1500', DATABASE_URL: url }, one = await start(4392, env), two = await start(4393, env); t.after(() => { one.kill(); two.kill(); });
  const a = await client(4392), b = await client(4393), c = await client(4393), all = [a, b, c], act = (w, a) => w.say({ t: 'act', a }), same = () => all.every(x => x.log.at(-1).n === a.log.at(-1).n);
  a.say({ t: 'new', name: 'Ali' }); await until('a seat', () => a.seat); const { code } = a.seat; b.say({ t: 'join', code, name: 'Bea' }); c.say({ t: 'join', code, name: 'Cy' }); await until('three players', () => all.every(x => x.s?.players.length === 3));
  act(a, { type: 'start' }); await until('the start everywhere', () => all.every(x => x.s.phase === 'play')); assert.deepEqual(a.s, c.s);
  const waves = x => x.log.flatMap(m => m.events || []).filter(e => e.t === 'emote').length; for (const x of all) act(x, { type: 'emote', n: 1 }); await until('all three waves on every phone', () => all.every(x => waves(x) === 3));
  const t0 = Date.now(); act(a, { type: 'emote', n: 2 }); await until('a wave on the other server', () => waves(b) === 4); assert.ok(Date.now() - t0 < 500, 'notifications arrive at once');
  for (let k = 0; k < 60 && a.s.stage !== 'auction'; k++) { const mine = Object.keys(a.s.props).map(Number).find(i => a.s.props[i].owner === a.s.players[a.s.turn].id); const n = a.log.at(-1).n, w = all.find(x => x.seat.id === a.s.players[a.s.turn].id); act(w, mine !== undefined && ['roll', 'end'].includes(a.s.stage) ? { type: 'putup', i: mine } : { type: { roll: 'roll', draw: 'draw', buy: 'buy', end: 'end' }[a.s.stage] }); await until('the move', () => a.log.at(-1).n > n && same()); }
  assert.equal(a.s.stage, 'auction'); assert.ok(a.log.at(-1).left > 0); await until('the clock to close the auction', () => all.every(x => x.s.stage !== 'auction')); assert.deepEqual(a.s, b.s); all.forEach(x => x.terminate());
});
