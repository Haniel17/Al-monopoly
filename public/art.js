import { DECKS } from '/shared/board.js';
import { drawIcon } from './icons.js';
// Nameplates and paving, drawn on canvas so Arabic letters join correctly.
const F = '"El Messiri", serif', INK = '#36170f';
const star = (c, x, y, r, k = .765, n = 8) => { c.beginPath(); for (let i = 0; i < n * 2; i++) { const a = i * Math.PI / n - Math.PI / 2, q = i % 2 ? r * k : r; c.lineTo(x + q * Math.cos(a), y + q * Math.sin(a)); } c.closePath(); };
const canvas = (w, h) => { const e = document.createElement('canvas'); e.width = w; e.height = h; return [e, e.getContext('2d')]; };
export const KIND = { gate: '#8e1f1b', fort: '#5c4033', rest: '#24795a', checkpoint: '#23508a', card: '#8a5a2b', fee: '#6a5a4a', school: '#34406b', util: '#1f7a78' };
export function plaques(board, groups) {
  const W = 512, H = 192, [e, c] = canvas(W * 4, H * 10); board.forEach((s, i) => {
    const col = s.group ? groups[s.group].color : s.deck ? DECKS[s.deck].color : KIND[s.type]; c.save(); c.translate(i % 4 * W, Math.floor(i / 4) * H); c.fillStyle = '#f6e9cd'; c.fillRect(0, 0, W, H); c.fillStyle = col; c.fillRect(0, 0, W, 34); c.fillRect(0, H - 9, W, 9);
    for (let k = 0; k < 15; k++) { c.fillStyle = k % 2 ? '#f0cd80' : '#f6e9cd'; const x = 18 + k * 34; c.beginPath(); c.moveTo(x - 11, 17); c.lineTo(x, 6); c.lineTo(x + 11, 17); c.lineTo(x, 28); c.fill(); }
    c.fillStyle = INK; const right = s.price ?? s.fee ?? (s.type === 'gate' ? '+200' : ''), room = right ? 356 : 470; const fit = (t, x, y, z, max, w = 700) => { do c.font = `${w} ${z}px ${F}`; while (c.measureText(t).width > max && (z -= 2) > 20); c.fillText(t, x, y); };
    c.textAlign = 'left'; c.direction = 'ltr'; fit(s.name, 20, 98, 58, room); c.direction = 'rtl'; c.textAlign = 'left'; const z = s.ar.length > 14 ? 42 : 52; c.font = `700 ${z}px ${F}`; const w = Math.min(room, c.measureText(s.ar).width); c.textAlign = 'right'; fit(s.ar, 20 + w, 160, z, room); c.direction = 'ltr';
    if (right) { c.fillStyle = col; star(c, 438, 112, 62, .86, 8); c.fill(); c.fillStyle = '#fff6e2'; c.textAlign = 'center'; fit(String(right), 438, 128, 50, 100); } c.restore(); }); return e;
}
export function paving() {
  const n = 512, [e, c] = canvas(n, n); c.fillStyle = '#d9c39b'; c.fillRect(0, 0, n, n); const tone = ['#e6d4b0', '#dfcaa2', '#ead9b8'];
  for (let y = 0; y < 2; y++) for (let x = 0; x < 2; x++) { const X = x * 256 + 128, Y = y * 256 + 128; c.fillStyle = tone[(x + y) % 3]; c.fillRect(X - 126, Y - 126, 252, 252); for (const [r, f] of [[112, '#cfb083'], [100, '#e9d8b6'], [46, '#b88a68'], [30, '#dcbd86']]) { star(c, X, Y, r); c.fillStyle = f; c.fill(); } for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { c.save(); c.translate(X + a * 128, Y + b * 128); c.rotate(Math.PI / 4); c.fillStyle = '#7d9a8e'; c.fillRect(-20, -20, 40, 40); c.fillStyle = '#ecdcbc'; c.fillRect(-9, -9, 18, 18); c.restore(); } } return e;
}
/** One side of a card: the patterned back, or the front when a card is given. */
export function cardFace(deck, card) {
  const W = 1024, H = 660, [e, c] = canvas(W, H), { name, ar, color } = DECKS[deck], cream = '#fbf0d8', gold = '#f1cd76'; c.textAlign = 'center';
  const chest = (x, y, k, a, b) => { c.save(); c.translate(x, y); c.scale(k, k); c.fillStyle = a; c.beginPath(); c.moveTo(-100, -14); c.lineTo(-100, -40); c.quadraticCurveTo(-96, -84, -54, -84); c.lineTo(54, -84); c.quadraticCurveTo(96, -84, 100, -40); c.lineTo(100, -14); c.fill(); c.fillRect(-100, -4, 200, 84); c.fillStyle = b; for (const q of [-72, 56]) c.fillRect(q, -84, 16, 164); c.beginPath(); c.arc(0, 4, 21, 0, 7); c.fill(); c.fillStyle = a; c.fillRect(-4, -4, 8, 20); c.restore(); };
  const icon = (x, y, k, a, b) => { if (deck === 'chest') return chest(x, y, k, a, b); c.fillStyle = a; c.font = `700 ${250 * k}px ${F}`; c.textBaseline = 'middle'; c.fillText('?', x, y + 14 * k); c.textBaseline = 'alphabetic'; };
  if (!card) {
    c.fillStyle = color; c.fillRect(0, 0, W, H); c.globalAlpha = .16; c.fillStyle = gold; for (let y = 0; y < 8; y++) for (let x = 0; x < 12; x++) { star(c, x * 94 - 5 + (y % 2) * 47, y * 94, 34); c.fill(); } c.globalAlpha = 1;
    c.strokeStyle = gold; c.lineWidth = 7; c.strokeRect(30, 30, W - 60, H - 60); c.lineWidth = 2; c.strokeRect(44, 44, W - 88, H - 88); c.fillStyle = gold; star(c, W / 2, 265, 186); c.fill(); c.fillStyle = color; star(c, W / 2, 265, 168); c.fill(); icon(W / 2, 262, .98, gold, color);
    c.fillStyle = color; c.fillRect(W / 2 - 330, 468, 660, 108); c.fillStyle = cream; c.font = `700 74px ${F}`; c.fillText(name, W / 2, 545);
  } else {
    c.fillStyle = cream; c.fillRect(0, 0, W, H); c.fillStyle = color; c.fillRect(0, 0, W, 150); c.fillStyle = gold; c.fillRect(0, 150, W, 7); c.strokeStyle = color; c.lineWidth = 14; c.strokeRect(7, 7, W - 14, H - 14);
    c.fillStyle = '#fff6e2'; c.textAlign = 'left'; c.font = `700 60px ${F}`; c.fillText(name, 46, 100); c.textAlign = 'right'; c.direction = 'rtl'; c.font = `700 48px ${F}`; c.fillText(ar, W - 46, 96); c.direction = 'ltr'; c.textAlign = 'center';
    const tint = deck === 'chest' ? '#d5e0cf' : '#f6d9b8'; c.fillStyle = gold; star(c, 206, 405, 172, .86); c.fill(); c.fillStyle = tint; star(c, 206, 405, 162, .86); c.fill(); drawIcon(c, card.art, 206, 405, 1.12, F);
    c.fillStyle = INK; let z = 60, lines; const room = 580; do { c.font = `700 ${z}px ${F}`; lines = ['']; for (const w of card.text.replace(/(Collect|Pay|clinic) (\d+\.)/g, '$1\u00a0$2').split(' ')) { const t = `${lines.at(-1)} ${w}`.trim(); if (c.measureText(t).width > room) lines.push(w); else lines[lines.length - 1] = t; } } while (lines.length * z * 1.22 > 420 && (z -= 2));
    lines.forEach((l, i) => c.fillText(l, 692, 408 + z * .3 + (i - (lines.length - 1) / 2) * z * 1.22));
  } return e;
}
