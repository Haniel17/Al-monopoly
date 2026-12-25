import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import * as CANNON from 'cannon-es';
import { BOARD, GROUPS, FORT } from '/shared/board.js';
import { vault } from '/shared/engine.js';
import { plaques, cardFace } from './art.js';
import * as Land from './land.js'; import * as Fx from './fx.js';
import { sfx } from './sound.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), H = 10.2, TW = 1.6, C = 3, TOP = .072, clamp = THREE.MathUtils.clamp, TAU = Math.PI * 2;
export const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const canvas = document.querySelector('#view');
const R = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
let ratio = Math.min(devicePixelRatio, 2); R.setPixelRatio(ratio); R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.0; R.shadowMap.enabled = true; R.shadowMap.type = THREE.VSMShadowMap; /* the default type draws everything dark in the iPhone simulator's Safari */ R.shadowMap.autoUpdate = false;
const S = new THREE.Scene(), cam = new THREE.PerspectiveCamera(33, 2, .2, 190), sunDir = V(-.55, .62, .52).normalize();

// ---------- golden hour ----------
const skyMat = g => new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { s: { value: sunDir }, g: { value: g } }, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: 'varying vec3 d;uniform vec3 s;uniform float g;void main(){vec3 n=normalize(d);float h=n.y;vec3 c=mix(vec3(.96,.80,.60),vec3(.72,.82,.80),smoothstep(0.,.14,h));c=mix(c,vec3(.16,.46,.70),smoothstep(.10,.62,h));c=mix(c,vec3(.30,.36,.22),smoothstep(0.,-.12,h));float k=max(dot(n,s),0.);c+=vec3(1.,.66,.36)*(pow(k,7.)*.40+pow(k,350.)*g);gl_FragColor=vec4(c,1.);}' });
S.add(new THREE.Mesh(new THREE.SphereGeometry(170, 40, 20), skyMat(3)));
{ const e = new THREE.Scene(); e.add(new THREE.Mesh(new THREE.SphereGeometry(10, 40, 20), skyMat(24))); S.environment = new THREE.PMREMGenerator(R).fromScene(e, .02).texture; S.environmentIntensity = .78; }
S.fog = new THREE.Fog(0xe6cfae, 38, 140); const clearFog = new THREE.Color(0xe6cfae), dustFog = new THREE.Color(0xc98d54);
const sun = new THREE.DirectionalLight(0xffdfb4, 3.5); sun.position.copy(sunDir).multiplyScalar(30); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -17.5, right: 17.5, top: 16, bottom: -16, near: 4, far: 58 }); sun.shadow.bias = -.0005; sun.shadow.normalBias = .03; S.add(sun);
const tex = (c, rep) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy()); if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); } return t; };
const flat = (w, d, mat, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), mat); m.position.set(x, y, z); m.receiveShadow = true; S.add(m); return m; };

// ---------- board geometry: u is a position along the road, 0..40 ----------
const spin = (x, y, s) => { for (s = ((s % 4) + 4) % 4; s--;) [x, y] = [y, -x]; return [x, y]; };
const local = (i, x, y) => { const s = Math.floor(i / 10), k = i % 10; const [a, b] = spin((k ? H - C - TW * (k - .5) : H - 1.5) + x, -H + y, s); return V(a, 0, -b); }; // x along, y inward from the outer edge
const lane = i => { i = ((i % 40) + 40) % 40; const s = Math.floor(i / 10), k = i % 10, [a, b] = spin(k ? H - C - TW * (k - .5) : H - 1.275, -H + 1.275, s); return V(a, TOP, -b); };
const yawAt = u => { u = ((u % 40) + 40) % 40; const s = Math.floor(u / 10), k = u - s * 10, e = t => t * t * (3 - 2 * t); let q = s; if (k > 9) q = s + e((k - 9) / 2); else if (k < 1) q = s - 1 + e((k + 1) / 2); return -q * Math.PI / 2; };
const mark = (m, i, x, y, h) => { const p = local(i, x, y); m.makeRotationY(-Math.floor(i / 10) * Math.PI / 2); m.setPosition(p.x, h, p.z); return m; };

// ---------- loading ----------
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), get = n => loader.loadAsync(`/models/${n}.glb`);
const chars = {}, thumbs = {}; export const portrait = id => thumbs[id] || '';
export async function loadCharacters() {
  await Promise.all(['salim', 'maryam', 'camel', 'oryx', 'leopard', 'turtle'].map(async id => { const g = await get('char-' + id); g.scene.traverse(o => { if (o.isMesh) { o.frustumCulled = false; } }); chars[id] = g; }));
  const s = new THREE.Scene(), c = new THREE.PerspectiveCamera(26, 1, .1, 20), l = new THREE.DirectionalLight(0xffe6c4, 3.2); s.environment = S.environment; l.position.set(-1, 2, 2.4); s.add(l); R.setPixelRatio(1); R.setSize(192, 192, false); R.setClearColor(0, 0);
  for (const [id, g] of Object.entries(chars)) { s.add(g.scene); const b = new THREE.Box3().setFromObject(g.scene), z = b.getSize(V()), hum = id === 'salim' || id === 'maryam', t = V(0, hum ? b.max.y - .13 : b.max.y * (id === 'turtle' ? .5 : id === 'leopard' ? .72 : .60), hum || id === 'turtle' ? 0 : z.z * .16), r = hum ? .98 : Math.max(z.y, id === 'turtle' ? .5 : .5) * 2.35; c.position.set(t.x + r * .52, t.y + r * .16, t.z + r * .84); c.lookAt(t); g.scene.visible = true; R.render(s, c); thumbs[id] = canvas.toDataURL('image/png'); s.remove(g.scene); }
  R.setPixelRatio(ratio); resize();
}
const palmSpots = [], stock = {}; let dieSrc, loaded = false;
export async function loadBoard(progress) {
  const names = ['props', 'base', 'side0', 'side1', 'side2', 'side3', 'palace', 'mosque', 'hajar']; let n = 0; const tick = p => p.then(v => (progress(++n / 14), v));
  const [g, lists] = await Promise.all([Promise.all(names.map(x => tick(get(x)))), Promise.all(['0', '1', '2', '3', 'palace'].map(x => tick(fetch(`/models/props-${x}.json`).then(r => r.json())))), document.fonts.load('700 40px "El Messiri"', 'مسقط'), document.fonts.load('700 40px "El Messiri"', 'Muscat'), document.fonts.load('500 40px "El Messiri"', 'Muscat')]);
  const by = Object.fromEntries(names.map((x, i) => [x, g[i].scene]));
  const still = (o, cut) => { o.updateMatrixWorld(true); o.traverse(m => { m.matrixAutoUpdate = false; if (m.isMesh) { m.castShadow = m.receiveShadow = true; if (m.material.map) m.material.map.anisotropy = 4; if (!done.has(m.material)) { done.add(m.material); const metal = m.material.metalness > .5; Land.paint(m.material, cut ? { rough: metal ? .1 : .75, moss: metal ? 0 : .4, cut: 10.2, size: 1.2 } : { rough: metal ? .08 : .34, foot: .34, size: 2.2 }); } } }); }, done = new Set();
  for (const k of ['side0', 'side1', 'side2', 'side3', 'palace', 'mosque']) { S.add(by[k]); still(by[k]); }
  for (let s = 0; s < 4; s++) { const b = by.base.clone(true); b.rotation.y = -s * Math.PI / 2; S.add(b); still(b, true); }
  const hz = by.hajar; hz.traverse(o => { if (o.isMesh) { const p = o.geometry.attributes.position, nn = o.geometry.attributes.normal, c = new Float32Array(p.count * 3), a = new THREE.Color(0xa57656), b = new THREE.Color(0x60463a), t = new THREE.Color(); for (let i = 0; i < p.count; i++) { t.copy(a).lerp(b, clamp((1 - nn.getY(i)) * 1.5 + .25 * Math.sin(p.getY(i) * 5), 0, 1)); c.set([t.r, t.g, t.b], i * 3); } o.geometry.setAttribute('color', new THREE.BufferAttribute(c, 3)); o.material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 }); } }); S.add(hz); still(hz); hz.traverse(o => { o.castShadow = o.receiveShadow = false; });
  flat(14.4, 14.4, Land.paint(new THREE.MeshStandardMaterial({ map: Land.paveMap(), roughness: .8 }), { rough: .55, moss: .3, size: .9 }), 0, .075, 0);
  // nameplates
  { const a = plaques(BOARD, GROUPS), pos = [], uv = [], idx = [], m = new THREE.Matrix4(), v = V(); BOARD.forEach((_, i) => { mark(m, i, 0, .32, .0785); const o = pos.length / 3; for (const [x, z, s, t] of [[-.76, .285, 0, 0], [.76, .285, 1, 0], [.76, -.285, 1, 1], [-.76, -.285, 0, 1]]) { v.set(x, 0, z).applyMatrix4(m); pos.push(v.x, v.y, v.z); uv.push((i % 4 + s) / 4, 1 - (Math.floor(i / 4) + 1 - t) / 10); } idx.push(o, o + 1, o + 2, o, o + 2, o + 3); }); const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); q.setIndex(idx); q.computeVertexNormals(); const p = new THREE.Mesh(q, Land.paint(new THREE.MeshStandardMaterial({ map: tex(a), roughness: .6 }), { rough: .16, size: 2 })); p.receiveShadow = true; S.add(p); }
  const src = n => { const o = by.props.getObjectByName(n), l = []; o.updateMatrixWorld(true); o.traverse(m => m.isMesh && l.push(m)); return l; };
  const inst = (name, count) => src(name).map(m => { const q = new THREE.InstancedMesh(m.geometry, m.material, count); q.castShadow = q.receiveShadow = true; q.frustumCulled = false; q.count = 0; S.add(q); q.userData.base = m.matrixWorld.clone(); return q; });
  const palms = lists.flat(), pm = inst('Palm', palms.length), m4 = new THREE.Matrix4(); palms.forEach(([, x, y, z, k, r], i) => { m4.compose(V(x, z, -y), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, r, 0)), V(k, k, k)); pm.forEach(q => q.setMatrixAt(i, m4.clone().multiply(q.userData.base))); }); pm.forEach(q => { q.count = palms.length; if (q.material.name === 'frond') q.material.side = THREE.DoubleSide; Land.paint(q.material, { rough: .3, sway: .03 }); }); Land.build(S, { chars, sunDir }); Fx.start(S, mark);
  stock.house = inst('House', 88); stock.resort = inst('Resort', 22);
  dieSrc = by.props.getObjectByName('Die'); makeDice(); makeFlags(); makeDecks(); makeShields(); loaded = true; R.shadowMap.needsUpdate = true;
}

// ---------- blob shadows, flags, buildings ----------
const blobTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 2, 32, 32, 31); g.addColorStop(0, 'rgba(40,18,8,.62)'); g.addColorStop(.55, 'rgba(40,18,8,.28)'); g.addColorStop(1, 'rgba(40,18,8,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const blob = r => { const m = new THREE.Mesh(new THREE.PlaneGeometry(r, r).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); m.renderOrder = 1; S.add(m); return m; };
let poles, cloths; const wave = { value: 0 };
function makeFlags() {
  poles = new THREE.InstancedMesh(new THREE.CylinderGeometry(.011, .014, .62, 6).translate(0, .31, 0), new THREE.MeshStandardMaterial({ color: 0xd9b25c, metalness: 1, roughness: .35 }), 40);
  const m = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: .75 }); m.onBeforeCompile = s => { s.uniforms.uT = wave; s.vertexShader = 'uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed.z+=sin(position.x*22.-uT*5.+instanceMatrix[3][0]*3.)*.035*position.x/.26;'); };
  cloths = new THREE.InstancedMesh(new THREE.PlaneGeometry(.26, .17, 8, 1).translate(.13, .52, 0), m, 40); for (const q of [poles, cloths]) { q.count = 0; q.frustumCulled = false; S.add(q); }
}
let built = '';
function dress(s, pop = -1) {
  const m = new THREE.Matrix4(), c = new THREE.Color(); let n = 0, h = 0, r = 0; popping.length = 0;
  for (const [k, pr] of Object.entries(s.props)) { const i = +k; mark(m, i, -.70, 1.63, .15); poles.setMatrixAt(n, m); cloths.setMatrixAt(n, m); cloths.setColorAt(n++, c.set(pr.mort ? '#8d8078' : s.players.find(p => p.id === pr.owner).color));
    const put = (list, idx, x, fresh) => { mark(m, i, x, .81, .085); if (fresh) popping.push({ list, idx, m: m.clone(), t: 0 }); const w = m.clone(); if (fresh) w.scale(V(.001, .001, .001)); list.forEach(q => q.setMatrixAt(idx, w.clone().multiply(q.userData.base))); };
    if (pr.houses === 5) put(stock.resort, r++, 0, pop === i); else for (let j = 0; j < pr.houses; j++) put(stock.house, h++, -.51 + .34 * j, pop === i && j === pr.houses - 1); }
  poles.count = cloths.count = n; stock.house.forEach(q => { q.count = h; q.instanceMatrix.needsUpdate = true; }); stock.resort.forEach(q => { q.count = r; q.instanceMatrix.needsUpdate = true; }); poles.instanceMatrix.needsUpdate = cloths.instanceMatrix.needsUpdate = true; if (cloths.instanceColor) cloths.instanceColor.needsUpdate = true;
  const sig = JSON.stringify(Object.entries(s.props).map(([i, p]) => [i, p.houses])); if (sig !== built) { built = sig; R.shadowMap.needsUpdate = true; }
}
const popping = [];

// ---------- characters ----------
const tokens = new Map(); let state = null;
function token(p) {
  let t = tokens.get(p.id); if (t && t.char === p.char) return t; if (t) remove(t);
  const g = chars[p.char].scene, mix = new THREE.AnimationMixer(g), clip = n => mix.clipAction(chars[p.char].animations.find(a => a.name === n)); t = { id: p.id, char: p.char, g, mix, walk: clip('walk'), idle: clip('idle'), blob: blob(p.char === 'salim' || p.char === 'maryam' ? .52 : .72), u: p.pos, goal: V(), face: 0, go: 0 };
  t.ring = new THREE.Mesh(new THREE.RingGeometry(.235, .285, 40).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: p.color, transparent: true, opacity: .95, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 })); t.ring.renderOrder = 2; S.add(g, t.ring); t.idle.play(); t.walk.play(); t.walk.setEffectiveWeight(0); t.idle.time = Math.random() * 2; tokens.set(p.id, t); t.fresh = true; return t;
}
function remove(t) { S.remove(t.g, t.blob, t.ring); t.mix.stopAllAction(); tokens.delete(t.id); }
const travel = u => { const s = Math.floor((((u % 40) + 40) % 40) / 10); return -Math.PI / 2 - s * Math.PI / 2; }; // heading along the road
function spots(s) {
  const at = {}; for (const p of s.players) if (!p.bankrupt) (at[p.jail ? 'j' : p.pos] ||= []).push(p);
  for (const [k, l] of Object.entries(at)) l.forEach((p, n) => { const t = token(p); if (k === 'j') { t.goal.copy(local(FORT, -.98 + .20 * (n % 5), 1.90 + .22 * (n > 4))).setY(.17); t.face = yawAt(FORT); } else { const i = +k, corner = i % 10 === 0, c = lane(i), f = travel(i), many = l.length > 1; const a = many ? [0, .44, -.44][n % 3] : 0, b = l.length > 3 ? (n < 3 ? .13 : -.13) : 0; t.goal.set(c.x + Math.sin(f) * a * (corner ? .55 : 1), TOP, c.z + Math.cos(f) * a * (corner ? .55 : 1)).add(V(Math.sin(yawAt(i)) * b, 0, Math.cos(yawAt(i)) * b)); t.face = f + 1.05; if (corner && many) { t.goal.copy(local(i, n % 2 ? .80 : .20, [1.42, .86, 1.98][n >> 1])).setY(TOP); t.face = yawAt(i) + .45; } } t.u = p.pos; if (t.fresh) { t.g.position.copy(t.goal); t.g.rotation.y = t.face; t.fresh = false; } });
}
export function sync(s) { state = s; if (!loaded || s.phase === 'lobby') { for (const t of [...tokens.values()]) remove(t); if (loaded) { Fx.weather(null); Fx.spot(null); } dust = 0; return; } const live = new Set(s.players.filter(p => !p.bankrupt).map(p => p.id)); for (const t of [...tokens.values()]) if (!live.has(t.id)) remove(t); spots(s); dress(s); Fx.weather(s); Land.vaultCoins(vault(s) / 20580); dust = s.mode === 'royale' ? (s.storm?.phase || 0) * .2 : 0; if (!s.auction) Fx.spot(null); }
let dust = 0, dustNow = 0;

// ---------- effects the rules call for ----------
let shields; function makeShields() { shields = new THREE.InstancedMesh(new THREE.SphereGeometry(.42, 24, 16), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uT: Land.time }, vertexShader: 'varying vec3 n,e,p;void main(){vec4 q=instanceMatrix*vec4(position,1.);p=position;vec4 v=modelViewMatrix*q;n=normalize(normalMatrix*normal);e=normalize(-v.xyz);gl_Position=projectionMatrix*v;}', fragmentShader: 'uniform float uT;varying vec3 n,e,p;void main(){float f=pow(1.-max(dot(n,e),0.),2.2);gl_FragColor=vec4(.35,.85,1.,f*.9+.07*step(.92,sin(p.y*30.-uT*4.)));}' }), 6); shields.count = 0; shields.frustumCulled = false; shields.renderOrder = 6; S.add(shields); }
const spotOf = id => { const t = tokens.get(id); return id && t ? t.g.position.clone().setY(t.g.position.y + .55) : V(Land.bankSpot.x, .8, Land.bankSpot.z + 1); };
export const coins = (from, to, amt) => { if (!quick.on && loaded) Fx.fly(spotOf(from), spotOf(to), clamp(Math.round(amt / 22), 4, 18)); };
export const emote = (id, text) => { const t = tokens.get(id); if (t && !quick.on) { Fx.bubble(id, text, () => tokens.has(id) ? t.g.position.clone().setY(t.g.position.y + .95) : null); t.hop = .7; } };
export const shine = (id, color, n) => { if (loaded && !quick.on) Fx.burst(spotOf(id), color, n); };
export const shineTile = (i, color, n) => { if (loaded && !quick.on) Fx.burst(local(i, 0, 1.28).setY(.3), color, n); };
export const dropCrate = i => { if (loaded && !quick.on) Fx.crate(i); };
export const spotlight = i => Fx.spot(i === null ? null : local(i, 0, 1.9));

// ---------- time ----------
const jobs = new Set(); export const quick = { on: false };
const tween = (ms, fn) => new Promise(done => { if (quick.on || calm && ms > 700) ms = Math.min(ms, quick.on ? 0 : 500); if (!ms) { fn(1); return done(); } jobs.add({ t: 0, ms, fn, done }); }); export const wait = ms => tween(ms, () => {});
export function hurry() { quick.on = true; for (const j of jobs) { j.fn(1); j.done(); } jobs.clear(); }

// ---------- camera: one orbit rig that glides between goals ----------
const rig = { t: V(), yaw: 0, pitch: .7, dist: 30 }, goal = { t: V(), yaw: 0, pitch: .7, dist: 30 }, user = { yaw: 0, pitch: 0, zoom: 1 }; let mode = 'orbit', focus = null, shift = 0, shiftNow = 0, speed = 2.6;
export const look = (m, id) => { if (m !== mode || id !== focus) { user.yaw = user.pitch = 0; user.zoom = 1; } mode = m; focus = id ?? focus; speed = m === 'dice' ? 3.6 : 2.7; }; export const viewMode = () => mode; export const setShift = px => { shift = px; };
function aim(now) {
  if (mode === 'follow' && tokens.has(focus)) { const t = tokens.get(focus), y = yawAt(t.u), p = t.g.position; goal.t.set(p.x - Math.sin(y) * .62, .40, p.z - Math.cos(y) * .62); goal.yaw = y; goal.pitch = .56; goal.dist = 6.3; }
  else if (mode === 'dice') { goal.t.set(-.1, .35, 3.0); goal.yaw = 0; goal.pitch = .66; goal.dist = 9.6; }
  else if (mode === 'deck') { goal.t.set(DECK[focus], .15, 6.42); goal.yaw = 0; goal.pitch = .95; goal.dist = 4.6; }
  else if (mode === 'bank') { goal.t.copy(Land.bankSpot).setY(.85); goal.yaw = .12; goal.pitch = .34; goal.dist = 7.2; }
  else if (mode === 'auction') { const p = local(focus, 0, 1.75); goal.t.set(p.x, .4, p.z); goal.yaw = yawAt(focus) + (calm ? 0 : Math.sin(now * .00035) * .55); goal.pitch = .46; goal.dist = 5.6; }
  else if (mode === 'tile') { const p = local(focus, 0, 1.62); goal.t.set(p.x, .34, p.z); goal.yaw = yawAt(focus); goal.pitch = .56; goal.dist = 6.3; }
  else { goal.t.set(0, 0, mode === 'orbit' ? 0 : 1.1); goal.yaw = mode === 'orbit' && !calm ? now * .00005 : 0; goal.pitch = mode === 'orbit' ? .42 : 1.0; goal.dist = mode === 'orbit' ? 25 : 35.5; }
}
function drive(dt, now) {
  aim(now); const k = 1 - Math.exp(-dt * speed), z = clamp(user.zoom, .45, 1.9); rig.t.lerp(goal.t, k); let dy = (goal.yaw + user.yaw - rig.yaw) % TAU; if (dy > Math.PI) dy -= TAU; if (dy < -Math.PI) dy += TAU; rig.yaw += dy * k; rig.pitch += (clamp(goal.pitch + user.pitch, .12, 1.5) - rig.pitch) * k; rig.dist += (goal.dist * z - rig.dist) * k; const far = Math.max(0, rig.t.distanceTo(goal.t) - 1.5), dist = rig.dist + far * .7, pitch = Math.min(1.5, rig.pitch + far * .06), c = Math.cos(pitch) * dist; // rise over the mosque on long flights
  cam.position.set(rig.t.x + Math.sin(rig.yaw) * c, rig.t.y + Math.sin(pitch) * dist, rig.t.z + Math.cos(rig.yaw) * c); cam.lookAt(rig.t); shiftNow += (shift - shiftNow) * (1 - Math.exp(-dt * 6)); const w = innerWidth, h = innerHeight; if (Math.abs(shiftNow) > .5) cam.setViewOffset(w, h, shiftNow / 2, 0, w, h); else cam.clearViewOffset();
}
{ const pts = new Map(); let gap = 0, moved = 0; const D = () => { const [a, b] = [...pts.values()]; return Math.hypot(a.x - b.x, a.y - b.y); };
  canvas.addEventListener('pointerdown', e => { canvas.setPointerCapture(e.pointerId); pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (pts.size === 1) moved = 0; if (pts.size === 2) { gap = D(); moved = 99; } });
  canvas.addEventListener('pointermove', e => { const p = pts.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; moved += Math.abs(dx) + Math.abs(dy); if (pts.size === 1 && moved > 8) { user.yaw -= dx * .006; user.pitch = clamp(user.pitch + dy * .005, -.6, .9); } else if (pts.size === 2) { const g = D(); user.zoom = clamp(user.zoom * gap / g, .45, 1.9); gap = g; } });
  const up = e => { const had = pts.delete(e.pointerId); if (e.type === 'pointerup' && had && !pts.size && moved < 9) tap(e.clientX, e.clientY); }; canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up); canvas.addEventListener('wheel', e => { e.preventDefault(); user.zoom = clamp(user.zoom * Math.exp(e.deltaY * .001), .45, 1.9); }, { passive: false }); }
let onTile = () => {}; export const onTap = f => { onTile = f; }; const ray = new THREE.Raycaster();
function tap(x, y) { if (mode === 'deck') return onTile('deck'); ray.setFromCamera(new THREE.Vector2(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2), cam); const p = ray.ray.intersectPlane(new THREE.Plane(V(0, 1, 0), -.25), V()); if (!p) return; const w = ray.ray.intersectPlane(new THREE.Plane(V(0, 1, 0), -Land.WATER), V()); if (w && Land.isWater(w.x, w.z)) { Land.ripple(w.x, w.z); Fx.burst(w, '#c9fff4', 12, 1.6); return sfx.splash(); }
  for (const q of Land.people) if (ray.ray.distanceToPoint(q.at.clone().setY(q.at.y + .35)) < .5) { q.wave = 1.8; q.g.rotation.y = Math.atan2(cam.position.x - q.at.x, cam.position.z - q.at.z); Fx.bubble(q, { salim: '👋', maryam: '😊', camel: '🐪', oryx: '🦌' }[q.id], () => q.at.clone().setY(q.at.y + .95)); return sfx.hello(); }
  if (p.distanceTo(V(Land.bankSpot.x, .25, Land.bankSpot.z)) < 1.5) { Fx.burst(V(Land.bankSpot.x, 1.2, Land.bankSpot.z + .8), '#ffd76a', 24); return onTile('bank'); } if (p.distanceTo(V(-5.4, .25, -2.4)) < 1.3) { Fx.burst(V(-5.4, .4, -2.4), '#bff8ff', 26, 2.6); return sfx.splash(); }
  for (let s = 0; s < 4; s++) { const [a, b] = spin(p.x, -p.z, 4 - s); if (b + H < 0 || b + H > C || a > H || a < -H + C) continue; return onTile(s * 10 + (a > H - C ? 0 : 1 + Math.floor((H - C - a) / TW))); } }

// ---------- the two card decks, face down on the plaza ----------
const DECK = { chance: -1.35, chest: 1.35 }, CW = 1.3, CD = CW * 660 / 1024, flying = {}; let held, pinned = null;
function makeDecks() {
  const edge = new THREE.MeshStandardMaterial({ color: 0xf3e6c8, roughness: .8 }), wood = new THREE.MeshStandardMaterial({ color: 0x5a2c17, roughness: .5 }), brass = new THREE.MeshStandardMaterial({ color: 0xd9b25c, metalness: 1, roughness: .35 });
  for (const k in DECK) {
    const back = tex(cardFace(k)), top = new THREE.MeshStandardMaterial({ map: back, roughness: .55 }), g = new THREE.Group(); g.position.set(DECK[k], .078, 6.42);
    for (const [w, h, d, y, m] of [[CW + .26, .05, CD + .26, .025, brass], [CW + .20, .07, CD + .20, .035, wood]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.y = y; g.add(b); }
    for (let i = 0; i < 9; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(CW, .022, CD), [edge, edge, i === 8 ? top : edge, edge, edge, edge]); b.position.y = .083 + i * .025; b.rotation.y = Math.sin(i * 5.3 + DECK[k]) * .022; g.add(b); }
    g.traverse(o => { o.castShadow = o.receiveShadow = true; }); S.add(g);
    const face = map => new THREE.MeshBasicMaterial({ map, toneMapped: false, transparent: true }), c = new THREE.Group(), a = new THREE.Mesh(new THREE.PlaneGeometry(CW, CD), face(back)), f = new THREE.Mesh(a.geometry, face(null)); a.rotation.y = Math.PI; c.add(a, f); c.visible = false; S.add(c); flying[k] = { c, f }; // the front faces +z
  }
}
const DOWN = new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI / 2, 0, Math.PI, 'XYZ')), ease = e => e * e * (3 - 2 * e);
const facing = v => { const h = 2 * Math.tan(cam.fov * Math.PI / 360), d = Math.max(CD / (.66 * h), CW / (.62 * h * cam.aspect)); return v.set(0, 0, -d).applyQuaternion(cam.quaternion).add(cam.position); };
/** Lift the top card, turn it over and hold it up to the camera. */
export async function drawCard(deck, card) {
  look('deck', deck); const { c, f } = flying[deck]; f.material.map?.dispose(); f.material.map = tex(cardFace(deck, card)); f.material.needsUpdate = true; await wait(900);
  const a = V(DECK[deck], .375, 6.42), b = V(), q = new THREE.Quaternion(), lift = V(); c.visible = true; held = c;
  await tween(1150, t => { const e = ease(t); facing(b); lift.copy(a).lerp(b, e); lift.y += Math.sin(e * Math.PI) * .35; c.position.copy(lift); q.copy(DOWN).slerp(cam.quaternion, e); c.quaternion.copy(q); });
  pinned = c; // the camera may still be settling on a slow phone
}
export async function putCard() { const c = held; if (!c) return; held = pinned = null; const p = c.position.clone(), d = V(0, -1, 0).applyQuaternion(cam.quaternion); await tween(320, t => { c.position.copy(p).addScaledVector(d, t * t * 1.6); }); c.visible = false; }

// ---------- dice: simulate the throw, then turn each die so the host's number lands up ----------
const HD = .33, UP = { 1: V(0, 1, 0), 6: V(0, -1, 0), 3: V(1, 0, 0), 4: V(-1, 0, 0), 2: V(0, 0, 1), 5: V(0, 0, -1) }, DT = 1 / 120, FLOOR = .078; let dice;
function makeDice() { dice = [0, 1].map(i => { const g = new THREE.Group(), m = dieSrc.clone(true); m.position.set(0, 0, 0); m.scale.setScalar(HD / .22); g.add(m); g.userData = { m, b: blob(1.15) }; g.position.set(-.5 + i, FLOOR + HD, 3 + i * .5); g.rotation.y = i * .7 - .3; S.add(g); return g; }); }
const seeded = n => () => { n |= 0; n = n + 0x6D2B79F5 | 0; let t = Math.imul(n ^ n >>> 15, 1 | n); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 2 ** 32; };
export function simulate(seed) {
  const f = seeded(seed), r = (a, b) => a + f() * (b - a);
  for (let tries = 0; tries < 60; tries++) {
    const w = new CANNON.World({ gravity: new CANNON.Vec3(0, -19, 0) }); w.allowSleep = true; w.defaultContactMaterial.friction = .32; w.defaultContactMaterial.restitution = .36; w.solver.iterations = 20;
    const fl = new CANNON.Body({ mass: 0, shape: new CANNON.Plane() }); fl.quaternion.setFromEuler(-Math.PI / 2, 0, 0); fl.position.y = FLOOR; w.addBody(fl);
    for (const [x, z, ry] of [[2.9, 0, -Math.PI / 2], [-3.2, 0, Math.PI / 2], [0, 5.8, Math.PI], [0, 1.0, 0]]) { const b = new CANNON.Body({ mass: 0, shape: new CANNON.Plane() }); b.position.set(x, 0, z); b.quaternion.setFromEuler(0, ry, 0); w.addBody(b); }
    const hits = [], bs = [0, 1].map(i => { const b = new CANNON.Body({ mass: 1, shape: new CANNON.Box(new CANNON.Vec3(HD, HD, HD)), allowSleep: true, sleepSpeedLimit: .14, sleepTimeLimit: .2, angularDamping: .12, linearDamping: .06 }); b.position.set(2.1 - i * .2, 1.9 + i * .8, 4.7 - i * .9); b.velocity.set(r(-6.6, -4.8), r(-.5, 1.2), r(-2.4, -.4)); b.angularVelocity.set(r(-15, 15), r(-8, 8), r(8, 18)); b.quaternion.setFromEuler(r(0, 6), r(0, 6), r(0, 6)); b.addEventListener('collide', e => hits.push([fr.length, Math.abs(e.contact.getImpactVelocityAlongNormal())])); w.addBody(b); return b; }), fr = [];
    for (let k = 0; k < 430; k++) { w.step(DT); fr.push(bs.map(b => [b.position.x, b.position.y, b.position.z, b.quaternion.x, b.quaternion.y, b.quaternion.z, b.quaternion.w])); if (bs.every(b => b.sleepState === 2)) break; }
    if (fr.length < 400 && bs.every(b => { const q = new THREE.Quaternion().copy(b.quaternion); return b.position.y < FLOOR + HD * 1.05 && Object.values(UP).some(u => u.clone().applyQuaternion(q).y > .999); })) return { fr, hits: hits.filter(h => h[1] > .8) };
  } throw Error('dice never settled');
}
export const faces = () => dice.map(d => { const q = d.quaternion.clone().multiply(d.userData.m.quaternion); return +Object.entries(UP).reduce((a, b) => b[1].clone().applyQuaternion(q).y > a[1].clone().applyQuaternion(q).y ? b : a)[0]; });
export async function rollDice(vals, seed) {
  const { fr, hits } = simulate(seed), qa = new THREE.Quaternion(), qb = new THREE.Quaternion(); fr.at(-1).forEach((p, i) => { const up = V(0, 1, 0).applyQuaternion(new THREE.Quaternion(p[3], p[4], p[5], p[6]).invert()); dice[i].userData.m.quaternion.setFromUnitVectors(UP[vals[i]], Object.values(UP).reduce((a, b) => b.dot(up) > a.dot(up) ? b : a)); });
  look('dice'); dice.forEach(d => { d.visible = false; d.userData.b.visible = false; }); await wait(750); dice.forEach(d => { d.visible = d.userData.b.visible = true; }); let h = 0;
  await tween(fr.length * DT * 1000, e => { const f = e * (fr.length - 1), i = Math.floor(f), j = Math.min(i + 1, fr.length - 1), k = f - i; while (h < hits.length && hits[h][0] <= i) { if (!quick.on) sfx.dice(hits[h][1] * .09); h++; } dice.forEach((d, n) => { const a = fr[i][n], b = fr[j][n]; d.position.set(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k); qa.set(a[3], a[4], a[5], a[6]); qb.set(b[3], b[4], b[5], b[6]); d.quaternion.slerpQuaternions(qa, qb, k); }); }); await wait(650);
}
export async function walk(id, from, steps, onPass) {
  const t = tokens.get(id); if (!t) return; look('follow', id); await wait(550); const n = Math.abs(steps), dir = Math.sign(steps), pts = [t.g.position.clone().setY(TOP)]; for (let k = 1; k <= n; k++) pts.push(lane(from + k * dir)); const len = [0]; for (let k = 1; k <= n; k++) len.push(len[k - 1] + pts[k].distanceTo(pts[k - 1])); const total = len[n], ms = Math.min(n * 720 + 350, 9500); let seg = 0; t.busy = true; t.rate = clamp(total / ms * 1000 * 1.35, 1.5, 4.2);
  await tween(ms, e => { const s = (e < .5 ? 1 : 1) * total * (e - Math.sin(TAU * e) / TAU * .35); while (seg < n - 1 && s >= len[seg + 1]) seg++; const a = pts[seg], b = pts[seg + 1], f = clamp((s - len[seg]) / Math.max(1e-6, len[seg + 1] - len[seg]), 0, 1); t.g.position.lerpVectors(a, b, f); t.u = from + (seg + f) * dir; t.head = Math.atan2(b.x - a.x, b.z - a.z); if (t.passed !== seg + (f > .5) && f > .5) { t.passed = seg + 1; onPass?.((from + (seg + 1) * dir + 40) % 40); if (!quick.on) sfx.step(); } });
  t.busy = false; t.passed = 0; const end = (from + steps + 40) % 40; t.u = end; t.goal.copy(lane(end)); t.face = travel(end) + 1.05; await wait(350);
}
export async function toFort(id) { const t = tokens.get(id); if (!t) return; look('follow', id); await wait(350); const a = t.g.position.clone(), b = local(FORT, -.98, 1.90).setY(.17); t.busy = true; t.head = undefined; await tween(420, e => { t.g.scale.setScalar(1 - e * .999); t.g.position.y = a.y + e * .5; }); t.g.position.copy(b); t.u = FORT; t.goal.copy(b); await tween(900, () => {}); await tween(420, e => t.g.scale.setScalar(Math.max(.001, e))); t.busy = false; t.face = yawAt(FORT); }
export const dressNow = (s, i) => { if (loaded) dress(s, i); };

// ---------- loop ----------
function resize() { const w = innerWidth, h = innerHeight; R.setSize(w, h, false); cam.aspect = w / h; cam.fov = clamp(33 + (1.9 - w / h) * 9, 30, 46); cam.updateProjectionMatrix(); } addEventListener('resize', resize); resize();
let last = 0, slow = 0, seen = 0, before = 0; export const stats = { fps: 0, info: R.info, get ratio() { return ratio; } };
function frame(now) {
  const raw = (now - last) / 1000, dt = Math.min(.05, raw); last = now; wave.value = now / 1000; if (!loaded) return;
  if (raw < .25) { slow = slow * .97 + raw * .03; stats.fps = 1 / slow; if (++seen > 150 && seen < 1e6) { const setRatio = r => { ratio = r; R.setPixelRatio(r); resize(); seen = 0; }; if (before && slow > before * .92) { setRatio(ratio + .25); seen = 1e6; } /* sharper is free: the browser caps the rate, not us */ else if (slow > .025 && ratio > 1) { before = slow; setRatio(Math.max(1, ratio - .25)); } } }
  for (const j of [...jobs]) { j.t = Math.min(j.ms, j.t + dt * 1000); j.fn(j.t / j.ms); if (j.t >= j.ms) { jobs.delete(j); j.done(); } }
  for (const t of tokens.values()) { const g = t.g; let want = t.face, moving = 0; if (t.busy) { if (t.head !== undefined) { want = t.head; moving = 1; } } else { const d = V().subVectors(t.goal, g.position); if (d.length() > 3.4) g.position.copy(t.goal); else if (d.length() > .02) { const st = Math.min(d.length(), dt * 1.3); g.position.addScaledVector(d.normalize(), st); if (d.lengthSq() && t.goal.distanceTo(g.position) > .05) { want = Math.atan2(d.x, d.z); moving = 1; t.rate = 1.8; } } } let a = (want - g.rotation.y) % TAU; if (a > Math.PI) a -= TAU; if (a < -Math.PI) a += TAU; g.rotation.y += a * (1 - Math.exp(-dt * 9)); if (t.hop > 0) { t.hop -= dt; g.position.y = (g.position.y < .14 ? TOP : g.position.y) ; t.g.children[0].position.y = Math.max(0, Math.sin((.7 - t.hop) / .7 * Math.PI * 2)) * .16; } t.go += (moving - t.go) * (1 - Math.exp(-dt * 10)); t.walk.setEffectiveWeight(t.go); t.idle.setEffectiveWeight(1 - t.go); t.walk.timeScale = t.rate || 1.5; t.mix.update(dt); const y = g.position.y < .14 ? TOP : .168; t.blob.position.set(g.position.x, y + .004, g.position.z); t.ring.position.set(g.position.x, y + .006, g.position.z); t.ring.visible = t.id === focus || state?.players[state.turn]?.id === t.id; }
  { let n = 0; for (const p of state?.players || []) { const t = p.shield && tokens.get(p.id); if (t) shields.setMatrixAt(n++, new THREE.Matrix4().setPosition(t.g.position.x, t.g.position.y + .33, t.g.position.z)); } shields.count = n; shields.instanceMatrix.needsUpdate = true; }
  Land.update(now / 1000, dt); Fx.step(now / 1000, dt, calm); dustNow += (dust - dustNow) * Math.min(1, dt); S.fog.color.copy(clearFog).lerp(dustFog, dustNow); S.fog.near = 38 - dustNow * 16;
  if (dice) for (const d of dice) { const h = d.position.y - FLOOR - HD; d.userData.b.position.set(d.position.x + h * .5, FLOOR + .004, d.position.z - h * .4); d.userData.b.material.opacity = clamp(1 - h * .45, .1, 1); }
  for (const p of [...popping]) { p.t = Math.min(1, p.t + dt * 2); const e = 1 + 2.7 * (p.t - 1) ** 3 + 1.7 * (p.t - 1) ** 2, m = p.m.clone().scale(V(e, e, e)); p.list.forEach(q => { q.setMatrixAt(p.idx, m.clone().multiply(q.userData.base)); q.instanceMatrix.needsUpdate = true; }); if (p.t === 1) { popping.splice(popping.indexOf(p), 1); R.shadowMap.needsUpdate = true; } }
  drive(dt, now); if (pinned) { facing(pinned.position); pinned.quaternion.copy(cam.quaternion); } R.render(S, cam);
}
R.setAnimationLoop(frame); export const debug = { Land, Fx, cam, rig, goal, user, tokens, local, lane, R, S };
