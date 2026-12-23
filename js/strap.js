// The strap: plain black leather, 20 mm between the lugs, one closed loop. It is worked out here from a path and a
// cross-section, so it adds nothing to download.
import * as T from '../vendor/three.module.js';
const bez = (a, b, c, d, t) => { const u = 1 - t, f = i => u * u * u * a[i] + 3 * u * u * t * b[i] + 3 * u * t * t * c[i] + t * t * t * d[i]; return [f(0), f(1)]; };
const smooth = x => (x = Math.min(1, Math.max(0, x)), x * x * (3 - 2 * x));
// half of the loop, in the plane through 12 and 6 o'clock: [distance from the middle, height]
export function path(n = 400) {
  const p = []; for (let i = 0; i <= n; i++) { const t = i / n; p.push(t < .5 ? bez([20.55, -2.0], [26.2, -3.6], [30.6, -10.5], [30.6, -22], t * 2) : bez([30.6, -22], [30.6, -40], [17, -50], [0, -50], t * 2 - 1)); }
  let s = 0; return p.map((q, i) => { if (i) s += Math.hypot(q[0] - p[i - 1][0], q[1] - p[i - 1][1]); const a = p[Math.max(0, i - 1)], b = p[Math.min(n, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return { y: q[0], z: q[1], ty: (b[0] - a[0]) / l, tz: (b[1] - a[1]) / l, s }; });
}
const half = s => 9.82 - 1.7 * smooth(s / 62), thick = s => 3.5 - 1.3 * smooth(s / 26);
// height of the top above the middle line, across the width (u from -1 to 1): padded, falling to a cut edge
const top = (u, s) => thick(s) * (.5 - .30 * Math.abs(u) ** 3.2 * (1 - .5 * smooth(s / 30)));

export function strap() {
  const P = path(), lea = { p: [], n: [], uv: [], i: [] }, thr = { p: [], n: [], uv: [], i: [] };
  for (const sy of [1, -1]) {
    const at = (x, h, q) => [x, sy * (q.y + h * -q.tz), q.z + h * q.ty];      // h along the outward normal
    // section: across the top, round the edge, across the lining
    const sec = s => { const w = half(s), t = thick(s), r = .42, out = []; const M = 28;
      for (let k = 0; k <= M; k++) { const u = -1 + 2 * k / M, e = Math.sign(u) * (1 - (1 - Math.abs(u)) ** 1.35); out.push([e * (w - r), top(e, s)]); }
      const yT = top(1, s), yB = -t / 2; for (let k = 1; k <= 8; k++) { const a = Math.PI / 2 * (1 - k / 4); out.push([w - r + r * Math.cos(a), (yT + yB) / 2 + Math.sin(a) * (yT - yB) / 2]); }
      for (let k = 1; k <= 6; k++) out.push([(w - r) * (1 - 2 * k / 6), yB]);
      for (let k = 1; k <= 8; k++) { const a = -Math.PI / 2 - Math.PI / 2 * k / 4; out.push([-(w - r) + r * Math.cos(a), (yT + yB) / 2 + Math.sin(a) * (yT - yB) / 2]); }
      return out; };
    const base = lea.p.length / 3, m = sec(0).length;
    // the first rings round off the end that sits between the lugs
    const rings = []; for (let k = 0; k <= 6; k++) rings.push([P[0], Math.sin(k / 6 * Math.PI / 2), -1.3 * Math.cos(k / 6 * Math.PI / 2)]);
    P.forEach((q, i) => i && rings.push([q, 1, 0]));
    for (const [q, f, back] of rings) for (const [x, h] of sec(q.s)) {
      const v = at(x, h * f, { ...q, y: q.y + back * q.ty, z: q.z + back * q.tz }); // the end follows the round of the case
      const fit = (20.3 - Math.sqrt(20.3 ** 2 - x * x)) * (1 - smooth((q.s + back + 1.3) / 9)); v[1] -= sy * (fit + (back ? .25 : 0)); lea.p.push(...v); lea.uv.push(x, sy * (q.s + back + 3)); }
    for (let i = 0; i < rings.length - 1; i++) for (let j = 0; j < m; j++) { const a = base + i * m + j, b = base + i * m + (j + 1) % m, c = a + m, d = b + m; sy > 0 ? lea.i.push(a, b, c, b, d, c) : lea.i.push(a, c, b, b, c, d); }
    // stitches
    let next = 3;
    for (let i = 1; i < P.length; i++) if (P[i].s >= next) { next += 2.05;
      const j = P.findIndex(q => q.s >= P[i].s + 1.4); if (j < 0) break;
      for (const sx of [1, -1]) { const b = thr.p.length / 3, R = 8, L = 9;
        for (let k = 0; k <= L; k++) { const q = P[Math.round(i + (j - i) * k / L)], w = half(q.s) - 1.55, u = w / (half(q.s) - .42), e = Math.sin(Math.PI * k / L), r = .15 * Math.sqrt(Math.max(.02, 1 - (2 * k / L - 1) ** 4));
          for (let a = 0; a < R; a++) { const g = a / R * 2 * Math.PI, c = Math.cos(g) * r, d = Math.sin(g) * r; thr.p.push(...at(sx * w + c + sx * .12 * (k / L - .5), top(u, q.s) - .1 + .1 * e + d, q)); thr.uv.push(0, 1); } }
        for (let k = 0; k < L; k++) for (let a = 0; a < R; a++) { const x = b + k * R + a, y = b + k * R + (a + 1) % R; thr.i.push(x, x + R, y, y, x + R, y + R); } }
    }
  }
  return [lea, thr].map(o => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(o.p), 3)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(o.uv), 2)); g.setIndex(o.i); g.computeVertexNormals(); g.computeBoundingBox(); g.computeBoundingSphere(); return g; });
}

// The fine grain of smooth calf, as a height in millimetres over the length and width of the strap.
export const GRAIN = `in vec2 q;uniform float grain;
vec2 h2(vec2 p){p=vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3)));return fract(sin(p)*43758.5453);}
float cell(vec2 p){vec2 i=floor(p),f=fract(p);float a=9.,b=9.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),d=g+.5+(h2(i+g)-.5)*.95-f;float m=length(d);if(m<a){b=a;a=m;}else b=min(b,m);}return b-a;}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i).x,h2(i+vec2(1,0)).x,f.x),mix(h2(i+vec2(0,1)).x,h2(i+1.).x,f.x),f.y);}
float high(vec2 p){return smoothstep(0.,.35,cell(p*vec2(3.4,3.1)))*.012+vn(p*.6)*.05;}`;
