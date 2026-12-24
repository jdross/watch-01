// Real-time renderer for the watch. The metal shader and studio lighting are the ones used for the
// still renders. While anything moves it draws one frame with soft shadows; once the picture rests it
// keeps adding samples (light, shadow, anti-aliasing) until it matches the stills, then stops drawing.
import * as T from '../vendor/three.module.js';
import { gunzipSync } from '../vendor/fflate.js';
import { MeshoptDecoder } from '../vendor/meshopt_decoder.module.js';
import { strap, GRAIN } from './strap.js';
import { pose, LAYERS, LAYER_OF, ROTOR } from './motion.js';

// tools/build.mjs puts a mark of the model files here and in index.html, so that the script never meets files from another version
export const VERSION = typeof MODEL === 'string' ? `?v=${MODEL}` : '';
const RAD = Math.PI / 180, SHADOW = 2048, REST_SAMPLES = 48;
const CLOSE = .035;     // millimetres to a pixel: nearer than this, the watch is drawn in fine detail
const SIZE = 1029948; // bytes in studio.bin and front.bin, for the loading line, written by tools/pack.mjs

//               colour, roughness, metal, surface (0..1 none, 6 to 7 brushed)
const FINISH = {
  rose: [[.84, .385, .215], .30, 1, 0], rosebough: [[.86, .40, .225], .40, 1, 0], yellow: [[1, .67, .20], .19, 1, 0],
  mottogold: [[1, .76, .34], .5, 1, 0], black: [[.050, .053, .060], .38, 1, 0], blackring: [[.026, .028, .033], .42, 1, 0],
  earth: [[.034, .034, .038], .5, 1, 0], cam: [[.13, .137, .155], .27, 1, 0], camtrack: [[.95, .62, .36], .2, 1, 0],
  steel: [[.74, .75, .77], .17, 1, 0], casepolish: [[.86, .47, .30], .1, 1, 0], casesatin: [[.78, .42, .265], .30, 1, 0],
  white: [[.88, .88, .87], .15, 1, 0], cube: [[.92, .62, .35], .23, 1, 0], nip: [[.55, .47, .39], .27, 1, 0],
  ruby: [[.55, .01, .05], .08, 0, 0], rubber: [[.02, .02, .02], .6, 0, 0], rhod: [[.50, .51, .53], .36, 1, 6],
  rhodb: [[.74, .75, .77], .30, 1, 6], dksteel: [[.27, .28, .31], .24, 1, 0], ink: [[.006, .006, .007], .6, 0, 0],
  sunr: [[.95, .62, .33], .22, 1, 0], moon: [[.82, .83, .85], .22, 1, 0], starm: [[.85, .86, .88], .25, 1, 0],
  hillfar: [[.060, .060, .066], .42, 1, 0], hillnear: [[.036, .036, .041], .46, 1, 0], signature: [[.062, .061, .064], .50, 1, 0],
  enggold: [[.88, .47, .29], .15, 1, 0], rotgold: [[.86, .46, .285], .22, 1, 0],
};

const PASSES = devicePixelRatio > 2 ? 2 : 3;       // looks at each moving frame, see sample()
const VERT = `centroid out vec3 wp,wn,op;
void main(){vec4 w=modelMatrix*vec4(position,1.);wp=w.xyz;op=position;wn=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*w;}`;

const COMMON = `precision highp float;precision highp int;precision highp sampler2DArray;precision highp sampler2DShadow;precision highp sampler2D;
centroid in vec3 wp,wn,op;out vec4 o;
uniform sampler2DArray env;uniform mat4 lm;
#ifdef PLAIN
uniform sampler2D shadow;     // where the graphics driver cannot compare depths itself (see start-up test in load)
float lit(vec3 p){vec2 t=p.xy*vec2(textureSize(shadow,0))-.5,f=fract(t);ivec2 i=ivec2(floor(t));
 #define D(x,y) step(p.z,texelFetch(shadow,i+ivec2(x,y),0).r)
 return mix(mix(D(0,0),D(1,0),f.x),mix(D(0,1),D(1,1),f.x),f.y);}
#else
uniform sampler2DShadow shadow;
float lit(vec3 p){return texture(shadow,p);}
#endif
uniform vec3 eye,ld,amb;uniform float er,keyGain,occGain,texel,bias,soft,fade,dim,seed;
float hash(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+seed)*43758.5453);}
vec3 E(vec3 d,float ro){float c=cos(-er),s=sin(-er);d=vec3(c*d.x-s*d.y,s*d.x+c*d.y,d.z);
 vec2 uv=vec2(atan(d.y,d.x)/6.2831853+.5,.5-asin(clamp(d.z,-1.,1.))/3.14159265);
 float l=ro<.2?ro/.2:ro<.35?1.+(ro-.2)/.15:ro<.5?2.+(ro-.35)/.15:ro<.75?3.+(ro-.5)/.25:4.+(ro-.75)/.25;l=clamp(l,0.,5.);
 vec3 a=textureLod(env,vec3(uv,floor(l)),0.).rgb,b=textureLod(env,vec3(uv,min(5.,floor(l)+1.)),0.).rgb;
 return mix(a,b,fract(l))+amb*(.35+.65*smoothstep(.75,-.1,abs(d.z)));}
// Bright light is folded into 0 to 1 before the four samples of a pixel are averaged, and unfolded after. Without
// this one glint outweighs its three dark neighbours, and every bright edge turns to stairs.
vec3 fold(vec3 c){return c/(1.+max(c.r,max(c.g,c.b)));}`;

const METAL = COMMON + `uniform vec3 col;uniform float rough,metal,brushed;
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float noise(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
const vec2 TAP[8]=vec2[8](vec2(-.33,-.94),vec2(.80,-.45),vec2(-.86,.20),vec2(.25,.32),vec2(.92,.35),vec2(-.40,-.20),vec2(-.45,.85),vec2(.35,.92));
void main(){
 vec3 N=normalize(wn),V=normalize(eye-wp);if(dot(N,V)<0.&&!gl_FrontFacing)N=-N;float ro=rough;
 if(brushed>1.){float k=noise(vec3(op.x*.8,op.y*26.,3.))+.6*noise(vec3(op.x*1.7,op.y*61.,7.))-.8;if(abs(N.z)>.9)N=normalize(N+vec3(0.,.05*k,0.));ro=clamp(ro+.10*k,.05,1.);}
 // while the watch moves there is one sample a pixel: spread the light where the surface bends faster than the screen can show
 if(soft>0.){vec3 bx=dFdx(N),by=dFdy(N);ro=min(1.,sqrt(ro*ro+min(.12,.6*(dot(bx,bx)+dot(by,by)))));}
 float nv=clamp(dot(N,V),.02,1.);
 vec3 s=(lm*vec4(wp+N*.02,1.)).xyz*.5+.5;s.z-=bias;float vis=0.;
 if(soft>0.){float a=6.2831853*hash(gl_FragCoord.xy+3.),c=cos(a),q=sin(a);for(int i=0;i<8;i++)vis+=lit(s+vec3(mat2(c,q,-q,c)*TAP[i]*soft*texel,0.));vis/=8.;}
 else vis=lit(s);
 float nl=dot(N,ld);if(nl<.02)vis*=smoothstep(-.12,.02,nl);
 vec3 F0=mix(vec3(.04),col,metal);
 vec4 r=ro*vec4(-1,-.0275,-.572,.022)+vec4(1,.0425,1.04,-.04);float a4=min(r.x*r.x,exp2(-9.28*nv))*r.x+r.y;vec2 ab=vec2(-1.04,1.04)*a4+r.zw;
 float occ=mix(1.-.90*occGain,1.,vis);
 vec3 c=E(reflect(-V,N),ro)*(F0*ab.x+ab.y)*occ;if(metal<.5)c+=E(N,1.)*col*occ;
 if(keyGain>0.&&nl>0.){vec3 H=normalize(V+ld);float nh=max(dot(N,H),0.),a=max(ro*ro,.03),d=nh*nh*(a*a-1.)+1.,D=a*a/(3.14159*d*d),k=a*.5,G=1./((nl*(1.-k)+k)*(nv*(1.-k)+k)*4.);
  vec3 F=F0+(1.-F0)*pow(1.-max(dot(V,H),0.),5.);c+=(D*G*F+col*(1.-metal)/3.14159)*nl*vis*vec3(3.6,3.35,3.0)*keyGain;}
 o=vec4(fold(min(c,vec3(12.))*dim),1.);}`;

// leather: the metal's light, over a fine grain, with the soft sheen that shows at its edges
const VERT_UV = VERT.replace('centroid', 'out vec2 q;centroid').replace('void main(){', 'void main(){q=uv;');
const LEATHER = METAL.replace('uniform vec3 col;', `${GRAIN}uniform vec3 col;`)
  .replace('float nv=', `vec3 Tx=normalize(vec3(1,0,0)-N*N.x),Ty=cross(N,Tx)*sign(q.y);float H=high(q);
 vec3 bx=dFdx(N),by=dFdy(N);ro=min(1.,sqrt(ro*ro+min(.5,4.*(dot(bx,bx)+dot(by,by)))));   // a bend too tight for the screen gets a wider, calmer light
 vec2 wide=fwidth(q);N=normalize(N-grain*smoothstep(.07,.035,max(wide.x,wide.y))*(Tx*(high(q+vec2(.05,0))-H)-Ty*(high(q+vec2(0,.05))-H))/.05);float nv=`)
  .replace('wp+N*.02', 'wp+N*.15').replace('6.2831853*hash(gl_FragCoord.xy+3.)', '.6').replace('*vec3(3.6,3.35,3.0)*keyGain', '*vec3(1.4,1.3,1.2)*keyGain')      // an even shadow edge: grain in it would crawl along the strap as it turns
  .replace('if(metal<.5)c+=E(N,1.)*col*occ;', 'c=c*vec3(.92,.98,1.05)+E(N,1.)*(col+vec3(.034,.036,.038)*pow(1.-nv,2.5))*occ;');
// The engraved back. One grey picture (assets/model/engraving.webp) holds, for the bridges and for the rotor, the slope of the
// surface across and up and how much of it is raised, polished metal rather than dark ground. The same light then falls on it.
const VERT_TURN = VERT.replace('centroid', 'flat out mat3 turn;centroid').replace('void main(){', 'void main(){turn=mat3(modelMatrix);');
const carved = (look, shine = '') => METAL.replace('uniform vec3 col;', 'uniform vec3 col;uniform sampler2D carving;flat in mat3 turn;')
  .replace('float ro=rough;', `float ro=rough;vec3 tint=col;{${look}N=normalize(turn*vec3(k.xy,-sqrt(max(.05,1.-dot(k.xy,k.xy)))));}${shine}`).replace('mix(vec3(.04),col,metal)', 'mix(vec3(.04),tint,metal)');
const READ = 'k=vec3(texture(carving,a).r,texture(carving,a+d).r,texture(carving,a+e).r);k.xy=(k.xy*255.-128.)/127.;';
const BRIDGES = carved(`vec2 a=vec2(op.x+15.12,15.12-op.y)/60.48,d=vec2(.5,0.),e=d.yx;vec3 k;${READ}tint=mix(vec3(.05,.05,.055),vec3(.82,.82,.815),k.z);ro=mix(.55,.21,k.z);`);
const WORDS = carved(`vec2 a=vec2((op.x-(${ROTOR[0]})+7.2)/51.861,(1.5-(op.y-${ROTOR[1]}))/51.861)+.5,d=vec2(0.,1./6.),e=d*2.;vec3 k;${READ}tint=mix(vec3(.042,.021,.016),vec3(.87,.47,.293),k.z);ro=mix(.55,.16,k.z);`);
const GRAINED = carved('vec3 k=texture(carving,op.xy/vec2(.72,1.2384)).rgb;k.xy=k.xy*2.-1.;');

// The wheel behind the tree: bronze rays spread from the sun (at 3 o'clock on the wheel, as it stands at 18:00) and fade
// into a blue-black night. The rays are cut into the metal, so they catch the light as the wheel turns.
const engraved = look => METAL.replace('uniform vec3 col;', 'uniform vec3 col;flat in mat3 turn;')
  .replace('float ro=rough;', `float ro=rough;vec3 tint=col;{vec2 d=op.xy-vec2(12.35,0.);float l=length(d),a=atan(d.y,d.x),fine=length(fwidth(op.xy))/max(l,.01);vec3 across=vec3(-d.y,d.x,0.)/max(l,.01);${look}}`)
  .replace('mix(vec3(.04),col,metal)', 'mix(vec3(.04),tint,metal)');
const RAYS = engraved(`float day=smoothstep(-.02,.62,op.x/(length(op.xy)+4.5));tint=mix(vec3(.018,.021,.034),vec3(.235,.13,.078),day*exp(-max(l-2.,0.)*.055));ro=mix(.38,.30,day);
 if(abs(N.z)>.9)N=normalize(N+turn*across*sin(a*100.)*.17*day*smoothstep(3.,1.6,fine*100.));`);
const SUN = engraved('N=normalize(N+turn*across*sin(a*40.)*.13*smoothstep(.1,.8,l)*smoothstep(3.,1.6,fine*40.));');

// The base plate's small round overlapping spots: one tile of them, drawn here.
function spots() {
  const W = 96, H = 165, X = .72, Y = 1.2384, R = .62, px = new Uint8Array(W * H * 4), high = (x, y) => {
    for (let j = 3; j > -4; j--) for (let i = 3; i > -4; i--) { const q = Math.hypot(x - (i + (j & 1) / 2) * X, y - j * Y / 2); if (q < R) return .010 * Math.cos(q * 40.54) + .018 * (q / R) ** 2; }
    return 0;
  };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const u = x / W * X, v = y / H * Y, e = .012, a = Math.max(-.5, Math.min(.5, (high(u + e, v) - high(u - e, v)) / e / 2)), b = Math.max(-.5, Math.min(.5, (high(u, v + e) - high(u, v - e)) / e / 2));
    px.set([128 + 127 * a, 128 + 127 * b, 255, 255], (y * W + x) * 4);
  }
  return Object.assign(new T.DataTexture(px, W, H), { wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, generateMipmaps: true, anisotropy: 4, needsUpdate: true });
}

const GLASS = COMMON + `uniform float refl;
void main(){if(fade<=0.)discard;vec3 N=normalize(wn),V=normalize(eye-wp);if(dot(N,V)<0.)N=-N;
 float f=.04+.96*pow(1.-dot(N,V),5.);o=vec4(fold(E(reflect(-V,N),.04)*f*refl*fade*dim),f*refl*fade*.5);}`;

const QUAD = `out vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}`;

const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
const orb = (az, el) => [Math.cos(el * RAD) * Math.sin(az * RAD), -Math.cos(el * RAD) * Math.cos(az * RAD), Math.sin(el * RAD)];

// The model files are packed with gzip, so they are just as small on a host that does not compress them.
async function bytes(url, tick, cache = 'default') {
  const r = await fetch(url + VERSION, { cache });
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  const reader = r.body.getReader(), chunks = []; let n = 0;
  for (;;) { const { done, value } = await reader.read(); if (done) break; chunks.push(value); n += value.length; tick(value.length); }
  const out = new Uint8Array(n); let o = 0; for (const c of chunks) { out.set(c, o); o += c.length; }
  if (out[0] !== 31 || out[1] !== 139) return out.buffer;
  if (!self.DecompressionStream) return gunzipSync(out).buffer;
  return new Response(new Blob([out]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}

// The studio light: six pictures, each blurrier than the last, their four bytes stored plane by plane, which packs
// better. The blurred ones are stored smaller and brought back to size here.
function sky(from) {
  const W = 256, H = 128, out = new Uint32Array(W * H * 6); let at = 0;
  [1, 1, 2, 4, 4, 4].forEach((f, l) => {
    const w = W / f, h = H / f, n = w * h, a = from.subarray(at, at += n * 4), px = i => (a[i] | a[n + i] << 8 | a[2 * n + i] << 16 | a[3 * n + i] << 24) >>> 0;
    if (f === 1) { for (let i = 0; i < n; i++) out[l * W * H + i] = px(i); return; }
    const c = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const p = px(i), e = 2 ** ((p >>> 27) - 24); for (let k = 0; k < 3; k++) c[i * 3 + k] = (p >>> 9 * k & 511) * e; }
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const v = (y + .5) / f - .5, u = (x + .5) / f - .5, y0 = Math.floor(v), x0 = Math.floor(u), b = v - y0, d = u - x0, q = [0, 0, 0];
      const A = Math.max(0, y0) * w, B = Math.min(h - 1, y0 + 1) * w, L = (x0 + w) % w, R = (x0 + 1) % w;
      for (let k = 0; k < 3; k++) q[k] = (c[(A + L) * 3 + k] * (1 - d) + c[(A + R) * 3 + k] * d) * (1 - b) + (c[(B + L) * 3 + k] * (1 - d) + c[(B + R) * 3 + k] * d) * b;
      const e = Math.max(-15, Math.floor(Math.log2(Math.max(q[0], q[1], q[2], 1e-5) * 1.001)) + 1), g = 2 ** (9 - e), z = k => Math.min(511, Math.round(q[k] * g));
      out[(l * H + y) * W + x] = (z(0) | z(1) << 9 | z(2) << 18 | (e + 15) << 27) >>> 0;
    }
  });
  return out;
}

// One packed file: the length of a list, the list, then each part's positions, normals and triangles (see tools/pack.mjs).
function open(file) {
  const n = new Uint32Array(file, 0, 1)[0];
  return { list: JSON.parse(new TextDecoder().decode(new Uint8Array(file, 4, n))), data: new Uint8Array(file, 4 + n) };
}
function decode({ v, i, wide, at: [p, q, x, end] }, data) {
  const P = new Int16Array(v * 4), N = new Int8Array(v * 4), I = new (wide ? Uint32Array : Uint16Array)(i), raw = a => new Uint8Array(a.buffer);
  if (v) MeshoptDecoder.decodeGltfBuffer(raw(P), v, 8, data.subarray(p, q), 'ATTRIBUTES');
  if (v) MeshoptDecoder.decodeGltfBuffer(raw(N), v, 4, data.subarray(q, x), 'ATTRIBUTES', 'OCTAHEDRAL');
  if (i) MeshoptDecoder.decodeGltfBuffer(raw(I), i, I.BYTES_PER_ELEMENT, data.subarray(x, end), 'TRIANGLES');
  return { P, N, I };
}
function place(P, { s, t }) { const n = P.length / 4, a = new Float32Array(n * 3); for (let j = 0; j < n; j++) for (let k = 0; k < 3; k++) a[j * 3 + k] = P[j * 4 + k] * s + t[k]; return a; }
function shape(P, N, I) {
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 4, true)); g.setIndex(new T.BufferAttribute(I, 1));
  g.computeBoundingBox(); g.computeBoundingSphere(); return g;
}

const pause = () => new Promise(f => setTimeout(f, 8));

export class Viewer {
  constructor(canvas) {
    this.canvas = canvas; this.meshes = [];
    this.lit = false;                       // true once there is something to draw
    this.whole = false;                     // true once every part is here
  }

  /** After a failed try the files are fetched afresh, in case a stored copy is at fault. */
  get cache() { return this.reload ? 'reload' : 'default'; }

  start() {
    const canvas = this.canvas;
    this.r = new T.WebGLRenderer({ canvas, antialias: false, alpha: true, premultipliedAlpha: true, powerPreference: 'high-performance' });
    Object.assign(this.r, { autoClear: false, outputColorSpace: T.LinearSRGBColorSpace, toneMapping: T.NoToneMapping });
    this.r.setPixelRatio(1);
    this.scene = new T.Scene(); this.scene.matrixWorldAutoUpdate = false;
    this.cam = new T.PerspectiveCamera(24, 1, 8, 700); this.light = new T.OrthographicCamera(-1, 1, 1, -1, 1, 10);
    this.key = this.sceneKey = ''; this.samples = 0; this.turned = this.melt = this.rested = this.fresh = false; this.scale = 1; this.budget = REST_SAMPLES; this.passes = PASSES;
    this.dimmed = null;
  }

  // Everything seen from the front of the whole watch comes first; the rest follows in more().
  async load(base, progress = () => {}) {
    this.start();                           // throws where there is no WebGL 2, before anything is downloaded
    let got = 0; const tick = n => progress(Math.min(1, (got += n) / SIZE));
    const [studio, watch] = await Promise.all([bytes(`${base}studio.bin`, tick, this.cache), bytes(`${base}front.bin`, tick, this.cache), MeshoptDecoder.ready]);
    const env = new T.DataArrayTexture(sky(new Uint8Array(studio)), 256, 128, 6);
    Object.assign(env, { format: T.RGBFormat, type: T.UnsignedInt5999Type, internalFormat: 'RGB9_E5', minFilter: T.LinearFilter, magFilter: T.LinearFilter, wrapS: T.RepeatWrapping, needsUpdate: true });

    const v3 = () => ({ value: new T.Vector3() }), f = (value = 0) => ({ value });
    this.u = { lm: { value: new T.Matrix4() }, ld: v3(), eye: v3(), amb: v3(), env: { value: env }, shadow: { value: null }, er: f(), keyGain: f(1), occGain: f(1), texel: f(1 / SHADOW), bias: f(.002), soft: f(0), seed: f(0) };
    const make = (fragmentShader, u, x) => new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: VERT, fragmentShader, uniforms: { ...this.u, fade: f(1), dim: f(1), ...u }, side: T.DoubleSide, ...x });
    const mats = this.mats = {};
    for (const k in FINISH) { const [c, ro, m, b] = FINISH[k]; mats[k] = make(METAL, { col: { value: new T.Vector3(...c) }, rough: f(ro), metal: f(m), brushed: f(b) }); }
    this.carving = f(null); const cut = (shader, k, map) => { mats[k] = make(shader, { col: { value: new T.Vector3(.17, .17, .182) }, rough: f(.33), metal: f(1), brushed: f(0), carving: map }, { vertexShader: VERT_TURN }); };
    cut(BRIDGES, 'engraved', this.carving); cut(WORDS, 'engravedrotor', this.carving); cut(GRAINED, 'perlage', this.grain = f(null));
    for (const [k, shader, c, ro] of [['sky', RAYS, [.03, .03, .035], .34], ['sund', SUN, [.95, .60, .30], .20]]) mats[k] = make(shader, { col: { value: new T.Vector3(...c) }, rough: f(ro), metal: f(1), brushed: f(0) }, { vertexShader: VERT_TURN });
    const blend = { transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor };
    mats.sapphire = make(GLASS, { refl: f(.32) }, blend); mats.smoked = make(GLASS, { refl: f(.35) }, blend); mats.clear = make(GLASS, { refl: f(.09) }, blend);

    await this.unpack(watch);
    const skin = (col, ro, grain) => make(LEATHER, { col: { value: new T.Vector3(...col) }, rough: f(ro), metal: f(0), brushed: f(0), grain: f(grain) }, { vertexShader: VERT_UV });
    this.strap = strap().map((geo, i) => this.mesh(geo, i ? skin([.03, .029, .028], .6, 0) : skin([.0085, .0082, .008], .5, 1), { part: 'strap', group: 'strap', layer: -1 }));

    this.shadow = new T.WebGLRenderTarget(SHADOW, SHADOW, { depthTexture: new T.DepthTexture(SHADOW, SHADOW, T.UnsignedIntType) });
    this.shadow.depthTexture.compareFunction = T.LessEqualCompare; this.shadow.depthTexture.minFilter = this.shadow.depthTexture.magFilter = T.LinearFilter; this.u.shadow.value = this.shadow.depthTexture;
    this.depthMat = new T.ShaderMaterial({ vertexShader: 'void main(){gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);}', fragmentShader: 'void main(){gl_FragColor=vec4(1.);}', side: T.DoubleSide, colorWrite: false });
    // the same for a moving frame with parts on their way in or out: a fine, even sieve, so that their shadow fades with them
    this.sieve = this.depthMat.clone(); this.sieve.uniforms = { fade: f(1) };
    this.sieve.fragmentShader = `uniform float fade;float b(vec2 a){a=floor(a);return fract(a.x*.5+a.y*a.y*.75);}
     void main(){if(b(gl_FragCoord.xy*.5)*.25+b(gl_FragCoord.xy)+.03>fade)discard;gl_FragColor=vec4(1.);}`;
    this.hit = new T.MeshBasicMaterial({ side: T.DoubleSide });

    this.quad = new T.Mesh(new T.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.quadScene = new T.Scene(); this.quadScene.add(this.quad); this.quadCam = new T.Camera();
    const flat = { glslVersion: T.GLSL3, vertexShader: QUAD, depthTest: false, depthWrite: false };
    this.add = new T.ShaderMaterial({ ...flat, uniforms: { t: { value: null }, before: { value: null }, share: f(1) }, fragmentShader: 'in vec2 v;out vec4 o;uniform sampler2D t,before;uniform float share;void main(){vec4 c=texture(t,v);if(c.a>0.){vec3 x=c.rgb/c.a;c.rgb=x/max(1.-max(x.r,max(x.g,x.b)),.05)*c.a;}o=share<1.?mix(texture(before,v),c,share):c;}', blending: T.NoBlending });
    this.finish = new T.ShaderMaterial({ ...flat, uniforms: { t: { value: null }, t0: { value: null }, k: f(1), gain: f(1) }, fragmentShader: `in vec2 v;out vec4 o;uniform sampler2D t,t0;uniform float k,gain;
      float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      vec3 tm(vec3 x){return (x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);}
      void main(){vec4 c=k<1.?mix(texture(t0,v),texture(t,v),k):texture(t,v);float a=clamp(c.a,0.,1.);if(a<.001){o=vec4(0.);return;}
       vec3 x=c.rgb/a*.806*gain;x=clamp(tm(x),0.,1.);x=mix(12.92*x,1.055*pow(x,vec3(1./2.4))-.055,step(.0031308,x));x+=(h(gl_FragCoord.xy)-.5)*1.5/255.;o=vec4(clamp(x,0.,1.)*a,a);}` });
    this.fit(); this.compare();
    // build the shaders in the background where the browser can, then draw once, so the first visible frame is not late
    this.r.setRenderTarget(this.rt); await this.r.compileAsync(this.scene, this.cam);
    const first = new T.Scene().add(...[this.depthMat, this.sieve].map(m => { const o = new T.Mesh(this.meshes[0].light, m); o.frustumCulled = false; return o; }));
    this.r.setRenderTarget(this.shadow); await this.r.compileAsync(first, this.light); this.r.render(first, this.light);
  }

  // Some graphics drivers answer every depth comparison with "in shadow", which turns the whole watch dark.
  // Ask one whose answer is known, and compare in the shader where it comes back wrong.
  compare() {
    const { r } = this, one = new T.WebGLRenderTarget(1, 1), px = new Uint8Array(4);
    const ask = new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: QUAD, depthTest: false, depthWrite: false, uniforms: { shadow: this.u.shadow }, fragmentShader: 'precision highp sampler2DShadow;in vec2 v;out vec4 o;uniform sampler2DShadow shadow;void main(){o=vec4(texture(shadow,vec3(v,.5)));}' });
    r.setRenderTarget(this.shadow); r.setClearColor(0, 0); r.clear();
    this.quad.material = ask; r.setRenderTarget(one); r.render(this.quadScene, this.quadCam); r.readRenderTargetPixels(one, 0, 0, 1, 1, px); one.dispose(); ask.dispose();
    this.plain = px[0] < 128; if (!this.plain) return;
    const d = this.shadow.depthTexture; d.compareFunction = null; d.minFilter = d.magFilter = T.NearestFilter; d.dispose(); this.shadow.dispose();
    for (const m of [...Object.values(this.mats), ...this.strap.map(o => o.material)]) { m.defines = { ...m.defines, PLAIN: '' }; m.needsUpdate = true; }
  }

  /** The movement, the back and what the tree hides. */
  async more(base) {
    this.base = base; const [file, map] = await Promise.all([bytes(`${base}inside.bin`, () => {}, this.cache), this.picture(`${base}engraving.webp${VERSION}`)]);
    this.carving.value = map; this.r.initTexture(map); await pause(); this.grain.value = spots(); await pause(); await this.unpack(file, true);
    this.r.setRenderTarget(this.rt); await this.r.compileAsync(this.scene, this.cam); this.whole = this.fresh = true;
  }

  async picture(url) {
    const img = new Image(); img.src = url; await img.decode();
    return Object.assign(new T.Texture(img), { format: T.RedFormat, internalFormat: 'R8', flipY: false, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, anisotropy: 8, needsUpdate: true });
  }

  /** Fine detail, fetched the first time a view is close enough to show it. */
  async refine() {
    this.asked = true;
    try {
      const { list, data } = open(await bytes(`${this.base}fine.bin`, () => {}, this.cache));
      for (const [i, m] of list.entries()) {
        const o = this.meshes[i], { P, N, I } = decode(m, data), a = o.light.attributes, join = (x, y) => { const z = new x.constructor(x.length + y.length); z.set(x); z.set(y, x.length); return z; };
        o.fine = shape(join(a.position.array, place(P, o.unit)), join(a.normal.array, N), I);
        if (i % 4 === 3) await pause();                                // in small steps, so the watch keeps moving
      }
      await this.upload(this.meshes.map(o => o.fine).filter(Boolean));
      this.fine = this.fresh = true;
    } catch (e) { console.warn(e); setTimeout(() => { this.asked = false; }, 15000); }
  }

  /** Hands shapes to the graphics chip a few at a time, so no single frame has to wait for all of them. */
  async upload(shapes) {
    const { r } = this, one = this.one ??= new T.WebGLRenderTarget(1, 1), mesh = new T.Mesh(shapes[0], this.depthMat), scene = new T.Scene().add(mesh); mesh.frustumCulled = false;
    for (const [i, g] of shapes.entries()) {
      mesh.geometry = g; r.setRenderTarget(one); r.render(scene, this.quadCam);
      if (i % 6 === 5) await pause();
    }
  }

  async unpack(file, inside = false) {
    const { list, data } = open(file), made = [];
    for (const [i, m] of list.entries()) {
      if (inside && i % 8 === 7) await pause();
      if (!m.part) {                        // triangles for the shadow of a part that is already here, in the same order
        const o = this.meshes[i - (list.length - this.meshes.length)], g = o.shade = new T.BufferGeometry();
        g.setAttribute('position', o.light.attributes.position); g.setIndex(new T.BufferAttribute(decode(m, data).I, 1)); g.boundingSphere = o.light.boundingSphere; made.push(g); continue;
      }
      const { P, N, I } = decode(m, data), light = shape(place(P, m), N, I), { part, group, material, under } = m;
      this.meshes.push(this.mesh(light, this.mats[part === 'back_crystal' ? 'clear' : material] || this.mats.steel, { part, group, under, inside: inside && !under, unit: { s: m.s, t: m.t }, layer: LAYER_OF[part] })); made.push(light);
    }
    if (inside) await this.upload(made);
  }

  mesh(light, mat, o) {
    const mesh = new T.Mesh(light, mat), b = light.boundingBox; mesh.matrixAutoUpdate = false; mesh.frustumCulled = false;
    Object.assign(mesh, { light, glass: !!mat.transparent, mid: (b.min.z + b.max.z) / 2, fade: 1, dim: 1, ...o });
    mesh.onBeforeRender = () => { if (this.shadowPass) { this.sieve.uniforms.fade.value = mesh.fade; this.sieve.uniformsNeedUpdate = true; return; } mat.uniforms.fade.value = mesh.fade; mat.uniforms.dim.value = mesh.dim; mat.uniformsNeedUpdate = true; };
    this.scene.add(mesh); return mesh;
  }

  /** Whether this view is of the whole watch from the front, where the parts inside cannot be seen. */
  closed(s) {
    return s.off.every(z => Math.abs(z) < .002) && s.fade.every(f => f > .998) && s.z + s.dist * Math.cos(s.yaw * RAD) * Math.cos(s.pitch * RAD) > 8;
  }

  /** Whether no underside of a part can be seen: the eye is less than about 44 degrees off the axis from every point of the watch. */
  facing(s) {
    const a = s.yaw * RAD, b = s.pitch * RAD, c = s.dist * Math.cos(b);
    return Math.hypot(s.x + c * Math.sin(a), s.y + s.dist * Math.sin(b)) + 18 < .96 * (s.z + c * Math.cos(a) - 4 - Math.max(0, ...s.off));
  }

  /** The canvas or the resolution changed. Applied when the next frame is drawn: a canvas is wiped when its size is set. */
  resize() { this.stale = true; }

  fit() {
    this.stale = false;
    const w = this.canvas.clientWidth, h = this.canvas.clientHeight; if (!w || !h) return;
    // up to two pixels a point, and towards three on a phone, whose screen shows the difference
    const d = Math.min(devicePixelRatio || 1, Math.max(2, Math.min(3, Math.sqrt(2.2e6 / (w * h))))) * this.scale, W = Math.round(w * d), H = Math.round(h * d);
    if (W === this.W && H === this.H) return;
    this.W = W; this.H = H; this.r.setSize(W, H, false);
    this.rt?.dispose(); this.acc?.dispose(); this.next?.dispose(); this.up?.dispose();
    this.rt = new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType, samples: 4 });
    [this.acc, this.next, this.up] = [0, 1, 2].map(() => new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType, depthBuffer: false }));
    this.add.uniforms.t.value = this.rt.texture; this.key = '';
  }

  /**
   * state: h, sec, rotor, off[], fade[], yaw, pitch, roll, dist, x, y, z, fov, sx, sy, env, amb[3], gain, rush, strap (0 to 1)
   * One target holds the picture on screen, the other gathers the next one. When the watch comes to rest its last moving
   * frame stays up and melts into the finished picture. When only the hands have crept on, the finished picture stays
   * up until the next one is finished too. So a watch at rest never shows a half-gathered, noisy picture.
   */
  draw(s) {
    if (this.stale) this.fit();
    if (!this.rt) return false;
    const round = v => typeof v === 'number' ? Math.round(v * 2000) / 2000 : v, { h, ...rest } = s;
    const scene = JSON.stringify(rest, (_, v) => round(v)) + (this.dimmed ? [...this.dimmed].join() : '') + this.W + 'x' + this.H, key = scene + round(h);
    const changed = key !== this.key, fresh = this.fresh && !!this.key;
    const creep = this.rested && (changed ? !!this.key && scene === this.sceneKey && Math.abs(h - this.upHour) < .006 : fresh);
    this.fresh = false;
    const moving = !creep && (changed || fresh);
    if (!moving && !creep && this.samples >= this.budget) return false;
    if (moving || creep) { this.key = key; this.place(s); }
    if (moving) { this.sceneKey = scene; this.upHour = h; this.samples = 0; this.sample(s, 0, false); this.turned = true; this.melt = this.rested = false; }
    else {
      if (this.turned) { [this.acc, this.up] = [this.up, this.acc]; this.samples = 0; this.turned = false; this.melt = true; }
      else if (creep) {
        if (this.samples >= this.budget) { [this.acc, this.up] = [this.up, this.acc]; this.melt = false; }
        this.samples = 0;
      }
      this.sample(s, this.samples, true); if (this.passes > 1 && this.samples < this.budget) this.sample(s, this.samples, true);
      if (this.samples >= this.budget) { this.rested = true; this.upHour = h; }
    }
    const f = this.finish.uniforms, x = Math.max(0, Math.min(1, (this.samples - 8) / Math.max(1, this.budget - 8)));
    f.k.value = moving || this.samples >= this.budget ? 1 : this.melt ? x * x * (3 - 2 * x) : 0;
    f.t.value = this.acc.texture; f.t0.value = this.up.texture; f.gain.value = s.gain ?? 1;
    this.quad.material = this.finish; this.r.setRenderTarget(null); this.r.setClearColor(0, 0); this.r.clear(); this.r.render(this.quadScene, this.quadCam);
    if (moving) this.pace(); else this.last = 0;
    return true;
  }

  // A device that cannot keep up gets fewer looks a frame, then a slightly lower resolution. If neither makes a difference,
  // the browser itself is holding the frames back, as a phone does on Low Power Mode, and full quality returns for good.
  pace() {
    const now = performance.now(), dt = now - (this.last || now); this.last = now;
    if (dt <= 0 || dt > 400 || this.settled) return;
    const t = this.tally ??= []; if (t.push(dt) < 24) return;
    const mid = t.sort((a, b) => a - b)[12]; this.tally = null;
    if (mid < 22) { this.tried = null; return; }                            // keeping up
    if (!this.tried) { this.tried = mid; this.passes = 1; return; }
    const helped = mid < this.tried * .85;
    if (this.scale < 1 || mid < 30 && helped) this.settled = true;
    if (this.scale < 1 && !helped) { this.passes = PASSES; this.scale = 1; this.resize(); }
    else if (!this.settled) { this.scale = .8; this.resize(); }
  }

  place(s) {
    const cache = {}, closed = this.closed(s), facing = this.facing(s);
    for (const o of this.meshes) {
      const p = cache[o.group] ??= pose(o.group, s.h, s.sec, s.rotor), a = p[0] * RAD, c = Math.cos(a), q = Math.sin(a), z = s.off[o.layer];
      o.matrixWorld.set(c, -q, 0, p[1] - (p[1] * c - p[2] * q), q, c, 0, p[2] - (p[1] * q + p[2] * c) + p[3], 0, 0, 1, z, 0, 0, 0, 1);
      o.z = o.mid + z;
      o.fade = s.fade[o.layer] * (o.group === 'minute' ? 1 - .8 * (s.rush || 0) : 1);   // a racing minute hand is a blur
      o.dim = this.dimmed && !this.dimmed.has(o.part) ? .28 : 1; o.shown = o.fade > .004 && !(closed && o.inside) && !(facing && o.under) && !this.hidden?.has(o.part);
    }
    for (const o of this.strap) { o.z = o.mid; o.fade = s.strap || 0; o.shown = o.fade > .004; }
    const yaw = s.yaw * RAD, pt = s.pitch * RAD, d = [Math.sin(yaw) * Math.cos(pt), Math.sin(pt), Math.cos(yaw) * Math.cos(pt)];
    this.sx = s.sx; this.sy = s.sy;
    this.dir = d; this.el = Math.asin(d[2]) / RAD;
    const c = this.cam, up = new T.Vector3(0, 1, 0).applyAxisAngle(new T.Vector3(...d), s.roll * RAD);
    // hold the framing on narrow screens: fov is the vertical angle for a square or wider view
    const aspect = this.W / this.H, fit = Math.min(1, aspect / (s.wide ?? .92));
    c.fov = 2 * Math.atan(Math.tan(s.fov * RAD / 2) / fit) / RAD; c.aspect = aspect; c.near = Math.max(1, s.dist - 90); c.far = s.dist + 140;
    c.up.copy(up); c.position.set(s.x + s.dist * d[0], s.y + s.dist * d[1], s.z + s.dist * d[2]); c.lookAt(s.x, s.y, s.z); c.updateMatrixWorld();
    let lo = 0, hi = 0; s.off.forEach((z, i) => { if (s.fade[i] > .01) { lo = Math.min(lo, z); hi = Math.max(hi, z); } });
    this.span = s.strap > .004 ? [-14, 38] : [(lo + hi) / 2, 25.5 + (hi - lo) / 2];      // the middle and reach of what casts a shadow
    this.near = 2 * s.dist * Math.tan(c.fov * RAD / 2) / this.H < CLOSE;
    if (this.near && this.whole && !this.asked) this.refine();
    this.u.eye.value.copy(c.position); this.u.er.value = s.env * RAD; this.u.amb.value.set(...s.amb);
  }

  sample(s, i, resting) {
    const { r, u, cam, light: l } = this, [zc, rad] = this.span, sg = Math.max(-1, Math.min(1, this.el / 22));
    // resting samples alternate the key light and the sky, as the still renders do
    const sky = resting && i % 2 === 1, q = (i >> 1) % 24, nq = 24;
    const [az, el] = !resting ? [-48 + s.env * .5, 48] : sky ? [360 * (q + .5) / nq * 5 + 20, 90 - Math.asin(Math.sqrt(.05 + .75 * halton(q + 1, 2))) / RAD] : [-48 + s.env * .5 + (halton(q + 1, 2) - .5) * 34, 48 + (halton(q + 1, 3) - .5) * 26];
    const L = u.ld.value.fromArray(orb(az, sg * el)), k = rad + 10;
    Object.assign(l, { left: -rad, right: rad, top: rad, bottom: -rad, near: 1, far: 2 * rad + 20 }); l.position.set(L.x * k, L.y * k, L.z * k + zc); l.up.set(0, 1, .01); l.lookAt(0, 0, zc); l.updateMatrixWorld(); l.updateProjectionMatrix();
    u.lm.value.multiplyMatrices(l.projectionMatrix, l.matrixWorldInverse); u.bias.value = .06 * Math.max(1, rad / 25.5) / (l.far - l.near);
    u.soft.value = resting ? 0 : 5 * 25.5 / rad; u.keyGain.value = !resting ? 1 : sky ? 0 : 2; u.occGain.value = resting ? 1 : .62; u.seed.value = resting ? i * 1.37 : 0;

    // fine detail where it can be seen; a moving shadow needs even less than light detail
    const near = this.near && this.fine;
    const all = [...this.meshes, ...this.strap], side = this.dir[2] < 0 ? 1 : -1;
    const fading = !resting && all.some(o => o.shown && !o.glass && o.fade < .99);
    let drawn = -1;
    (resting ? [[1, ((q * 7) % nq + .5) / nq]] : this.looks(all)).forEach(([share, t], k, { length }) => {
      const there = o => o.shown && (o.glass || o.fade >= t);
      if (!k) {                                                             // the shadow, one for all looks
        this.shadowPass = true;
        for (const o of all) { o.geometry = !resting && o.shade || near && o.fine || o.light; o.visible = !o.glass && (resting ? there(o) : o.shown); }
        this.scene.overrideMaterial = fading ? this.sieve : this.depthMat; r.setRenderTarget(this.shadow); r.setClearColor(0, 0); r.clear(); r.render(this.scene, l); this.scene.overrideMaterial = null; this.shadowPass = false;
        for (const o of all) { o.geometry = near && o.fine || o.light; o.renderOrder = o.glass ? 1e4 : side * o.z; }
      }
      if (t !== drawn) { drawn = t; for (const o of all) o.visible = there(o); }
      const n = resting ? i + 1 : k + 1, still = length < 2 && !resting;
      if (!resting) u.seed.value = k * 1.37;
      cam.setViewOffset(this.W, this.H, (still ? 0 : halton(n, 2) - .5) - s.sx * this.W, (still ? 0 : halton(n, 3) - .5) - s.sy * this.H, this.W, this.H);
      r.setRenderTarget(this.rt); r.clear(); r.render(this.scene, cam);
      // a running average, written from one target into the other, so nothing depends on blending into wide-range colour
      [this.acc, this.next] = [this.next, this.acc]; this.sum = (this.samples ? this.sum : 0) + share;
      this.add.uniforms.before.value = this.next.texture; this.add.uniforms.share.value = share / this.sum;
      this.quad.material = this.add; r.setRenderTarget(this.acc); r.render(this.quadScene, this.quadCam);
      this.samples++;
    });
  }

  // What one moving frame is made of, as [weight, threshold]. It looks at the same light a few times from within the pixel,
  // so edges and glints are smooth. A part on its way in or out is there in some looks and gone in others, and their
  // weights add up to its fade, so it dissolves evenly. Resting pictures do the same over all their samples.
  looks(all) {
    const at = [0, ...new Set(all.filter(o => o.shown && !o.glass && o.fade < .99).map(o => Math.round(o.fade * 100) / 100 || .01)), 1].sort((a, b) => a - b);
    while (at.length > (this.passes > 1 ? 4 : 3)) { let m = 1; for (let j = 2; j < at.length - 1; j++) if (at[j + 1] - at[j - 1] < at[m + 1] - at[m - 1]) m = j; at.splice(m, 1); }
    const parts = at.slice(1).map((t, j) => ({ w: t - at[j], t: (t + at[j]) / 2, n: 1 }));
    for (let n = parts.length, want = n > 1 && this.passes > 1 ? 3 : this.passes; n < want; n++) parts.reduce((b, x) => x.w / x.n > b.w / b.n ? x : b).n++;      // spare looks go where they count most
    return parts.flatMap(x => Array(x.n).fill([x.w / x.n, x.t]));
  }

  /** The part under a point given in canvas pixels, or null. */
  pick(x, y) {
    const rc = new T.Raycaster(), c = this.canvas; this.cam.setViewOffset(this.W, this.H, -this.sx * this.W, -this.sy * this.H, this.W, this.H);
    rc.setFromCamera(new T.Vector2(x / c.clientWidth * 2 - 1, 1 - y / c.clientHeight * 2), this.cam);
    const see = this.meshes.filter(o => o.shown && !o.glass && o.fade > .5); see.forEach(o => { o.keep = o.material; o.material = this.hit; });
    const h = rc.intersectObjects(see, false)[0]; see.forEach(o => { o.material = o.keep; });
    return h ? h.object.part : null;
  }
}
