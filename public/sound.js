// Every sound is synthesised here: plucked strings, wooden clicks, coins and a frame drum.
let ctx, out, on = localStorage.bilad_sound !== 'off', music = false, timer;
const boot = () => { if (!ctx) { ctx = new (window.AudioContext || window.webkitAudioContext)(); out = ctx.createGain(); out.gain.value = on ? .55 : 0; const c = ctx.createDynamicsCompressor(); out.connect(c).connect(ctx.destination); } if (ctx.state === 'suspended') ctx.resume(); };
addEventListener('pointerdown', boot, { capture: true });
const cache = {};
function pluck(f, when = 0, vol = .5, len = 1.3) { if (!ctx) return; const k = f + '|' + len; // Karplus-Strong string
  if (!cache[k]) { const sr = ctx.sampleRate, n = Math.floor(sr * len), b = cache[k] = ctx.createBuffer(1, n, sr), d = b.getChannelData(0), p = Math.round(sr / f); for (let i = 0; i < n; i++) d[i] = i < p ? Math.random() * 2 - 1 : (d[i - p] + d[i - p + 1 < i ? i - p + 1 : i - p]) * .4975; }
  const s = ctx.createBufferSource(), g = ctx.createGain(), l = ctx.createBiquadFilter(); s.buffer = cache[k]; l.type = 'lowpass'; l.frequency.value = 2600; g.gain.value = vol; s.connect(l).connect(g).connect(out); s.start(ctx.currentTime + when); }
function hit(f, f2, dur, vol, type = 'sine', when = 0) { if (!ctx) return; const o = ctx.createOscillator(), g = ctx.createGain(), t = ctx.currentTime + when; o.type = type; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f2, t + dur); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.001, t + dur); o.connect(g).connect(out); o.start(t); o.stop(t + dur); }
function gust(len, vol) { if (!ctx) return; const n = Math.floor(ctx.sampleRate * len), b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.sin(i / n * Math.PI); const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(), t = ctx.currentTime; f.type = 'bandpass'; f.Q.value = 1.6; f.frequency.setValueAtTime(240, t); f.frequency.linearRampToValueAtTime(900, t + len * .5); f.frequency.linearRampToValueAtTime(280, t + len); g.gain.value = vol; s.buffer = b; s.connect(f).connect(g).connect(out); s.start(); }
const N = [146.8, 155.6, 185, 196, 220, 233.1, 261.6, 293.7]; // hijaz mode on D
export const sfx = {
  dice: v => { hit(900 + Math.random() * 500, 240, .05, Math.min(.5, v), 'triangle'); hit(320, 120, .07, Math.min(.35, v * .7)); }, step: () => hit(190, 90, .06, .10),
  coin: () => { hit(1900, 1850, .22, .12, 'sine'); hit(2850, 2800, .3, .09, 'sine', .06); }, pay: () => { hit(1500, 900, .16, .12); hit(1100, 600, .2, .1, 'sine', .08); },
  card: () => [0, 3, 5].forEach((n, i) => pluck(N[n] * 2, i * .09, .35)), turn: () => [4, 7].forEach((n, i) => pluck(N[n] * 2, i * .13, .5)), build: () => { hit(260, 80, .12, .4); hit(520, 200, .08, .2, 'triangle', .13); },
  bad: () => [3, 1, 0].forEach((n, i) => pluck(N[n], i * .16, .5)), win: () => [0, 2, 4, 7, 5, 4, 7].forEach((n, i) => pluck(N[n] * 2, i * .16, .5, 1.8)), bid: () => { pluck(N[4] * 2, 0, .3, .6); hit(700, 300, .06, .3, 'triangle'); },
  splash: () => { hit(520, 1300, .09, .16); hit(900, 260, .22, .12, 'sine', .06); }, hello: () => [5, 7].forEach((n, i) => pluck(N[n] * 2, i * .1, .3, .7)), gavel: () => [0, .17, .34].forEach(t => { hit(340, 90, .11, .5, 'triangle', t); hit(1500, 300, .03, .3, 'square', t); }),
  drop: () => { hit(1200, 300, .9, .10); hit(180, 60, .2, .4, 'sine', .9); }, loot: () => [4, 5, 7].forEach((n, i) => pluck(N[n] * 4, i * .07, .3, .8)), storm: () => gust(3.2, .5), tick: () => hit(1400, 1100, .03, .12, 'square'),
};
export const isOn = () => on, musicOn = () => music;
export function toggle() { on = !on; localStorage.bilad_sound = on ? 'on' : 'off'; boot(); out.gain.value = on ? .55 : 0; }
export function toggleMusic() { boot(); music = !music; clearInterval(timer); let i = 4, b = 0; if (music) timer = setInterval(() => { if (document.hidden) return; b = (b + 1) % 16; if ([0, 6, 10].includes(b)) hit(110, 62, .22, .13); if ([4, 12, 14].includes(b)) hit(420, 260, .05, .04, 'triangle'); if (Math.random() < (b % 4 ? .34 : .8)) { i = Math.max(0, Math.min(7, i + Math.floor(Math.random() * 5) - 2)); pluck(N[i], 0, .17, 1.8); } }, 240); }
