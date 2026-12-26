import { DECKS } from '/shared/board.js';
import { drawIcon } from './icons.js';
// Nameplates and cards, drawn on canvas so Arabic letters join correctly.
const F = '"Readex Pro", sans-serif', INK = '#2c2019', PAPER = '#fffaf0';
const star = (c, x, y, r, k = .765, n = 8) => { c.beginPath(); for (let i = 0; i < n * 2; i++) { const a = i * Math.PI / n - Math.PI / 2, q = i % 2 ? r * k : r; c.lineTo(x + q * Math.cos(a), y + q * Math.sin(a)); } c.closePath(); };
const canvas = (w, h) => { const e = document.createElement('canvas'); e.width = w; e.height = h; return [e, e.getContext('2d')]; };
export const KIND = { gate: '#a3271f', fort: '#6b4a37', rest: '#24795a', checkpoint: '#23508a', card: '#8a5a2b', fee: '#6a5a4a', school: '#4a4a86', util: '#1f7a78' };
export function plaques(board, groups) {
  const W = 512, H = 192, [e, c] = canvas(W * 4, H * 10); board.forEach((s, i) => {
    const col = s.group ? groups[s.group].color : s.deck ? DECKS[s.deck].color : KIND[s.type]; c.save(); c.translate(i % 4 * W, Math.floor(i / 4) * H); const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#fdf7ea'); g.addColorStop(1, '#efe2c8'); c.fillStyle = g; c.fillRect(0, 0, W, H); c.fillStyle = col; c.fillRect(0, 0, W, 26); c.fillRect(0, H - 6, W, 6); c.globalAlpha = .16; c.fillRect(0, 26, W, 26); c.globalAlpha = 1;
    c.fillStyle = INK; const right = s.price ?? s.fee ?? (s.type === 'gate' ? '+200' : ''), room = right ? 344 : 470; const fit = (t, x, y, z, max, w = 600) => { do c.font = `${w} ${z}px ${F}`; while (c.measureText(t).width > max && (z -= 2) > 20); c.fillText(t, x, y); };
    c.textAlign = 'left'; c.direction = 'ltr'; fit(s.name, 20, 104, 56, room); if (s.real) { const n = c.measureText(s.name).width; c.fillStyle = col; if (n < 190) fit(s.real, 34 + n, 102, 32, room - n - 14); } c.fillStyle = '#6b4a37'; c.direction = 'rtl'; let z = 46; do c.font = `600 ${z}px ${F}`; while (c.measureText(s.ar).width > room && (z -= 2) > 20); const w = c.measureText(s.ar).width; c.textAlign = 'right'; c.fillText(s.ar, 20 + w, 164); c.direction = 'ltr';
    if (right) { c.strokeStyle = col; c.lineWidth = 5; c.beginPath(); c.roundRect(380, 66, 114, 96, 22); c.stroke(); c.globalAlpha = .2; c.fillStyle = col; c.fill(); c.globalAlpha = 1; c.fillStyle = INK; c.textAlign = 'center'; fit(String(right), 437, 133, 50, 98); } c.restore(); }); return e;
}
/** One side of a card: the patterned back, or the front when a card is given. */
export function cardFace(deck, card) {
  const W = 1024, H = 660, [e, c] = canvas(W, H), { name, ar, color } = DECKS[deck], gold = color; c.textAlign = 'center';
  const chest = (x, y, k, a, b) => { c.save(); c.translate(x, y); c.scale(k, k); c.fillStyle = a; c.beginPath(); c.moveTo(-100, -14); c.lineTo(-100, -40); c.quadraticCurveTo(-96, -84, -54, -84); c.lineTo(54, -84); c.quadraticCurveTo(96, -84, 100, -40); c.lineTo(100, -14); c.fill(); c.fillRect(-100, -4, 200, 84); c.fillStyle = b; for (const q of [-72, 56]) c.fillRect(q, -84, 16, 164); c.beginPath(); c.arc(0, 4, 21, 0, 7); c.fill(); c.fillStyle = a; c.fillRect(-4, -4, 8, 20); c.restore(); };
  const icon = (x, y, k, a, b) => { if (deck === 'chest') return chest(x, y, k, a, b); c.fillStyle = a; c.font = `700 ${250 * k}px ${F}`; c.textBaseline = 'middle'; c.fillText('?', x, y + 14 * k); c.textBaseline = 'alphabetic'; };
  const g = c.createLinearGradient(0, 0, W, H); g.addColorStop(0, '#fffaf0'); g.addColorStop(.55, '#fbf1de'); g.addColorStop(1, '#f1e2c6'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  c.globalAlpha = .10; c.strokeStyle = color; c.lineWidth = 3; for (let y = 0; y < 8; y++) for (let x = 0; x < 12; x++) { star(c, x * 94 - 5 + (y % 2) * 47, y * 94, 34); c.stroke(); } c.globalAlpha = 1; c.lineWidth = 10; c.strokeRect(14, 14, W - 28, H - 28);
  if (!card) {
    star(c, W / 2, 268, 186); c.lineWidth = 8; c.stroke(); c.globalAlpha = .2; c.fillStyle = color; c.fill(); c.globalAlpha = 1; icon(W / 2, 262, .98, color, PAPER); c.fillStyle = INK; c.font = `700 72px ${F}`; c.fillText(name, W / 2, 566);
  } else {
    c.fillStyle = color; c.fillRect(14, 14, W - 28, 128); c.fillStyle = PAPER; c.textAlign = 'left'; c.font = `700 56px ${F}`; c.fillText(name, 50, 98); c.textAlign = 'right'; c.direction = 'rtl'; c.font = `700 44px ${F}`; c.fillText(ar, W - 50, 95); c.direction = 'ltr'; c.textAlign = 'center';
    c.fillStyle = color; star(c, 206, 400, 172, .86); c.fill(); c.fillStyle = '#fffdf6'; star(c, 206, 400, 161, .86); c.fill(); drawIcon(c, card.art, 206, 400, 1.12, F);
    c.fillStyle = INK; let z = 56, lines; const room = 570; do { c.font = `600 ${z}px ${F}`; lines = ['']; for (const w of card.text.replace(/(Collect|Pay|clinic) (\d+\.)/g, '$1\u00a0$2').split(' ')) { const t = `${lines.at(-1)} ${w}`.trim(); if (c.measureText(t).width > room) lines.push(w); else lines[lines.length - 1] = t; } } while (lines.length * z * 1.24 > 420 && (z -= 2));
    lines.forEach((l, i) => c.fillText(l, 692, 402 + z * .34 + (i - (lines.length - 1) / 2) * z * 1.24));
  } return e;
}
