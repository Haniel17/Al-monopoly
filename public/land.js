// The country around the board: a Muscat bay with its corniche, white town, palms and bare brown mountains.
import * as THREE from 'three';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), TAU = Math.PI * 2, clamp = THREE.MathUtils.clamp, smooth = THREE.MathUtils.smoothstep, mix = THREE.MathUtils.lerp;
let seed = 7; const rnd = (a = 1, b) => { seed = seed * 16807 % 2147483647; const r = (seed - 1) / 2147483646; return b === undefined ? r * a : a + r * (b - a); }; // the same land on every phone
export const time = { value: 0 }, WATER = -.62; const EDGE = 10.42, GROUND = -.05, SHADE = 92;
const sheet = (w, h) => { const e = document.createElement('canvas'); e.width = w; e.height = h; return [e, e.getContext('2d')]; };
const picture = (e, rep) => { const t = new THREE.CanvasTexture(e); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); } return t; };
const shadeMap = { value: new THREE.DataTexture(new Uint8Array(4), 1, 1) }; shadeMap.value.needsUpdate = true; // the town's shadows on the ground, drawn once by bakeShade

// ---------- one noise picture feeds every surface: r grain, g cracks, b clouds ----------
const noise = (() => {
  const n = 256, d = new Uint8Array(n * n * 4), hash = (x, y, s) => { const v = Math.sin(x * 127.1 + y * 311.7 + s * 74.7) * 43758.5453; return v - Math.floor(v); };
  const val = (x, y, p, s) => { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g), m = k => ((k % p) + p) % p; return mix(mix(hash(m(i), m(j), s), hash(m(i + 1), m(j), s), u), mix(hash(m(i), m(j + 1), s), hash(m(i + 1), m(j + 1), s), u), v); };
  const fbm = (x, y, p, s, o) => { let a = .5, t = 0, w = 0; for (let k = 0; k < o; k++) { t += a * val(x * p, y * p, p, s + k); w += a; a *= .55; p *= 2; } return t / w; };
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = i / n, y = j / n, a = fbm(x, y, 8, 1, 5), c = Math.abs(fbm(x, y, 5, 9, 4) - .5) * 2, b = fbm(x, y, 3, 21, 4); d.set([a * 255, clamp(1 - c * 13, 0, 1) * 255, clamp((b - .5) * 1.7 + .5, 0, 1) * 255, 255], (j * n + i) * 4); }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
})();
/** Give a plain material grain, chips, soft dirt at its foot and drifting cloud shadows. */
export function paint(m, { rough = .5, moss = 0, foot = 0, cut = 0, size = 1.3, sway = 0, shade = 0, fused = false } = {}) {
  const a = { value: new THREE.Vector4(rough, moss, foot, cut) }, b = { value: new THREE.Vector3(size, sway, shade) };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uN: { value: noise }, uT: time, uA: a, uB: b, uS: shadeMap });
    s.vertexShader = 'uniform float uT;uniform vec3 uB;varying vec3 vWp,vWn;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef USE_INSTANCING
        vec2 at=instanceMatrix[3].xz;
      #else
        vec2 at=vec2(0.);
      #endif
      if(uB.y>0.){float k=uB.y*max(0.,transformed.y);transformed.x+=k*(sin(uT*1.1+at.x*.7+at.y*.4)+.45*sin(uT*2.9+transformed.x*3.+at.x));transformed.z+=k*.7*sin(uT*1.4+at.y+transformed.z*2.);}`).replace('#include <project_vertex>', `#include <project_vertex>
      vec4 wq=vec4(transformed,1.);vec3 wn=objectNormal;
      #ifdef USE_INSTANCING
        wq=instanceMatrix*wq;wn=mat3(instanceMatrix)*wn;
      #endif
      vWp=(modelMatrix*wq).xyz;vWn=mat3(modelMatrix)*wn;`);
    s.fragmentShader = 'uniform sampler2D uN,uS;uniform float uT;uniform vec4 uA;uniform vec3 uB;varying vec3 vWp,vWn;\n' + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      if(uA.w>0.&&max(abs(vWp.x),abs(vWp.z))>uA.w)discard;
      vec3 wN=normalize(vWn),an=abs(wN);vec2 wq=an.y>.62?vWp.xz:(an.x>an.z?vWp.zy:vWp.xy);
      vec3 n1=texture2D(uN,wq*uB.x*.5).rgb,n2=texture2D(uN,wq*uB.x*.13+.37).rgb;float relief=n1.r*.7+n2.r*.6-n1.g*.12;
      diffuseColor.rgb*=1.+uA.x*((n1.r-.5)*1.1+(n2.r-.5)*1.3-n1.g*(.04+.12*uA.x));
      float ms=uA.y*smoothstep(.35,.8,wN.y)*smoothstep(.42,.62,n2.b+(n1.r-.5)*.5);diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.10,.17,.03),vec3(.30,.37,.07),n1.r),ms);
      diffuseColor.rgb*=1.-uA.z*(1.-smoothstep(.07,.42,vWp.y))*(1.-an.y*.6);
      float cl=texture2D(uN,vWp.xz*.011+vec2(uT*.0032,uT*.0018)).b;diffuseColor.rgb*=mix(.84,1.03,smoothstep(.36,.58,cl));
      if(uB.z>0.){vec2 sq=vWp.xz/${SHADE.toFixed(1)}+.5;float sh=0.;for(int k=0;k<4;k++)sh+=texture2D(uS,sq+vec2(k<2?-.0004:.0004,(k==0||k==2)?-.0004:.0004)).r;diffuseColor.rgb*=mix(vec3(1.),vec3(.40,.43,.50),sh*.25*(1.-smoothstep(.46,.5,max(abs(sq.x-.5),abs(sq.y-.5)))));}
      diffuseColor.rgb=max(vec3(0.),mix(vec3(dot(diffuseColor.rgb,vec3(.3,.59,.11))),diffuseColor.rgb,1.06));`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      if(uA.x>0.){vec3 px=dFdx(-vViewPosition),py=dFdy(-vViewPosition),r1=cross(py,normal),r2=cross(normal,px);float dt=dot(px,r1);vec3 gn=abs(dt)*normal-sign(dt)*(dFdx(relief)*r1+dFdy(relief)*r2)*.07*uA.x*uA.x;float gl=length(gn);if(gl>1e-7)normal=gn/gl;}`);
    // light from the sky as a short formula fitted to the sky picture; only shiny parts look the picture up
    s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', `#if defined(USE_ENVMAP)&&defined(RE_IndirectDiffuse)
      vec3 gn=inverseTransformDirection(geometryNormal,viewMatrix),skyIn=vec3(.29,.345,.44)+gn.y*vec3(-.063,.042,.214)-gn.y*gn.y*vec3(.035,.043,.031)+dot(gn.xz,vec2(-.727,.687))*vec3(.036,.033,.025);
      irradiance+=PI*skyIn;if(material.roughness<.55)radiance+=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness);else radiance+=skyIn;
    #endif`);
    if (fused) { s.vertexShader = 'attribute vec2 rm;varying vec2 vRm;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvRm=rm;'); s.fragmentShader = 'varying vec2 vRm;\n' + s.fragmentShader.replace('#include <roughnessmap_fragment>', 'float roughnessFactor=vRm.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=vRm.y;').replace('#include <color_fragment>', '#include <color_fragment>\nfloat soft=vRm.y>.5?.2:1.;').replace(/uA\.x/g, '(uA.x*soft)'); }
    if (sway) s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>\nnormal=normalize(vNormal);`);
  }; m.customProgramCacheKey = () => 'paint' + (sway > 0) + fused; return m;
}
const plain = a => { const n = a.count, k = a.itemSize, o = new Float32Array(n * k); for (let i = 0; i < n; i++) for (let j = 0; j < k; j++) o[i * k + j] = a.getComponent(i, j); return new THREE.BufferAttribute(o, k); };
/** One building, one draw: its parts share a picture, so how rough or metallic each part is can travel with its corners. */
export function fuse(root, p) {
  const l = []; let map; root.updateMatrixWorld(true); root.traverse(o => { if (!o.isMesh) return; const m = o.material, g = o.geometry, n = g.attributes.position.count, rm = new Float32Array(n * 2); map ||= m.map; for (let i = 0; i < n; i++) { rm[i * 2] = m.roughness; rm[i * 2 + 1] = m.metalness; } const q = new THREE.BufferGeometry(); for (const k of ['position', 'normal', 'uv']) q.setAttribute(k, plain(g.attributes[k])); q.setAttribute('rm', new THREE.BufferAttribute(rm, 2)); q.setIndex(g.index); l.push(q.applyMatrix4(o.matrixWorld)); });
  map.anisotropy = 8; return new THREE.Mesh(mergeGeometries(l), paint(new THREE.MeshStandardMaterial({ map }), { rough: .22, size: 2.2, ...p, fused: true }));
}
const mat = (color, o = {}, p = {}) => paint(new THREE.MeshStandardMaterial({ color, roughness: .92, ...o }), p);

// ---------- geometry helpers ----------
const tint = (g, c, f) => { const k = new THREE.Color(c), p = g.attributes.position, a = new Float32Array(p.count * 3), t = new THREE.Color(); for (let i = 0; i < p.count; i++) { t.copy(k); if (f) f(t, p.getX(i), p.getY(i), p.getZ(i)); a.set([t.r, t.g, t.b], i * 3); } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
const box = (w, h, d, x, y, z, ry = 0) => new THREE.BoxGeometry(w, h, d).rotateY(ry).translate(x, y, z), cyl = (a, b, h, x, y, z, n = 14) => new THREE.CylinderGeometry(a, b, h, n).translate(x, y, z), one = l => mergeGeometries(l.map(g => g.index ? g.toNonIndexed() : g));
const place = (S, geo, m, spots, shadow = true) => { const q = new THREE.InstancedMesh(geo, m, spots.length), d = new THREE.Object3D(), c = new THREE.Color(); spots.forEach((s, i) => { d.position.set(s.x, s.y, s.z); d.rotation.set(s.rx || 0, s.r || 0, s.rz || 0); d.scale.set(s.k * (s.kx || 1), s.k * (s.ky || 1), s.k); d.updateMatrix(); q.setMatrixAt(i, d.matrix); if (s.c) q.setColorAt(i, c.set(s.c)); }); q.castShadow = q.receiveShadow = shadow; q.frustumCulled = false; S.add(q); return q; };

/** Sort things into fifths around the middle, so what is behind the camera is never drawn. */
export const around = (l, at = s => [s.x, s.z]) => { const o = []; for (const s of l) { const [x, z] = at(s); (o[Math.floor((Math.atan2(x, z) / TAU + .5) * 4.999)] ||= []).push(s); } return o.filter(Boolean); };
const spread = (S, geo, m, spots, shadow = true) => around(spots).map(l => { const q = place(S, geo, m, l, shadow); q.frustumCulled = true; return q; });
/** Cut a big fixed model into pieces that can each be skipped when out of sight. */
export function slice(root, n) {
  const l = []; root.updateMatrixWorld(true); root.traverse(o => { if (o.isMesh && o.geometry.index?.count > 15000) l.push(o); });
  for (const o of l) { const g = o.geometry, ix = g.index, p = g.attributes.position, v = V(), box = new THREE.Box3(), mid = [], cut = Array.from({ length: n }, () => []); for (let i = 0; i < ix.count; i += 3) { v.fromBufferAttribute(p, ix.getX(i)); box.expandByPoint(v); mid.push(v.clone()); } const c = box.getCenter(V()), z = box.getSize(V()), long = Math.max(z.x, z.z) > 1.6 * Math.min(z.x, z.z), ax = z.x > z.z ? 'x' : 'z';
    mid.forEach((q, k) => { const f = long ? (q[ax] - box.min[ax]) / z[ax] : Math.atan2(q.x - c.x, q.z - c.z) / TAU + .5; cut[Math.min(n - 1, Math.floor(f * n))].push(ix.getX(k * 3), ix.getX(k * 3 + 1), ix.getX(k * 3 + 2)); });
    for (const k of cut) { if (!k.length) continue; const h = new THREE.BufferGeometry(); for (const a in g.attributes) h.setAttribute(a, g.attributes[a]); h.setIndex(k); const b = new THREE.Box3(); for (const i of k) b.expandByPoint(v.fromBufferAttribute(p, i)); h.boundingBox = b; h.boundingSphere = b.getBoundingSphere(new THREE.Sphere()); const q = new THREE.Mesh(h, o.material); q.castShadow = o.castShadow; q.receiveShadow = o.receiveShadow; q.matrixAutoUpdate = false; o.parent.add(q); q.matrix.copy(o.matrix); } o.removeFromParent(); } root.updateMatrixWorld(true);
}
/** Sun shadows for whatever moves: the thing itself, laid flat on the ground away from the sun. The stencil keeps overlaps from darkening twice. */
const flatten = {}, SUN = { value: new THREE.Vector2(-.887, .839) }; export const shadows = [];
const shadeMat = y => flatten[y] ||= (() => { const m = new THREE.MeshBasicMaterial({ color: 0x0c1220, transparent: true, opacity: .50, depthWrite: false, fog: false, side: THREE.DoubleSide, stencilWrite: true, stencilRef: 0, stencilFunc: THREE.EqualStencilFunc, stencilZPass: THREE.IncrementStencilOp, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
  m.onBeforeCompile = s => { s.uniforms.uSun = SUN; s.vertexShader = 'uniform vec2 uSun;\n' + s.vertexShader.replace('#include <project_vertex>', `vec4 w=vec4(transformed,1.);
    #ifdef USE_INSTANCING
      w=instanceMatrix*w;
    #endif
    w=modelMatrix*w;w.xz-=uSun*max(0.,w.y-(${y.toFixed(4)}));w.y=${y.toFixed(4)};vec4 mvPosition=viewMatrix*w;gl_Position=projectionMatrix*mvPosition;`); }; m.customProgramCacheKey = () => 'shade' + y; return m; })();
export function shade(root, y) {
  const l = []; root.traverse(o => o.isMesh && l.push(o)); for (const o of l) { const m = shadeMat(y), q = o.isInstancedMesh ? new THREE.InstancedMesh(o.geometry, m, o.count) : o.isSkinnedMesh ? new THREE.SkinnedMesh(o.geometry, m) : new THREE.Mesh(o.geometry, m); if (o.isInstancedMesh) q.instanceMatrix = o.instanceMatrix; q.frustumCulled = false; q.renderOrder = 1; shadows.push(q); if (o.isSkinnedMesh) { q.bind(o.skeleton, o.bindMatrix); q.position.copy(o.position); q.quaternion.copy(o.quaternion); q.scale.copy(o.scale); o.parent.add(q); } else if (o.isInstancedMesh) o.parent.add(q); else o.add(q); }
}

// ---------- the lie of the land: a harbour island, a ring of water, and a bay that opens to the sea on one side ----------
const out = (x, z) => { const a = Math.max(Math.abs(x) - EDGE, 0), b = Math.max(Math.abs(z) - EDGE, 0); return a || b ? Math.hypot(a, b) : Math.max(Math.abs(x), Math.abs(z)) - EDGE; }; // distance from the island
const OPEN = 1.75, turn = a => { let d = (a - OPEN) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return Math.abs(d); };
const at = (a, d) => { let lo = 5, hi = 260; for (let k = 0; k < 26; k++) { const r = (lo + hi) / 2; out(Math.sin(a) * r, Math.cos(a) * r) < d ? lo = r : hi = r; } return [Math.sin(a) * lo, Math.cos(a) * lo]; };
const RN = 1440, RT = Float32Array.from({ length: RN }, (_, i) => { const a = i / RN * TAU, [x, z] = at(a, 5.0 + .45 * Math.sin(3 * a + 1) + .3 * Math.sin(5 * a + 2.2)); return mix(125, Math.hypot(x, z), smooth(turn(a), .42, .98) ** .55); });
const reach = a => { const f = (((a / TAU) % 1) + 1) % 1 * RN, i = Math.floor(f); return mix(RT[i % RN], RT[(i + 1) % RN], f - i); }; // how far out the shore lies in each direction
/** Points every half unit along a line, smoothed. */
const even = (p, step = .5) => { const c = [0]; for (let i = 1; i < p.length; i++) c.push(c[i - 1] + p[i].distanceTo(p[i - 1])); const n = Math.floor(c.at(-1) / step), o = []; let j = 0; for (let k = 0; k <= n; k++) { const s = k * step; while (j < c.length - 2 && c[j + 1] < s) j++; o.push(p[j].clone().lerp(p[j + 1], clamp((s - c[j]) / (c[j + 1] - c[j] || 1), 0, 1))); } for (let q = 0; q < 4; q++) for (let k = 1; k < o.length - 1; k++) o[k].multiplyScalar(2).add(o[k - 1]).add(o[k + 1]).multiplyScalar(.25); return o; };
const normals = p => p.map((_, i) => { const a = p[Math.max(0, i - 2)], b = p[Math.min(p.length - 1, i + 2)]; return V(-(b.z - a.z), 0, b.x - a.x).normalize(); }); // towards the land
const COAST = even(Array.from({ length: 1500 }, (_, i) => { const a = OPEN + .44 + (TAU - .88) * i / 1499, r = reach(a); return V(Math.sin(a) * r, 0, Math.cos(a) * r); }).filter(p => p.length() < 112)), CN = normals(COAST);
/** Distance from the water's edge: positive on land. */
const edge = (x, z) => { let m = 1e9; for (let i = 0; i < COAST.length - 1; i++) { const a = COAST[i], b = COAST[i + 1], X = b.x - a.x, Z = b.z - a.z, t = clamp(((x - a.x) * X + (z - a.z) * Z) / (X * X + Z * Z), 0, 1), d = (a.x + X * t - x) ** 2 + (a.z + Z * t - z) ** 2; if (d < m) m = d; } return Math.sqrt(m) * (Math.hypot(x, z) < reach(Math.atan2(x, z)) ? -1 : 1); };
const paths = {}, path = d => paths[d] ||= even(COAST.map((p, i) => p.clone().addScaledVector(CN[i], d)).filter(p => edge(p.x, p.z) > d - .06)); // a line that keeps its distance from the shore
export function height(x, z) { return edge(x, z) < .4 ? -1.7 : GROUND; }
export const isWater = (x, z) => out(x, z) > .2 && Math.hypot(x, z) < reach(Math.atan2(x, z));

// ---------- pictures ----------
const leafy = () => { const [e, c] = sheet(256, 256); for (let k = 0; k < 95; k++) { const a = rnd(TAU), r = Math.sqrt(rnd()) * 96, x = 128 + Math.cos(a) * r, y = 128 + Math.sin(a) * r, l = 46 + (128 - y) * .13 + rnd(-9, 12); c.save(); c.translate(x, y); c.rotate(a + rnd(-1, 1)); c.fillStyle = `hsl(${rnd(72, 100)} ${rnd(24, 38)}% ${l * .72}%)`; c.beginPath(); c.moveTo(-19, 0); c.quadraticCurveTo(0, -13, 22, 0); c.quadraticCurveTo(0, 13, -19, 0); c.fill(); c.strokeStyle = `hsla(70 30% ${l + 14}% / .6)`; c.lineWidth = 1.5; c.beginPath(); c.moveTo(-15, 0); c.lineTo(18, 0); c.stroke(); c.restore(); } return picture(e); };
const speck = (c, w, h, n, l0, l1, a) => { for (let k = 0; k < n; k++) { const l = rnd(l0, l1); c.fillStyle = `rgba(${l},${l},${l * .97},${a})`; c.fillRect(rnd(w), rnd(h), rnd(1, 3), rnd(1, 3)); } };
/** One stretch of road: kerb, white edge line, dashes, kerb. */
const road = double => { const [e, c] = sheet(256, 256); c.fillStyle = '#4b4a49'; c.fillRect(0, 0, 256, 256); speck(c, 256, 256, 2600, 50, 105, .35); for (const x of double ? [66, 190] : [92, 164]) { c.fillStyle = 'rgba(30,30,32,.16)'; c.fillRect(x - 13, 0, 26, 256); } c.fillStyle = '#c9bfae'; c.fillRect(0, 0, 9, 256); c.fillRect(247, 0, 9, 256); c.fillStyle = '#e8e6df'; c.fillRect(16, 0, 4, 256); c.fillRect(236, 0, 4, 256); if (double) { c.fillRect(100, 0, 4, 256); c.fillRect(152, 0, 4, 256); for (const x of [58, 194]) c.fillRect(x, 30, 4, 100); } else c.fillRect(126, 20, 4, 110); return picture(e, 1); };
const paving = () => { const [e, c] = sheet(256, 256); c.fillStyle = '#b9a791'; c.fillRect(0, 0, 256, 256); for (let j = 0; j < 8; j++) for (let i = 0; i < 8; i++) { const r = i === 0 || i === 7, l = rnd(-5, 5); c.fillStyle = r ? `hsl(14 32% ${50 + l}%)` : `hsl(${(i + j) % 2 ? 30 : 36} 24% ${70 + l}%)`; c.fillRect(i * 32 + 1, j * 32 + 1, 30, 30); } return picture(e, 1); };

const live = []; // things to move every frame
let burnerRock;
// ---------- the ground everybody plays on: roads, pavements and the stone plaza, drawn by a shader ----------
const vec4s = n => Array.from({ length: n }, () => new THREE.Vector4()), plots = vec4s(40), lit = vec4s(40), K = new THREE.Color();
/** Paint the kerb in front of a plot: its set's colour, or stronger in its owner's. */
export const setPlot = (i, color, power) => { K.set(color); plots[i].set(K.r, K.g, K.b, power); };
/** Warm up one space for a moment. */
export const pulse = (i, color, power = 1.6) => { K.set(color); lit[(i + 40) % 40].set(K.r, K.g, K.b, power); };
function ground(S) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff }); m.onBeforeCompile = s => { Object.assign(s.uniforms, { uN: { value: noise }, uP: { value: plots }, uL: { value: lit } });
    s.vertexShader = 'varying vec3 vWp;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\nvWp=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = `uniform sampler2D uN;uniform vec4 uP[40];uniform vec4 uL[40];varying vec3 vWp;
      float ln(float d,float w,float px){return 1.-smoothstep(w,w+px*1.3,abs(d));}
      float hs(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
      float star(vec2 q,float r){float a=max(abs(q.x),abs(q.y))-r;vec2 k=vec2(q.x+q.y,q.x-q.y)*.70710678;return min(a,max(abs(k.x),abs(k.y))-r);}
      vec3 slabs(vec2 p,float z,vec3 a,vec3 b,float px){vec2 g=p/z;g.x+=.5*mod(floor(g.y),2.);vec2 f=abs(fract(g)-.5);float j=(.5-max(f.x,f.y))*z;return mix(a,b,hs(floor(g)+7.))*(1.-.24*(1.-smoothstep(.003,.003+px*1.2,j))*smoothstep(z*.35,z*.06,px));}\n` + s.fragmentShader.replace('#include <color_fragment>', `
      vec2 p=vWp.xz;float ax=abs(p.x),az=abs(p.y),px=max(length(fwidth(p)),.0006),u,v,sd;const float H=10.2;
      if(p.y>=ax){sd=0.;u=p.x;v=H-p.y;}else if(-p.x>=az){sd=1.;u=p.y;v=H+p.x;}else if(-p.y>=ax){sd=2.;u=-p.x;v=H+p.y;}else{sd=3.;u=-p.y;v=H-p.x;}
      vec3 n1=texture2D(uN,p*.62).rgb,n2=texture2D(uN,p*.11+.3).rgb,base;float rough=.9;
      if(v<3.){
        float k=u>7.2?0.:min(10.,1.+floor((7.2-u)/1.6));int id=int(mod(sd*10.+k,40.)+.5);bool corner=k<.5||k>9.5;vec4 P=uP[id],L=uL[id];
        float e=corner?min(v,min(H-abs(u),abs(3.-v))):.8-abs(fract((7.2-u)/1.6)-.5)*1.6,d=v-1.275,road=1.-smoothstep(.40,.40+px*1.5,abs(d));
        base=slabs(vec2(u,v),.16,vec3(.44,.37,.29),vec3(.56,.48,.39),px);
        vec3 tar=vec3(.062,.061,.060)*(.72+.55*n1.r)*(1.-.18*exp(-pow((abs(d)-.18)/.07,2.)));float line=corner?0.:max(ln(abs(d)-.345,.007,px),ln(d,.008,px)*step(.42,fract(u*2.5)));tar=mix(tar,vec3(.70,.69,.64)*(.75+.35*n1.r),line*.88);
        base=mix(base,tar,road);float kerb=ln(abs(d)-.425,.022,px);base=mix(base,vec3(.62,.57,.49)*(.85+.25*n1.r),kerb);
        float band=ln(v-.690,.022,px)*step(.03,e)*(corner?0.:1.);base=mix(base,P.rgb*(.80+.3*n1.r),band*(.45+.5*min(P.a,1.)));
        base=mix(base,L.rgb,min(.42,L.a*.24)*(.35+.65*road));
      }else{
        base=slabs(p,.45,vec3(.50,.44,.35),vec3(.62,.55,.45),px);vec2 c=mod(p+.9,1.8)-.9;float s8=star(c,.40),r=length(p-vec2(-.1,3.4));
        base=mix(base,vec3(.33,.17,.10)*(.8+.4*n1.r),ln(s8,.016,px)*.75);base=mix(base,vec3(.22,.27,.24)*(.8+.4*n1.r),(1.-smoothstep(-.20,-.20+px,s8))*.8);
        float inr=1.-smoothstep(2.62,2.62+px,r);vec3 mar=slabs(p-vec2(-.1,3.4),.6,vec3(.66,.61,.53),vec3(.72,.67,.59),px);float big=star(p-vec2(-.1,3.4),1.42);mar=mix(mar,vec3(.36,.19,.11),ln(big,.030,px)*.85);mar=mix(mar,vec3(.20,.26,.23),ln(big+.12,.014,px)*.8);base=mix(base,mar,inr);rough=mix(rough,.55,inr);
        base=mix(base,vec3(.19,.24,.21)*(.8+.4*n1.r),ln(r-2.62,.055,px));base=mix(base,vec3(.40,.22,.13),ln(r-2.48,.018,px));base=mix(base,vec3(.60,.55,.47),ln(v-3.05,.05,px));
      }
      diffuseColor.rgb=base*(.82+.36*n2.r)*1.12;`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=rough;'); };
  const q = new THREE.Mesh(new THREE.PlaneGeometry(20.5, 20.5).rotateX(-Math.PI / 2), m); q.position.y = .074; q.receiveShadow = true; S.add(q);
}

// ---------- the town: every building stands along a street and looks onto it ----------
const rows = [ // distance from the shore, which way it faces, how full, what stands there
  [3.15, -1, 1, ['Merchant', 'Flats1', 'Merchant', 'Flats4', 'Villa1', 'Merchant', 'Masjid1', 'Flats4', 'Merchant', 'Flats1', 'Villa3']], [4.72, 1, 1, ['Flats1', 'Villa1', 'Flats4', 'Flats2', 'Villa3', 'Villa1', 'Flats1']],
  [7.32, -1, 1, ['Flats2', 'Office', 'Flats1', 'Flats3', 'Villa2', 'Flats4', 'Office', 'Masjid2', 'Flats3']], [8.92, 1, .85, ['Villa1', 'Flats1', 'Villa3', 'Flats3', 'Villa2', 'Flats4']], [11.45, -1, .55, ['Villa1', 'Flats2', 'Villa2', 'Villa1', 'Flats1', 'Villa3', 'Masjid1']], [13.2, -1, .4, ['Villa2', 'Villa1', 'Villa3']]];
const size = { Merchant: [1.04, .95], Flats1: [1.2, 1.05], Flats2: [1.45, 1.1], Flats3: [1.05, 1.05], Flats4: [1.65, 1], Villa1: [1.3, 1.32], Villa2: [1.3, 1.32], Villa3: [1.3, 1.32], Masjid1: [1.5, 1.35], Masjid2: [1.5, 1.35], Office: [1.32, 1.08] };
const crags = [[2.95, 9.5, 2.0, .4], [3.75, 13, 2.5, 2.1], [4.55, 10.2, 2.0, 3.3], [5.6, 12.4, 2.3, 1.2], [.35, 11, 2.0, 5]].map(([a, d, k, r]) => { const R = reach(a) + d; return { x: Math.sin(a) * R, z: Math.cos(a) * R, y: GROUND - .12, k, r }; });
const HILL = (() => { const a = 2.62, r = reach(a) + 5.2; return V(Math.sin(a) * r, 0, Math.cos(a) * r); })(); // the incense burner of Riyam looks over the bay
const homes = (() => { const l = []; for (const [d, face, full, names] of rows) { const p = path(d), n = normals(p); let i = 2, k = 0; while (i < p.length - 3) { const name = names[k++ % names.length], g = rnd(.94, 1.1), w = size[name][0] * g, j = i + Math.max(1, Math.round(w)), c = p[Math.min(j, p.length - 1)], o = n[Math.min(j, p.length - 1)]; i = j + Math.max(1, Math.round(w)) + (rnd() < .3 ? 1 : 0); if (rnd() > full || c.length() > 66 || edge(c.x, c.z) < d - .3) continue; if (crags.some(q => Math.hypot(q.x - c.x, q.z - c.z) < q.k * 1.35 + .5) || c.distanceTo(HILL) < 3.2) continue; if (l.some(h => Math.hypot(h.x - c.x, h.z - c.z) < (h.w + w) * .5 - .02)) continue; l.push({ name, x: c.x, z: c.z, y: GROUND, k: g, w, r: Math.atan2(o.x * face, o.z * face), c: ['#ffffff', '#fff8ec', '#f6efe4', '#ffffff', '#f4e6d2'][Math.floor(rnd(5))] }); } } return l; })();
/** Date palms in the median and between the houses: [name, x, y, z, size, turn] as the board's own list has them. */
export const palms = (() => { const l = [], add = (p, k) => l.push(['Palm', p.x, -p.z, GROUND + .02, k, rnd(TAU)]); path(1.45).forEach((p, i) => { if (i % 5 === 2 && p.length() < 70) add(p, rnd(.72, .9)); }); for (const d of [2.32, 5.5, 9.9]) path(d).forEach((p, i) => { if (i % 7 === 3 && rnd() < .55 && p.length() < 55 && homes.every(h => Math.hypot(h.x - p.x, h.z - p.z) > h.w * .5 + .12)) add(p, rnd(.7, 1)); }); for (const [x, z] of [[-6.6, -5.2], [-6.6, 5.4], [6.6, 1.2], [-6.6, 1.0], [6.7, -5.9]]) l.push(['Palm', x, -z, .07, rnd(.6, .75), rnd(TAU)]); return l; })();

export const people = [];
let ripples, bankCoins, bankSpot = V(5.35, .08, -3.1), cast;
export { bankSpot };

export function build(S, { chars, sunDir, town }) {
  ground(S); cast = new THREE.Group(); S.add(cast);
  // ---------- terrain ----------
  { const A = 260, rings = [.45, 1.2, 2.2, 3.4, 5, 7, 9, 11, 13.5, 16, 19, 23, 28, 36, 48], pos = [], idx = [], col = [], c = new THREE.Color(), pale = new THREE.Color('#b39c80'), sand = new THREE.Color('#a68a69'), gravel = new THREE.Color('#8c7158');
    rings.forEach((d, j) => { for (let i = 0; i <= A; i++) { const a = i / A * TAU, r = reach(a) + d, x = Math.sin(a) * r, z = Math.cos(a) * r, e = edge(x, z), n = .5 + .5 * Math.sin(x * .8 + Math.sin(z * .7) * 1.4) * Math.cos(z * .55); pos.push(x, e < .4 ? -1.7 : GROUND, z); c.copy(pale).lerp(sand, n * .8).lerp(gravel, smooth(e, 10, 19)); col.push(c.r, c.g, c.b); if (j && i < A) { const o = j * (A + 1) + i, u = o - A - 1; idx.push(u, o, u + 1, u + 1, o, o + 1); } } });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); S.add(new THREE.Mesh(g, mat(0xffffff, { vertexColors: true, side: THREE.DoubleSide }, { rough: .55, size: .9, shade: 1 }))); }
  // ---------- the corniche, the streets behind it and the sea wall ----------
  const strip = (d, w, y, m, tile = 1) => { const p = path(d), n = normals(p), pos = [], nor = [], uv = [], idx = []; p.forEach((q, i) => { pos.push(q.x - n[i].x * w, y, q.z - n[i].z * w, q.x + n[i].x * w, y, q.z + n[i].z * w); nor.push(0, 1, 0, 0, 1, 0); uv.push(0, i * .5 / tile, 1, i * .5 / tile); if (i) { const o = i * 2; idx.push(o - 2, o - 1, o, o, o - 1, o + 1); } }); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); S.add(new THREE.Mesh(g, m)); };
  const flat = map => mat(0xffffff, { map, side: THREE.DoubleSide }, { rough: .3, size: 1.2, shade: 1 }), wide = road(true), lane = road(false);
  { const p = path(0), n = normals(p), pos = [], uv = [], idx = []; p.forEach((q, i) => { for (const [d, y] of [[-.35, -1.3], [-.05, GROUND + .03], [.06, GROUND + .03]]) { pos.push(q.x + n[i].x * d, y, q.z + n[i].z * d); uv.push(d, i); } if (i) { const o = i * 3; for (const k of [0, 1]) idx.push(o - 3 + k, o + k, o - 2 + k, o - 2 + k, o + k, o + 1 + k); } }); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); S.add(new THREE.Mesh(g, mat(0xb9a58a, { side: THREE.DoubleSide }, { rough: .9, size: 1.6 }))); }
  strip(.42, .42, GROUND + .03, flat(paving()), .9); strip(1.45, .64, GROUND + .022, flat(wide), 2); strip(1.45, .10, GROUND + .034, mat(0x9a5a40, {}, { rough: .7, size: 2, shade: 1 })); strip(2.27, .20, GROUND + .03, flat(paving()), .5); strip(6.05, .40, GROUND + .02, flat(lane), 1.6); strip(10.2, .40, GROUND + .02, flat(lane), 1.6);
  { const p = path(.07), n = normals(p), post = [], bar = []; p.forEach((q, i) => { if (q.length() > 60) return; post.push({ x: q.x, y: GROUND + .03, z: q.z, k: 1 }); if (i) { const a = p[i - 1], l = q.distanceTo(a), r = Math.atan2(-(q.z - a.z), q.x - a.x); bar.push({ x: (q.x + a.x) / 2, y: GROUND + .15, z: (q.z + a.z) / 2, k: 1, kx: l, r }); } }); const w = mat(0xe9e2d3, {}, { rough: .3 }); spread(cast, new THREE.CylinderGeometry(.018, .024, .13, 6).translate(0, .065, 0), w, post, false); spread(cast, new THREE.BoxGeometry(1, .026, .05), w, bar, false); }
  // stone causeways from the island to the town
  { const g = [], r = []; for (const a of [Math.PI / 4, 5 * Math.PI / 4, 7 * Math.PI / 4]) { const l = reach(a) - 14.3, f = q => q.rotateY(a); g.push(f(box(1.02, .34, l + .3, 0, -.24, 14.45 + l / 2 - .1))); for (const x of [-.48, .48]) g.push(f(box(.07, .13, l, x, .0, 14.45 + l / 2 - .1))); for (let j = 1; j < 4; j++) g.push(f(box(.8, 1.3, .3, 0, -.9, 14.45 + l * j / 4))); const q = new THREE.PlaneGeometry(.88, l + 1.0).rotateX(-Math.PI / 2).translate(0, -.065, 14.45 + l / 2 + .25), u = q.attributes.uv; for (let i = 0; i < 4; i++) u.setY(i, u.getY(i) * l / 1.6); r.push(f(q)); } const b = new THREE.Mesh(one(g), mat(0xb7a386, {}, { rough: .8 })); b.receiveShadow = true; S.add(b, new THREE.Mesh(one(r), flat(lane))); }

  // ---------- the sea ----------
  { const A = 420, pos = [], dep = [], idx = [], R0 = a => { let lo = 5, hi = 16; for (let k = 0; k < 20; k++) { const r = (lo + hi) / 2; out(Math.sin(a) * r, Math.cos(a) * r) < -.5 ? lo = r : hi = r; } return lo; }, B = [0, .5, 1, 1.6, 2.4, 3.4], F = [.12, .3, .55, .8], E = [-1.6, -.9, -.4, .1, .9], n = B.length + F.length + E.length;
    for (let i = 0; i <= A; i++) { const a = i / A * TAU, r0 = R0(a), r1 = reach(a), a0 = r0 + 3.4, a1 = r1 - 1.6; [...B.map(d => r0 + d), ...F.map(f => mix(a0, a1, f)), ...E.map(d => r1 + d)].forEach((r, j) => { const x = Math.sin(a) * r, z = Math.cos(a) * r; pos.push(x, WATER, z); dep.push(Math.min(out(x, z) + .1, -edge(x, z) + .1)); if (i && j) { const o = i * n + j, u = o - n; idx.push(u - 1, u, o - 1, o - 1, u, o); } }); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('dep', new THREE.Float32BufferAttribute(dep, 1)); g.setIndex(idx); ripples = Array.from({ length: 6 }, () => new THREE.Vector3(0, 0, -99));
    const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, fog: true, uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { sun: { value: sunDir } }]), vertexShader: 'attribute float dep;varying float vD;varying vec3 vP;\n#include <fog_pars_vertex>\nvoid main(){vD=dep;vP=position;vec4 mvPosition=viewMatrix*vec4(position,1.);gl_Position=projectionMatrix*mvPosition;\n#include <fog_vertex>\n}',
      fragmentShader: `uniform float uT;uniform sampler2D uN;uniform vec3 sun;uniform vec3 rip[6];varying float vD;varying vec3 vP;
        #include <fog_pars_fragment>
        void main(){vec2 q=vP.xz;float ring=0.;for(int k=0;k<6;k++){float a=uT-rip[k].z;if(a>0.&&a<2.6){float d=distance(q,rip[k].xy)-a*1.5;ring+=sin(d*13.)*exp(-d*d*7.)*(1.-a/2.6);}}
          vec3 a=texture2D(uN,q*.42+uT*vec2(.021,.014)).rgb,b=texture2D(uN,q.yx*.37-uT*vec2(.018,.011)).rgb,c1=texture2D(uN,q*.09+uT*vec2(.006,-.004)).rgb;
          vec3 E=cameraPosition-vP;float far=length(E);E/=far;float calmw=1./(1.+far*.035);vec3 f1=texture2D(uN,q*1.35+uT*vec2(-.05,.035)).rgb,f2=texture2D(uN,q.yx*1.7+uT*vec2(.04,.045)).rgb;vec2 sl=(vec2(a.r-b.r,b.r-a.g*.2-.45)*.12+vec2(f1.r-.5,f2.r-.5)*.30)*calmw+ring*.35;vec3 N=normalize(vec3(sl.x,1.,sl.y));
          float d=vD+(c1.r-.5)*.9;vec3 c=mix(vec3(.17,.34,.30),vec3(.022,.165,.200),smoothstep(-.1,1.5,d));c=mix(c,vec3(.008,.085,.140),smoothstep(1.2,5.5,d));c*=.86+.32*c1.b;
          float fr=.03+.97*pow(1.-max(dot(N,E),0.),5.);vec3 R=reflect(-E,N);vec3 sky=mix(vec3(.62,.74,.82),vec3(.16,.36,.64),smoothstep(.0,.55,max(R.y,0.)));c=mix(c,sky,clamp(fr,0.,.72));
          vec3 h=normalize(sun+E);c+=vec3(1.,.93,.80)*(pow(max(dot(N,h),0.),420.)*2.2+pow(max(dot(N,h),0.),60.)*.10);
          float foam=smoothstep(.36,.05,vD+(b.r-.5)*.75+.06*sin(uT*1.1+q.x*2.+q.y*1.6))*smoothstep(.35,.62,a.r+.2);c=mix(c,vec3(.80,.86,.85),foam*.62);c+=ring*.10;
          gl_FragColor=vec4(c,1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #include <fog_fragment>
        }` }); m.uniforms.uT = time; m.uniforms.uN = { value: noise }; m.uniforms.rip = { value: ripples }; const q = new THREE.Mesh(g, m); q.renderOrder = 8; S.add(q); }

  // ---------- rock armour round the island ----------
  { const g = mergeVertices(new THREE.IcosahedronGeometry(1, 2).deleteAttribute('uv').deleteAttribute('normal')), p = g.attributes.position, v = V(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const k = 1 + .17 * Math.sin(v.x * 4 + 1) * Math.cos(v.y * 3.3) + .12 * Math.sin(v.z * 5 + v.x * 2); v.multiplyScalar(k); v.set(clamp(v.x, -.84, .84), clamp(v.y, -.72, .72), clamp(v.z, -.84, .84)); p.setXYZ(i, v.x, v.y, v.z); } g.computeVertexNormals();
    const l = [], tone = ['#7f6b56', '#6f5d4b', '#8b7660', '#645446']; for (let s = 0; s < 4; s++) for (let u = -10.4; u < 10.5; u += rnd(.3, .5)) for (const deep of [0, 1]) { if (deep && rnd() < .35) continue; const o = deep ? rnd(10.9, 11.45) : rnd(10.38, 10.56), k = deep ? rnd(.2, .38) : rnd(.32, .48), [x, z] = [[u, o], [o, u], [u, -o], [-o, u]][s]; l.push({ x, z, y: deep ? rnd(-.78, -.6) : rnd(-.44, -.36), k, ky: deep ? .8 : rnd(.72, .86), r: rnd(TAU), c: tone[Math.floor(rnd(4))] }); }
    burnerRock = g; spread(S, g, mat(0xffffff, { roughness: 1 }, { rough: .95, moss: 0, size: 1.1 }), l);
    // a kerb of worn blocks where the old wooden frame was
    const k = []; for (let s = 0; s < 4; s++) for (let u = -10.35; u < 10.3; ) { const w = rnd(.42, .86), [x, z] = [[u + w / 2, 10.36], [10.36, u + w / 2], [u + w / 2, -10.36], [-10.36, u + w / 2]][s]; k.push({ x, z, y: rnd(-.075, -.045), k: 1, kx: w + .01, r: s % 2 ? Math.PI / 2 : 0, c: tone[Math.floor(rnd(3))] }); u += w; } const b = mergeVertices(new THREE.BoxGeometry(1, .34, .34, 3, 2, 2)); spread(S, b, mat(0xffffff, {}, { rough: .8, moss: 0 }), k); }


  // ---------- buildings, cars and lamps from the town model ----------
  town.updateMatrixWorld(true); const seen = {}, model = name => seen[name] ||= (() => { const q = fuse(town.getObjectByName(name), { foot: .18, size: 1.6 }); return [[q.geometry, q.material]]; })();
  const put = (name, spots, shadow = false, to = cast) => model(name).map(([g, m]) => place(to, g, m, spots, shadow));
  for (const name of Object.keys(size)) for (const l of around(homes.filter(h => h.name === name))) put(name, l).forEach(q => { q.frustumCulled = true; });
  put('Crag', crags);
  { const l = [], p = path(.72), n = normals(p); p.forEach((q, i) => { if (i % 6 === 0 && q.length() < 60) l.push({ x: q.x, y: GROUND + .03, z: q.z, k: .78, r: Math.atan2(n[i].x, n[i].z) }); }); for (const e of around(l)) put('Lantern', e).forEach(q => { q.frustumCulled = true; }); put('Lantern', [[-3.6, 6.7], [3.6, 6.7], [-6.8, -.9], [6.8, 2.6], [-3.2, -6.7], [3.2, -6.7], [2.95, -1.4], [-3.35, -.6]].map(([x, z]) => ({ x, y: .075, z, k: .8, r: x })), true, S); }
  let odd = false, owed = 0; // slow phones move the traffic every other frame
  /** Cars that keep to the right, as they do in Oman. */
  const traffic = (name, d, lanes, n, k, speed) => { const p = path(d), L = p.length - 2, l = put(name, Array.from({ length: n }, () => ({ x: 0, y: -9, z: 0, k: 1, c: ['#ffffff', '#ffffff', '#f3f1ec', '#b9bdc2', '#5a5f66', '#8d2b23', '#33506e', '#cbb48f'][name === 'Coach' ? 0 : Math.floor(rnd(8))] })), false, S), o = new THREE.Object3D(), a = V(), b = V(), cars = Array.from({ length: n }, (_, i) => ({ s: (i + rnd(.7)) / n * L, dir: i % 2 ? 1 : -1, lane: lanes[(i >> 1) % lanes.length], v: speed * (.9 + .1 * ((i >> 1) % 3)) })), get = (s, v) => { const i = clamp(Math.floor(s), 0, L); return v.lerpVectors(p[i], p[i + 1], clamp(s - i, 0, 1)); }; for (const q of l) q.geometry = q.geometry.clone().rotateY(-Math.PI / 2); l.forEach(q => shade(q, GROUND + .036));
    live.push((t, dt) => { if (look.lite && (odd = !odd)) { owed = dt; return; } dt += owed; owed = 0; cars.forEach((c, i) => { c.s += c.dir * c.v * dt * 2; if (c.s > L) c.s = 0; if (c.s < 0) c.s = L; get(c.s, a); get(c.s + c.dir * 1.2, b); o.position.copy(a).setY(GROUND + .03); b.y = o.position.y; o.lookAt(b); o.translateX(-c.lane); o.scale.setScalar(k); o.updateMatrix(); for (const q of l) q.setMatrixAt(i, o.matrix); }); for (const q of l) q.instanceMatrix.needsUpdate = true; }); };
  traffic('Sedan', 1.45, [.23, .47], 34, .62, 1.5); traffic('Jeep', 1.45, [.47, .23], 22, .62, 1.35); traffic('Coach', 1.45, [.47], 4, .62, 1.0); traffic('Sedan', 6.05, [.18], 20, .62, 1.0); traffic('Jeep', 6.05, [.18], 10, .62, 1.0);
  put('Bank', [{ ...bankSpot, k: .96, r: 0 }], true, S);
  { const coin = new THREE.CylinderGeometry(.075, .075, .026, 14), n = 150, gold = new THREE.MeshStandardMaterial({ color: 0xd9a441, metalness: 1, roughness: .32 }); bankCoins = new THREE.InstancedMesh(coin, gold, n); const m = new THREE.Matrix4(); for (let k = 0; k < n; k++) { const s = k % 15, h = Math.floor(k / 15); m.setPosition(bankSpot.x - 1.0 + (s % 8) * .285 + (s > 7 ? .14 : 0) + Math.sin(k * 7) * .008, .093 + h * .027, bankSpot.z + (s > 7 ? 1.12 : .94) + Math.cos(k * 5) * .008); bankCoins.setMatrixAt(k, m); } bankCoins.castShadow = true; bankCoins.frustumCulled = false; S.add(bankCoins); }

  // ---------- the incense burner of Riyam, white on its rock above the bay ----------
  { place(cast, burnerRock, mat(0x86684e, { roughness: 1 }, { rough: .95, size: .9 }), [{ x: HILL.x, y: GROUND + .1, z: HILL.z, k: 2.1, ky: .62, r: .4 }, { x: HILL.x + 1.5, y: GROUND, z: HILL.z - .8, k: 1.5, ky: .55, r: 2 }, { x: HILL.x - 1.4, y: GROUND, z: HILL.z + .5, k: 1.4, ky: .5, r: 4 }], false);
    const pr = [[0, 0], [.62, 0], [.62, .12], [.40, .16], [.28, .30], [.24, .52], [.30, .66], [.62, .86], [.74, 1.10], [.76, 1.16], [.68, 1.18], [.62, 1.16], [.58, 1.30], [.44, 1.50], [.20, 1.62], [.07, 1.66], [.07, 1.76], [0, 1.80]], b = new THREE.Mesh(new THREE.LatheGeometry(pr.map(p => new THREE.Vector2(...p)), 28), mat(0xf2ede2, { side: THREE.DoubleSide }, { rough: .2 })); b.position.set(HILL.x, .95, HILL.z); cast.add(b); }

  // ---------- dhows on the bay ----------
  { const l = put('Dhow', Array.from({ length: 11 }, () => ({ x: 0, y: -9, z: 0, k: 1 })), false, S), o = new THREE.Object3D(), way = Array.from({ length: 11 }, (_, k) => k < 5 ? { a: 2.7 + k * .95, r: a => mix(EDGE * 1.18, reach(a), .60), v: k % 2 ? .010 : -.010, k: .42 } : { a: OPEN - .34 + (k * .37 % .7), r: () => 19 + (k - 5) * 7.5, v: k % 2 ? .0022 : -.0022, k: .62 });
    live.push(t => { way.forEach((w, k) => { const s = w.v * t, a = k < 5 ? w.a + s : w.a + .16 * Math.sin(t * w.v * 4 + k), dir = k < 5 ? Math.sign(w.v) : Math.sign(w.v * Math.cos(t * w.v * 4 + k)), p = q => { let r = w.r(q); if (k < 5) { const [x, z] = at(q, 2.6); r = Math.hypot(x, z); } return [Math.sin(q) * r, Math.cos(q) * r]; }, [x, z] = p(a), [X, Z] = p(a + dir * .02); o.position.set(x, WATER - .02 + Math.sin(t * 1.3 + k) * .012, z); o.rotation.set(Math.sin(t * 1.1 + k) * .03, Math.atan2(-(Z - z), X - x), Math.sin(t * .9 + k * 2) * .025); o.scale.setScalar(w.k); o.updateMatrix(); l.forEach(q => q.setMatrixAt(k, o.matrix)); }); l.forEach(q => { q.instanceMatrix.needsUpdate = true; }); }); }

  // ---------- shade trees along the streets, shrubs on the plaza ----------
  const leaves = paint(new THREE.MeshStandardMaterial({ map: leafy(), vertexColors: true, alphaTest: .42, side: THREE.DoubleSide, roughness: .95 }), { rough: 0, sway: .012 }), bark = mat(0xffffff, { vertexColors: true }, { rough: .9, size: 3 });
  const tree = (blobs, trunk) => { const wood = trunk.map(([a, b, r0, r1]) => { const c = new THREE.CatmullRomCurve3([V(...a), V((a[0] + b[0]) / 2 + rnd(-.12, .12), (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + rnd(-.12, .12)), V(...b)]), g = new THREE.TubeGeometry(c, 6, 1, 8), p = g.attributes.position, o = V(); for (let i = 0; i < p.count; i++) { const t = Math.floor(i / 9) / 6; c.getPointAt(t, o); const k = mix(r0, r1, t ** .7); p.setXYZ(i, o.x + (p.getX(i) - o.x) * k, o.y + (p.getY(i) - o.y) * k, o.z + (p.getZ(i) - o.z) * k); } g.computeVertexNormals(); return tint(g, '#735b42', (c, x, y) => c.multiplyScalar(.75 + .25 * smooth(y, 0, 1))); });
    const parts = [], cen = blobs.reduce((s, b) => s.add(V(b[0], b[1], b[2])), V()).divideScalar(blobs.length), lo = Math.min(...blobs.map(b => b[1] - b[3])), hi = Math.max(...blobs.map(b => b[1] + b[3])); for (const [x, y, z, r] of blobs) for (let k = 0, n = Math.round(34 * r * r + 14); k < n; k++) { const h = 1 - 2 * (k + .5) / n, a = k * 2.39996, q = Math.sqrt(1 - h * h), o = V(q * Math.cos(a), h * .82, q * Math.sin(a)), s = rnd(.62, .98) * (.55 + r * .42), g = new THREE.PlaneGeometry(s, s), p = V(x, y, z).addScaledVector(o, r * rnd(.72, .98)); g.rotateZ(rnd(TAU)); g.lookAt(o.clone().add(V(rnd(-.7, .7), rnd(-.5, .7), rnd(-.7, .7)))); g.translate(p.x, p.y, p.z); const nn = p.clone().sub(cen).normalize().lerp(o, .55).add(V(0, .25, 0)).normalize(), na = g.attributes.normal; for (let i = 0; i < 4; i++) na.setXYZ(i, nn.x, nn.y, nn.z); parts.push(tint(g, '#ffffff', (c, X, Y) => { const t = smooth(Y, lo, hi); c.setRGB(.52 + .62 * t, .60 + .52 * t, .44 + .2 * t); })); }
    return [mergeGeometries(wood), mergeGeometries(parts)]; };
  const kinds = [tree([[0, 2.5, 0, 1.0], [.85, 2.1, .25, .8], [-.8, 2.2, -.2, .82], [.1, 2.15, .85, .75], [-.1, 2.1, -.85, .75], [.2, 3.15, .1, .7]], [[[0, -.3, 0], [.05, 2.1, 0], .24, .11], [[.03, 1.2, 0], [.8, 2.0, .25], .1, .05], [[.03, 1.3, 0], [-.75, 2.1, -.2], .1, .05]]), tree([[0, 1.75, 0, .72], [.95, 1.6, .1, .62], [-.9, 1.65, .2, .6], [.1, 1.6, -.85, .6], [-.1, 1.62, .9, .58]], [[[0, -.3, 0], [.1, 1.5, 0], .17, .07], [[.05, .8, 0], [.9, 1.5, .1], .08, .04], [[.05, .8, 0], [-.85, 1.55, .2], .08, .04]]), tree([[0, .32, 0, .42], [.4, .26, .1, .32], [-.36, .25, .15, .32]], [[[0, -.1, 0], [0, .3, 0], .04, .02]])];
  const wood = [[], [], []], hue = ['#ffffff', '#eef4dd', '#f6efd2', '#e2ecda', '#f4e8d0']; for (const [d, n] of [[2.34, 11], [5.45, 9], [6.68, 13], [10.8, 12]]) path(d).forEach((p, i) => { if (i % n === 5 && p.length() < 52 && homes.every(h => Math.hypot(h.x - p.x, h.z - p.z) > h.w * .5 + .22)) wood[i % 2].push({ x: p.x, z: p.z, y: GROUND, k: rnd(.24, .36), r: rnd(TAU), c: hue[i % 5] }); });
  for (const [x, z, k] of [[-6.75, -2.2, .5], [-4.05, -6.3, .45], [6.7, -5.2, .45], [4.05, -6.6, .4], [6.8, .3, .45], [-6.8, 1.9, .45], [-4.0, -.6, .35]]) wood[2].push({ x, y: .05, z, k, r: x, c: hue[2] });
  kinds.forEach(([w, l], i) => { const to = i === 2 ? S : cast; spread(to, w, bark, wood[i].map(({ c, ...s }) => s), i === 2); spread(to, l, leaves, wood[i], i === 2); });

  // ---------- the plaza fountain ----------
  {     const [e, c] = sheet(256, 256), gr = c.createRadialGradient(128, 128, 10, 128, 128, 126); gr.addColorStop(0, '#2f7f8c'); gr.addColorStop(.75, '#4f9ea6'); gr.addColorStop(1, '#9cc9c6'); c.fillStyle = gr; c.fillRect(0, 0, 256, 256); const w = new THREE.Mesh(new THREE.CircleGeometry(1.06, 40).rotateX(-Math.PI / 2), mat(0xffffff, { map: picture(e), roughness: .12, emissive: 0x06282a }, { rough: .25, size: 2 })); w.position.set(-5.4, .1, -2.4); S.add(w);
    const ring = []; for (let k = 0; k < 22; k++) { const a = k / 22 * TAU; ring.push({ x: -5.4 + Math.cos(a) * 1.13, z: -2.4 + Math.sin(a) * 1.13, y: .12, k: 1, r: -a + Math.PI / 2, c: k % 2 ? '#cbb492' : '#b89e7c' }); } place(S, new THREE.BoxGeometry(.29, .15, .2, 2, 1, 1), mat(0xffffff, {}, { rough: .8, moss: 0 }), ring);
    const urn = new THREE.LatheGeometry([[.0, .0], [.2, .0], [.17, .06], [.06, .1], [.05, .28], [.1, .33], [.3, .42], [.33, .47], [.0, .44]].map(p => new THREE.Vector2(...p)), 20), u = new THREE.Mesh(urn, mat(0xd9c39d, {}, { rough: .7 })); u.position.set(-5.4, .09, -2.4); u.castShadow = true; S.add(u);
    const N = 90, drop = new THREE.InstancedMesh(new THREE.SphereGeometry(.017, 5, 4), new THREE.MeshBasicMaterial({ color: 0xd8fbff, transparent: true, opacity: .8 }), N), m = new THREE.Matrix4(); drop.boundingSphere = new THREE.Sphere(V(-5.4, .8, -2.4), 1.6); S.add(drop); live.push(t => { if (!look.view.intersectsSphere(drop.boundingSphere)) return; for (let k = 0; k < N; k++) { const f = (t * .8 + k * .618) % 1, a = k * 2.4, r = f * (.55 + .12 * (k % 3)); m.makeScale(1, 1.8, 1).setPosition(-5.4 + Math.cos(a) * r, .55 + f * 1.5 - f * f * 1.95, -2.4 + Math.sin(a) * r); drop.setMatrixAt(k, m); } drop.instanceMatrix.needsUpdate = true; }); }


  // ---------- gulls ----------
  { const wing = s => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, .2, 0, 0, -.1, s * .5, 0, -.16, 0, 0, -.1, 0, 0, -.2, s * .06, 0, -.3], 3)); return g; }, g = mergeGeometries([wing(1), wing(-1)]), flap = (color, n, k, rate, path) => { const m = new THREE.MeshBasicMaterial({ color, side: THREE.DoubleSide }); m.onBeforeCompile = s => { s.uniforms.uT = time; s.vertexShader = 'uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\ntransformed.y+=abs(position.x)*sin(uT*${rate.toFixed(1)}+instanceMatrix[3][0]*.6)*.9;`); }; m.customProgramCacheKey = () => 'flap' + rate; const q = new THREE.InstancedMesh(g, m, n), d = new THREE.Object3D(), e = V(); q.frustumCulled = false; S.add(q); live.push(t => { for (let i = 0; i < n; i++) { path(i, t, d.position); path(i, t + .08, e); d.lookAt(e); d.scale.setScalar(k); d.updateMatrix(); q.setMatrixAt(i, d.matrix); } q.instanceMatrix.needsUpdate = true; }); };
    flap(0xfdf6ea, 12, .5, 7, (i, t, p) => { const a = t * .11 + (i < 7 ? 0 : 2.6), r = 13 + (i < 7 ? 0 : 5), w = i % 7; p.set(Math.sin(a - w * .05) * r + (w % 2 ? .9 : -.9) * w * .3, 7.2 + Math.sin(t * .4 + i) * .3 + (i < 7 ? 0 : 1.6), Math.cos(a - w * .05) * r); });
  }

  // ---------- people and animals going about their day ----------
  { const walk = (id, path, k, speed, tone) => { const g = cloneSkinned(chars[id].scene), mixer = new THREE.AnimationMixer(g), clip = n => mixer.clipAction(chars[id].animations.find(a => a.name === n)), w = clip('walk'), i = clip('idle'); g.scale.setScalar(k); g.traverse(o => { if (o.isMesh) { o.frustumCulled = false; if (tone) { o.material = o.material.clone(); o.material.color.multiply(new THREE.Color(tone)); } } }); w.play(); i.play(); i.setEffectiveWeight(0); S.add(g); const curve = new THREE.CatmullRomCurve3(path.map(([x, z, y]) => V(x, y ?? Math.max(.078, 0), z)), true), L = curve.getLength(), me = { g, id, wave: 0, u: rnd(), at: g.position }; people.push(me); let pause = rnd(3, 9), rest = 0, go = 1, idle = 0; const p = V(), ball = new THREE.Sphere(V(), .9); shade(g, path[0][2] === undefined ? .0795 : GROUND + .038);
      live.push((t, dt) => { ball.center.copy(g.position); g.visible = look.view.intersectsSphere(ball) && g.position.distanceTo(look.from) < (look.lite ? 9 : 24); if (!g.visible && ++idle % 30) { me.u = (me.u + dt * speed / L) % 1; return; } if (rest > 0) rest -= dt; else if ((pause -= dt) < 0) { rest = rnd(2, 5); pause = rnd(6, 15); } const still = rest > 0 || me.wave > 0; go += ((still ? 0 : 1) - go) * Math.min(1, dt * 5); me.u = (me.u + dt * speed * go / L) % 1; curve.getPointAt(me.u, g.position); curve.getPointAt((me.u + .004) % 1, p); if (!(me.wave > 0)) g.rotation.y = Math.atan2(p.x - g.position.x, p.z - g.position.z); if (me.wave > 0) { me.wave -= dt; g.position.y += Math.abs(Math.sin(me.wave * 7)) * .13; } w.setEffectiveWeight(go); i.setEffectiveWeight(1 - go); w.timeScale = 1.1; mixer.update(dt); }); };
    walk('salim', [[-6.6, -.3], [-4.0, .5], [-3.85, -5.9], [-6.7, -6.5]], .8, .34, '#ffe9d0'); walk('maryam', [[4.0, .4], [6.6, .6], [6.7, -1.2], [4.05, -1.35]], .8, .3); walk('salim', [[3.9, -5.9], [3.95, -6.6], [-3.6, -6.55], [-3.4, -6.0]], .78, .36, '#cfe0ff'); walk('maryam', [[-4.6, .9], [-6.5, 1.5], [-6.6, .2], [-4.4, -.5]], .8, .26, '#ffd6b8'); const stroll = (i, j, d) => { const p = path(d), q = path(d + .3), at = k => p[Math.floor(clamp(k, 0, .999) * p.length)], bt = k => q[Math.floor(clamp(k, 0, .999) * q.length)]; return [0, .33, .66, 1].map(k => at(mix(i, j, k))).concat([1, .66, .33, 0].map(k => bt(mix(i, j, k)))).map(v => [v.x, v.z, GROUND + .03]); };
    walk('salim', stroll(.44, .50, .2), .62, .3, '#fff2e2'); walk('maryam', stroll(.52, .58, .2), .62, .27); walk('salim', stroll(.36, .41, .2), .62, .33, '#cfe0ff'); walk('camel', stroll(.60, .66, .25), .95, .26); }
}

/** Draw the town's shadows once, from above, onto a picture that the ground reads. */
export function bakeShade(R, extra, sun) {
  const t = new THREE.WebGLRenderTarget(2048, 2048, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), s = new THREE.Scene(), list = [...cast.children, ...extra], home = list.map(o => o.parent), c = new THREE.OrthographicCamera(); s.background = new THREE.Color(0); const cull = list.map(o => o.frustumCulled); list.forEach(o => { o.frustumCulled = false; s.add(o); });
  s.overrideMaterial = new THREE.ShaderMaterial({ side: THREE.DoubleSide, depthTest: false, depthWrite: false, uniforms: { d: { value: V(sun.x / sun.y, GROUND, sun.z / sun.y) } }, vertexShader: `uniform vec3 d;void main(){vec4 w=vec4(position,1.);
    #ifdef USE_INSTANCING
      w=instanceMatrix*w;
    #endif
    w=modelMatrix*w;float h=max(0.,w.y-d.y);gl_Position=vec4((w.xz-d.xz*h)/${(SHADE / 2).toFixed(1)},0.,1.);}`, fragmentShader: 'void main(){gl_FragColor=vec4(1.);}' });
  const old = R.getRenderTarget(); R.setRenderTarget(t); R.render(s, c); R.setRenderTarget(old); list.forEach((o, i) => { o.frustumCulled = cull[i]; home[i].add(o); }); shadeMap.value = t.texture;
}
export const vaultCoins = f => { if (bankCoins) bankCoins.count = Math.round(clamp(f, .06, 1) * 150); };
let rk = 0; export const ripple = (x, z) => { ripples[rk++ % 6].set(x, z, time.value); };
/** Where the camera is and what it can see. */
const look = { view: new THREE.Frustum(), from: V(), lite: false };
export function update(now, dt, view, from, lite) { look.view = view; look.from = from; look.lite = lite; for (const q of shadows) if (q.visible === lite) q.visible = !lite; time.value = now; for (const l of lit) if (l.w > 0) l.w = Math.max(0, l.w - dt * Math.max(.5, l.w) * 1.5); for (const f of live) f(now, dt); }
