// The radio: each player picks their own song. Songs play from the artists' official videos in YouTube's own player, which has to stay in view.
import { musicOn, toggleMusic } from './sound.js';
export const SONGS = [
  { id: 'H7rhMqTQ4WI', name: "C'est la vie", by: 'Khaled' },
  { id: 'rESGUAPreks', name: 'Hiya Hiya', by: 'Khaled and Pitbull' },
  { id: 'lhnmVSB-Rxc', name: 'Ghazali', by: 'Saad Lamjarred' },
  { id: 'oud', name: 'Oud and drum', by: 'Made for this game' },
];
const $ = q => document.querySelector(q); let api, player, now = null, playing = false, hint, changed = () => {};
let vol = localStorage.bilad_volume === undefined ? 45 : +localStorage.bilad_volume;
export const state = () => ({ now, playing, vol }), last = () => Math.max(0, SONGS.findIndex(s => s.id === localStorage.bilad_song)), onChange = f => { changed = f; };
const load = () => api ||= new Promise((ok, no) => { if (window.YT?.Player) return ok(); const t = setTimeout(() => no(Error('slow')), 12000); window.onYouTubeIframeAPIReady = () => { clearTimeout(t); ok(); }; const s = document.createElement('script'); s.src = 'https://www.youtube.com/iframe_api'; s.onerror = no; document.head.append(s); }).catch(e => { api = null; throw e; });
const oud = on => { if (musicOn() !== on) toggleMusic(); }, say = t => { $('#radio p').textContent = t; };
const set = on => { playing = on; const b = $('#radio [data-ui="rplay"]'); b.textContent = on ? '❚❚' : '▶'; b.setAttribute('aria-label', on ? 'Pause' : 'Play'); changed(); };
export async function play(i) {
  now = (i + SONGS.length) % SONGS.length; const s = SONGS[now], box = $('#radio'); localStorage.bilad_song = s.id; clearTimeout(hint); box.hidden = false; box.classList.toggle('plain', s.id === 'oud'); $('#radio b').textContent = s.name; say(s.by);
  if (s.id === 'oud') { player?.pauseVideo?.(); oud(true); return set(true); }
  oud(false); set(false); const want = now;
  try { await load(); } catch { return say('The song needs the internet. Try again'); } if (now !== want) return;
  const wake = () => { player.setVolume(vol); player.playVideo(); };
  if (player?.loadVideoById) { player.loadVideoById(s.id); wake(); }
  else if (!player) player = new YT.Player('screen', { width: 200, height: 200, videoId: s.id, playerVars: { autoplay: 1, playsinline: 1, rel: 0 }, events: { onReady: () => { const c = SONGS[now]; if (!c || c.id === 'oud') return; if (c.id !== s.id) player.loadVideoById(c.id); wake(); }, onError: () => say('This song will not play here. Pick another'), onStateChange: e => { if (now === null || SONGS[now].id === 'oud') return; if (e.data === 1) { clearTimeout(hint); say(SONGS[now].by); set(true); } if (e.data === 2) set(false); if (e.data === 0) play(now === 2 ? 0 : now + 1); } } });
  hint = setTimeout(() => { if (!playing) say('Tap the video once to start'); }, 4500);
}
export function pause() { if (now === null) return play(last()); if (SONGS[now].id === 'oud') { oud(!playing); return set(!playing); } playing ? player?.pauseVideo?.() : player?.playVideo?.(); }
export function stop() { player?.stopVideo?.(); oud(false); clearTimeout(hint); now = null; $('#radio').hidden = true; playing = false; changed(); }
export function volume(v) { vol = v; localStorage.bilad_volume = v; player?.setVolume?.(v); }
