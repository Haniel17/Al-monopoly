import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import * as CANNON from 'cannon-es';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';
import { BOARD, CHARACTERS, GROUPS, FORT } from '/shared/board.js';
import { vault } from '/shared/engine.js';
import { plaques, cardFace } from './art.js';
import * as Land from './land.js'; import * as Life from './life.js'; import * as Fx from './fx.js';
import { sfx } from './sound.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), H = 10.2, TW = 1.6, C = 3, TOP = .072, clamp = THREE.MathUtils.clamp, TAU = Math.PI * 2;
export const life = Life.S;
export const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const canvas = document.querySelector('#view');
const R = new THREE.WebGLRenderer({ canvas, antialias: true, stencil: true, powerPreference: 'high-performance' });
// How sharp to draw: the most this screen can use, or what this phone managed last time.
const SHARP = Math.min(devicePixelRatio, /iPhone|iPad/.test(navigator.userAgent) ? 2.5 : 2), kept = +localStorage.bilad_sharp; let ratio = kept ? clamp(kept * 1.12, .8, SHARP) : SHARP, lite = false; R.setPixelRatio(ratio); R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.02; R.info.autoReset = false; R.shadowMap.enabled = true; R.shadowMap.type = THREE.VSMShadowMap; /* the default type draws everything dark in the iPhone simulator's Safari */ R.shadowMap.autoUpdate = false;
// Mist goes in before the light is graded for the screen, so far hills melt into the sky.
{ const q = THREE.ShaderChunk, c = new THREE.Color(0xbcd6ea); q.tonemapping_fragment = `#ifdef USE_FOG\ngl_FragColor.rgb=mix(gl_FragColor.rgb,vec3(${c.r.toFixed(4)},${c.g.toFixed(4)},${c.b.toFixed(4)}),smoothstep(fogNear,fogFar,vFogDepth));\n#endif\n` + q.tonemapping_fragment; q.fog_fragment = ''; }
const S = new THREE.Scene(), cam = new THREE.PerspectiveCamera(33, 2, .2, 240), sunDir = V(-.55, .62, .52).normalize();

// ---------- a clear winter morning in Muscat ----------
const HAZE = 0xbcd6ea, skyMat = env => new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { s: { value: sunDir }, e: { value: env }, uT: Land.time, haze: { value: new THREE.Color(HAZE) } }, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `varying vec3 d;uniform vec3 s,haze;uniform float e,uT;float hs(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
  float no(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1.,0.)),f.x),mix(hs(i+vec2(0.,1.)),hs(i+1.),f.x),f.y);}
  float fb(vec2 p){float a=.5,t=0.;for(int k=0;k<5;k++){t+=a*no(p);p=p*2.03+7.1;a*=.5;}return t;}
  void main(){vec3 n=normalize(d);float h=max(n.y,0.),m=max(dot(n,s),0.);vec3 c=mix(haze,vec3(.20,.50,.92),smoothstep(0.,.22,h));c=mix(c,vec3(.075,.22,.56),smoothstep(.22,.95,h));
  if(e<.5){vec2 q=n.xz/(h+.16);float w=fb(q*.75+vec2(uT*.004,0.)+fb(q*1.7)*.55);c=mix(c,vec3(.98,.97,.95),smoothstep(.58,.92,w)*smoothstep(.05,.25,h)*.7);}
  c+=vec3(1.,.90,.72)*(pow(m,700.)*4.+pow(m,24.)*.16);if(e>.5){c=mix(c*1.15,vec3(.42,.34,.25),smoothstep(.02,-.12,n.y));c+=vec3(1.,.9,.7)*pow(m,60.)*3.;}gl_FragColor=vec4(c,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
{ const sky = new THREE.Mesh(new THREE.SphereGeometry(170, 40, 20), skyMat(0)); sky.renderOrder = 9; S.add(sky); } // last, so clouds are only painted where nothing stands in front
{ const e = new THREE.Scene(); e.add(new THREE.Mesh(new THREE.SphereGeometry(10, 40, 20), skyMat(1))); S.environment = new THREE.PMREMGenerator(R).fromScene(e, .02).texture; S.environmentIntensity = .75; }
S.fog = new THREE.Fog(HAZE, 45, 190);
const sun = new THREE.DirectionalLight(0xffeccb, 4.6); sun.position.copy(sunDir).multiplyScalar(30); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -17.5, right: 17.5, top: 16, bottom: -16, near: 4, far: 58 }); sun.shadow.bias = -.0005; sun.shadow.normalBias = .03; S.add(sun);
const tex = (c, rep) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = Math.min(8, R.capabilities.getMaxAnisotropy()); if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); } return t; };

// ---------- board geometry: u is a position along the road, 0..40 ----------
const spin = (x, y, s) => { for (s = ((s % 4) + 4) % 4; s--;) [x, y] = [y, -x]; return [x, y]; };
const local = (i, x, y) => { const s = Math.floor(i / 10), k = i % 10; const [a, b] = spin((k ? H - C - TW * (k - .5) : H - 1.5) + x, -H + y, s); return V(a, 0, -b); }; // x along, y inward from the outer edge
const lane = i => { i = ((i % 40) + 40) % 40; const s = Math.floor(i / 10), k = i % 10, [a, b] = spin(k ? H - C - TW * (k - .5) : H - 1.275, -H + 1.275, s); return V(a, TOP, -b); };
const yawAt = u => { u = ((u % 40) + 40) % 40; const s = Math.floor(u / 10), k = u - s * 10, e = t => t * t * (3 - 2 * t); let q = s; if (k > 9) q = s + e((k - 9) / 2); else if (k < 1) q = s - 1 + e((k + 1) / 2); return -q * Math.PI / 2; };
const mark = (m, i, x, y, h) => { const p = local(i, x, y); m.makeRotationY(-Math.floor(i / 10) * Math.PI / 2); m.setPosition(p.x, h, p.z); return m; };

// ---------- loading ----------
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), AT = typeof MODELS === 'undefined' ? '/models' : MODELS; // the build fills in MODELS and PACKED
const get = async n => {
  if (typeof PACKED === 'undefined' || !self.DecompressionStream) return loader.loadAsync(`${AT}/${n}.glb`);
  const file = `${AT}/${n}.glb.gz`; let r = await fetch(file, { credentials: 'same-origin' }); if (!r.ok) r = await fetch(file, { cache: 'reload' }); if (!r.ok) throw new Error(n + ' ' + r.status); let b = await r.arrayBuffer();
  if (new Uint8Array(b, 0, 1)[0] === 0x1f) b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); // unless something on the way already unpacked it
  return loader.parseAsync(b, '');
};
const chars = {}, coming = {}, KIND = Object.fromEntries(CHARACTERS.map(c => [c.id, c.kind])), FLY = new Set(['plane', 'helicopter', 'rocket']);
/** How each hero crosses the board, and the colour of what they leave behind. */
const POWER = { jabal: ['smash', '#8a6a4c'], sakhra: ['smash', '#c98d8c'], hadid: ['smash', '#e07a2c'], raad: ['fly', '#bfe9ff'], najma: ['fly', '#fbe08a'], shams: ['fly', '#ffc247'], jamra: ['fly', '#ff7a2a'], shihab: ['jet', '#ffb35c'], nahas: ['jet', '#8ff0dc'], marsa: ['swing', '#c9a063'], nakhla: ['swing', '#6fb35a'], layl: ['glide', '#d8c7a2'], saqr: ['glide', '#efe6d2'], wamid: ['dash', '#7ff2ea'], nimr: ['dash', '#e3c08a'], mawj: ['surf', '#bfeef2'], marjan: ['surf', '#ffc2b5'], rimal: ['surf', '#d9b27a'], thalj: ['surf', '#e6f6ff'], dira: ['leap', '#e6c06a'], sada: ['leap', '#f0b63a'], zujaj: ['leap', '#7fd3dc'], zill: ['blink', '#6d64a0'], luban: ['hover', '#e9e4da'], qamar: ['hover', '#dfe6ee'] }, AIR = { fly: .95, jet: 1.15, glide: .85 }; export const portrait = id => `${AT}/pieces/${id}.webp`;
/** Fetch one piece the first time somebody needs it. */
const piece = id => coming[id] ||= get('pieces/' + id).then(g => {
  g.scene.traverse(o => { if (!o.isMesh) return; o.frustumCulled = false; const m = o.material; m.onBeforeCompile = m.name === 'pc_glow' ? s => { s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=diffuseColor.rgb*.9;'); } : s => { s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', (m.emissiveMap ? '#include <emissivemap_fragment>\n' : '') + 'totalEmissiveRadiance+=diffuseColor.rgb*.06;'); }; m.customProgramCacheKey = () => m.name === 'pc_glow' ? 'glow' : m.emissiveMap ? 'lit' : 'plain'; if (m.map) for (const k of ['map', 'normalMap', 'roughnessMap']) if (m[k]) m[k].anisotropy = 4; }); return chars[id] = g;
}).catch(e => { delete coming[id]; throw e; });
export const loadCharacters = () => Promise.all(['salim', 'maryam', 'camel'].map(piece)); // the people and camels who live in the city
const palmSpots = [], stock = {}; let dieSrc, loaded = false;
export async function loadBoard(progress) {
  const names = ['props', 'side0', 'side1', 'side2', 'side3', 'palace', 'mosque', 'hajar', 'town']; let n = 0; const tick = p => p.then(v => (progress(++n / 14), v));
  const [g, lists] = await Promise.all([Promise.all(names.map(x => tick(get(x)))), Promise.all(['0', '1', '2', '3', 'palace'].map(x => tick(fetch(`${AT}/props-${x}.json`).then(r => r.json())))), document.fonts.load('700 40px "Readex Pro"', 'مسقط'), document.fonts.load('700 40px "Readex Pro"', 'Muscat'), document.fonts.load('500 40px "Readex Pro"', 'Muscat')]);
  const by = Object.fromEntries(names.map((x, i) => [x, g[i].scene]));
  for (const k of ['side0', 'side1', 'side2', 'side3', 'palace', 'mosque']) { const q = Land.fuse(by[k], { foot: .14 }); q.castShadow = q.receiveShadow = true; by[k] = new THREE.Group().add(q); S.add(by[k]); Land.slice(by[k], k === 'mosque' ? 4 : 5); }
  by.hajar.traverse(o => { if (!o.isMesh) return; const p = o.geometry.attributes.position, nn = o.geometry.attributes.normal, c = new Float32Array(p.count * 3), a = new THREE.Color(0x6c5747), b = new THREE.Color(0x46372d), l = new THREE.Color(0x8b7660), t = new THREE.Color(); for (let i = 0; i < p.count; i++) { const y = p.getY(i), st = .5 + .5 * Math.sin(y * 3.1 + Math.sin(p.getX(i) * .11) * 2.2 + Math.sin(p.getZ(i) * .09) * 2); t.copy(a).lerp(b, clamp((1 - nn.getY(i)) * 1.5 - .15, 0, 1)).lerp(l, .32 * st * st); c.set([t.r, t.g, t.b], i * 3); } o.geometry.setAttribute('color', new THREE.BufferAttribute(c, 3)); o.material = Land.paint(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 }), { rough: .95, size: .5 }); const base = o.material.onBeforeCompile; o.material.onBeforeCompile = s => { base(s); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal=normalize(mix(normal,normalize(cross(dFdx(vViewPosition),dFdy(vViewPosition))),.62));'); }; o.matrixAutoUpdate = false; }); S.add(by.hajar); Land.slice(by.hajar, 10); // bare brown rock, layered
  // nameplates
  { const a = plaques(BOARD, GROUPS), pos = [], uv = [], idx = [], m = new THREE.Matrix4(), v = V(); BOARD.forEach((_, i) => { mark(m, i, 0, .32, .0785); const o = pos.length / 3; for (const [x, z, s, t] of [[-.76, .285, 0, 0], [.76, .285, 1, 0], [.76, -.285, 1, 1], [-.76, -.285, 0, 1]]) { v.set(x, 0, z).applyMatrix4(m); pos.push(v.x, v.y, v.z); uv.push((i % 4 + s) / 4, 1 - (Math.floor(i / 4) + 1 - t) / 10); } idx.push(o, o + 1, o + 2, o, o + 2, o + 3); }); const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); q.setIndex(idx); q.computeVertexNormals(); const p = new THREE.Mesh(q, new THREE.MeshBasicMaterial({ map: tex(a), color: new THREE.Color(.86, .86, .86) })); S.add(p); }
  const src = n => { const o = by.props.getObjectByName(n), l = []; o.updateMatrixWorld(true); o.traverse(m => m.isMesh && l.push(m)); return l; };
  const inst = (name, count) => src(name).map(m => { const q = new THREE.InstancedMesh(m.geometry, m.material, count); q.castShadow = q.receiveShadow = true; q.frustumCulled = false; q.count = 0; S.add(q); q.userData.base = m.matrixWorld.clone(); return q; });
  const m4 = new THREE.Matrix4(), pm = [], grove = (l, bare) => Land.around(l, p => [p[1], -p[2]]).forEach(palms => { const w = inst('Palm', palms.length).filter(q => !bare || q.material.name !== 'dates' || (S.remove(q), false)); palms.forEach(([, x, y, z, k, r], i) => { m4.compose(V(x, z, -y), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, r, 0)), V(k, k, k)); w.forEach(q => q.setMatrixAt(i, m4.clone().multiply(q.userData.base))); }); w.forEach(q => { q.count = palms.length; q.frustumCulled = true; }); pm.push(...w); }); grove(lists.flat()); grove(Land.palms, true); for (const m of new Set(pm.map(q => q.material))) { if (m.name === 'frond') m.side = THREE.DoubleSide; Land.paint(m, { rough: .2, sway: .03 }); } Land.build(S, { chars, sunDir, town: by.town }); Life.build(S); Land.bakeShade(R, pm, sunDir); Fx.start(S);
  stock.house = inst('House', 88); stock.resort = inst('Resort', 22);
  dieSrc = by.props.getObjectByName('Die'); makeDice(); makeFlags(); makeDecks(); R.shadowMap.needsUpdate = true; S.traverse(o => { if (o.isInstancedMesh) o.matrixAutoUpdate = false; });
  // send every picture and shader to the graphics chip now, not in the middle of a move
  S.traverse(o => { for (const m of o.isMesh ? [o.material].flat() : []) if (m.map) R.initTexture(m.map); }); await R.compileAsync(S, cam).catch(() => {}); loaded = true;
}

// ---------- blob shadows, ownership flags, buildings ----------
const blobTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 2, 32, 32, 31); g.addColorStop(0, 'rgba(30,20,12,.62)'); g.addColorStop(.55, 'rgba(30,20,12,.28)'); g.addColorStop(1, 'rgba(30,20,12,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
const blob = r => { const m = new THREE.Mesh(new THREE.PlaneGeometry(r, r).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); m.renderOrder = 1; S.add(m); return m; };
let poles, cloths;
function makeFlags() { // a flag in the owner's colour on every place that has been bought
  poles = new THREE.InstancedMesh(new THREE.CylinderGeometry(.011, .014, .66, 6).translate(0, .33, 0), new THREE.MeshStandardMaterial({ color: 0xe9e4da, roughness: .5 }), 40);
  const m = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: .8 }); m.onBeforeCompile = s => { s.uniforms.uT = Land.time; s.vertexShader = 'uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed.z+=sin(position.x*22.-uT*5.+instanceMatrix[3][0]*3.)*.035*position.x/.26;'); };
  cloths = new THREE.InstancedMesh(new THREE.PlaneGeometry(.28, .18, 8, 1).translate(.14, .56, 0), m, 40); for (const q of [poles, cloths]) { q.count = 0; q.castShadow = true; q.frustumCulled = false; S.add(q); }
}
let built = '';
function dress(s, pop = -1) {
  const m = new THREE.Matrix4(), c = new THREE.Color(); let n = 0, h = 0, r = 0; popping.length = 0; for (let i = 0; i < 40; i++) if (!s.props[i]) Land.setPlot(i, BOARD[i].group ? GROUPS[BOARD[i].group].color : '#8c7a62', .2);
  for (const [k, pr] of Object.entries(s.props)) { const i = +k; mark(m, i, -.70, 1.72, .08); c.set(pr.mort ? '#8d8078' : s.players.find(p => p.id === pr.owner).color); Land.setPlot(i, '#' + c.getHexString(), pr.mort ? .1 : 1); poles.setMatrixAt(n, m); cloths.setMatrixAt(n, m); cloths.setColorAt(n++, c);
    const put = (list, idx, x, fresh) => { mark(m, i, x, .81, .085); if (fresh) popping.push({ list, idx, m: m.clone(), t: 0 }); const w = m.clone(); if (fresh) w.scale(V(1, .001, 1)); list.forEach(q => q.setMatrixAt(idx, w.clone().multiply(q.userData.base))); };
    if (pr.houses === 5) put(stock.resort, r++, 0, pop === i); else for (let j = 0; j < pr.houses; j++) put(stock.house, h++, -.51 + .34 * j, pop === i && j === pr.houses - 1); }
  poles.count = cloths.count = n; stock.house.forEach(q => { q.count = h; }); stock.resort.forEach(q => { q.count = r; }); for (const q of [poles, cloths, ...stock.house, ...stock.resort]) { q.instanceMatrix.needsUpdate = true; if (q.instanceColor) q.instanceColor.needsUpdate = true; }
  const sig = JSON.stringify(Object.entries(s.props).map(([i, p]) => [i, p.houses])); if (sig !== built) { built = sig; R.shadowMap.needsUpdate = true; }
}
const popping = [];

// ---------- characters ----------
const tokens = new Map(); let state = null;
/** The player's number in the turn order, floating over their head. */
function tag(n, color) { const e = document.createElement('canvas'); e.width = e.height = 96; const c = e.getContext('2d'); c.fillStyle = color; c.beginPath(); c.roundRect(14, 10, 68, 68, 20); c.fill(); c.beginPath(); c.moveTo(38, 76); c.lineTo(48, 90); c.lineTo(58, 76); c.fill(); c.fillStyle = '#fff'; c.font = '700 54px "Readex Pro"'; c.textAlign = 'center'; c.fillText(n, 48, 65); const t = new THREE.CanvasTexture(e); t.colorSpace = THREE.SRGBColorSpace; const q = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, toneMapped: false })); q.renderOrder = 5; return q; }
function token(p) {
  let t = tokens.get(p.id); if (t && t.char === p.char && t.color === p.color && t.n === p.n) return t; const was = t; if (t) remove(t);
  const g = new THREE.Group(); t = { id: p.id, char: p.char, n: p.n, g, body: new THREE.Group(), parts: [], blob: blob(.6), top: .7, size: 1, u: p.pos, goal: V(), face: 0, go: 0, step: Math.random() * 9, was: V() }; g.add(t.body);
  t.ring = new THREE.Mesh(new THREE.RingGeometry(.24, .29, 40).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: p.color, transparent: true, opacity: .9, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 })); t.ring.renderOrder = 2; t.color = p.color; t.tag = tag(p.n, p.color); S.add(g, t.ring, t.tag); tokens.set(p.id, t); t.fresh = true;
  if (was?.char === p.char && chars[p.char]) dressToken(t, chars[p.char]); else piece(p.char).then(m => { if (tokens.get(p.id) === t) { dressToken(t, m); t.pop = .5; } }, () => { if (tokens.get(p.id) === t) { dressToken(t, chars.salim); t.char = 'salim?'; } }); // no signal: stand someone in, and try again at the next move
  return t;
}
/** Put the loaded model on the token: rigged ones walk, the rest roll, fly or hop. */
function dressToken(t, src) {
  const m = cloneSkinned(src.scene), box = new THREE.Box3().setFromObject(m), z = box.getSize(V()); t.body.add(m); t.top = Math.max(.42, box.max.y); t.wide = clamp(Math.max(z.x, z.z) / .56, .9, 1.45); t.blob.scale.setScalar(clamp(Math.max(z.x, z.z) * 1.5, .5, 1.1) / .6);
  if (src.animations.length) { t.mix = new THREE.AnimationMixer(m); const clip = n => t.mix.clipAction(src.animations.find(a => a.name === n)); t.walk = clip('walk'); t.idle = clip('idle'); t.idle.play(); t.walk.play(); t.walk.setEffectiveWeight(0); if (src.animations.some(a => a.name === 'power')) { t.power = clip('power'); t.power.play(); t.power.setEffectiveWeight(0); [t.how, t.dust] = POWER[t.char] || []; } t.idle.time = Math.random() * 2; Land.shade(m, .0795); return; }
  Land.shade(m, .0795); m.traverse(o => { if (/^wheel/.test(o.name)) { const b = new THREE.Box3().setFromObject(o); t.parts.push({ o, r: Math.max(.02, (b.max.y - b.min.y) / 2) }); } else if (/^spin/.test(o.name)) t.parts.push({ o, axis: { spinprop: 'z', spintail: 'x' }[o.name] || 'y', fast: o.name === 'spintop' ? 9 : o.name === 'spinflame' ? 14 : 26 }); });
  t.how = FLY.has(t.char) ? 'fly' : t.parts.some(q => q.r) ? 'roll' : { dhow: 'sail', rockinghorse: 'sail', spinningtop: 'spin' }[t.char] || 'hop';
}
/** Pieces without a skeleton. `dist` is how far it moved this frame. */
function liven(t, dt, now, dist) {
  const b = t.body, go = t.go, s = now / 1000 + t.step, still = calm ? 0 : 1 - go; t.step += dt * go * (t.rate || 1.5) * .9;
  for (const q of t.parts) if (q.r) q.o.rotation.x += dist / q.r; else q.o.rotation[q.axis] += dt * q.fast * (calm ? 0 : t.how === 'fly' ? .35 + .65 * go : .25 + .75 * go);
  let y = 0, pitch = 0, roll = 0, sq = 1; const beat = t.step * Math.PI;
  if (t.how === 'fly') { t.up = (t.up || 0) + ((go > .3 ? .34 : .05) - (t.up || 0)) * (1 - Math.exp(-dt * 3)); y = t.up + Math.sin(s * 2.1) * .018 * (calm ? 0 : 1); pitch = go * (t.char === 'rocket' ? .55 : t.char === 'plane' ? -.05 : .16); roll = Math.sin(s * 1.7) * .05 * go; }
  else if (t.how === 'roll') { pitch = clamp((t.go - (t.gone || 0)) / Math.max(dt, .001) * -.012, -.05, .05); t.gone = t.go; if (t.char !== 'football') y = Math.abs(Math.sin(beat * 5)) * .004 * go; }
  else if (t.how === 'sail') { pitch = Math.sin(go > .3 ? beat * 2 : s * 1.4) * (t.char === 'dhow' ? .07 : .17) * (go > .3 ? 1 : calm ? 0 : .5); roll = t.char === 'dhow' ? Math.sin(s * 1.1) * .05 * (calm ? 0 : 1) : 0; }
  else if (t.how === 'spin') { roll = Math.sin(s * 3) * .07 * (calm ? 0 : 1); pitch = Math.cos(s * 3) * .07 * (calm ? 0 : 1); b.rotation.y += dt * (calm ? 0 : 2 + go * 14); }
  else { const h = Math.abs(Math.sin(beat)); y = h * .15 * go; sq = 1 + (h - .45) * .16 * go + Math.sin(s * 2.4) * .012 * still; roll = Math.sin(beat) * .10 * go + Math.sin(s * 1.3) * .02 * still; pitch = .07 * go; }
  if (t.how === 'roll') { b.rotation.x += (pitch - b.rotation.x) * (1 - Math.exp(-dt * 8)); b.rotation.z = 0; } else { b.rotation.x = pitch; b.rotation.z = roll; }
  return [y, sq];
}
/** The rope a swinging hero throws to the next place, and the crest a surfer rides. */
const rope = () => { const m = new THREE.Mesh(new THREE.CylinderGeometry(.011, .011, 1, 6).translate(0, .5, 0), new THREE.MeshStandardMaterial({ color: 0xc9a063, roughness: .9 })), h = new THREE.Mesh(new THREE.TorusGeometry(.045, .012, 6, 12, 4.4), new THREE.MeshStandardMaterial({ color: 0xd5d8da, metalness: .9, roughness: .3 })), g = new THREE.Group(); g.add(m, h); g.userData = { m, h }; S.add(g); return g; };
const crest = color => { const q = new THREE.SphereGeometry(1, 26, 14, 0, TAU, 0, Math.PI / 2), p = q.attributes.position; for (let i = 0; i < p.count; i++) { const z = p.getZ(i), y = p.getY(i), x = p.getX(i); p.setXYZ(i, x * (.95 + .12 * Math.sin(z * 9)), y * (.62 + .38 * z) + .06 * Math.sin(x * 11 + z * 6) * y, z * .9 + y * y * .5 * (z > 0 ? 1 : .35)); } q.computeVertexNormals(); const m = new THREE.Mesh(q, new THREE.MeshStandardMaterial({ color, roughness: .18, transparent: true, opacity: .93 })); m.scale.set(.40, .30, .62); return m; };
/** How each hero's power looks. s: streamers as [across, up, width], c: their colour, m: what is left behind, n: how much of it. */
const LOOK = { raad: { s: [[0, .3, .10]], c: '#7fd0ff', m: 'spark', n: 26, bolt: '#a9e2ff' }, najma: { s: [[0, .3, .13]], c: '#f7c95a', m: 'glitter', n: 46 }, shams: { s: [[-.12, .3, .10], [.12, .3, .10]], c: '#ffab2e', m: 'glitter', n: 40, halo: '#ffb63d' }, jamra: { s: [[0, .28, .12]], c: '#ff5a1c', m: 'fire', n: 70 }, shihab: { s: [[-.07, .12, .05], [.07, .12, .05]], c: '#6fd8ff', m: 'jet', n: 64 }, nahas: { s: [[0, .12, .07]], c: '#7ff0dc', m: 'steam', n: 34 },
  marsa: { s: [[0, .32, .045]], c: '#bfe6ff', m: 'foam', n: 16 }, nakhla: { s: [[0, .32, .045]], c: '#a5e06a', m: 'leaf', n: 14 }, layl: { s: [[-.34, .42, .035], [.34, .42, .035]], c: '#cdb8ff', m: 'glitter', n: 14 }, saqr: { s: [[-.34, .42, .035], [.34, .42, .035]], c: '#ffffff', m: 'sand', n: 12 }, wamid: { s: [[0, .42, .09], [0, .22, .13]], c: '#35f0e2', m: 'spark', n: 34, bolt: '#8dfff5' }, nimr: { s: [[0, .32, .08]], c: '#ffb347', m: 'sand', n: 34 },
  mawj: { s: [], m: 'foam', n: 60 }, marjan: { s: [[0, .3, .04]], c: '#ff9c8a', m: 'foam', n: 52 }, rimal: { s: [], m: 'sand', n: 60 }, thalj: { s: [[0, .06, .16]], c: '#bfe9ff', m: 'frost', n: 48 }, dira: { s: [[.2, .4, .06]], c: '#ffcf62', m: 'glitter', n: 14 }, sada: { s: [[0, .35, .07]], c: '#c26bff', m: 'glitter', n: 16 }, zujaj: { s: [[-.1, .3, .05], [.1, .45, .05]], c: '#58e0ff', m: 'glass', n: 24 }, zill: { s: [], m: 'shade', n: 60 }, luban: { s: [], m: 'incense', n: 44 }, qamar: { s: [[0, .4, .10]], c: '#cfdcff', m: 'glitter', n: 34, halo: '#b9caff' } };
const GLASS = ['#e2434b', '#f0b63a', '#3aa866', '#3b82d8', '#9550c4', '#37c4cb'], any = l => l[Math.random() * l.length | 0];
const LEAVE = { spark: (p, d) => Fx.mote(p, d, { size: .10, life: .35, wide: .2 }), glitter: (p, d) => { Fx.mote(p, d, { size: .085, life: .9, wide: .2, fall: .35 }); if (Math.random() < .2) Fx.mote(p, '#ffffff', { size: .13, life: .3, wide: .22 }); }, fire: p => { Fx.mote(p, any(['#ff7a1c', '#ff4a10', '#ffb636']), { size: .26, life: .45, grow: .3, v: V(0, .7, 0), wide: .09 }); if (Math.random() < .25) Fx.mote(p, '#3a2a24', { size: .22, life: .8, solid: 1, grow: 2.2, v: V(0, .5, 0), a: .35 }); }, jet: p => { Fx.mote(p, any(['#58c8ff', '#ffb35c']), { size: .20, life: .22, grow: .3, v: V(0, -.9, 0), wide: .07 }); if (Math.random() < .35) Fx.mote(p, '#e9eef0', { size: .18, life: .9, solid: 1, grow: 2.6, a: .30 }); }, steam: p => { Fx.mote(p, '#f4f4ef', { size: .20, life: 1, solid: 1, grow: 2.6, v: V(0, .35, 0), a: .42, wide: .08 }); if (Math.random() < .5) Fx.mote(p, '#7ff0dc', { size: .16, life: .25, v: V(0, -.6, 0) }); },
  foam: p => { Fx.mote(p, '#f4fdff', { size: .15, life: .7, solid: 1, grow: 1.8, v: V((Math.random() - .5) * .7, .5, (Math.random() - .5) * .7), fall: 2, a: .6, wide: .2 }); }, sand: (p, d) => Fx.mote(p, d, { size: .20, life: .8, solid: 1, grow: 2.6, v: V((Math.random() - .5) * .5, .25, (Math.random() - .5) * .5), a: .42, wide: .16 }), frost: p => { Fx.mote(p, '#dff5ff', { size: .16, life: 1, solid: 1, grow: 2, v: V(0, .15, 0), a: .3, wide: .2 }); Fx.mote(p, '#bfeaff', { size: .07, life: .8, wide: .25, fall: .5 }); }, leaf: p => Fx.trail(p, any(['#4f9d3d', '#79b84c', '#cfa53a']), .1), glass: p => Fx.mote(p, any(GLASS), { size: .13, life: .5, wide: .2, fall: 1 }), shade: p => Fx.mote(p, any(['#17131f', '#2b2340', '#4b3f78']), { size: .30, life: .8, solid: 1, grow: 2, v: V((Math.random() - .5) * .6, .3, (Math.random() - .5) * .6), a: .6, wide: .16 }), incense: p => Fx.mote(p, '#efeae0', { size: .22, life: 1.7, solid: 1, grow: 3, v: V((Math.random() - .5) * .3, .32, (Math.random() - .5) * .3), a: .62, wide: .05 }) };
/** Streamers, sparks and smoke around a hero on the way. */
function dazzle(t, on, e, y, dt) {
  const L = LOOK[t.char]; if (!L) return; const a = t.g.rotation.y, at = (x, h, back = 0) => V(x, h, -back).applyAxisAngle(UPWARD, a).add(t.g.position).setY(t.g.position.y + h + y), hide = quick.on || calm;
  if (on || t.stream) { t.stream ||= L.s.map(([, , w]) => Fx.streamer(L.c, w * 1.15)); t.stream.forEach((r, k) => r.run(at(L.s[k][0], L.s[k][1], .1), on && !hide ? Math.min(1, e * 1.4) * (t.how === 'leap' || t.how === 'swing' ? clamp((y - .2) * 2.2, .02, .8) : 1) : 0, dt)); }
  if (!on || hide || e < .1) return; t.mote = Math.min(4, (t.mote || 0) + dt * L.n * (lite ? .5 : 1)); while (t.mote >= 1) { t.mote--; LEAVE[L.m](at(0, t.how === 'surf' || t.how === 'dash' ? .08 : .2, t.how === 'surf' ? .30 : .18), t.dust); }
  if (L.halo && Math.random() < dt * 14) Fx.mote(at(0, .32), L.halo, { size: .85, life: .3, a: .32, wide: .02 });
  if (L.bolt && Math.random() < dt * 7) { const s = at((Math.random() - .5) * .3, .5), r = Math.random() * TAU; Fx.bolt(s, t.how === 'fly' ? V(s.x + Math.cos(r) * .5, .14, s.z + Math.sin(r) * .5) : V(s.x + Math.cos(r) * .45, s.y - .35, s.z + Math.sin(r) * .45), L.bolt, .022); }
}
const UPWARD = V(0, 1, 0), quake = { v: 0 };
/** Heroes on the move. Returns how high the body is; also tilts it, throws ropes and kicks up dust. */
function heroic(t, dt, now) {
  const b = t.body, on = t.busy && t.head !== undefined && t.far, q = on ? t.at : 0, u = q - Math.floor(q), s = now / 1000, ends = on ? clamp(Math.min(q, t.far - q) / .85, 0, 1) : 0, e = ends * ends * (3 - 2 * ends); let y = 0, tilt = 0, roll = 0, sq = 1; t.pw = (t.pw || 0) + ((on ? 1 : 0) - (t.pw || 0)) * (1 - Math.exp(-dt * 9));
  if (AIR[t.how]) { y = AIR[t.how] * e + (on ? Math.sin(s * 2.6) * .05 * e : 0); tilt = 1.18 * e; let turn = (t.head ?? 0) - t.g.rotation.y; turn = Math.atan2(Math.sin(turn), Math.cos(turn)); roll = clamp(-turn * .9, -.6, .6) * e + (t.how === 'glide' ? Math.sin(s * 1.8) * .16 * e : 0); }
  else if (t.how === 'swing') { const w = 1 - Math.sin(Math.PI * u); y = on ? e * (.34 + .52 * w * w) : 0; tilt = on ? Math.sin(u * TAU) * -.42 * e : 0; if (on && t.next) { t.rope ||= rope(); const r = t.rope, hand = V(.05, .60 * t.small, .06).applyAxisAngle(UPWARD, t.g.rotation.y).add(t.g.position); hand.y += y; const tip = t.next.clone().setY(1.75).sub(hand), len = tip.length() * clamp(u / .16, .02, 1); tip.normalize(); r.visible = u < .93; r.position.copy(hand); r.quaternion.setFromUnitVectors(UPWARD, tip); r.userData.m.scale.y = len; r.userData.h.position.y = len; } }
  else if (t.how === 'smash') { const h = Math.sin(Math.PI * u); y = on ? .24 * h : 0; sq = on ? 1 - .16 * Math.max(0, 1 - u / .16) : 1; }
  else if (t.how === 'leap') { const h = Math.sin(Math.PI * u); y = on ? .92 * h : 0; tilt = on ? .30 * Math.cos(Math.PI * u) : 0; sq = on ? 1 - .2 * Math.max(0, 1 - u / .12) : 1; }
  else if (t.how === 'dash') { tilt = .10 * e; }
  else if (t.how === 'surf') { y = .24 * e; roll = Math.sin(s * 3) * .09 * e; if (on || t.wave?.visible) { if (!t.wave) { t.wave = crest(t.char === 'rimal' ? 0xd2a566 : t.char === 'thalj' ? 0xd3ecf8 : t.char === 'marjan' ? 0x2f97a0 : 0x2b93b8); t.g.add(t.wave); } t.wave.visible = e > .02; t.wave.scale.set(.40, .30 * Math.max(.01, e), .62); t.wave.position.y = Math.sin(s * 5) * .012; } }
  else if (t.how === 'hover') { y = .34 * e + Math.sin(s * 2.2) * .03 * e; tilt = .12 * e; }
  else if (t.how === 'blink') { const f = on ? clamp(Math.abs(Math.cos(Math.PI * u)) * 1.5 - .12, .02, 1) : 1; sq = 1; t.fade = f; }
  if (t.how !== 'swing' || !on) { if (t.rope) t.rope.visible = false; } if (t.how !== 'blink') t.fade = 1;
  dazzle(t, on, e, y, dt); const hip = .30 * t.small; b.rotation.set(tilt, 0, roll); b.position.z = -Math.sin(tilt) * hip; b.position.x = Math.sin(roll) * hip * .6; t.lift = y; return [y + (1 - Math.cos(tilt)) * hip, sq];
}
/** What happens each time a hero reaches a place on the way. */
function arrive(t, i) {
  const p = lane(i).setY(.125), up = h => p.clone().setY(h), c = t.char, still = calm;
  if (t.how === 'smash') { quake.v = 1; Fx.ring(p, t.dust, 1.25, .6); Fx.cracks(p, c === 'jabal' ? '#ff7a1c' : c === 'hadid' ? '#ffb347' : '#1d130d', c === 'jabal' ? 1.9 : 1.6); Fx.burst(up(.2), t.dust, 16, 3.2); Fx.burst(up(.2), '#57412f', 10, 2.6); Fx.bloom(up(.18), c === 'sakhra' ? '#d3aaa6' : '#b79c7d', 14, 1.5, { size: .34, life: .9, solid: 1, grow: 2.2, a: .5 }); if (c !== 'sakhra') Fx.bloom(up(.25), '#ff8a2a', 12, 1.6, { size: .10, life: .6, fall: 2.4, up: 1.6 }); sfx.thud(); }
  else if (t.how === 'leap') { if (c === 'sada') for (let k = 0; k < 3; k++) Fx.wave(p, k % 2 ? '#f0b63a' : '#a045d8', 1.1, .6, k * .13); else if (c === 'zujaj') { for (const q of GLASS) Fx.bloom(up(.2), q, 4, 1.5, { size: .12, life: .7, fall: 2.6, up: 1.8 }); Fx.wave(p, '#58e0ff', .8, .5); } else { Fx.wave(p, '#ffc95a', 1.05, .55); Fx.bloom(up(.25), '#ffd77a', 12, 1.3, { size: .11, life: .6 }); } Fx.ring(p, t.dust, .9, .5); sfx.thud(.45); }
  else if (t.how === 'swing') { Fx.bloom(up(.5), LOOK[c].c, 7, .8, { size: .10, life: .5 }); sfx.whip(); }
  else if (t.how === 'blink') { Fx.bloom(up(.4), '#1d1728', 12, .9, { size: .34, life: .7, solid: 1, grow: 1.8, a: .6 }); Fx.bloom(up(.4), '#8e7be0', 8, 1.1, { size: .12, life: .5 }); sfx.whoosh(.5); }
  else if (t.how === 'surf') { Fx.bloom(up(.2), t.dust, 12, 1.2, { size: .16, life: .7, solid: 1, grow: 1.8, fall: 2.4, up: 1.7, a: .6 }); if (c === 'thalj') Fx.wave(p, '#a8e2ff', .7, .8); sfx.wash(); }
  else if (t.how) { if (c === 'raad' && !still) { Fx.bolt(up(2.6), up(.13), '#a9e2ff', .05, .3); Fx.wave(p, '#7fd0ff', .7, .45); } else if (AIR[t.how]) Fx.wave(up(AIR[t.how] + .2), LOOK[c]?.c || t.dust, .45, .45); sfx.whoosh(t.how === 'jet' ? .8 : .45); }
  else sfx.step(t.passed || 0);
}
function remove(t) { if (t.rope) S.remove(t.rope); t.stream?.forEach(r => r.drop()); S.remove(t.g, t.blob, t.ring, t.tag); t.tag.material.map.dispose(); t.mix?.stopAllAction(); tokens.delete(t.id); }
const travel = u => { const s = Math.floor((((u % 40) + 40) % 40) / 10); return -Math.PI / 2 - s * Math.PI / 2; }; // heading along the road
function spots(s) {
  s.players.forEach((p, i) => { p.n = i + 1; });
  if (s.phase === 'lobby') { s.players.forEach((p, i) => { const t = token(p); t.size = 1; t.goal.set((i - (s.players.length - 1) / 2) * .95, .078, 4.9); t.face = .25; if (t.fresh) { t.g.position.copy(t.goal); t.g.rotation.y = t.face; t.fresh = false; } }); return; } // lined up on the plaza for everyone to see
  const at = {}; for (const p of s.players) if (!p.bankrupt) (at[p.jail ? 'j' : p.pos] ||= []).push(p);
  for (const [k, l] of Object.entries(at)) l.forEach((p, n) => { const t = token(p); if (k === 'j') { t.size = l.length > 1 ? .72 : 1; t.goal.copy(local(FORT, l.length > 1 ? -1.0 + .84 * n / (l.length - 1) : -.70, 1.96)).setY(.17); t.face = yawAt(FORT); } else { const i = +k, corner = i % 10 === 0, c = lane(i), f = travel(i), many = l.length > 1; const a = many ? [0, .44, -.44][n % 3] : 0, b = l.length > 3 ? (n < 3 ? .24 : -.24) : 0; t.size = l.length > 3 && !corner ? .72 : 1; t.goal.set(c.x + Math.sin(f) * a * (corner ? .55 : 1), TOP, c.z + Math.cos(f) * a * (corner ? .55 : 1)).add(V(Math.sin(yawAt(i)) * b, 0, Math.cos(yawAt(i)) * b)); t.face = f + (many ? 1.45 : 1.05); if (corner && many) { t.goal.copy(local(i, n % 2 ? .80 : .20, [1.42, .86, 1.98][n >> 1])).setY(TOP); t.face = yawAt(i) + .45; } } t.u = p.pos; if (t.fresh) { t.g.position.copy(t.goal); t.g.rotation.y = t.face; t.fresh = false; } });
}
export function sync(s) { state = s; if (!loaded || s.phase === 'lobby' && !s.players.length) { for (const t of [...tokens.values()]) remove(t); if (loaded) Fx.spot(null); return; } const live = new Set(s.players.filter(p => !p.bankrupt).map(p => p.id)); for (const t of [...tokens.values()]) if (!live.has(t.id)) remove(t); spots(s); dress(s); Land.vaultCoins(vault(s) / 20580); if (!s.auction) Fx.spot(null); }

// ---------- effects the rules call for ----------
const spotOf = id => { const t = tokens.get(id); return id && t ? t.g.position.clone().setY(t.g.position.y + .55) : V(Land.bankSpot.x, .8, Land.bankSpot.z + 1); };
export const coins = (from, to, amt) => { if (!quick.on && loaded) Fx.fly(spotOf(from), spotOf(to), clamp(Math.round(amt / 22), 4, 18)); };
export const emote = (id, text) => { const t = tokens.get(id); if (t && !quick.on) { Fx.bubble(id, text, () => tokens.has(id) ? t.g.position.clone().setY(t.g.position.y + t.top + .35) : null); t.hop = .7; } };
export const shine = (id, color, n) => { if (loaded && !quick.on) Fx.burst(spotOf(id), color, n); };
export const shineTile = (i, color, n) => { if (loaded && !quick.on) Fx.burst(local(i, 0, 1.28).setY(.3), color, n); };
/** A place changes hands or gets a building: dust off the ground, confetti in the owner's colour, and a word. */
export const claim = (i, color, word) => { if (!loaded || quick.on) return; const p = local(i, 0, 2.0).setY(.1); Land.pulse(i, color, 2); Fx.ring(p, color, 1.5); Fx.burst(p.clone().setY(.5), color, 26, 2.8); if (word) Fx.label(word, V(p.x, 1.7, p.z), color, { size: .5, life: 2 }); };
/** Passing the gate: confetti at the corner and the pay floats up. */
export const gate = (id, word) => { const t = tokens.get(id); if (!loaded || quick.on || !t) return; const p = t.g.position; Fx.ring(p.clone().setY(.12), '#d9a441', 1.6, 1); for (const c of ['#c8302a', '#ffffff', '#1f8a4c']) Fx.burst(p.clone().setY(.6), c, 16, 3.4); Fx.label(word, V(p.x, 1.25, p.z), '#1d7a45', { size: .5 }); };
/** Money floating over a player. */
export const word = (id, text, color) => { const p = spotOf(id); if (loaded && !quick.on) Fx.label(text, p.setY(p.y + .55), color, { size: .38, life: 1.5 }); };
export const spotlight = i => Fx.spot(i === null ? null : local(i, 0, 1.9));

// ---------- time ----------
const jobs = new Set(); export const quick = { on: false, pace: 1 }; // pace: above 1 when moves are waiting, so a slow phone catches up without skipping any
const tween = (ms, fn) => new Promise(done => { if (quick.on || calm && ms > 700) ms = Math.min(ms, quick.on ? 0 : 500); if (!ms) { fn(1); return done(); } jobs.add({ t: 0, ms, fn, done }); }); export const wait = ms => tween(ms, () => {});
export function hurry() { quick.on = true; for (const j of jobs) { j.fn(1); j.done(); } jobs.clear(); }

// ---------- camera: one orbit rig that glides between goals ----------
const eye = Object.assign(V(-.1, .35, 3.0), { w: 0 }), rig = { t: V(), yaw: 0, pitch: .7, dist: 30 }, goal = { t: V(), yaw: 0, pitch: .7, dist: 30 }, user = { yaw: 0, pitch: 0, zoom: 1 }; let mode = 'orbit', focus = null, shift = 0, shiftNow = 0, speed = 2.6;
export const look = (m, id) => { if (m !== mode || id !== focus) { user.yaw = user.pitch = 0; user.zoom = 1; } mode = m; focus = id ?? focus; speed = m === 'dice' ? 3.6 : 2.7; }; export const viewMode = () => mode; export const setShift = px => { shift = px; };
function aim(now) {
  if (mode === 'follow' && tokens.has(focus)) { const t = tokens.get(focus), y = yawAt(t.u), k = ((t.u % 10) + 10) % 10, p = t.g.position; { const o = t.busy ? .12 : .62; goal.t.set(p.x - Math.sin(y) * o, .40, p.z - Math.cos(y) * o); } goal.yaw = y + (t.busy && t.head !== undefined ? (.30 + .68 * clamp((Math.min(k, 10 - k) - .6) / 1.6, 0, 1)) * (t.dir || 1) : .42); goal.pitch = t.busy ? .27 : .40; goal.dist = (t.busy ? 4.7 : 5.5) + (t.lift || 0) * 1.1; goal.t.y = .52 + (t.lift || 0) * .62; }
  else if (mode === 'show') { const t = tokens.get(focus), p = t?.g.position || lane(0); goal.t.set(p.x, TOP + (t?.top || .5) * .5 + .14, p.z); goal.yaw = -.15 + (calm ? 0 : Math.sin(now * .0005) * .75); goal.pitch = .22; goal.dist = 1.6 + (t?.top || .5) * 2.1; }
  else if (mode === 'dice') { goal.t.copy(eye); goal.yaw = calm ? 0 : eye.w * .22; goal.pitch = .56 + eye.w * .2; goal.dist = 9.2 - eye.w * 3.4; }
  else if (mode === 'deck') { goal.t.set(DECK[focus], .15, 6.42); goal.yaw = 0; goal.pitch = .95; goal.dist = 4.6; }
  else if (mode === 'bank') { goal.t.copy(Land.bankSpot).setY(.85); goal.yaw = .12; goal.pitch = .34; goal.dist = 7.2; }
  else if (mode === 'auction') { const p = local(focus, 0, 1.75); goal.t.set(p.x, .4, p.z); goal.yaw = yawAt(focus) + (calm ? 0 : Math.sin(now * .00035) * .55); goal.pitch = .46; goal.dist = 5.6; }
  else if (mode === 'tile') { const p = local(focus, 0, 1.62); goal.t.set(p.x, .34, p.z); goal.yaw = yawAt(focus); goal.pitch = .56; goal.dist = 6.3; }
  else { goal.t.set(0, 0, mode === 'orbit' ? 0 : 1.1); goal.yaw = mode === 'orbit' && !calm ? now * .00005 : 0; goal.pitch = mode === 'orbit' ? .27 : .92; goal.dist = mode === 'orbit' ? 24 : 34; }
}
function drive(dt, now) {
  aim(now); const fast = mode === 'follow' && tokens.get(focus)?.busy && tokens.get(focus).how ? 2 + 1.6 * Math.min(4, rig.t.distanceTo(goal.t)) : 1, k = 1 - Math.exp(-dt * speed * fast), z = clamp(user.zoom, .45, 1.9); rig.t.lerp(goal.t, k); let dy = (goal.yaw + user.yaw - rig.yaw) % TAU; if (dy > Math.PI) dy -= TAU; if (dy < -Math.PI) dy += TAU; rig.yaw += dy * k; rig.pitch += (clamp(goal.pitch + user.pitch, .12, 1.5) - rig.pitch) * k; rig.dist += (goal.dist * z - rig.dist) * k; const far = Math.max(0, rig.t.distanceTo(goal.t) - 1.5), dist = rig.dist + far * .7, pitch = Math.min(1.5, rig.pitch + far * .06), c = Math.cos(pitch) * dist; // rise over the mosque on long flights
  cam.position.set(rig.t.x + Math.sin(rig.yaw) * c, rig.t.y + Math.sin(pitch) * dist, rig.t.z + Math.cos(rig.yaw) * c); cam.lookAt(rig.t); if (quake.v > .01) { quake.v *= Math.exp(-dt * 7); if (!calm) { cam.position.x += Math.sin(now * .09) * .05 * quake.v; cam.position.y += Math.sin(now * .121) * .07 * quake.v; } } shiftNow += (shift - shiftNow) * (1 - Math.exp(-dt * 6)); const w = canvas.clientWidth, h = canvas.clientHeight; if (Math.abs(shiftNow) > .5) cam.setViewOffset(w, h, shiftNow / 2, 0, w, h); else cam.clearViewOffset();
}
{ const pts = new Map(); let gap = 0, moved = 0; const D = () => { const [a, b] = [...pts.values()]; return Math.hypot(a.x - b.x, a.y - b.y); };
  canvas.addEventListener('pointerdown', e => { canvas.setPointerCapture(e.pointerId); pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (pts.size === 1) moved = 0; if (pts.size === 2) { gap = D(); moved = 99; } });
  canvas.addEventListener('pointermove', e => { const p = pts.get(e.pointerId); if (!p) return; const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; moved += Math.abs(dx) + Math.abs(dy); if (pts.size === 1 && moved > 8) { user.yaw -= dx * .006; user.pitch = clamp(user.pitch + dy * .005, -.6, .9); } else if (pts.size === 2) { const g = D(); user.zoom = clamp(user.zoom * gap / g, .45, 1.9); gap = g; } });
  const up = e => { const had = pts.delete(e.pointerId); if (e.type === 'pointerup' && had && !pts.size && moved < 9) tap(e.clientX, e.clientY); }; canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up); canvas.addEventListener('wheel', e => { e.preventDefault(); user.zoom = clamp(user.zoom * Math.exp(e.deltaY * .001), .45, 1.9); }, { passive: false }); }
let onTile = () => {}; export const onTap = f => { onTile = f; }; const ray = new THREE.Raycaster();
function tap(x, y) { if (mode === 'deck') return onTile('deck'); ray.setFromCamera(new THREE.Vector2(x / canvas.clientWidth * 2 - 1, 1 - y / canvas.clientHeight * 2), cam); const p = ray.ray.intersectPlane(new THREE.Plane(V(0, 1, 0), -.25), V()); if (!p) return; const w = ray.ray.intersectPlane(new THREE.Plane(V(0, 1, 0), -Land.WATER), V()); if (w && Land.isWater(w.x, w.z)) { Land.ripple(w.x, w.z); Fx.burst(w, '#c9fff4', 12, 1.6); return sfx.splash(); }
  for (const q of Land.people) if (ray.ray.distanceToPoint(q.at.clone().setY(q.at.y + .35)) < .5) { q.wave = 1.8; q.g.rotation.y = Math.atan2(cam.position.x - q.at.x, cam.position.z - q.at.z); Fx.bubble(q, { salim: '👋', maryam: '😊', camel: '🐪', oryx: '🦌' }[q.id], () => q.at.clone().setY(q.at.y + .95)); return sfx.hello(); }
  if (p.distanceTo(V(Land.bankSpot.x, .25, Land.bankSpot.z)) < 1.5) { Fx.burst(V(Land.bankSpot.x, 1.2, Land.bankSpot.z + .8), '#ffd76a', 24); return onTile('bank'); } if (p.distanceTo(V(-5.4, .25, -2.4)) < 1.3) { Fx.burst(V(-5.4, .4, -2.4), '#bff8ff', 26, 2.6); return sfx.splash(); }
  for (let s = 0; s < 4; s++) { const [a, b] = spin(p.x, -p.z, 4 - s); if (b + H < 0 || b + H > C || a > H || a < -H + C) continue; return onTile(s * 10 + (a > H - C ? 0 : 1 + Math.floor((H - C - a) / TW))); } }

// ---------- the two card decks, face down on the plaza ----------
const DECK = { chance: -1.35, chest: 1.35 }, CW = 1.3, CD = CW * 660 / 1024, flying = {}; let held, pinned = null;
function makeDecks() {
  const edge = new THREE.MeshStandardMaterial({ color: 0xf0e6d2, roughness: .85 }), wood = new THREE.MeshStandardMaterial({ color: 0x5a3420, roughness: .55 }), brass = new THREE.MeshStandardMaterial({ color: 0xc99a4a, metalness: 1, roughness: .38 });
  for (const k in DECK) {
    const back = tex(cardFace(k)), top = new THREE.MeshStandardMaterial({ map: back, roughness: .6 }), g = new THREE.Group(); g.position.set(DECK[k], .078, 6.42);
    for (const [w, h, d, y, m] of [[CW + .26, .05, CD + .26, .025, brass], [CW + .20, .07, CD + .20, .035, wood]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.y = y; g.add(b); }
    for (let i = 0; i < 9; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(CW, .022, CD), [edge, edge, i === 8 ? top : edge, edge, edge, edge]); b.position.y = .083 + i * .025; b.rotation.y = Math.sin(i * 5.3 + DECK[k]) * .022; g.add(b); }
    g.traverse(o => { o.castShadow = o.receiveShadow = true; }); S.add(g);
    const face = map => new THREE.MeshBasicMaterial({ map, toneMapped: false, fog: false, transparent: true }), c = new THREE.Group(), a = new THREE.Mesh(new THREE.PlaneGeometry(CW, CD), face(back)), f = new THREE.Mesh(a.geometry, face(null)); a.rotation.y = Math.PI; a.layers.set(1); f.layers.set(1); c.add(a, f); c.visible = false; S.add(c); flying[k] = { c, f }; // the front faces +z
  }
}
const DOWN = new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI / 2, 0, Math.PI, 'XYZ')), ease = e => e * e * (3 - 2 * e);
const facing = v => { const h = 2 * Math.tan(cam.fov * Math.PI / 360), d = Math.max(CD / (.66 * h), CW / (.62 * h * cam.aspect)); return v.set(0, 0, -d).applyQuaternion(cam.quaternion).add(cam.position); };
/** Lift the top card, turn it over and hold it up to the camera. */
export async function drawCard(deck, card) {
  look('deck', deck); const { c, f } = flying[deck]; f.material.map?.dispose(); f.material.map = tex(cardFace(deck, card)); f.material.needsUpdate = true; await wait(900);
  const a = V(DECK[deck], .375, 6.42), b = V(), q = new THREE.Quaternion(), lift = V(); c.visible = true; held = c;
  await tween(1150, t => { const e = ease(t); facing(b); lift.copy(a).lerp(b, e); lift.y += Math.sin(e * Math.PI) * .35; c.position.copy(lift); q.copy(DOWN).slerp(cam.quaternion, e); c.quaternion.copy(q).multiply(new THREE.Quaternion().setFromAxisAngle(V(0, 1, 0), calm ? 0 : (1 - e) * TAU * -Math.sin(e * Math.PI) * .5)); });
  pinned = c; // the camera may still be settling on a slow phone
}
export async function putCard() { const c = held; if (!c) return; held = pinned = null; const p = c.position.clone(), d = V(0, -1, 0).applyQuaternion(cam.quaternion); await tween(320, t => { c.position.copy(p).addScaledVector(d, t * t * 1.6); }); c.visible = false; }

// ---------- dice: simulate the throw, then turn each die so the host's number lands up ----------
const HD = .33, UP = { 1: V(0, 1, 0), 6: V(0, -1, 0), 3: V(1, 0, 0), 4: V(-1, 0, 0), 2: V(0, 0, 1), 5: V(0, 0, -1) }, DT = 1 / 120, FLOOR = .078; let dice;
function makeDice() { dice = [0, 1].map(i => { const g = new THREE.Group(), m = dieSrc.clone(true); m.position.set(0, 0, 0); m.scale.setScalar(HD / .22); m.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = false; }); Land.shade(m, .0785); g.add(m); g.userData = { m, b: blob(1.15) }; g.position.set(-.5 + i, FLOOR + HD, 3 + i * .5); g.rotation.y = i * .7 - .3; S.add(g); return g; }); }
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
  const { fr, hits } = simulate(seed), qa = new THREE.Quaternion(), qb = new THREE.Quaternion(), ax = V(.4, 1, .3).normalize(), rest = fr.at(-1); rest.forEach((p, i) => { const up = V(0, 1, 0).applyQuaternion(new THREE.Quaternion(p[3], p[4], p[5], p[6]).invert()); dice[i].userData.m.quaternion.setFromUnitVectors(UP[vals[i]], Object.values(UP).reduce((a, b) => b.dot(up) > a.dot(up) ? b : a)); });
  const pose = (d, a, b, k) => { d.position.set(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k); qa.set(a[3], a[4], a[5], a[6]); qb.set(b[3], b[4], b[5], b[6]); d.quaternion.slerpQuaternions(qa, qb, k); };
  eye.set(.4, .7, 3.4); eye.w = 0; look('dice'); await tween(850, e => dice.forEach((d, n) => { const a = fr[0][n], g = ease(e); pose(d, a, a, 0); d.quaternion.premultiply(qb.setFromAxisAngle(ax, -((1 - e) ** 2) * 15 * (n ? 1 : -1))); d.position.y += Math.sin(e * Math.PI) * .25; d.scale.setScalar(Math.max(.001, g)); }));
  // the throw runs at full speed, then time stretches as the dice decide
  let h = 0, drop = 0; const run = fr.length * DT * 1000, slowAt = .62; eye.w = 0;
  await tween(run * 1.28, e => { const g = calm ? e : e < .5 ? e * (slowAt / .5) : slowAt + (1 - slowAt) * (1 - (1 - (e - .5) / .5) ** 1.5), f = Math.min(1, g) * (fr.length - 1), i = Math.floor(f), j = Math.min(i + 1, fr.length - 1);
    while (h < hits.length && hits[h][0] <= i) { if (!quick.on) { const v = hits[h][1]; sfx.dice(v * .09); if (v > 2.2 && drop++ < 7) { const near = dice.reduce((a, b) => a.position.y < b.position.y ? a : b), p = near.position.clone().setY(FLOOR + .02); Fx.ring(p, '#d8c4a2', .3 + v * .09, .55); } } h++; }
    dice.forEach((d, n) => { pose(d, fr[i][n], fr[j][n], f - i); }); eye.lerpVectors(dice[0].position, dice[1].position, .5).setY(.35); eye.w = clamp((e - .4) / .5, 0, 1); });
  if (!quick.on) { Fx.label(String(vals[0] + vals[1]), V(eye.x, 1.15, eye.z), vals[0] === vals[1] ? '#a3271f' : '#2c2019', { size: .8, life: 1.7 }); if (vals[0] === vals[1]) for (const c of ['#c8302a', '#ffffff', '#1f8a4c']) Fx.burst(V(eye.x, .7, eye.z), c, 20, 3.2); sfx.reveal(vals[0] === vals[1]); } await wait(1050);
}
export async function walk(id, from, steps, onPass) {
  const t = tokens.get(id); if (!t) return; look('follow', id); await wait(550); const n = Math.abs(steps), dir = Math.sign(steps), pts = [t.g.position.clone().setY(TOP)]; for (let k = 1; k <= n; k++) pts.push(lane(from + k * dir)); const len = [0]; for (let k = 1; k <= n; k++) len.push(len[k - 1] + pts[k].distanceTo(pts[k - 1])); const total = len[n], ms = Math.min(n * 600 + 400, 8500) * ({ dash: .62, fly: .85, jet: .75, glide: .9, swing: 1.1, smash: 1.05, leap: 1 }[t.how] || 1); let seg = 0; t.busy = true; t.dir = dir; t.at = 0; t.far = n; const last = (from + steps + 40) % 40, home = lane(last).setY(.09); if (!quick.on) Land.pulse(last, t.color, 2.4); t.rate = clamp(total / ms * 1000 * 1.35, 1.5, 4.2);
  await tween(ms, e => { const s = (e < .5 ? 1 : 1) * total * (e - Math.sin(TAU * e) / TAU * .35); while (seg < n - 1 && s >= len[seg + 1]) seg++; const a = pts[seg], b = pts[seg + 1], g = clamp((s - len[seg]) / Math.max(1e-6, len[seg + 1] - len[seg]), 0, 1), f = t.how === 'swing' || t.how === 'leap' ? g * g * (3 - 2 * g) : t.how === 'blink' ? clamp(g * 3 - 1, 0, 1) : g; t.at = seg + g; t.next = b; t.g.position.lerpVectors(a, b, f); t.u = from + (seg + f) * dir; t.head = Math.atan2(b.x - a.x, b.z - a.z); if (t.passed !== seg + (f > .5) && f > .5) { t.passed = seg + 1; onPass?.((from + (seg + 1) * dir + 40) % 40); if (!quick.on) { arrive(t, from + (seg + 1) * dir); Land.pulse(from + (seg + 1) * dir, t.color, 1.1); } } });
  t.busy = false; t.passed = t.far = 0; const end = (from + steps + 40) % 40; t.u = end; t.goal.copy(lane(end)); t.face = travel(end) + 1.05; if (!quick.on) { Land.pulse(end, t.color, 2.4); Fx.ring(home, t.color, 1.5, .9); Fx.burst(home.clone().setY(.2), t.color, 26, 2.6); t.hop = .7; } await wait(650);
}
export async function toFort(id) { const t = tokens.get(id); if (!t) return; look('follow', id); await wait(350); const a = t.g.position.clone(), b = local(FORT, -.98, 1.90).setY(.17); t.busy = true; t.head = undefined; if (!quick.on) { Fx.ring(a.clone().setY(.1), '#c9ad82', 1.4); } await tween(420, e => { t.g.scale.setScalar(1 - e * .999); t.g.position.y = a.y + e * .5; }); t.g.position.copy(b); t.u = FORT; t.goal.copy(b); await tween(900, () => {}); if (!quick.on) Fx.ring(b.clone(), '#c9ad82', .8); await tween(420, e => t.g.scale.setScalar(Math.max(.001, e))); t.busy = false; t.face = yawAt(FORT); }
export const dressNow = (s, i) => { if (loaded) dress(s, i); };

// ---------- loop ----------
function resize() { const w = canvas.clientWidth, h = canvas.clientHeight; R.setSize(w, h, false); cam.aspect = w / h; cam.fov = clamp(33 + (1.9 - w / h) * 9, 30, 46); cam.updateProjectionMatrix(); } addEventListener('resize', resize); resize();
let last = 0, sum = 0, seen = -60, before = 0, was = 0, settled = false; const view = new THREE.Frustum(), vm = new THREE.Matrix4();
/** Keep it smooth: draw fewer dots when a phone cannot keep up, and remember what worked. */
function pace(raw) {
  if (raw > .4 || ++seen <= 0) return; sum += raw; if (seen < 40) return; const avg = sum / seen; stats.fps = 1 / avg; sum = seen = 0; if (settled) return; const set = r => { ratio = r; R.setPixelRatio(r); resize(); seen = -8; localStorage.bilad_sharp = r.toFixed(2); };
  if (before && avg > before * .92) { lite = before > .024; set(was); settled = true; } // fewer dots did not help, so the picture is not what holds it back
  else if (avg > .0195 && ratio > .8) { before = avg; was = ratio; set(Math.max(.8, ratio * clamp(Math.sqrt(.0155 / avg), .72, .92))); } else before = 0;
}
 export const stats = { fps: 0, info: R.info, get ratio() { return ratio; } };
function frame(now) {
  if (now - last < 9.5) return; /* 60 a second is plenty on a 120 Hz phone, and it stays cool */ const raw = (now - last) / 1000, dt = Math.min(.05, raw); last = now; if (!loaded) return; pace(raw);
  for (const j of [...jobs]) { j.t = Math.min(j.ms, j.t + dt * 1000 * quick.pace); j.fn(j.t / j.ms); if (j.t >= j.ms) { jobs.delete(j); j.done(); } }
  for (const t of tokens.values()) { const g = t.g; let want = t.face, moving = 0; if (t.busy) { if (t.head !== undefined) { want = t.head; moving = 1; } } else { const d = V().subVectors(t.goal, g.position); if (d.length() > 3.4) g.position.copy(t.goal); else if (d.length() > .02) { const st = Math.min(d.length(), dt * 1.3); g.position.addScaledVector(d.normalize(), st); if (d.lengthSq() && t.goal.distanceTo(g.position) > .05) { want = Math.atan2(d.x, d.z); moving = 1; t.rate = 1.8; } } } let a = (want - g.rotation.y) % TAU; if (a > Math.PI) a -= TAU; if (a < -Math.PI) a += TAU; g.rotation.y += a * (1 - Math.exp(-dt * 9)); t.go += (moving - t.go) * (1 - Math.exp(-dt * 10)); if (t.mix) { const w = t.pw || 0; t.power?.setEffectiveWeight(t.go * w); if (t.power) t.power.timeScale = { smash: 1.15, dash: 2.6, swing: 1.1 }[t.how] || .9; t.walk.setEffectiveWeight(t.go * (1 - w)); t.idle.setEffectiveWeight(1 - t.go); t.walk.timeScale = t.rate || 1.5; t.mix.update(dt); }
    const [lift, sq] = t.power ? heroic(t, dt, now) : t.mix || !t.body.children[0] ? [0, 1] : liven(t, dt, now, Math.min(.3, Math.hypot(g.position.x - t.was.x, g.position.z - t.was.z))); t.was.copy(g.position); t.small = (t.small || 1) + (t.size - (t.small || 1)) * (1 - Math.exp(-dt * 6)); if (t.pop > 0) t.pop -= dt; const grow = t.pop > 0 ? 1 - (t.pop / .5) ** 3 : 1; if (t.hop > 0) t.hop -= dt; t.body.position.y = lift + (t.hop > 0 ? Math.abs(Math.sin((.7 - t.hop) / .7 * TAU)) * .16 : 0); t.body.scale.set(t.small * grow * (t.fade || 1) / Math.sqrt(sq), t.small * grow * sq * (t.fade ? .35 + .65 * t.fade : 1), t.small * grow * (t.fade || 1) / Math.sqrt(sq)); const y = g.position.y < .14 ? TOP : .168; t.blob.material.opacity = .55 / (1 + (t.lift || 0) * 1.6); t.blob.position.set(g.position.x, y + .004, g.position.z); t.ring.position.set(g.position.x, y + .006, g.position.z); const on = state?.phase === 'play' && state.players[state.turn]?.id === t.id; t.ring.visible = on || t.id === focus; t.ring.scale.setScalar((t.wide || 1) * t.small * (on && !calm ? 1.08 + .14 * Math.sin(now * .005) : 1)); t.tag.position.set(g.position.x, g.position.y + t.top * t.small + t.body.position.y + .30 + (on && !calm ? .04 * Math.sin(now * .004) : 0), g.position.z); t.tag.visible = state?.phase !== 'lobby'; t.tag.material.opacity = clamp(t.tag.position.distanceTo(cam.position) - 2.2, 0, 1); t.tag.scale.setScalar((on ? .36 : .25) * (t.busy && t.head === undefined ? g.scale.x : 1)); }
  Land.update(now / 1000, dt, view.setFromProjectionMatrix(vm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)), cam.position, lite); Life.update(calm ? 0 : now / 1000); Fx.eye.copy(cam.position); Fx.step(now / 1000, dt, calm);
  if (dice) for (const d of dice) { d.visible = d.userData.b.visible = state?.phase !== 'lobby'; const h = d.position.y - FLOOR - HD; d.userData.b.position.set(d.position.x + h * .5, FLOOR + .004, d.position.z - h * .4); d.userData.b.material.opacity = clamp(.6 - h * .45, 0, 1); }
  for (const p of [...popping]) { p.t = Math.min(1, p.t + dt * 1.1); const e = 1 + 2.7 * (p.t - 1) ** 3 + 1.7 * (p.t - 1) ** 2, m = p.m.clone().scale(V(1, Math.max(.001, e), 1)); p.list.forEach(q => { q.setMatrixAt(p.idx, m.clone().multiply(q.userData.base)); q.instanceMatrix.needsUpdate = true; }); if (p.t === 1) { popping.splice(popping.indexOf(p), 1); R.shadowMap.needsUpdate = true; } }
  drive(dt, now); if (pinned) { facing(pinned.position); pinned.quaternion.copy(cam.quaternion); } R.info.reset(); R.autoClear = true; cam.layers.set(0); R.render(S, cam); if (held || Fx.over()) { R.autoClear = false; R.clearDepth(); cam.layers.set(1); R.render(S, cam); cam.layers.set(0); } // cards and words lie on top
}
R.setAnimationLoop(frame); export const debug = { Land, Fx, cam, rig, goal, user, tokens, local, lane, R, S, frame };
