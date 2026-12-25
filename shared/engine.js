import { BOARD, GROUPS, CARDS, CHARACTERS, COLORS, GATE_PAY, FORT, BAIL, START_CASH, HOUSES, HOTELS, CASH_SUPPLY, DUEL, FALCON, BAG, STORM, ITEMS, ownable, groupOf } from './board.js';

const fail = m => { throw new Error(m); };
export { ownable };
export const P = (s, id) => s.players.find(p => p.id === id);
export const cur = s => s.players[s.turn];
export const alive = s => s.players.filter(p => !p.bankrupt);
const int = (n, lo = 0, hi = 1e6) => Number.isInteger(n) && n >= lo && n <= hi;
const shuffle = (a, rng) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

export const create = code => ({ code, phase: 'lobby', players: [], turn: 0, turnNo: 1, stage: 'lobby', dice: null, doubles: 0, again: false,
  props: {}, decks: {}, bank: { houses: HOUSES, hotels: HOTELS }, debts: [], auction: null, auctionQ: [], trade: null, then: null, resume: null, winner: null, mode: 'royale', round: 1, storm: null, drops: [] });

export function join(s, id, name) {
  if (s.phase !== 'lobby') fail('That game has already started');
  if (s.players.length >= 6) fail('That game is full');
  name = String(name ?? '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, 14) || fail('Enter your name');
  const color = COLORS.find(c => !s.players.some(p => p.color === c));
  const char = CHARACTERS.find(c => !s.players.some(p => p.char === c.id)).id;
  s.players.push({ id, name, color, char, cash: START_CASH, pos: 0, jail: 0, free: [], bankrupt: false, bag: [], shield: false, kos: 0, place: 0 });
}

// ---------- queries, shared with the phone UI ----------
export const royale = s => s.mode === 'royale';
export const inArc = (z, i) => !z || (i - z.from + 40) % 40 < z.len;
export const inStorm = (s, i) => royale(s) && i % 10 !== 0 && !inArc(s.storm?.safe, i); // the four corners are always shelter
export const vault = s => Math.max(0, CASH_SUPPLY - s.players.reduce((n, p) => n + p.cash, 0));
export const worth = (s, id) => P(s, id).cash + owned(s, id).reduce((n, i) => n + (s.props[i].mort ? BOARD[i].mortgage : BOARD[i].price) + s.props[i].houses * (GROUPS[BOARD[i].group]?.house || 0), 0);
export function putUpError(s, id, i) {
  if (s.props[i]?.owner !== id) return 'You do not own that';
  if (s.props[i].mort) return 'Lift the mortgage first';
  if (!tradable(s, i)) return 'Sell the region\'s buildings first';
  return null;
}
export const ownsGroup = (s, id, i) => groupOf(i).every(j => s.props[j]?.owner === id);
export function rent(s, i, { mult = 1, tenfold = false } = {}) {
  const sp = BOARD[i], pr = s.props[i];
  if (!pr || pr.mort || pr.dark >= s.round) return 0;
  const count = t => BOARD.filter(b => b.type === t && s.props[b.i]?.owner === pr.owner).length;
  if (sp.type === 'school') return 25 * 2 ** (count('school') - 1) * mult;
  if (sp.type === 'util') return (s.dice ? s.dice[0] + s.dice[1] : 7) * (tenfold || count('util') === 2 ? 10 : 4);
  if (pr.houses) return sp.rent[pr.houses];
  return sp.rent[0] * (ownsGroup(s, pr.owner, i) ? 2 : 1);
}
export function buildError(s, id, i) {
  const sp = BOARD[i], pr = s.props[i];
  if (sp?.type !== 'place' || pr?.owner !== id) return 'You do not own that place';
  const g = groupOf(i);
  if (!ownsGroup(s, id, i)) return 'Own the whole region first';
  if (g.some(j => s.props[j].mort)) return 'Lift the region\'s mortgages first';
  if (pr.houses >= 5) return 'Already a hotel';
  if (g.some(j => s.props[j].houses < pr.houses)) return 'Build evenly across the region';
  if (pr.houses === 4 ? !s.bank.hotels : !s.bank.houses) return pr.houses === 4 ? 'The bank has no hotels left' : 'The bank has no houses left';
  if (P(s, id).cash < GROUPS[sp.group].house) return 'Not enough cash';
  return null;
}
/** Places where this player could put the bank's next house or hotel right now. */
export const buildable = (s, id, kind, over = 0) => owned(s, id).filter(i => (s.props[i].houses === 4) === (kind === 'hotels') && !buildError(s, id, i) && P(s, id).cash > over);
export function sellError(s, id, i) {
  const pr = s.props[i];
  if (BOARD[i]?.type !== 'place' || pr?.owner !== id || !pr.houses) return 'Nothing to sell there';
  if (groupOf(i).some(j => s.props[j].houses > pr.houses)) return 'Sell evenly across the region';
  if (pr.houses === 5 && s.bank.houses < 4) return 'The bank is short of houses. Sell the whole region instead';
  return null;
}
export function mortgageError(s, id, i) {
  const pr = s.props[i];
  if (!pr || pr.owner !== id) return 'You do not own that';
  if (pr.mort) return 'Already mortgaged';
  if (BOARD[i].type === 'place' && groupOf(i).some(j => s.props[j]?.houses)) return 'Sell the region\'s buildings first';
  return null;
}
export const liftCost = i => Math.ceil(BOARD[i].mortgage * 1.1);
const interest = i => Math.ceil(BOARD[i].mortgage * .1);
export const owned = (s, id) => Object.keys(s.props).map(Number).filter(i => s.props[i].owner === id);
export const canRaise = (s, id) => P(s, id).cash + owned(s, id).reduce((n, i) => n + (s.props[i].mort ? 0 : BOARD[i].mortgage) + s.props[i].houses * (BOARD[i].type === 'place' ? GROUPS[BOARD[i].group].house / 2 : 0), 0);
export const tradable = (s, i) => BOARD[i].type !== 'place' || !groupOf(i).some(j => s.props[j]?.houses);
export function waitingOn(s) {
  if (s.phase !== 'play') return [];
  if (s.stage === 'auction') return s.auction.in.filter(id => id !== s.auction.by);
  if (s.stage === 'debt') return [s.debts[0].from];
  return [cur(s).id];
}
export function tradeError(s, t) {
  const a = P(s, t.from), b = P(s, t.to);
  if (!a || !b || a === b || a.bankrupt || b.bankrupt) return 'That player cannot trade';
  const side = (p, x) => {
    if (!x || !int(x.cash) || !int(x.cards, 0, 2) || !Array.isArray(x.props) || new Set(x.props).size !== x.props.length) return 'That offer is not valid';
    if (x.cash > p.cash) return `${p.name} does not have that much cash`;
    if (x.cards > p.free.length) return `${p.name} does not have that card`;
    for (const i of x.props) {
      if (!Number.isInteger(i) || s.props[i]?.owner !== p.id) return `${p.name} no longer owns one of those places`;
      if (!tradable(s, i)) return 'Sell the region\'s buildings before trading it';
    }
  };
  const e = side(a, t.give) || side(b, t.get); if (e) return e;
  if (![t.give, t.get].some(x => x.cash || x.cards || x.props.length)) return 'The offer is empty';
  const fee = x => x.props.reduce((n, i) => n + (s.props[i].mort ? interest(i) : 0), 0);
  if (a.cash - t.give.cash + t.get.cash < fee(t.get) || b.cash - t.get.cash + t.give.cash < fee(t.give)) return 'Not enough cash for the mortgage interest';
  return null;
}

// ---------- turn flow ----------
let rand = Math.random; // the current action's random source
const d6 = () => 1 + Math.floor(rand() * 6);
const owe = (s, from, to, amt, why) => { if (amt > 0) s.debts.push({ from, to, amt, why }); };
function toFort(s, p, ev) { p.pos = FORT; p.jail = 1; s.again = false; ev.push({ t: 'fort', p: p.id }); }
function move(s, p, steps, ev, opt) {
  const from = p.pos; p.pos = (p.pos + steps + 40) % 40;
  ev.push({ t: 'walk', p: p.id, from, steps });
  if (steps > 0 && from + steps >= 40) { p.cash += GATE_PAY; ev.push({ t: 'salary', p: p.id, amt: GATE_PAY }); }
  if (royale(s)) for (let k = 1; k <= Math.abs(steps); k++) { const at = (from + k * Math.sign(steps) + 40) % 40, d = s.drops.findIndex(x => x.i === at); if (d >= 0) loot(s, p, s.drops.splice(d, 1)[0], ev); }
  land(s, p, ev, opt);
}
function loot(s, p, d, ev) { const full = p.bag.length >= BAG; if (full) p.cash += 50; else p.bag.push(d.item); ev.push({ t: 'loot', p: p.id, i: d.i, item: full ? null : d.item }); }
function block(s, p, why, ev) { if (!p.shield) return false; p.shield = false; ev.push({ t: 'blocked', p: p.id, why }); return true; }
function battle(s, p, ev) { // two players on one space duel for cash
  const q = p.pos % 10 && alive(s).find(q => q !== p && !q.jail && q.pos === p.pos); if (!q) return;
  let a, b; do { a = d6(); b = d6(); } while (a === b);
  const [w, l] = a > b ? [p, q] : [q, p]; ev.push({ t: 'duel', p: p.id, to: q.id, d: [a, b], win: w.id, seed: Math.floor(rand() * 2 ** 31) }); owe(s, l.id, w.id, DUEL, 'the duel');
}
function weather(s, ev) { // called at the start of every round
  const n = STORM.findIndex(x => x.at === s.round), pick = (z, len) => ({ from: (z ? z.from + Math.floor(rand() * (z.len - len + 1)) : Math.floor(rand() * 40)) % 40, len });
  if (!s.storm) s.storm = { phase: 0, dmg: 0, safe: null, next: pick(null, STORM[0].len) };
  if (n >= 0) { s.storm = { phase: n + 1, dmg: STORM[n].dmg, safe: s.storm.next, next: STORM[n + 1] ? pick(s.storm.next, STORM[n + 1].len) : null }; ev.push({ t: 'storm', phase: n + 1, dmg: STORM[n].dmg }); }
  else if (s.round > STORM.at(-1).at && (s.round - STORM.at(-1).at) % 4 === 0) { s.storm.dmg += 100; ev.push({ t: 'storm', phase: s.storm.phase, dmg: s.storm.dmg }); }
  if (s.round > 1 && s.drops.length < 3) { const free = BOARD.filter(b => b.i % 10 && inArc(s.storm.safe, b.i) && !s.drops.some(d => d.i === b.i)); if (free.length) { const i = free[Math.floor(rand() * free.length)].i; s.drops.push({ i, item: Object.keys(ITEMS)[Math.floor(rand() * 4)] }); ev.push({ t: 'drop', i }); } }
}
function land(s, p, ev, opt) {
  const sp = BOARD[p.pos]; if (royale(s)) battle(s, p, ev);
  if (ownable(sp)) {
    const pr = s.props[sp.i];
    if (!pr) s.stage = 'buy';
    else if (pr.owner !== p.id) {
      if (opt?.tenfold && sp.type === 'util' && !pr.mort) { s.dice = [d6(), d6()]; ev.push({ t: 'roll', p: p.id, d: s.dice, seed: Math.floor(rand() * 2 ** 31) }); }
      const amt = rent(s, sp.i, opt); if (amt && !block(s, p, 'rent', ev)) owe(s, p.id, pr.owner, amt, `rent for ${sp.name}`);
    }
  } else if (sp.type === 'fee') owe(s, p.id, null, sp.fee, sp.name);
  else if (sp.type === 'checkpoint') toFort(s, p, ev);
  else if (sp.type === 'card') s.stage = 'draw';
  if (inStorm(s, p.pos) && !s.debts.some(d => d.from === p.id && d.why === 'the sandstorm') && !block(s, p, 'storm', ev)) owe(s, p.id, null, s.storm.dmg, 'the sandstorm');
}
function drawCard(s, p, ev) {
  const { deck } = BOARD[p.pos];
  const n = s.decks[deck].shift(), c = CARDS[deck][n];
  ev.push({ t: 'card', p: p.id, deck: deck, n });
  if (c.free) p.free.push(deck); else s.decks[deck].push(n);
  if (c.cash > 0) { p.cash += c.cash; ev.push({ t: 'gain', p: p.id, amt: c.cash }); }
  if (c.cash < 0) owe(s, p.id, null, -c.cash, 'the card');
  if (c.each) for (const q of alive(s)) if (q !== p) c.each > 0 ? owe(s, q.id, p.id, c.each, 'the card') : owe(s, p.id, q.id, -c.each, 'the card');
  if (c.repair) owe(s, p.id, null, owned(s, p.id).reduce((t, i) => t + (s.props[i].houses === 5 ? c.repair[1] : s.props[i].houses * c.repair[0]), 0), 'repairs');
  if (c.jail) toFort(s, p, ev);
  if (c.back) move(s, p, -c.back, ev);
  if (c.to !== undefined) move(s, p, (c.to - p.pos + 40) % 40 || 40, ev);
  if (c.near) { let k = 1; while (BOARD[(p.pos + k) % 40].type !== c.near) k++; move(s, p, k, ev, { mult: 2, tenfold: true }); }
}
function next(s, ev) {
  const was = s.turn; do s.turn = (s.turn + 1) % s.players.length; while (cur(s).bankrupt);
  s.turnNo++; s.doubles = 0; s.again = false; s.dice = null; s.stage = 'roll'; if (s.turn <= was) { s.round++; if (royale(s)) weather(s, ev); } ev.push({ t: 'turn', p: cur(s).id });
}
function openAuction(s, i, ev) { s.auction = { i, bid: 0, by: null, in: alive(s).map(p => p.id) }; s.trade = null; ev.push({ t: 'auction', i }); }
function putBuilding(s, p, i, cost, ev) {
  const pr = s.props[i]; p.cash -= cost; if (++pr.houses === 5) { s.bank.hotels--; s.bank.houses += 4; } else s.bank.houses--; ev.push({ t: 'build', p: p.id, i, n: pr.houses, amt: cost });
}
function closeAuction(s, ev) {
  const a = s.auction; if (a.in.length > 1 || (a.in.length === 1 && !a.by)) return false;
  if (a.kind) { s.auction = null; if (a.by) putBuilding(s, P(s, a.by), a.at[a.by], a.bid, ev); return true; }
  if (a.seller) { if (a.by) { P(s, a.by).cash -= a.bid; P(s, a.seller).cash += a.bid; s.props[a.i].owner = a.by; ev.push({ t: 'buy', p: a.by, i: a.i, amt: a.bid, auction: true, from: a.seller }); } else ev.push({ t: 'unsold', i: a.i, from: a.seller }); }
  else if (a.by) { P(s, a.by).cash -= a.bid; s.props[a.i] = { owner: a.by, houses: 0, mort: false }; ev.push({ t: 'buy', p: a.by, i: a.i, amt: a.bid, auction: true }); }
  else ev.push({ t: 'unsold', i: a.i });
  s.auction = null; return true;
}
/** The auction clock ran out: the top bid wins, or nobody buys. */
export function expire(s, rng = Math.random) { const ev = [], a = s.auction; if (s.stage !== 'auction' || !a) return ev; rand = rng; a.in = a.by ? [a.by] : []; closeAuction(s, ev); settle(s, ev); return ev; }
/** Run everything that needs no decision, then stop at the next stage that does. */
function settle(s, ev) {
  s.stage = 'busy';
  while (s.phase === 'play') {
    if (s.auction) { s.stage = 'auction'; return; } // first, so a pending charge never eats a leading bid
    const d = s.debts[0];
    if (d) {
      const a = P(s, d.from); if (a.cash < d.amt) { s.stage = 'debt'; return; }
      a.cash -= d.amt; if (d.to) P(s, d.to).cash += d.amt;
      s.debts.shift(); ev.push({ t: 'pay', ...d }); continue;
    }
    if (s.auctionQ.length) { openAuction(s, s.auctionQ.shift(), ev); continue; }
    if (cur(s).bankrupt) { s.resume = s.then = null; next(s, ev); return; }
    if (s.resume) { s.stage = s.resume; s.resume = null; return; }
    if (s.then) { const n = s.then; s.then = null; move(s, cur(s), n, ev); if (['buy', 'draw'].includes(s.stage)) return; continue; }
    s.stage = s.again ? 'roll' : 'end'; return;
  }
}
function sellAll(s, i) { const pr = s.props[i], n = pr.houses; if (!n) return 0; n === 5 ? s.bank.hotels++ : s.bank.houses += n; pr.houses = 0; return n * GROUPS[BOARD[i].group].house / 2; }
function bankrupt(s, p, to, ev) {
  if (p.id !== cur(s).id && ['roll', 'buy', 'draw', 'end'].includes(s.stage)) s.resume = s.stage;
  const mine = owned(s, p.id); for (const i of mine) p.cash += sellAll(s, i);
  s.debts = s.debts.filter(d => d.from !== p.id && d.to !== p.id);
  const c = to && P(s, to);
  if (c) {
    c.cash += p.cash; c.free.push(...p.free);
    for (const i of mine) { s.props[i].owner = c.id; if (s.props[i].mort) owe(s, c.id, null, interest(i), 'mortgage interest'); }
  } else {
    for (const d of p.free) s.decks[d].push(CARDS[d].findIndex(x => x.free));
    for (const i of mine) { delete s.props[i]; s.auctionQ.push(i); }
  }
  p.cash = 0; p.free = []; p.jail = 0; p.bag = []; p.place = alive(s).length; p.bankrupt = true; if (c) c.kos++; ev.push({ t: 'bankrupt', p: p.id, to: c ? c.id : null, place: p.place });
  if (s.trade && [s.trade.from, s.trade.to].includes(p.id)) s.trade = null;
  if (s.auction?.seller === p.id) s.auction = null;
  if (s.auction) { const a = s.auction; a.in = a.in.filter(x => x !== p.id); if (a.by === p.id) { if (a.kind) s.auction = null; else { a.by = null; a.bid = a.seller ? a.min - 1 : 0; a.in = alive(s).map(q => q.id).filter(q => q !== a.seller); } } }
  const left = alive(s);
  if (left.length === 1) { s.phase = 'over'; s.stage = 'over'; s.winner = left[0].id; s.auction = s.trade = null; s.auctionQ = []; s.debts = []; ev.push({ t: 'win', p: left[0].id }); return; }
  if (s.auction) closeAuction(s, ev);
  settle(s, ev);
}

/** Apply one player's action. Changes `s` in place and returns events to animate. Throws a readable message if not allowed. */
export function act(s, id, a, rng = Math.random) {
  const ev = [], p = P(s, id) || fail('You are not in this game'); rand = rng;
  if (a.type === 'emote') { if (!int(a.n, 0, 5)) fail('No such emote'); return [{ t: 'emote', p: id, n: a.n }]; }
  if (s.phase === 'lobby') {
    if (a.type === 'char') { if (!CHARACTERS.some(c => c.id === a.char)) fail('No such character'); if (s.players.some(q => q !== p && q.char === a.char)) fail('Already taken'); p.char = a.char; }
    else if (a.type === 'mode') { if (s.players[0] !== p) fail('Only the host can choose'); if (!['royale', 'classic'].includes(a.mode)) fail('No such mode'); s.mode = a.mode; }
    else if (a.type === 'leave') s.players = s.players.filter(q => q !== p);
    else if (a.type === 'start') {
      if (s.players[0] !== p) fail('Only the host can start'); if (s.players.length < 3) fail('You need at least 3 players');
      shuffle(s.players, rng); for (const d of ['chance', 'chest']) s.decks[d] = shuffle(CARDS[d].map((_, i) => i), rng);
      s.phase = 'play'; s.stage = 'roll'; ev.push({ t: 'start' }); if (royale(s)) weather(s, ev); ev.push({ t: 'turn', p: cur(s).id });
    } else fail('The game has not started');
    return ev;
  }
  if (s.phase !== 'play') fail('The game is over');
  if (p.bankrupt) fail('You are out of the game');
  if (s.auction?.kind && ['sell', 'sellregion', 'mortgage'].includes(a.type)) fail('Wait for the auction to finish');
  const mine = cur(s) === p, need = (...st) => { if (!mine) fail('It is not your turn'); if (!st.includes(s.stage)) fail('You cannot do that now'); };
  const between = () => { if (!['roll', 'end'].includes(s.stage)) fail('Wait a moment, then try again'); }; // building and lifting are open to everyone between moves
  const i = a.i; if (a.type === 'mortgage' && s.auction?.i === i) fail('That is being auctioned');
  switch (a.type) {
    case 'roll': {
      need('roll'); s.trade = null;
      const d = s.dice = [d6(), d6()], dbl = d[0] === d[1], n = d[0] + d[1];
      ev.push({ t: 'roll', p: id, d, seed: Math.floor(rng() * 2 ** 31) }); s.stage = 'busy'; s.again = false;
      if (p.jail) {
        if (dbl) { p.jail = 0; ev.push({ t: 'free', p: id, how: 'doubles' }); s.then = n; }
        else if (p.jail === 3) { p.jail = 0; owe(s, id, null, BAIL, 'leaving Jail'); ev.push({ t: 'free', p: id, how: 'bail' }); s.then = n; }
        else { p.jail++; ev.push({ t: 'stuck', p: id }); }
      } else if (dbl && ++s.doubles === 3) toFort(s, p, ev);
      else { s.again = dbl; s.then = n; }
      settle(s, ev); break;
    }
    case 'bail': need('roll'); if (!p.jail) fail('You are not in Jail'); if (p.cash < BAIL) fail('Not enough cash');
      p.cash -= BAIL; p.jail = 0; ev.push({ t: 'pay', from: id, to: null, amt: BAIL, why: 'leaving Jail' }, { t: 'free', p: id, how: 'bail' }); break;
    case 'freecard': { need('roll'); if (!p.jail || !p.free.length) fail('You have no card to use');
      const d = p.free.shift(); s.decks[d].push(CARDS[d].findIndex(c => c.free)); p.jail = 0; ev.push({ t: 'free', p: id, how: 'card' }); break; }
    case 'draw': need('draw'); s.stage = 'busy'; drawCard(s, p, ev); if (!['buy', 'draw'].includes(s.stage)) settle(s, ev); break;
    case 'buy': { need('buy'); const sp = BOARD[p.pos]; if (p.cash < sp.price) fail('Not enough cash');
      p.cash -= sp.price; s.props[sp.i] = { owner: id, houses: 0, mort: false }; ev.push({ t: 'buy', p: id, i: sp.i, amt: sp.price }); settle(s, ev); break; }
    case 'decline': need('buy'); openAuction(s, p.pos, ev); s.stage = 'auction'; break;
    case 'bid': { const u = s.auction; if (s.stage !== 'auction' || !u.in.includes(id)) fail('You are not in this auction');
      if (u.by === id) fail('You already lead'); if (!int(a.amt, 1) || a.amt <= u.bid) fail(`Bid more than ${u.bid}`); if (a.amt > p.cash) fail('Not enough cash');
      if (u.kind) { const l = buildable(s, id, u.kind); u.at[id] = l.includes(i) ? i : l.at(-1); }
      u.bid = a.amt; u.by = id; ev.push({ t: 'bid', p: id, amt: a.amt }); if (closeAuction(s, ev)) settle(s, ev); break; }
    case 'pass': { const u = s.auction; if (s.stage !== 'auction' || !u.in.includes(id)) fail('You are not in this auction'); if (u.by === id) fail('You have the top bid');
      u.in = u.in.filter(x => x !== id); if (closeAuction(s, ev)) settle(s, ev); break; }
    case 'end': need('end'); s.trade = null; next(s, ev); break;
    case 'build': { between(); const e = buildError(s, id, i); if (e) fail(e); const cost = GROUPS[BOARD[i].group].house, kind = s.props[i].houses === 4 ? 'hotels' : 'houses';
      const rivals = s.bank[kind] === 1 ? alive(s).filter(q => q !== p && buildable(s, q.id, kind, cost).length) : [];
      if (!rivals.length) { putBuilding(s, p, i, cost, ev); break; }
      s.resume = s.stage; s.stage = 'auction'; s.trade = null; s.auction = { i, kind, at: { [id]: i }, bid: cost, by: id, in: [id, ...rivals.map(q => q.id)] }; ev.push({ t: 'auction', i, kind, p: id }); break; }
    case 'sell': { const e = sellError(s, id, i); if (e) fail(e); const pr = s.props[i];
      p.cash += GROUPS[BOARD[i].group].house / 2; if (pr.houses-- === 5) { s.bank.hotels++; s.bank.houses -= 4; } else s.bank.houses++; ev.push({ t: 'sell', p: id, i, n: pr.houses }); break; }
    case 'sellregion': { if (BOARD[i]?.type !== 'place' || !ownsGroup(s, id, i)) fail('Nothing to sell there'); const got = groupOf(i).reduce((n, j) => n + sellAll(s, j), 0); if (!got) fail('Nothing to sell there');
      p.cash += got; ev.push({ t: 'sell', p: id, i, n: 0 }); break; }
    case 'putup': { if (!mine) fail('Sell on your own turn'); if (!['roll', 'end', 'buy', 'debt'].includes(s.stage) || s.stage === 'debt' && s.debts[0].from !== id) fail('Wait a moment, then try again'); const e = putUpError(s, id, i); if (e) fail(e); const min = BOARD[i].mortgage;
      if (s.stage !== 'debt') s.resume = s.stage; s.stage = 'auction'; s.trade = null; s.auction = { i, bid: min - 1, min, by: null, seller: id, in: alive(s).filter(q => q !== p).map(q => q.id) }; ev.push({ t: 'auction', i, p: id, seller: id }); break; }
    case 'use': { if (!p.bag.includes(a.item)) fail('You do not have that'); need(...a.item === 'jeep' ? ['roll'] : ['roll', 'end']);
      if (a.item === 'jeep') { if (p.jail) fail('You cannot drive out of Jail'); if (!int(a.n, 1, 12)) fail('Choose 1 to 12'); }
      if (a.item === 'shield' && p.shield) fail('Your shield is already up');
      const q = P(s, a.to); if (a.item === 'falcon' && (!q || q === p || q.bankrupt)) fail('Choose a rival');
      if (a.item === 'power' && (!s.props[i] || s.props[i].owner === id)) fail('Choose a rival place');
      p.bag.splice(p.bag.indexOf(a.item), 1); ev.push({ t: 'use', p: id, item: a.item, to: a.item === 'power' ? s.props[i].owner : q?.id ?? null, i: a.item === 'power' ? i : null, n: a.item === 'jeep' ? a.n : null });
      if (a.item === 'shield') p.shield = true;
      if (a.item === 'power') s.props[i].dark = s.round + 1;
      if (a.item === 'falcon' && !block(s, q, 'falcon', ev)) { const amt = Math.min(FALCON, q.cash); q.cash -= amt; p.cash += amt; ev.push({ t: 'pay', from: q.id, to: id, amt, why: 'the falcon' }); }
      if (a.item === 'jeep') { s.trade = null; s.dice = [Math.ceil(a.n / 2), Math.floor(a.n / 2)]; s.again = false; s.stage = 'busy'; s.then = a.n; settle(s, ev); } break; }
    case 'mortgage': { const e = mortgageError(s, id, i); if (e) fail(e); s.props[i].mort = true; p.cash += BOARD[i].mortgage; ev.push({ t: 'mortgage', p: id, i }); break; }
    case 'lift': between(); if (s.props[i]?.owner !== id || !s.props[i].mort) fail('That is not mortgaged'); if (p.cash < liftCost(i)) fail('Not enough cash');
      p.cash -= liftCost(i); s.props[i].mort = false; ev.push({ t: 'lift', p: id, i }); break;
    case 'offer': { if (s.stage === 'auction') fail('Wait for the auction to finish'); if (s.trade) fail('Another trade is open');
      if (s.stage === 'debt' && s.debts[0].from !== id) fail('Wait for the debt to be settled');
      const side = x => ({ cash: x?.cash, cards: x?.cards, props: x?.props }), t = { from: id, to: a.to, give: side(a.give), get: side(a.get) }, e = tradeError(s, t); if (e) fail(e); s.trade = t; ev.push({ t: 'offer', p: id, to: a.to }); break; }
    case 'accept': { const t = s.trade; if (!t || t.to !== id) fail('There is no offer for you'); const e = tradeError(s, t); if (e) { s.trade = null; ev.push({ t: 'trade', ok: false, p: t.from, to: id }); break; }
      const f = P(s, t.from), hand = (x, A, B) => { A.cash -= x.cash; B.cash += x.cash; B.free.push(...A.free.splice(0, x.cards)); for (const j of x.props) s.props[j].owner = B.id; };
      hand(t.give, f, p); hand(t.get, p, f);
      for (const [x, B] of [[t.give, p], [t.get, f]]) for (const j of x.props) if (s.props[j].mort) B.cash -= interest(j);
      s.trade = null; ev.push({ t: 'trade', ok: true, p: f.id, to: id }); break; }
    case 'reject': { const t = s.trade; if (!t || ![t.to, t.from].includes(id)) fail('There is no offer for you'); s.trade = null; ev.push({ t: 'trade', ok: false, p: t.from, to: t.to }); break; }
    case 'bankrupt': if (s.stage !== 'debt' || s.debts[0].from !== id) fail('You have no debt to settle'); if (canRaise(s, id) >= s.debts[0].amt) fail('You can still raise the money'); bankrupt(s, p, s.debts[0].to, ev); break;
    case 'leave': bankrupt(s, p, s.stage === 'debt' && s.debts[0].from === id ? s.debts[0].to : null, ev); break;
    default: fail('Unknown action');
  }
  if (s.phase === 'play' && s.stage === 'debt') settle(s, ev);
  return ev;
}

/** A cautious move for a player who has dropped out, or null when nothing is waiting on them. */
export function autoMove(s, id) {
  if (s.phase !== 'play') return null;
  if (s.trade?.to === id) return { type: 'reject' };
  if (!waitingOn(s).includes(id)) return null;
  if (s.stage === 'debt') {
    const list = owned(s, id), sell = list.find(i => !sellError(s, id, i)); if (sell !== undefined) return { type: 'sell', i: sell };
    const built = list.find(i => s.props[i].houses); if (built !== undefined) return { type: 'sellregion', i: built };
    const m = list.find(i => !mortgageError(s, id, i)); return m !== undefined ? { type: 'mortgage', i: m } : { type: 'bankrupt' };
  }
  return { type: { roll: 'roll', draw: 'draw', buy: 'decline', auction: 'pass', end: 'end' }[s.stage] };
}
export const view = ({ decks, drops = [], ...s }) => ({ ...s, drops: drops.map(d => ({ i: d.i })) }); // deck order and crate contents stay secret
