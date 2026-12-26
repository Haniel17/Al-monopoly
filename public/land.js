// The open world: a bay city at dusk. Smart roads, lit towers, a sky-rail, flying traffic, water, parks, the bank, and everyone who lives there.
import * as THREE from 'three';
import { mergeGeometries, toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), TAU = Math.PI * 2, clamp = THREE.MathUtils.clamp, smooth = THREE.MathUtils.smoothstep, mix = THREE.MathUtils.lerp;
let seed = 7; const rnd = (a = 1, b) => { seed = seed * 16807 % 2147483647; const r = (seed - 1) / 2147483646; return b === undefined ? r * a : a + r * (b - a); }; // the same land on every phone
export const time = { value: 0 }, WATER = -.62; const EDGE = 10.42;
const sheet = (w, h) => { const e = document.createElement('canvas'); e.width = w; e.height = h; return [e, e.getContext('2d')]; };
const picture = (e, rep) => { const t = new THREE.CanvasTexture(e); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); } return t; };

// ---------- one noise picture feeds every hand-painted surface: r brush strokes, g cracks, b clouds ----------
const noise = (() => {
  const n = 256, d = new Uint8Array(n * n * 4), hash = (x, y, s) => { const v = Math.sin(x * 127.1 + y * 311.7 + s * 74.7) * 43758.5453; return v - Math.floor(v); };
  const val = (x, y, p, s) => { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g), m = k => ((k % p) + p) % p; return mix(mix(hash(m(i), m(j), s), hash(m(i + 1), m(j), s), u), mix(hash(m(i), m(j + 1), s), hash(m(i + 1), m(j + 1), s), u), v); };
  const fbm = (x, y, p, s, o) => { let a = .5, t = 0, w = 0; for (let k = 0; k < o; k++) { t += a * val(x * p, y * p, p, s + k); w += a; a *= .55; p *= 2; } return t / w; };
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = i / n, y = j / n, a = fbm(x, y, 8, 1, 5), c = Math.abs(fbm(x, y, 5, 9, 4) - .5) * 2, b = fbm(x, y, 3, 21, 4); d.set([a * 255, clamp(1 - c * 13, 0, 1) * 255, clamp((b - .5) * 1.7 + .5, 0, 1) * 255, 255], (j * n + i) * 4); }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
})();
/** Give a plain material surface detail, dirt at its foot, and warm floodlights washing up its walls. */
export function paint(m, { rough = .5, moss = 0, foot = 0, cut = 0, size = 1.3, sway = 0, flood = 0 } = {}) {
  const a = { value: new THREE.Vector4(rough, moss, foot, cut) }, b = { value: new THREE.Vector3(size, sway, flood) };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uN: { value: noise }, uT: time, uA: a, uB: b });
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
    s.fragmentShader = 'uniform sampler2D uN;uniform float uT;uniform vec4 uA;uniform vec3 uB;varying vec3 vWp,vWn;\n' + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      if(uA.w>0.&&max(abs(vWp.x),abs(vWp.z))>uA.w)discard;
      vec3 wN=normalize(vWn),an=abs(wN);vec2 wq=an.y>.62?vWp.xz:(an.x>an.z?vWp.zy:vWp.xy);
      vec3 n1=texture2D(uN,wq*uB.x*.5).rgb,n2=texture2D(uN,wq*uB.x*.13+.37).rgb;float relief=n1.r*.7+n2.r*.6-n1.g*.35;
      diffuseColor.rgb*=1.+uA.x*((n1.r-.5)*1.1+(n2.r-.5)*1.3-n1.g*(.10+.38*uA.x));
      float ms=uA.y*smoothstep(.35,.8,wN.y)*smoothstep(.42,.62,n2.b+(n1.r-.5)*.5);diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(.10,.17,.03),vec3(.30,.37,.07),n1.r),ms);
      diffuseColor.rgb*=1.-uA.z*(1.-smoothstep(.07,.42,vWp.y))*(1.-an.y*.6);
      diffuseColor.rgb=max(vec3(0.),mix(vec3(dot(diffuseColor.rgb,vec3(.3,.59,.11))),diffuseColor.rgb,1.1));`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      totalEmissiveRadiance+=diffuseColor.rgb*uB.z*(1.-an.y*.75)*(vec3(1.5,.86,.40)*exp(-max(vWp.y,0.)*1.15)+vec3(.05,.16,.26));`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      if(uA.x>0.){vec3 px=dFdx(-vViewPosition),py=dFdy(-vViewPosition),r1=cross(py,normal),r2=cross(normal,px);float dt=dot(px,r1);normal=normalize(abs(dt)*normal-sign(dt)*(dFdx(relief)*r1+dFdy(relief)*r2)*.07*uA.x*uA.x);}`);
    if (sway) s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>\nnormal=normalize(vNormal);`);
  }; m.customProgramCacheKey = () => 'paint' + (sway > 0); return m;
}
const mat = (color, o = {}, p = {}) => paint(new THREE.MeshStandardMaterial({ color, roughness: .92, ...o }), p);

// ---------- geometry helpers ----------
const tint = (g, c, f) => { const k = new THREE.Color(c), p = g.attributes.position, a = new Float32Array(p.count * 3), t = new THREE.Color(); for (let i = 0; i < p.count; i++) { t.copy(k); if (f) f(t, p.getX(i), p.getY(i), p.getZ(i)); a.set([t.r, t.g, t.b], i * 3); } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
const box = (w, h, d, x, y, z, ry = 0) => new THREE.BoxGeometry(w, h, d).rotateY(ry).translate(x, y, z), cyl = (a, b, h, x, y, z, n = 14) => new THREE.CylinderGeometry(a, b, h, n).translate(x, y, z), one = l => mergeGeometries(l.map(g => g.index ? g.toNonIndexed() : g));
const place = (S, geo, m, spots, shadow = true) => { const q = new THREE.InstancedMesh(geo, m, spots.length), d = new THREE.Object3D(), c = new THREE.Color(); spots.forEach((s, i) => { d.position.set(s.x, s.y, s.z); d.rotation.set(s.rx || 0, s.r || 0, s.rz || 0); d.scale.set(s.k * (s.kx || 1), s.k * (s.ky || 1), s.k); d.updateMatrix(); q.setMatrixAt(i, d.matrix); if (s.c) q.setColorAt(i, c.set(s.c)); }); q.castShadow = q.receiveShadow = shadow; q.frustumCulled = false; S.add(q); return q; };

// ---------- the lie of the land ----------
const out = (x, z) => { const a = Math.max(Math.abs(x) - EDGE, 0), b = Math.max(Math.abs(z) - EDGE, 0); return a || b ? Math.hypot(a, b) : Math.max(Math.abs(x), Math.abs(z)) - EDGE; }; // distance from the island
const shore = a => 5.3 + .75 * Math.sin(3 * a + 1) + .5 * Math.sin(5 * a + 2.2) + .3 * Math.sin(11 * a); // width of the water in each direction
const at = (a, d) => { let lo = 5, hi = 260; for (let k = 0; k < 26; k++) { const r = (lo + hi) / 2; out(Math.sin(a) * r, Math.cos(a) * r) < d ? lo = r : hi = r; } return [Math.sin(a) * lo, Math.cos(a) * lo]; };
export function height(x, z) { const a = Math.atan2(x, z), d = out(x, z) - shore(a); if (d < -1.5) return -1.6; const dune = (1 - Math.abs(Math.sin(x * .055 + Math.sin(z * .04) * 1.3))) * 3.4 * smooth(d, 40, 75); return mix(-1.6, -.18, smooth(d, -1.5, 1.1)) + .22 * smooth(d, .8, 3) + dune; }
export const isWater = (x, z) => out(x, z) > .2 && height(x, z) < WATER;

// ---------- pictures ----------
const leafy = () => { const [e, c] = sheet(256, 256); for (let k = 0; k < 95; k++) { const a = rnd(TAU), r = Math.sqrt(rnd()) * 96, x = 128 + Math.cos(a) * r, y = 128 + Math.sin(a) * r, l = 46 + (128 - y) * .13 + rnd(-9, 12); c.save(); c.translate(x, y); c.rotate(a + rnd(-1, 1)); c.fillStyle = `hsl(${rnd(72, 100)} ${rnd(42, 64)}% ${l * .92}%)`; c.beginPath(); c.moveTo(-19, 0); c.quadraticCurveTo(0, -13, 22, 0); c.quadraticCurveTo(0, 13, -19, 0); c.fill(); c.strokeStyle = `hsla(70 60% ${l + 14}% / .6)`; c.lineWidth = 1.5; c.beginPath(); c.moveTo(-15, 0); c.lineTo(18, 0); c.stroke(); c.restore(); } return picture(e); };
const blades = flowers => { const [e, c] = sheet(128, 128); for (let k = 0; k < 34; k++) { const x = rnd(22, 106), h = rnd(45, 112), b = rnd(-26, 26); c.fillStyle = `hsl(${rnd(68, 100)} 52% ${rnd(34, 60)}%)`; c.beginPath(); c.moveTo(x - 4, 128); c.quadraticCurveTo(x, 128 - h * .6, x + b, 128 - h); c.quadraticCurveTo(x + 4, 128 - h * .55, x + 5, 128); c.fill(); } if (flowers) for (let k = 0; k < 9; k++) { const x = rnd(20, 108), y = rnd(14, 66), col = ['#ff8fb4', '#fff3f0', '#ffd257', '#e86aa6'][k % 4]; c.fillStyle = col; for (let p = 0; p < 5; p++) { c.beginPath(); c.arc(x + 5.5 * Math.cos(p * TAU / 5), y + 5.5 * Math.sin(p * TAU / 5), 4.6, 0, TAU); c.fill(); } c.fillStyle = '#c96a10'; c.beginPath(); c.arc(x, y, 3, 0, TAU); c.fill(); } return picture(e); };
const live = []; // things to move every frame
// ---------- the ground everybody plays on: one plane, drawn by a shader ----------
const vec4s = n => Array.from({ length: n }, () => new THREE.Vector4()), plots = vec4s(40), lit = vec4s(40), K = new THREE.Color();
/** Colour each plot's light frame; owned plots burn in their owner's colour. */
export const setPlot = (i, color, power) => { K.set(color); plots[i].set(K.r, K.g, K.b, power); };
/** Make one space flash, then fade. */
export const pulse = (i, color, power = 1.6) => { K.set(color); lit[(i + 40) % 40].set(K.r, K.g, K.b, power); };
function ground(S) {
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: .15 }); m.onBeforeCompile = s => { Object.assign(s.uniforms, { uN: { value: noise }, uT: time, uP: { value: plots }, uL: { value: lit } });
    s.vertexShader = 'varying vec3 vWp;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\nvWp=(modelMatrix*vec4(transformed,1.)).xyz;');
    s.fragmentShader = `uniform sampler2D uN;uniform float uT;uniform vec4 uP[40];uniform vec4 uL[40];varying vec3 vWp;
      float ln(float d,float w,float px){return 1.-smoothstep(w,w+px*1.3,abs(d));}
      float star(vec2 q,float r){float a=max(abs(q.x),abs(q.y))-r;vec2 k=vec2(q.x+q.y,q.x-q.y)*.70710678;return min(a,max(abs(k.x),abs(k.y))-r);}\n` + s.fragmentShader.replace('#include <color_fragment>', `
      vec2 p=vWp.xz;float ax=abs(p.x),az=abs(p.y),px=max(length(fwidth(p)),.0006),u,v,sd;const float H=10.2;
      if(p.y>=ax){sd=0.;u=p.x;v=H-p.y;}else if(-p.x>=az){sd=1.;u=p.y;v=H+p.x;}else if(-p.y>=ax){sd=2.;u=-p.x;v=H+p.y;}else{sd=3.;u=-p.y;v=H-p.x;}
      vec3 n1=texture2D(uN,p*.42).rgb,n2=texture2D(uN,p*.09+.3).rgb,glow=vec3(0.),base;float rough,far=smoothstep(.10,.02,px);
      if(v<3.){
        float k=u>7.2?0.:min(10.,1.+floor((7.2-u)/1.6));int id=int(mod(sd*10.+k,40.)+.5);bool corner=k<.5||k>9.5;vec4 P=uP[id],L=uL[id];
        float e=corner?min(v,min(H-abs(u),abs(3.-v))):.8-abs(fract((7.2-u)/1.6)-.5)*1.6;float d=v-1.275,road=1.-smoothstep(.40,.40+px*1.5,abs(d));
        base=mix(vec3(.050,.066,.092),vec3(.070,.088,.118),n1.r);base*=1.-.35*ln(e,.012,px);rough=mix(.30,.56,n2.b);
        vec3 tar=vec3(.020,.026,.038)*(.7+.6*n1.r);base=mix(base,tar,road);rough=mix(rough,.36+.25*n2.r,road);
        float flow=fract((abs(d)*.75-u)*.9-uT*.42),chev=smoothstep(.72,.80,flow)*(1.-smoothstep(.94,.99,flow))*smoothstep(.17,.13,abs(d));
        glow+=vec3(.10,.62,.78)*(ln(abs(d)-.40,.009,px)*1.5+chev*.55*far)*(corner?.8:1.);
        float frame=corner?0.:ln(e-.045,.011+.012*P.a,px)*smoothstep(1.76,1.82,v)+ln(v-.66,.012+.014*P.a,px)*step(.045,e);
        glow+=P.rgb*frame*(.7+P.a*(2.3+.7*sin(uT*2.2+v*3.)))+P.rgb*P.a*.10*(1.-road)*exp(-e*4.);
        float ring=fract(v*.8-uT*1.6);glow+=L.rgb*L.a*(.22+.5*road+.9*ln(e-.045,.03,px)+.25*smoothstep(.8,1.,ring));
      }else{
        vec2 c=mod(p+.9,1.8)-.9;float s8=star(c,.50),slab=min(abs(mod(p.x+.9,.9)),abs(mod(p.y+.9,.9)));
        base=mix(vec3(.060,.074,.100),vec3(.105,.120,.150),n1.r*.7+n2.b*.4);base=mix(base,vec3(.115,.10,.085),step(s8,0.)*.7);base*=1.-.4*ln(slab,.008,px);rough=mix(.30,.55,n2.b);
        float r=length(p),wave=pow(.5+.5*sin(r*.95-uT*1.05),10.);glow+=vec3(.95,.58,.20)*ln(s8,.010,px)*(.22+wave*1.5)*far;
        vec2 a=p-vec2(-.1,3.4);float q=length(a),t=atan(a.y,a.x);glow+=vec3(.10,.70,.90)*(ln(q-2.62,.016,px)*1.7+ln(q-2.40,.045,px)*step(.55,fract(t*7.6394+uT*.12))*.8);base=mix(base,vec3(.022,.036,.058),smoothstep(2.62,2.55,q));rough=mix(rough,.28,smoothstep(2.62,2.55,q));
        glow+=vec3(.10,.62,.78)*ln(v-3.04,.012,px)*1.3;
      }
      diffuseColor.rgb=base;`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=rough;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=glow;').replace('#include <opaque_fragment>', 'outgoingLight=min(outgoingLight,glow+vec3(.42,.34,.40));\n#include <opaque_fragment>'); };
  const q = new THREE.Mesh(new THREE.PlaneGeometry(20.4, 20.4).rotateX(-Math.PI / 2), m); q.position.y = .074; q.receiveShadow = true; S.add(q);
  // sea wall with a strip of light, and a low rail
  const w = [], g = []; for (let s = 0; s < 4; s++) { const t = s * Math.PI / 2, f = q => q.rotateY(t); w.push(f(box(20.9, 1.5, .28, 0, -.69, 10.33)), f(box(20.9, .3, .1, 0, -.55, 10.5))); g.push(f(box(20.84, .022, .03, 0, .072, 10.46)), f(box(20.95, .03, .03, 0, -.40, 10.56))); }
  const wall = new THREE.Mesh(one(w), mat(0x3a4456, { roughness: .6 }, { rough: .5 })); wall.receiveShadow = true; S.add(wall, new THREE.Mesh(one(g), neon(0x35d6f2, 2.2)));
}
/** A self-lit colour, bright enough to bloom. */
export const neon = (c, k = 2, o = {}) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), ...o });

// ---------- towers: lofted shapes with procedural windows; each instance's colour is its accent light ----------
/** n-sided loft of height 1: f(t) gives { r, rx, rot, x } at height t. */
export function loft(f, sides = 4, rows = 24, round = 0) {
  const per = sides === 4 ? 4 : 1, N = sides === 4 ? 16 : sides, pos = [], uv = [], idx = []; for (let j = 0; j <= rows; j++) { const t = j / rows, q = { r: .5, rot: 0, x: 0, ...f(t) }; for (let i = 0; i <= N; i++) { let x, z; if (sides === 4) { const e = Math.floor(i / 4) % 4, h = (i % 4) / 4 * 2 - 1; [x, z] = [[h, -1], [1, h], [-h, 1], [-1, -h]][e]; const l = Math.hypot(x, z), k = mix(1, 1 / l * 1.12, round); x *= k; z *= k; } else { const a = i / N * TAU; x = Math.cos(a); z = Math.sin(a); } const c = Math.cos(q.rot), s = Math.sin(q.rot), X = x * q.r * (q.rx || 1), Z = z * q.r; pos.push(X * c - Z * s + q.x, t, X * s + Z * c); uv.push(i / N * 4, t); if (j && i < N) { const o = j * (N + 1) + i, d = o - N - 1; idx.push(d, o, d + 1, d + 1, o, o + 1); } } }
  const top = pos.length / 3; { const o = rows * (N + 1); let x = 0, z = 0; for (let i = 0; i < N; i++) { x += pos[(o + i) * 3] / N; z += pos[(o + i) * 3 + 2] / N; } pos.push(x, 1, z); uv.push(.5, 1); for (let i = 0; i < N; i++) idx.push(o + i, top, o + i + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); return toCreasedNormals(g, .7);
}
export function facade({ cell = .17, body = 0x1b2a40, warm = .6 } = {}) {
  const m = new THREE.MeshStandardMaterial({ color: body, metalness: .55, roughness: .24, side: THREE.DoubleSide }); m.onBeforeCompile = s => { s.uniforms.uT = time; s.uniforms.uC = { value: new THREE.Vector2(cell, warm) };
    s.vertexShader = 'varying vec2 vF,vU;varying vec3 vA;varying float vS,vY;\n' + s.vertexShader.replace('#include <color_vertex>', '').replace('#include <begin_vertex>', `#include <begin_vertex>
      vec3 sc=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));vU=uv;vF=vec2(uv.x*sc.x,uv.y*sc.y);vS=fract(sin(dot(instanceMatrix[3].xz,vec2(12.9,78.2)))*437.5);vY=sc.y;
      vA=vec3(1.);
      #ifdef USE_INSTANCING_COLOR
        vA=instanceColor;
      #endif`);
    s.fragmentShader = 'uniform float uT;uniform vec2 uC;varying vec2 vF,vU;varying vec3 vA;varying float vS,vY;float hs(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}\n' + s.fragmentShader.replace('#include <color_fragment>', '').replace('#include <emissivemap_fragment>', `
      vec2 g=vF/vec2(uC.x,uC.x*.78),c=floor(g),f=fract(g);float px=max(fwidth(g.x),fwidth(g.y)),h=hs(c+vS*91.),on=step(.60-.16*step(.5,hs(vec2(c.y,vS*57.))),h),flick=step(.985,hs(c+floor(uT*.35)));
      float pane=smoothstep(.12,.12+px,f.x)*smoothstep(.88,.88-px,f.x)*smoothstep(.20,.20+px,f.y)*smoothstep(.84,.84-px,f.y);vec3 lamp=mix(vec3(.42,.82,1.),vec3(1.,.70,.36),step(1.-uC.y,hs(c*1.7+3.)));
      float up=abs(normalize(vNormal).y)>2.?0.:1.;vec3 w=mix(lamp*pane*abs(on-flick)*(.35+1.0*hs(c+7.)),vec3(.62,.60,.58)*.26,smoothstep(.55,1.6,px));
      float edge=min(fract(vU.x),1.-fract(vU.x))*vF.y/max(vU.y,.001)/max(vY,.001);float strip=step(.45,vS)*(1.-smoothstep(.012,.022+px*.01,min(fract(vU.x),1.-fract(vU.x))));
      float crown=smoothstep(.972,.982,vU.y),run=.6+.4*sin(vU.y*9.-uT*1.6+vS*6.);if(vU.y>.999)w*=0.;
      totalEmissiveRadiance+=w+vA*(strip*run*1.5+crown*1.25);`); };
  m.customProgramCacheKey = () => 'facade'; return m;
}
export const homeShapes = () => ({ // what players build: a glass villa and a twisting tower
  house: loft(t => t < .55 ? { r: .135, rx: 1 } : t < .60 ? { r: .150 } : t < .62 ? { r: .100, x: -.03 } : { r: .100, x: -.03 }, 4, 26),
  hotel: loft(t => ({ r: .30 * (1 - .42 * t ** 1.6), rot: t * 1.35 }), 4, 30, .25) });
function skyline(S, spots) {
  const kinds = [loft(t => ({ r: .5 * (t > .93 ? .5 : t > .78 ? .72 : 1) }), 4, 30), loft(t => ({ r: .5 * (1 - .28 * t), rot: t * 1.6 }), 4, 34, .2), loft(t => ({ r: .46 * (1 - .30 * Math.sin(t * Math.PI * .92) + .02) }), 28, 26), loft(t => ({ r: .5 * Math.max(.03, Math.cos(t * 1.5) ** .75), rx: .62, x: .26 * t }), 4, 26, .55), loft(t => ({ r: t < .62 ? .5 : .5 * Math.sqrt(Math.max(0, 1 - ((t - .62) / .38) ** 2)) + .001 }), 28, 30)], glass = facade();
  kinds.forEach((g, k) => { const l = spots.filter(p => p.kind === k); if (l.length) place(S, g, glass, l, false); });
}
/** Vehicles that glide for ever along a ring or a line. */
function traffic(S, path, n, { size = 1, speed = 1, lanes = [0], closed = true, lift = 0 } = {}) {
  const body = new THREE.InstancedMesh(new THREE.CapsuleGeometry(.075, .26, 4, 10).rotateX(Math.PI / 2).scale(1, .62, 1), new THREE.MeshStandardMaterial({ color: 0xcfe0f2, metalness: .8, roughness: .22 }), n), lamp = new THREE.InstancedMesh(one([box(.13, .025, .02, 0, 0, .205), box(.018, .012, .7, 0, -.01, -.52)]), neon(0xffffff, 2.4), n), c = new THREE.CatmullRomCurve3(path, closed), L = c.getLength(), pts = c.getSpacedPoints(600), d = new THREE.Object3D(), a = V(), b = V(); lamp.frustumCulled = body.frustumCulled = false; S.add(body, lamp);
  const cars = Array.from({ length: n }, (_, k) => { lamp.setColorAt(k, K.set(k % 2 ? '#ffd9a0' : '#7fe9ff').lerp(new THREE.Color(k % 3 ? '#ffffff' : '#ff5a7a'), .25)); return { u: rnd(), lane: k % lanes.length, v: speed * rnd(.8, 1.25), y: rnd(-lift, lift) }; }), get = (u, o) => { const f = ((u % 1) + 1) % 1 * 600, i = Math.floor(f); return o.lerpVectors(pts[i], pts[Math.min(600, i + 1)], f - i); };
  live.push((t, dt) => { cars.forEach((q, k) => { const w = q.lane % 2 ? -1 : 1; q.u += dt * q.v / L * w; get(q.u, a); get(q.u + .003 * w, b); d.position.copy(a); d.lookAt(b); d.translateX(lanes[q.lane]); d.position.y += q.y; d.scale.setScalar(size); d.updateMatrix(); body.setMatrixAt(k, d.matrix); lamp.setMatrixAt(k, d.matrix); }); body.instanceMatrix.needsUpdate = lamp.instanceMatrix.needsUpdate = true; });
}
const ringAt = (d, y, n = 90) => Array.from({ length: n }, (_, i) => { const a = i / n * TAU, [x, z] = at(a, shore(a) + d); return V(x, y, z); });

export const people = [];
let ripples, bankCoins, bankSpot = V(5.35, .08, -3.1);
export { bankSpot };

export function build(S, { chars, sunDir }) {
  ground(S);
  // ---------- terrain ----------
  { const A = 200, rings = [-1.4, -.7, 0, .5, 1.1, 1.8, 2.8, 4, 5.5, 7.5, 10, 13, 17, 22, 28, 36, 46, 60, 80, 110, 150], pos = [], idx = [], col = [], c = new THREE.Color(), g1 = new THREE.Color('#31452c'), g2 = new THREE.Color('#3f5a34'), wet = new THREE.Color('#5a4c40'), sand = new THREE.Color('#8a7560'), pale = new THREE.Color('#2c3444');
    rings.forEach((d, j) => { for (let i = 0; i <= A; i++) { const a = i / A * TAU - Math.PI, [x, z] = at(a, shore(a) + d), y = height(x, z), n = .5 + .5 * Math.sin(x * .8 + Math.sin(z * .7) * 1.4) * Math.cos(z * .55); pos.push(x, y, z); c.copy(wet).lerp(sand, smooth(d, -.4, .6)).lerp(n > .5 ? g2 : g1, smooth(d, .3, 1.7) * (.72 + .28 * n)).lerp(pale, smooth(d, 3.4 + 1.4 * n, 7)); col.push(c.r, c.g, c.b); if (j && i < A) { const o = j * (A + 1) + i, u = o - A - 1; idx.push(u, o, u + 1, u + 1, o, o + 1); } } });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat(0xffffff, { vertexColors: true, side: THREE.DoubleSide }, { rough: .75, size: .55 })); m.receiveShadow = true; S.add(m); }

  // ---------- water: caustics, foam at both shores, sun glints and rings where you touch it ----------
  { const A = 160, B = 14, pos = [], dep = [], idx = []; for (let j = 0; j <= B; j++) for (let i = 0; i <= A; i++) { const a = i / A * TAU, w = shore(a) + 1.2, d = -.9 + (w + .9) * j / B, [x, z] = at(a, d); pos.push(x, WATER, z); dep.push(Math.min(d + .1, shore(a) - d + .1)); if (j && i < A) { const o = j * (A + 1) + i, u = o - A - 1; idx.push(u, o, u + 1, u + 1, o, o + 1); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('dep', new THREE.Float32BufferAttribute(dep, 1)); g.setIndex(idx); ripples = Array.from({ length: 6 }, () => new THREE.Vector3(0, 0, -99));
    const m = new THREE.ShaderMaterial({ side: THREE.DoubleSide, fog: true, uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { sun: { value: sunDir } }]), vertexShader: 'attribute float dep;varying float vD;varying vec3 vP;\n#include <fog_pars_vertex>\nvoid main(){vD=dep;vP=position;vec4 mvPosition=viewMatrix*vec4(position,1.);gl_Position=projectionMatrix*mvPosition;\n#include <fog_vertex>\n}',
      fragmentShader: `uniform float uT;uniform sampler2D uN;uniform vec3 sun;uniform vec3 rip[6];varying float vD;varying vec3 vP;
        #include <fog_pars_fragment>
        float web(vec2 p){vec2 i=p;float c=1.;for(int n=0;n<3;n++){float t=uT*.55*(1.-3.5/float(n+1));i=p+vec2(cos(t-i.x)+sin(t+i.y),sin(t-i.y)+cos(t+i.x));c+=1./length(vec2(p.x/(sin(i.x+t)/.006),p.y/(cos(i.y+t)/.006)));}c=1.17-pow(c/3.,1.4);return pow(abs(c),8.);}
        void main(){vec2 q=vP.xz;vec3 n=texture2D(uN,q*.16+uT*vec2(.012,.009)).rgb,n2=texture2D(uN,q*.31-uT*vec2(.017,.006)).rgb;float ring=0.;
          for(int k=0;k<6;k++){float a=uT-rip[k].z;if(a>0.&&a<2.6){float d=distance(q,rip[k].xy)-a*1.5;ring+=sin(d*13.)*exp(-d*d*7.)*(1.-a/2.6);}}
          float d=vD+(n.r-.5)*.8;vec3 c=mix(vec3(.05,.36,.38),vec3(.004,.13,.18),smoothstep(0.,1.4,d));c=mix(c,vec3(.002,.035,.075),smoothstep(1.1,3.1,d));
          vec2 w=mod(q*1.7+(n.rg-.5)*1.6+ring*.5,6.2831853)-250.;float k=clamp(web(w),0.,1.3);c+=vec3(.02,.24,.30)*k*mix(.70,.22,smoothstep(.5,3.,d));
          float foam=smoothstep(.34,.0,vD+(n2.r-.5)*.7+.07*sin(uT*1.3+q.x*2.+q.y*1.6));c=mix(c,vec3(.35,.62,.70),foam*.4);
          vec3 N=normalize(vec3((n.r-n2.b)*.55+ring*.5,1.,(n2.r-n.b)*.55+ring*.4)),E=normalize(cameraPosition-vP);float f=pow(1.-max(dot(N,E),0.),4.);c=mix(c,vec3(.42,.34,.46),f*.55);vec3 R=reflect(-E,normalize(vec3(N.x*.12,1.,N.z*.12)));float az=atan(R.x,R.z)*46.+(n.r-.5)*.7,sl=fract(sin(floor(az)*12.9898)*43758.5453),beam=step(.52,sl)*smoothstep(.5,.12,abs(fract(az)-.5))*exp(-R.y*2.6)*(.55+.9*n2.r);c+=mix(mix(vec3(1.,.55,.22),vec3(.15,.75,1.),step(.68,sl)),vec3(.95,.25,.60),step(.90,sl))*beam*.62;c+=vec3(1.,.70,.45)*pow(max(dot(N,normalize(sun+E)),0.),320.)*1.4+ring*vec3(.16,.26,.24);
          gl_FragColor=vec4(c,1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #include <fog_fragment>
        }` }); m.uniforms.uT = time; m.uniforms.uN = { value: noise }; m.uniforms.rip = { value: ripples }; S.add(new THREE.Mesh(g, m)); }

  // ---------- the city: near the bay it is low and green, behind that the towers climb ----------
  const hueA = ['#2fd9ff', '#ffb04a', '#ff5fa8', '#7d8bff', '#39f0b4'], spotsT = []; { const near = (x, z, r) => spotsT.some(p => Math.hypot(p.x - x, p.z - z) < (p.k + r) * .62); let n = 0; while (spotsT.length < 215 && n++ < 9000) { const a = rnd(TAU), d = 4.6 + rnd() ** 1.35 * 52, [x, z] = at(a, shore(a) + d), k = rnd(1.1, 2.0) * (d > 22 ? 1.5 : 1); if (near(x, z, k) || Math.abs(d - 9.6) < 1.1 + k * .5) continue; const tall = mix(1.6, 9.5, smooth(d, 4, 17)) * rnd(.55, 1.35) + (d > 14 && rnd() < .14 ? rnd(5, 9) : 0), kind = d < 8 ? [0, 4, 0, 4][Math.floor(rnd(4))] : Math.floor(rnd(5)); spotsT.push({ x, z, y: height(x, z) - .05, k, ky: tall / k, r: rnd(TAU), kind, c: hueA[Math.floor(rnd(5))] }); } skyline(S, spotsT); }
  // two ring roads, a sky-rail on pillars, bridges from the four corners, and air lanes above it all
  { const deck = (d, y, w, m) => { const p = ringAt(d, y, 240), pos = [], idx = []; p.forEach((q, i) => { const n = p[(i + 1) % 240], t = V(n.z - q.z, 0, q.x - n.x).normalize(); pos.push(q.x - t.x * w, q.y, q.z - t.z * w, q.x + t.x * w, q.y, q.z + t.z * w); const o = i * 2, u = (i + 1) % 240 * 2; idx.push(o, o + 1, u, u, o + 1, u + 1); }); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); S.add(new THREE.Mesh(g, m)); }, tar = new THREE.MeshStandardMaterial({ color: 0x141a24, roughness: .5, side: THREE.DoubleSide }), line = neon(0x2cc6e4, 1.5, { side: THREE.DoubleSide }), amber = neon(0xffa24a, 1.3, { side: THREE.DoubleSide });
    deck(2.7, .10, .42, tar); deck(2.24, .11, .02, amber); deck(3.16, .11, .02, amber); deck(9.6, .12, .6, tar); deck(8.96, .13, .025, amber); deck(10.24, .13, .025, amber); deck(3.9, 2.05, .13, tar); deck(3.9, 1.97, .035, line);
    const rail = ringAt(3.9, 0, 60); place(S, new THREE.CylinderGeometry(.05, .1, 2.3, 8).translate(0, .95, 0), mat(0x5a6880, { metalness: .5, roughness: .4 }, { rough: .2 }), rail.map(p => ({ x: p.x, y: 0, z: p.z, k: 1 })), false);
    traffic(S, ringAt(2.7, .16), 34, { lanes: [-.2, .2], speed: 1.5, size: .9 }); traffic(S, ringAt(9.6, .2), 44, { lanes: [-.3, .3], speed: 2.4 });
    for (const [d, y, n, v] of [[1.2, 4.3, 14, 2.6], [7, 6.4, 26, 4], [15, 9.5, 26, 5]]) traffic(S, ringAt(d, y), n, { lanes: [-.5, .5, -1.1, 1.1], speed: v, size: 1.25, lift: .35 });
    // the train: five cars nose to tail
    const c = new THREE.CatmullRomCurve3(ringAt(3.9, 2.17), true), pts = c.getSpacedPoints(900), L = c.getLength(), car = new THREE.CapsuleGeometry(.13, .62, 5, 12).rotateX(Math.PI / 2).scale(1, .95, 1), T = 12, shell = new THREE.InstancedMesh(car, new THREE.MeshStandardMaterial({ color: 0xeef4fb, metalness: .6, roughness: .18 }), T), win = new THREE.InstancedMesh(one([box(.27, .06, .62, 0, .03, 0), box(.10, .03, .03, 0, -.02, .43)]), neon(0xffe2b0, 1.7), T), d = new THREE.Object3D(); shell.frustumCulled = win.frustumCulled = false; S.add(shell, win);
    live.push(t => { for (let k = 0; k < T; k++) { const u = (t * 3.4 / L + (k > 5 ? .5 : 0) - (k % 6) * .9 / L) % 1, i = ((u + 1) % 1) * 900 | 0; d.position.copy(pts[i]).lerp(pts[(i + 1) % 900], ((u + 1) % 1) * 900 - i); d.lookAt(pts[(i + 5) % 900]); d.updateMatrix(); shell.setMatrixAt(k, d.matrix); win.setMatrixAt(k, d.matrix); } shell.instanceMatrix.needsUpdate = win.instanceMatrix.needsUpdate = true; });
    const br = [], bl = []; for (let k = 0; k < 4; k++) { const a = Math.PI / 4 + k * Math.PI / 2, l = shore(a) + 3.2, f = g => g.rotateY(a); br.push(f(box(1.0, .09, l, 0, -.02, 14.45 + l / 2 - .2))); for (const x of [-.5, .5]) bl.push(f(box(.03, .03, l, x, .04, 14.45 + l / 2 - .2))); for (let j = 1; j < 4; j++) { br.push(f(box(.12, 1.3, .12, -.34, -.7, 14.45 + l * j / 4)), f(box(.12, 1.3, .12, .34, -.7, 14.45 + l * j / 4))); } for (const z of [15.2, 14.45 + l * .55]) bl.push(f(new THREE.TorusGeometry(.62, .02, 6, 28, Math.PI).translate(0, .02, z))); } S.add(new THREE.Mesh(one(br), mat(0x4a5870, { roughness: .5 }, { rough: .3 })), new THREE.Mesh(one(bl), neon(0x35d6f2, 1.9))); }

  // ---------- trees: a bent trunk and a cloud of painted leaves ----------
  const leafMap = leafy(), leaves = paint(new THREE.MeshStandardMaterial({ map: leafMap, vertexColors: true, alphaTest: .42, side: THREE.DoubleSide, roughness: .85 }), { rough: 0, sway: .016, flood: .16 }), bark = mat(0xffffff, { vertexColors: true }, { rough: .95, moss: .3, size: 3, flood: .25 });
  const tree = (blobs, trunk) => { const wood = trunk.map(([a, b, r0, r1]) => { const c = new THREE.CatmullRomCurve3([V(...a), V((a[0] + b[0]) / 2 + rnd(-.12, .12), (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + rnd(-.12, .12)), V(...b)]), g = new THREE.TubeGeometry(c, 6, 1, 8), p = g.attributes.position, o = V(); for (let i = 0; i < p.count; i++) { const t = Math.floor(i / 9) / 6; c.getPointAt(t, o); const k = mix(r0, r1, t ** .7); p.setXYZ(i, o.x + (p.getX(i) - o.x) * k, o.y + (p.getY(i) - o.y) * k, o.z + (p.getZ(i) - o.z) * k); } g.computeVertexNormals(); return tint(g, '#735b42', (c, x, y) => c.multiplyScalar(.75 + .25 * smooth(y, 0, 1))); });
    const parts = [], cen = blobs.reduce((s, b) => s.add(V(b[0], b[1], b[2])), V()).divideScalar(blobs.length), lo = Math.min(...blobs.map(b => b[1] - b[3])), hi = Math.max(...blobs.map(b => b[1] + b[3])); for (const [x, y, z, r] of blobs) for (let k = 0, n = Math.round(34 * r * r + 14); k < n; k++) { const h = 1 - 2 * (k + .5) / n, a = k * 2.39996, q = Math.sqrt(1 - h * h), o = V(q * Math.cos(a), h * .82, q * Math.sin(a)), s = rnd(.62, .98) * (.55 + r * .42), g = new THREE.PlaneGeometry(s, s), p = V(x, y, z).addScaledVector(o, r * rnd(.72, .98)); g.rotateZ(rnd(TAU)); g.lookAt(o.clone().add(V(rnd(-.7, .7), rnd(-.5, .7), rnd(-.7, .7)))); g.translate(p.x, p.y, p.z); const nn = p.clone().sub(cen).normalize().lerp(o, .55).add(V(0, .25, 0)).normalize(), na = g.attributes.normal; for (let i = 0; i < 4; i++) na.setXYZ(i, nn.x, nn.y, nn.z); parts.push(tint(g, '#ffffff', (c, X, Y) => { const t = smooth(Y, lo, hi); c.setRGB(.52 + .62 * t, .60 + .52 * t, .44 + .2 * t); })); }
    return [mergeGeometries(wood), mergeGeometries(parts)]; };
  const kinds = [tree([[0, 2.5, 0, 1.0], [.85, 2.1, .25, .8], [-.8, 2.2, -.2, .82], [.1, 2.15, .85, .75], [-.1, 2.1, -.85, .75], [.2, 3.15, .1, .7]], [[[0, -.3, 0], [.05, 2.1, 0], .24, .11], [[.03, 1.2, 0], [.8, 2.0, .25], .1, .05], [[.03, 1.3, 0], [-.75, 2.1, -.2], .1, .05]]), tree([[0, 1.75, 0, .72], [.95, 1.6, .1, .62], [-.9, 1.65, .2, .6], [.1, 1.6, -.85, .6], [-.1, 1.62, .9, .58]], [[[0, -.3, 0], [.1, 1.5, 0], .17, .07], [[.05, .8, 0], [.9, 1.5, .1], .08, .04], [[.05, .8, 0], [-.85, 1.55, .2], .08, .04]]), tree([[0, .32, 0, .42], [.4, .26, .1, .32], [-.36, .25, .15, .32]], [[[0, -.1, 0], [0, .3, 0], .04, .02]])];
  const wood = [[], [], []], hue = ['#e8ffe0', '#d2f5cf', '#fff0c0', '#c2e6cc', '#ffe2b8'], busyRoad = d => Math.abs(d - 2.7) < .75; { let k = 0; while (wood[0].length + wood[1].length < 58 && k++ < 2500) { const a = rnd(TAU), d = rnd(1.0, 7.6), [x, z] = at(a, shore(a) + d); if (busyRoad(d) || spotsT.some(h => Math.hypot(h.x - x, h.z - z) < h.k * .7 + .5) || [...wood[0], ...wood[1]].some(h => Math.hypot(h.x - x, h.z - z) < 1.6)) continue; const w = d > 3.5 && rnd() < .5 ? 0 : 1; wood[w].push({ x, z, y: height(x, z), k: rnd(.55, .9), r: rnd(TAU), c: hue[Math.floor(rnd(5))] }); } }
  for (let k = 0; k < 110; k++) { const a = rnd(TAU), d = rnd(.7, 7), [x, z] = at(a, shore(a) + d); if (!busyRoad(d)) wood[2].push({ x, z, y: height(x, z) - .03, k: rnd(.6, 1.2), r: rnd(TAU), c: hue[k % 5] }); }
  for (const [x, z, k] of [[-6.75, -2.2, .5], [-4.05, -6.3, .45], [6.7, -5.6, .5], [4.05, -6.6, .4], [6.8, .9, .45], [-6.8, 1.2, .45]]) wood[2].push({ x, y: .05, z, k, r: x, c: hue[2] });
  kinds.forEach(([w, l], i) => { place(S, w, bark, wood[i].map(({ c, ...s }) => s)); place(S, l, leaves, wood[i]); });
  { const [e, c] = sheet(64, 64), g = c.createRadialGradient(32, 32, 2, 32, 32, 31); g.addColorStop(0, 'rgba(2,6,14,.6)'); g.addColorStop(1, 'rgba(2,6,14,0)'); c.fillStyle = g; c.fillRect(0, 0, 64, 64); const p = place(S, new THREE.PlaneGeometry(3.4, 3.4).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: picture(e), transparent: true, depthWrite: false }), [...wood[0], ...wood[1]].map(s => ({ x: s.x, y: s.y + .14, z: s.z, k: s.k })).filter(s => out(s.x, s.z) > 0), false); p.renderOrder = 1; }

  // ---------- supertrees: steel vases of light, one on the plaza and a grove along the bay ----------
  { const ribs = [], tips = []; for (let k = 0; k < 20; k++) { const a = k * TAU / 20, c = new THREE.CatmullRomCurve3([[.26, 0], [.17, .8], [.16, 1.7], [.42, 2.5], [1.15, 3.0]].map(([r, y], i) => V(Math.cos(a + i * .16) * r, y, Math.sin(a + i * .16) * r))); ribs.push(new THREE.TubeGeometry(c, 16, .018, 5)); const e = c.getPoint(1); tips.push(new THREE.SphereGeometry(.035, 8, 6).translate(e.x, e.y, e.z)); } for (const [r, y] of [[.19, .45], [.17, 1.25], [.22, 2.0], [.62, 2.72]]) tips.push(new THREE.TorusGeometry(r, .012, 6, 40).rotateX(Math.PI / 2).translate(0, y, 0)); ribs.push(cyl(.10, .2, 2.4, 0, 1.2, 0, 14)); for (let k = 0; k < 3; k++) ribs.push(new THREE.TorusGeometry(.55 + k * .22, .012, 5, 40).rotateX(Math.PI / 2).translate(0, 2.62 + k * .13, 0));
    const grove = [{ x: -5.45, y: .07, z: -4.75, k: .82 }]; for (let k = 0; k < 11; k++) { const a = k * TAU / 11 + .25, [x, z] = at(a, shore(a) + 1.35); grove.push({ x, z, y: height(x, z), k: rnd(.95, 1.5), r: k }); } place(S, one(ribs), mat(0x6f7fae, { metalness: .6, roughness: .35 }, { rough: .1, flood: .5 }), grove); place(S, one(tips), neon(0xffffff, 1.9), grove.map((g, k) => ({ ...g, c: ['#ff6fc0', '#6be8ff', '#a98bff'][k % 3] })), false); }

  // ---------- the plaza fountain: light and water ----------
  { const rim = new THREE.Mesh(new THREE.TorusGeometry(1.1, .07, 10, 60).rotateX(-Math.PI / 2), mat(0x55657e, { metalness: .4, roughness: .4 }, { rough: .2 })), pool = new THREE.Mesh(new THREE.CircleGeometry(1.08, 48).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x0a4a66, roughness: .06, metalness: .3, emissive: 0x0a5f7a, emissiveIntensity: .8 })), halo = new THREE.Mesh(new THREE.TorusGeometry(1.18, .016, 6, 60).rotateX(-Math.PI / 2), neon(0x35d6f2, 2)); rim.position.set(-5.4, .1, -2.4); pool.position.set(-5.4, .11, -2.4); halo.position.set(-5.4, .09, -2.4); S.add(rim, pool, halo);
    const N = 170, drop = new THREE.InstancedMesh(new THREE.SphereGeometry(.017, 5, 4), neon(0xbff4ff, 1.5, { transparent: true, opacity: .9 }), N), m = new THREE.Matrix4(); drop.frustumCulled = false; S.add(drop); live.push(t => { const h = 1.35 + .35 * Math.sin(t * .8); for (let k = 0; k < N; k++) { const f = (t * .75 + k * .618) % 1, a = (k % 10) * TAU / 10 + t * .25, r = .85 - f * .75 * (k % 2 ? 1 : .4); m.makeScale(1, 2, 1).setPosition(-5.4 + Math.cos(a) * r, .12 + 4 * h * f * (1 - f) * (k % 2 ? 1 : .55), -2.4 + Math.sin(a) * r); drop.setMatrixAt(k, m); } drop.instanceMatrix.needsUpdate = true; }); }

  // ---------- the bank ----------
  { const st = '#c9d2de', g = [tint(box(2.5, .1, 2.0, 0, .05, 0), '#7e8ca0'), tint(box(2.3, .1, 1.84, 0, .14, 0), '#a9b6c6'), tint(box(1.95, 1.1, 1.15, 0, .74, -.25), st), tint(box(2.2, .16, 1.75, 0, 1.36, 0), '#a9b6c6'), tint(box(2.05, .1, 1.62, 0, 1.48, 0), st), tint(cyl(.5, .56, .26, 0, 1.64, -.1, 8), '#a9b6c6')]; for (let k = 0; k < 6; k++) { if (k === 2 || k === 3) { if (k === 2) continue; continue; } const x = -.95 + k * .38; g.push(tint(cyl(.075, .09, 1.0, x, .72, .68, 12), '#e6edf6'), tint(box(.23, .07, .23, x, 1.25, .68), st), tint(box(.23, .06, .23, x, .22, .68), st)); }
    const b = new THREE.Group(); b.position.copy(bankSpot); b.add(new THREE.Mesh(one(g), mat(0xffffff, { vertexColors: true }, { rough: .75, foot: .2, flood: .55 }))); const gold = new THREE.MeshStandardMaterial({ color: 0xe2b04a, metalness: 1, roughness: .28 }), steel = new THREE.MeshStandardMaterial({ color: 0x8e9aa0, metalness: .9, roughness: .35 }), add = (geo, m, x, y, z) => { const q = new THREE.Mesh(geo, m); q.position.set(x, y, z); b.add(q); return q; };
    add(new THREE.SphereGeometry(.5, 28, 14, 0, TAU, 0, Math.PI / 2), gold, 0, 1.76, -.1); add(new THREE.ConeGeometry(.035, .3, 8), gold, 0, 2.38, -.1); { const c = add(new THREE.CylinderGeometry(.34, .34, .05, 40).rotateX(Math.PI / 2), neon(0xffc24d, 1.5, { transparent: true, opacity: .8 }), 0, 3.05, -.1), r = add(new THREE.TorusGeometry(.46, .012, 6, 48), neon(0xffe2a0, 2), 0, 3.05, -.1); live.push(t => { c.rotation.y = t * 1.1; r.rotation.set(Math.sin(t * .7) * .5, t * .6, 0); }); for (const [x, z, w, d] of [[0, 1.01, 2.5, .02], [0, -1.01, 2.5, .02], [1.26, 0, .02, 2.0], [-1.26, 0, .02, 2.0]]) add(new THREE.BoxGeometry(w, .025, d), neon(0xffb54a, 1.8), x, .1, z); } add(new THREE.CylinderGeometry(.4, .4, .08, 32).rotateX(Math.PI / 2), steel, 0, .66, .35); add(new THREE.TorusGeometry(.4, .045, 8, 32), gold, 0, .66, .39); const wheel = add(mergeGeometries([new THREE.TorusGeometry(.16, .022, 6, 20), ...[0, 1, 2].map(k => new THREE.CylinderGeometry(.013, .013, .4, 6).rotateZ(k * Math.PI / 3))]), gold, 0, .66, .43); live.push(t => { wheel.rotation.z = Math.sin(t * .35) * 2.5; });
    const [e, c] = sheet(512, 96); c.fillStyle = '#071425'; c.fillRect(0, 0, 512, 96); c.strokeStyle = '#ffc861'; c.lineWidth = 6; c.strokeRect(6, 6, 500, 84); c.fillStyle = '#ffe6ad'; c.font = '700 60px "Readex Pro"'; c.textAlign = 'center'; c.fillText('BANK', 130, 70); c.direction = 'rtl'; c.fillText('البنك', 370, 66); add(new THREE.PlaneGeometry(1.3, .245), new THREE.MeshBasicMaterial({ map: picture(e), color: new THREE.Color(1.5, 1.5, 1.5) }), 0, 1.36, .89); b.traverse(o => { o.castShadow = o.receiveShadow = true; }); S.add(b);
    const coin = new THREE.CylinderGeometry(.075, .075, .026, 14), n = 150; bankCoins = new THREE.InstancedMesh(coin, gold, n); const m = new THREE.Matrix4(); for (let k = 0; k < n; k++) { const s = k % 15, h = Math.floor(k / 15); m.setPosition(bankSpot.x - 1.0 + (s % 8) * .285 + (s > 7 ? .14 : 0) + Math.sin(k * 7) * .008, .093 + h * .027, bankSpot.z + (s > 7 ? 1.32 : 1.14) + Math.cos(k * 5) * .008); bankCoins.setMatrixAt(k, m); } bankCoins.castShadow = true; bankCoins.frustumCulled = false; S.add(bankCoins); }

  // ---------- boats ----------
  { const hull = new THREE.CylinderGeometry(.34, .16, .34, 12, 3, true).scale(1, 1, 1), p = hull.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i); p.setX(i, x * 2.7); p.setY(i, p.getY(i) + Math.abs(x) * Math.abs(x) * 2.3); } hull.computeVertexNormals(); const deck = new THREE.CircleGeometry(.3, 14).rotateX(-Math.PI / 2).scale(2.6, 1, 1).translate(0, .06, 0), mast = cyl(.018, .025, 1.5, .05, .8, 0, 6), yard = new THREE.CylinderGeometry(.013, .013, 1.7, 5).rotateZ(.95).translate(.05, 1.15, .02), sail = new THREE.BufferGeometry(), P = [], I = []; const A = [-.62, .62, .03], B = [.75, 1.66, .03], C = [-.5, .3, .03]; for (let i = 0; i <= 8; i++) for (let j = 0; j <= 8; j++) { const u = i / 8, v = j / 8, f = k => mix(mix(A[k], B[k], u), C[k] + u * (k ? .15 : 1.0), v); P.push(f(0), f(1), .03 + .26 * Math.sin(u * Math.PI) * Math.sin(v * Math.PI * .8)); if (i < 8 && j < 8) { const o = i * 9 + j; I.push(o, o + 9, o + 1, o + 1, o + 9, o + 10); } } sail.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); sail.setIndex(I); sail.computeVertexNormals();
    const w = mat(0x7a4524, { side: THREE.DoubleSide }, { rough: .8, size: 3 }), s = mat(0xf3e4c4, { side: THREE.DoubleSide }, { rough: .25, size: 2 }), stripe = mat(0xb63a24, { side: THREE.DoubleSide }, { rough: .25, size: 2 }); const lamp = neon(0xffc27a, 2.2), edge = neon(0x55e2ff, 1.8); for (let k = 0; k < 6; k++) { const b = new THREE.Group(), l1 = new THREE.Mesh(new THREE.SphereGeometry(.035, 8, 6), lamp), l2 = new THREE.Mesh(new THREE.TorusGeometry(.32, .012, 6, 40).scale(2.7, 1, 1).rotateX(Math.PI / 2), edge); l1.position.set(.05, 1.58, 0); l2.position.y = .02; b.add(l1, l2); b.add(new THREE.Mesh(hull, w), new THREE.Mesh(deck, w), new THREE.Mesh(mast, w), new THREE.Mesh(yard, w), new THREE.Mesh(sail, k % 2 ? stripe : s)); b.scale.setScalar(.72); S.add(b); const a0 = k * TAU / 6 + .4, dir = k % 2 ? 1 : -1; live.push(t => { const a = a0 + dir * t * .012, q = a + dir * .02, [x, z] = at(a, shore(a) * .56), [X, Z] = at(q, shore(q) * .56); b.position.set(x, WATER + .09 + Math.sin(t * 1.3 + k) * .025, z); b.rotation.set(Math.sin(t * 1.1 + k) * .05, Math.atan2(-(Z - z), X - x), Math.sin(t * .9 + k * 2) * .04); }); } }

  // ---------- birds and butterflies: one flapping shape ----------
  { const wing = s => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, .2, 0, 0, -.1, s * .5, 0, -.16, 0, 0, -.1, 0, 0, -.2, s * .06, 0, -.3], 3)); return g; }, g = mergeGeometries([wing(1), wing(-1)]), flap = (color, n, k, rate, path) => { const m = new THREE.MeshBasicMaterial({ color, side: THREE.DoubleSide }); m.onBeforeCompile = s => { s.uniforms.uT = time; s.vertexShader = 'uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\ntransformed.y+=abs(position.x)*sin(uT*${rate.toFixed(1)}+instanceMatrix[3][0]*.6)*.9;`); }; m.customProgramCacheKey = () => 'flap' + rate; const q = new THREE.InstancedMesh(g, m, n), d = new THREE.Object3D(), e = V(); q.frustumCulled = false; S.add(q); live.push(t => { for (let i = 0; i < n; i++) { path(i, t, d.position); path(i, t + .08, e); d.lookAt(e); d.scale.setScalar(k); d.updateMatrix(); q.setMatrixAt(i, d.matrix); } q.instanceMatrix.needsUpdate = true; }); };
    flap(0xb9c6dc, 12, .5, 7, (i, t, p) => { const a = t * .11 + (i < 7 ? 0 : 2.6), r = 13 + (i < 7 ? 0 : 5), w = i % 7; p.set(Math.sin(a - w * .05) * r + (w % 2 ? .9 : -.9) * w * .3, 7.2 + Math.sin(t * .4 + i) * .3 + (i < 7 ? 0 : 1.6), Math.cos(a - w * .05) * r); });
    const n = 14, arm = one([box(.30, .022, .03, 0, 0, 0, Math.PI / 4), box(.30, .022, .03, 0, 0, 0, -Math.PI / 4), box(.11, .05, .13, 0, 0, 0), ...[[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([x, z]) => cyl(.062, .062, .008, x * .106, .02, z * .106, 12))]), body = new THREE.InstancedMesh(arm, new THREE.MeshStandardMaterial({ color: 0x9fb0c8, metalness: .6, roughness: .3 }), n), eye = new THREE.InstancedMesh(new THREE.SphereGeometry(.024, 8, 6).translate(0, -.03, .05), neon(0xffffff, 2.6), n), d = new THREE.Object3D(), e = V(); body.frustumCulled = eye.frustumCulled = false; for (let k = 0; k < n; k++) eye.setColorAt(k, K.set(k % 2 ? '#ff6a5a' : '#58f0c0')); S.add(body, eye);
    live.push(t => { for (let k = 0; k < n; k++) { const f = (T, o) => o.set(Math.sin(T * (.10 + k % 3 * .025) + k * 1.9) * (3.5 + k % 5 * 1.7), 2.9 + k % 4 * .55 + Math.sin(T * .7 + k) * .25, Math.cos(T * (.12 + k % 4 * .02) + k * 2.7) * (3.5 + k % 6 * 1.4)); f(t, d.position); f(t + .3, e); e.y = d.position.y; d.lookAt(e); d.rotateX(.18); d.scale.setScalar(1); d.updateMatrix(); body.setMatrixAt(k, d.matrix); eye.setMatrixAt(k, d.matrix); } body.instanceMatrix.needsUpdate = eye.instanceMatrix.needsUpdate = true; }); }

  // ---------- people and animals going about their day ----------
  { const walk = (id, path, k, speed, tone) => { const g = cloneSkinned(chars[id].scene), mixer = new THREE.AnimationMixer(g), clip = n => mixer.clipAction(chars[id].animations.find(a => a.name === n)), w = clip('walk'), i = clip('idle'); g.scale.setScalar(k); g.traverse(o => { if (o.isMesh) { o.frustumCulled = false; if (tone) { o.material = o.material.clone(); o.material.color.multiply(new THREE.Color(tone)); } } }); w.play(); i.play(); i.setEffectiveWeight(0); S.add(g); const curve = new THREE.CatmullRomCurve3(path.map(([x, z, y]) => V(x, y ?? Math.max(.078, 0), z)), true), L = curve.getLength(), me = { g, id, wave: 0, u: rnd(), at: g.position }; people.push(me); let pause = rnd(3, 9), rest = 0, go = 1; const p = V();
      live.push((t, dt) => { if (rest > 0) rest -= dt; else if ((pause -= dt) < 0) { rest = rnd(2, 5); pause = rnd(6, 15); } const still = rest > 0 || me.wave > 0; go += ((still ? 0 : 1) - go) * Math.min(1, dt * 5); me.u = (me.u + dt * speed * go / L) % 1; curve.getPointAt(me.u, g.position); curve.getPointAt((me.u + .004) % 1, p); if (!(me.wave > 0)) g.rotation.y = Math.atan2(p.x - g.position.x, p.z - g.position.z); if (me.wave > 0) { me.wave -= dt; g.position.y += Math.abs(Math.sin(me.wave * 7)) * .13; } w.setEffectiveWeight(go); i.setEffectiveWeight(1 - go); w.timeScale = 1.1; mixer.update(dt); }); };
    const bank = (a, b, d) => Array.from({ length: 5 }, (_, k) => { const t = mix(a, b, k / 4), [x, z] = at(t, shore(t) + d + Math.sin(k * 2) * .3); return [x, z, height(x, z) + .02]; }).flatMap((p, k, l) => k ? [p] : [p]).concat(Array.from({ length: 3 }, (_, k) => { const t = mix(b, a, (k + 1) / 4), [x, z] = at(t, shore(t) + d + .7); return [x, z, height(x, z) + .02]; }));
    walk('salim', [[-6.6, -.3], [-4.0, .5], [-3.85, -5.9], [-6.7, -6.5]], .8, .34, '#ffe9d0'); walk('maryam', [[4.0, .4], [6.6, .6], [6.7, -1.2], [4.05, -1.35]], .8, .3); walk('salim', [[3.9, -5.9], [3.95, -6.6], [-3.6, -6.55], [-3.4, -6.0]], .78, .36, '#cfe0ff'); walk('maryam', [[-4.6, .9], [-6.5, 1.5], [-6.6, .2], [-4.4, -.5]], .8, .26, '#ffd6b8'); walk('camel', bank(2.4, 3.1, 1.5), 1.2, .3); walk('oryx', bank(-1.9, -1.35, 1.7), 1.1, .34); walk('oryx', bank(.95, 1.5, 1.6), 1.05, .3); }
}
export const vaultCoins = f => { if (bankCoins) bankCoins.count = Math.round(clamp(f, .06, 1) * 150); };
let rk = 0; export const ripple = (x, z) => { ripples[rk++ % 6].set(x, z, time.value); };
export function update(now, dt) { time.value = now; for (const l of lit) if (l.w > 0) l.w = Math.max(0, l.w - dt * Math.max(.5, l.w) * 1.5); for (const f of live) f(now, dt); }
