import test from 'node:test'; import assert from 'node:assert/strict'; import { sleep, start, client as connect } from './helpers.mjs';
const PORT = 4391, client = origin => connect(PORT, origin);
test('rooms, rejoin, away play and bad input', async t => {
  const srv = await start(PORT, { AWAY_MS: '400' }); t.after(() => srv.kill());
  await assert.rejects(client('http://evil.example'));
  for (const u of ['/../server.js', '/..%2fserver.js', '/shared/..%2f..%2fpackage.json', '/vendor/three/../../package.json']) { const r = await fetch(`http://127.0.0.1:${PORT}${u}`); assert.equal(r.status, 404, u); }
  const a = await client(); a.say({ t: 'new', name: 'Ali' }); await sleep(60); const code = a.seat.code; const b = await client(), c = await client();
  b.say({ t: 'join', code: code.toLowerCase(), name: 'Bea' }); await sleep(30); c.say({ t: 'join', code, name: 'Cy' }); await sleep(60); assert.equal(a.s.players.length, 3);
  a.send('nonsense'); a.say({ t: 'act', a: { type: 'build', i: '__proto__' } }); a.say({ t: 'act', a: { type: 'start' } }); await sleep(60); assert.equal(c.s.phase, 'play'); assert.equal(c.s.decks, undefined); assert.ok(!JSON.stringify(c.log).includes(a.seat.secret));
  const all = { [a.seat.id]: a, [b.seat.id]: b, [c.seat.id]: c }, turn = c.s.players[c.s.turn].id, w = all[turn], other = Object.values(all).find(x => x !== w);
  other.say({ t: 'act', a: { type: 'roll' } }); await sleep(40); assert.match(other.log.at(-1).msg, /not your turn/);
  w.close(); await sleep(60); const back = await client(); back.say({ t: 'back', code, secret: w.seat.secret }); await sleep(60); assert.equal(back.seat.id, turn);
  back.close(); const n = other.s.turnNo; await sleep(4500); assert.ok(other.s.turnNo > n || other.s.stage !== 'roll', 'away player was played for');
  const z = await client(); z.say({ t: 'back', code, secret: 'wrong' }); await sleep(40); assert.equal(z.log.at(-1).t, 'gone'); [a, b, c, z].forEach(x => x.terminate());
});
