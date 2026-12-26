// The final picture: the scene is drawn in high range, the sun's glints bloom a little, then it is graded for the screen.
import * as THREE from 'three';
const vs = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), Q = new THREE.Scene().add(quad), qc = new THREE.Camera(); quad.frustumCulled = false;
const mk = (fs, u, o = {}) => new THREE.ShaderMaterial({ vertexShader: vs, fragmentShader: fs, uniforms: Object.fromEntries(Object.entries(u).map(([k, value]) => [k, { value }])), depthTest: false, depthWrite: false, toneMapped: false, ...o });
const down = mk('uniform sampler2D t;uniform vec2 p;uniform float first;varying vec2 u;vec3 g(vec2 o){vec3 c=texture2D(t,u+o*p).rgb;return (c.r+c.g+c.b)>=0.?min(c,vec3(3.)):vec3(0.);}void main(){vec3 c=(g(vec2(-1.))+g(vec2(1.))+g(vec2(1.,-1.))+g(vec2(-1.,1.)))*.25;if(first>.5){float l=max(c.r,max(c.g,c.b));c*=smoothstep(1.3,2.8,l);}gl_FragColor=vec4(c,1.);}', { t: null, p: new THREE.Vector2(), first: 0 });
const up = mk('uniform sampler2D t;uniform vec2 p;varying vec2 u;vec3 g(float x,float y){return texture2D(t,u+vec2(x,y)*p).rgb;}void main(){vec3 c=g(0.,0.)*.25+(g(1.,0.)+g(-1.,0.)+g(0.,1.)+g(0.,-1.))*.125+(g(1.,1.)+g(-1.,1.)+g(1.,-1.)+g(-1.,-1.))*.0625;gl_FragColor=vec4(c*.9,1.);}', { t: null, p: new THREE.Vector2() }, { blending: THREE.AdditiveBlending, transparent: true });
const last = mk('uniform sampler2D t,b;varying vec2 u;void main(){vec3 c=texture2D(t,u).rgb+texture2D(b,u).rgb*.10;vec2 v=u-.5;c*=1.-dot(v,v)*.28;gl_FragColor=vec4(c,1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}', { t: null, b: null }, { toneMapped: true });
const T = (w, h, o) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, ...o }); let main, mips = [];
export function setSize(w, h) { main?.dispose(); mips.forEach(m => m.dispose()); main = T(w, h, { depthBuffer: true, samples: 4 }); mips = []; for (let k = 0; k < 5; k++) mips.push(T(Math.max(2, w >> k + 1), Math.max(2, h >> k + 1))); }
const pass = (R, m, to) => { quad.material = m; R.setRenderTarget(to); R.render(Q, qc); };
/** Draw layer 0 through the glow, then layer 1 (cards and speech) crisp on top. */
export function draw(R, S, cam) {
  R.autoClear = true; cam.layers.set(0); R.setRenderTarget(main); R.render(S, cam); R.autoClear = false;
  let src = main; mips.forEach((m, k) => { down.uniforms.t.value = src.texture; down.uniforms.p.value.set(.5 / src.width, .5 / src.height); down.uniforms.first.value = +!k; pass(R, down, m); src = m; });
  for (let k = mips.length - 1; k; k--) { up.uniforms.t.value = mips[k].texture; up.uniforms.p.value.set(1 / mips[k].width, 1 / mips[k].height); pass(R, up, mips[k - 1]); }
  last.uniforms.t.value = main.texture; last.uniforms.b.value = mips[0].texture; pass(R, last, null); R.clearDepth(); cam.layers.set(1); R.render(S, cam); cam.layers.set(0);
}
