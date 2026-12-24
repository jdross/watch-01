import { MeshoptSimplifier } from 'meshoptimizer';

// Parts cut as flat plates come with a separate flat triangle for every step along their outline. Join the points, drop
// those the outline does not need, and shade it as the smooth curve it is, with a crease at every real edge.
export const isPlate = (part, material) => /^(cam_wheel|stars|moon|base_ring)$/.test(part) || part === 'sun' && material === 'sunr';
const CREASE = Math.cos(28 * Math.PI / 180);
export function plate(P, ix, error) {
  const at = new Map(), id = new Uint32Array(P.length / 3), pts = [];
  for (let i = 0; i < id.length; i++) { const k = [0, 1, 2].map(c => Math.round(P[i * 3 + c] * 2e4)).join(); if (!at.has(k)) { at.set(k, pts.length / 3); pts.push(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]); } id[i] = at.get(k); }
  const p = new Float32Array(pts), [t] = MeshoptSimplifier.simplify(ix.map(i => id[i]), p, 3, 0, error, ['ErrorAbsolute']), F = [], round = new Map();
  for (let f = 0; f < t.length; f += 3) {
    const [a, b, c] = [0, 1, 2].map(k => p.subarray(t[f + k] * 3, t[f + k] * 3 + 3)), u = [0, 1, 2].map(k => b[k] - a[k]), v = [0, 1, 2].map(k => c[k] - a[k]);
    const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1; F.push({ n, d: n.map(x => x / l) });
    for (let k = 0; k < 3; k++) round.has(t[f + k]) ? round.get(t[f + k]).push(f / 3) : round.set(t[f + k], [f / 3]);
  }
  const pos = new Float32Array(t.length * 3), nor = new Float32Array(t.length * 3);
  t.forEach((q, j) => {
    const d = F[Math.floor(j / 3)].d, s = [0, 0, 0]; for (const g of round.get(q)) if (F[g].d[0] * d[0] + F[g].d[1] * d[1] + F[g].d[2] * d[2] > CREASE) for (let k = 0; k < 3; k++) s[k] += F[g].n[k];
    const l = Math.hypot(...s) || 1; for (let k = 0; k < 3; k++) { pos[j * 3 + k] = p[q * 3 + k]; nor[j * 3 + k] = s[k] / l; }
  });
  return [pos, nor];
}
