// Packs the model for the page, from watch.glb and movement.glb:
//   front.bin   all that shows while the watch is whole and seen from the front, in light detail. Loaded first.
//   inside.bin  everything else, in light detail, and simpler triangles for the moving shadow. Loaded next.
//   fine.bin    the points and triangles that light detail leaves out, for close views. Loaded when a view needs them.
// Also packs the studio light.
//   node tools/pack.mjs [studio light, raw RGB9E5]
// Needs: npm i @gltf-transform/core @gltf-transform/extensions meshoptimizer
import fs from 'node:fs';
import { gzipSync } from 'node:zlib';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from 'meshoptimizer';

const dir = new URL('../assets/model/', import.meta.url).pathname, zip = b => gzipSync(b, { level: 9, memLevel: 9 });
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });

// Never seen from the front while the watch is whole, at any hour or angle (checked by drawing each part in its own colour).
const INSIDE = /^(movement_|holder_screw|back_|arbor_|bezel_gasket|cam_roller|carriage_screw|hour_bell|locating_pin|module_screw|pinion_|reduction_|support_)/;
const STEP = .002;                                       // millimetres between two positions a point can take
const LETTERS = [.0004, .03];   // the lettering is under a millimetre tall
const BARK = [[.0012, 1], [.008, .8]];                 // the grain of the trunk and roots is all in how it shades
const FINE = [.0015, .1], LIGHT = [.012, .5], SHADE = .02;   // furthest a surface may move, in millimetres, and how much its shading counts

const simplify = (I, P, N, [error, w]) => MeshoptSimplifier.simplifyWithAttributes(I, P, 3, N, 3, [w, w, w], null, 0, error, ['ErrorAbsolute'])[0];
const u8 = x => new Uint8Array(x.buffer, x.byteOffset, x.byteLength);
const encode = (P, N, I, wide) => {
  const n = P.length / 4, index = wide ? I : new Uint16Array(I);
  return [n ? MeshoptEncoder.encodeGltfBuffer(u8(P), n, 8, 'ATTRIBUTES') : new Uint8Array(), n ? MeshoptEncoder.encodeGltfBuffer(MeshoptEncoder.encodeFilterOct(N, n, 4, 8), n, 4, 'ATTRIBUTES') : new Uint8Array(),
    MeshoptEncoder.encodeGltfBuffer(u8(index), I.length, index.BYTES_PER_ELEMENT, 'TRIANGLES')];
};

const front = [], inside = [], count = [0, 0, 0, 0];
for (const f of ['watch', 'movement']) {
  const doc = await io.read(`${dir}${f}.glb`);
  for (const n of doc.getRoot().listNodes()) if (n.getMesh()) {
    const { part, group, material } = n.getExtras(), [p] = n.getMesh().listPrimitives(), s = n.getScale();
    if (Math.abs(s[0] - s[1]) + Math.abs(s[0] - s[2]) > 1e-9) throw new Error(`${part}: uneven scale`);
    const from = p.getAttribute('POSITION'), slopes = p.getAttribute('NORMAL'), all = from.getCount(), P = new Float32Array(all * 3), N = new Float32Array(all * 3), e = [];
    for (let i = 0; i < all; i++) { from.getElement(i, e); for (let k = 0; k < 3; k++) P[i * 3 + k] = e[k] * s[0]; slopes.getElement(i, e); const l = Math.hypot(...e) || 1; for (let k = 0; k < 3; k++) N[i * 3 + k] = e[k] / l; }
    const [near, far] = /^(motto|base_ring|signature)$/.test(part) ? [LETTERS, LETTERS] : material === 'rose' && /^(trunk|roots)$/.test(part) ? BARK : [FINE, LIGHT], fine = simplify(new Uint32Array(p.getIndices().getArray()), P, N, near), light = simplify(fine, P, N, far), shade = MeshoptSimplifier.simplify(light, P, 3, 0, SHADE, ['ErrorAbsolute', 'Permissive', 'Prune'])[0];
    count[0] += p.getIndices().getCount() / 3; count[1] += fine.length / 3; count[2] += light.length / 3; count[3] += shade.length / 3;
    // both share one list of points: first those of light detail, then the rest
    const sort = I => { const [map, used] = MeshoptEncoder.reorderMesh(I, true, true), order = new Uint32Array(used); map.forEach((to, i) => { if (to !== 0xffffffff) order[to] = i; }); I.forEach((to, i) => { I[i] = order[to]; }); return order; };
    const first = sort(light), have = new Set(first), order = [...first, ...[...sort(fine)].filter(i => !have.has(i))], v = first.length, at = new Map(order.map((i, k) => [i, k]));
    const pos = new Int16Array(order.length * 4), nor = new Float32Array(order.length * 4);
    order.forEach((i, j) => { for (let k = 0; k < 3; k++) { pos[j * 4 + k] = Math.round(P[i * 3 + k] / STEP); nor[j * 4 + k] = N[i * 3 + k]; } });
    const wide = order.length > 65535, re = I => I.map(i => at.get(i));
    (INSIDE.test(part) ? inside : front).push({ part, group: group.replace(/[' ()]/g, ''), material, t: n.getTranslation().map(x => +x.toFixed(6)), s: STEP, v, i: light.length, wide, shade: { v: 0, i: shade.length, wide, data: encode(pos.subarray(0, 0), nor.subarray(0, 0), re(shade), wide) },
      data: encode(pos.subarray(0, v * 4), nor.subarray(0, v * 4), re(light), wide), more: { v: order.length - v, i: fine.length, wide, data: encode(pos.subarray(v * 4), nor.subarray(v * 4), re(fine), wide) } });
  }
}
const sizes = {};
const write = (name, list) => {
  let at = 0; const blobs = list.flatMap(m => m.data);
  let head = Buffer.from(JSON.stringify(list.map(({ data, more, shade, ...m }) => ({ ...m, at: [at, at += data[0].length, at += data[1].length, at += data[2].length] }))));
  while (head.length % 4) head = Buffer.concat([head, Buffer.from(' ')]);
  const n = Buffer.alloc(4); n.writeUInt32LE(head.length); const out = zip(Buffer.concat([n, head, ...blobs]));
  fs.writeFileSync(`${dir}${name}.bin`, out); sizes[name] = out.length; console.log(name, list.length, 'meshes', out.length);
};
console.log('triangles: design, fine, light, shadow', count);
write('front', front); write('inside', [...inside, ...front.map(m => m.shade), ...inside.map(m => m.shade)]); write('fine', [...front, ...inside].map(m => m.more));

if (process.argv[2]) {   // six roughness levels of 256 x 128, four bytes a pixel, stored plane by plane; the blurred ones are stored smaller
  const raw = fs.readFileSync(process.argv[2]), all = new Uint32Array(raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length)), planes = [];
  [1, 1, 2, 4, 4, 4].forEach((f, l) => {
    const w = 256 / f, h = 128 / f, out = new Uint32Array(w * h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      if (f === 1) { out[y * w + x] = all[l * 32768 + y * w + x]; continue; }
      const c = [0, 0, 0];
      for (let j = 0; j < f; j++) for (let i = 0; i < f; i++) { const p = all[l * 32768 + (y * f + j) * 256 + x * f + i], e = 2 ** ((p >>> 27) - 24); for (let k = 0; k < 3; k++) c[k] += (p >>> 9 * k & 511) * e / f / f; }
      const e = Math.max(-15, Math.floor(Math.log2(Math.max(...c, 1e-5) * 1.001)) + 1), q = c.map(a => Math.min(511, Math.round(a * 2 ** (9 - e))));
      out[y * w + x] = (q[0] | q[1] << 9 | q[2] << 18 | (e + 15) << 27) >>> 0;
    }
    const b = u8(out); for (let k = 0; k < 4; k++) planes.push(Buffer.from(b.filter((_, i) => i % 4 === k)));
  });
  fs.writeFileSync(`${dir}studio.bin`, zip(Buffer.concat(planes)));
}
const js = new URL('../js/viewer.js', import.meta.url).pathname, size = sizes.front + fs.statSync(`${dir}studio.bin`).size;
fs.writeFileSync(js, fs.readFileSync(js, 'utf8').replace(/const SIZE = \d+/, `const SIZE = ${size}`)); console.log('first load', size);
