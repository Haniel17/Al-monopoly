// Rooms: who sits where, whose move it is to make, and telling every phone what happened.
import crypto from 'node:crypto'; import { WebSocketServer } from 'ws';
import * as E from '../shared/engine.js';

const AWAY_MS = +process.env.AWAY_MS || 45000, GONE = Math.min(25000, AWAY_MS), OPENING = +process.env.AUCTION_MS || 25000, GOING = OPENING * .48;
const rng = () => crypto.randomInt(2 ** 47) / 2 ** 47, hash = s => crypto.createHash('sha256').update(String(s)).digest('base64url');
const letters = () => Array.from({ length: 4 }, () => 'ABCDEFGHJKLMNPQRSTUVWXYZ'[crypto.randomInt(24)]).join('');
const send = (ws, m) => ws.readyState === 1 && ws.send(JSON.stringify(m)), fail = m => { throw Error(m); };
const quiet = (d, id) => Date.now() - (d.seen[id] ?? Date.now()), absent = (d, id) => quiet(d, id) > AWAY_MS;

export function openRooms(server, store, path) {
  const here = new Map(), last = new Map(), line = new Map(); // code -> phones on this server, the newest copy of the game, and work in order
  const queue = (code, job) => { const p = (line.get(code) || Promise.resolve()).then(job, job); line.set(code, p); p.catch(() => {}).then(() => { if (line.get(code) === p) line.delete(code); }); return p; };
  const socks = code => here.get(code) || new Set();

  /** Load the game, change it, save it; start over if another server got there first. */
  async function change(code, edit) {
    for (let k = 0; k < 8; k++) {
      const d = await store.get(code) || fail('No game has that code'), n = d.n, ev = edit(d); if (!ev) return d;
      if (d.s.stage !== 'auction') d.ends = null; else if (ev.some(e => e.t === 'auction')) d.ends = Date.now() + OPENING; else if (ev.some(e => e.t === 'bid')) d.ends = Date.now() + GOING;
      d.recent = [...d.recent, { n: n + 1, events: ev, s: E.view(d.s) }].slice(-4);
      const { seen, n: _, ...data } = d; if (await store.put(code, data, n)) return d;
    } fail('The game is busy. Try again');
  }
  const refresh = code => queue(code, async () => { // send each phone whatever it has not seen
    if (!socks(code).size) return; const d = await store.get(code); if (!d) return; last.set(code, d);
    const more = { away: d.s.players.filter(p => quiet(d, p.id) >= GONE).map(p => p.id), left: d.ends ? Math.max(0, d.ends - Date.now()) : null };
    const key = `${d.n} ${more.away}`; for (const ws of socks(code)) { if (ws.key === key) continue; ws.key = key; const news = ws.n && ws.n >= d.n - d.recent.length ? d.recent.filter(r => r.n > ws.n) : []; if (news.length) for (const r of news) send(ws, { t: 'state', ...r, ...more }); else send(ws, { t: 'state', n: d.n, events: [], s: E.view(d.s), ...more }); ws.n = d.n; }
  });
  const nudge = code => { refresh(code).catch(e => console.error(e)); };
  store.onChange(code => { if (here.has(code)) nudge(code); }, () => { for (const c of here.keys()) nudge(c); });

  async function sit(ws, code, id, secret) {
    if (ws.readyState !== 1) return;
    for (const o of socks(code)) if (o !== ws && o.id === id) { stand(o); send(o, { t: 'replaced' }); o.close(); }
    ws.code = code; ws.id = id; if (!here.has(code)) here.set(code, new Set()); here.get(code).add(ws); send(ws, { t: 'seat', code, id, secret }); await store.seen(code, id, Date.now(), true);
  }
  function stand(ws) { const c = ws.code; if (!c) return; ws.code = null; const set = socks(c); set.delete(ws); if (!set.size) { here.delete(c); last.delete(c); } return c; }
  const vacate = (d, id) => { d.seats = Object.fromEntries(Object.entries(d.seats).filter(([, v]) => v !== id)); };

  async function hear(ws, m) {
    if (m.t === 'act') {
      if (!ws.code) fail('Join a game first'); if (!m.a || typeof m.a !== 'object') return; const { code, id } = ws, leaving = d => m.a.type === 'leave' && d.s.phase === 'lobby';
      const d = await change(code, d => { const ev = E.act(d.s, id, m.a, rng); if (leaving(d)) vacate(d, id); return ev; });
      if (leaving(d)) { stand(ws); send(ws, { t: 'left' }); } return;
    }
    if (m.t === 'ping') return send(ws, { t: 'pong' }); // lets a phone notice a dead line
    if (ws.code) return;
    if (m.t === 'back') { const code = String(m.code), d = await store.get(code), id = d?.seats[hash(m.secret)]; return id ? sit(ws, code, id, m.secret) : send(ws, { t: 'gone' }); }
    if (m.t !== 'new' && m.t !== 'join') return;
    const id = crypto.randomBytes(4).toString('hex'), secret = crypto.randomBytes(16).toString('hex'); let code = String(m.code ?? '').toUpperCase().trim();
    if (m.t === 'new') { let s; do { code = letters(); s = E.create(code); E.join(s, id, m.name); } while (!await store.add(code, { s, seats: { [hash(secret)]: id }, recent: [], ends: null })); }
    else await change(code, d => { E.join(d.s, id, m.name); d.seats[hash(secret)] = id; return []; });
    await sit(ws, code, id, secret);
  }

  const wss = new WebSocketServer({ server, path, maxPayload: 4096, verifyClient: ({ origin, req }) => { try { return !origin || new URL(origin).host === (req.headers['x-forwarded-host'] || req.headers.host); } catch { return false; } } });
  wss.on('connection', ws => {
    ws.live = true; ws.n = 0; ws.quota = 30; let turn = Promise.resolve(); ws.on('pong', () => { ws.live = true; }); ws.on('error', () => {});
    ws.on('message', raw => {
      if (ws.quota <= 0) return send(ws, { t: 'error', msg: 'Slow down a little' }); ws.quota--;
      turn = turn.then(async () => { try { const m = JSON.parse(raw); if (m && typeof m === 'object') await hear(ws, m); } catch (e) { const ours = e.constructor === Error && !e.code; if (!ours && !(e instanceof SyntaxError)) console.error(e); send(ws, { t: 'error', msg: ours ? e.message : 'That did not work' }); } });
    });
    ws.on('close', () => { const { id } = ws, c = stand(ws); if (c) store.seen(c, id, Date.now() - GONE, true).catch(() => {}); });
  });

  let beat = 0;
  setInterval(() => {
    const now = Date.now(); beat++; for (const ws of wss.clients) ws.quota = Math.min(30, ws.quota + 5);
    if (beat % 10 === 0) for (const ws of wss.clients) { if (!ws.live) ws.terminate(); else { ws.live = false; ws.ping(); if (ws.code) store.seen(ws.code, ws.id, now).catch(() => {}); } }
    for (const code of here.keys()) {
      if (store.listening === false || store.shared && beat % 3 === 0) nudge(code); // a lost notification only costs a moment
      const late = x => x.ends && Date.now() > x.ends + 400, lost = x => x.s.phase === 'lobby' ? x.s.players.map(p => p.id).find(id => absent(x, id)) : E.waitingOn(x.s).concat(x.s.trade?.to ?? []).find(id => absent(x, id));
      const d = last.get(code); if (!d || d.ticking || !late(d) && !lost(d)) continue; d.ticking = true;
      change(code, x => { // the clock on an auction, or a safe move for someone who has left
        if (late(x)) return E.expire(x.s, rng); const id = lost(x); if (!id) return null;
        if (x.s.phase === 'lobby') { vacate(x, id); return E.act(x.s, id, { type: 'leave' }, rng); }
        const a = E.autoMove(x.s, id); return a ? E.act(x.s, id, a, rng) : null;
      }).then(x => { if (last.get(code) === d) last.set(code, x); }, e => { d.ticking = false; console.error(e); });
    }
  }, Math.min(1000, AWAY_MS / 2)).unref();
}
