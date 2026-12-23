// Packs the model for the page: watch.glb and movement.glb become front.bin (all that shows from the front,
// loaded first) and back.bin (the movement and the back, loaded after). Also packs the studio light.
//   node tools/pack.mjs [studio light, raw RGB9E5]
// Needs: npm i @gltf-transform/core @gltf-transform/extensions meshoptimizer
import fs from 'node:fs';
import { gzipSync, constants } from 'node:zlib';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';

const dir = new URL('../assets/model/', import.meta.url).pathname, zip = b => gzipSync(b, { level: 9, memLevel: 9 });
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const BACK = /^(movement_|holder_screw|casing_clamp|case_back|back_)/;

const front = [], back = [];
for (const f of ['watch', 'movement']) {
  const doc = await io.read(`${dir}${f}.glb`);
  for (const n of doc.getRoot().listNodes()) if (n.getMesh()) {
    const { part, group, material } = n.getExtras(), [p] = n.getMesh().listPrimitives(), s = n.getScale();
    if (Math.abs(s[0] - s[1]) + Math.abs(s[0] - s[2]) > 1e-9) throw new Error(`${part}: uneven scale`);
    const P = p.getAttribute('POSITION'), N = p.getAttribute('NORMAL'), I = p.getIndices(), v = P.getCount();
    if (!(P.getArray() instanceof Int16Array) || !(N.getArray() instanceof Int8Array)) throw new Error(`${part}: unexpected types`);
    const pos = new Int16Array(v * 4), nor = new Float32Array(v * 4), a = P.getArray(), e = [];
    for (let i = 0; i < v; i++) { pos.set(a.subarray(i * 3, i * 3 + 3), i * 4); const q = N.getElement(i, e), l = Math.hypot(...q) || 1; nor.set([q[0] / l, q[1] / l, q[2] / l, 0], i * 4); }
    const ix = I.getArray(), index = v < 65536 ? new Uint16Array(ix) : new Uint32Array(ix), u8 = x => new Uint8Array(x.buffer);
    (BACK.test(part) ? back : front).push({ part, group: group.replace(/[' ()]/g, ''), material, t: n.getTranslation().map(x => +x.toFixed(6)), s: +s[0].toFixed(6), v, i: ix.length, data: [
      MeshoptEncoder.encodeGltfBuffer(u8(pos), v, 8, 'ATTRIBUTES'),
      MeshoptEncoder.encodeGltfBuffer(MeshoptEncoder.encodeFilterOct(nor, v, 4, 8), v, 4, 'ATTRIBUTES'),
      MeshoptEncoder.encodeGltfBuffer(u8(index), ix.length, index.BYTES_PER_ELEMENT, 'TRIANGLES'),
    ] });
  }
}
const sizes = {};
const write = (name, list) => {
  let at = 0; const blobs = list.flatMap(m => m.data);
  let head = Buffer.from(JSON.stringify(list.map(({ data, ...m }) => ({ ...m, at: [at, at += data[0].length, at += data[1].length, at += data[2].length] }))));
  while (head.length % 4) head = Buffer.concat([head, Buffer.from(' ')]);
  const n = Buffer.alloc(4); n.writeUInt32LE(head.length); const out = zip(Buffer.concat([n, head, ...blobs]));
  fs.writeFileSync(`${dir}${name}.bin`, out); sizes[name] = out.length; console.log(name, list.length, 'meshes', out.length);
};
write('front', front); write('back', back);

if (process.argv[2]) {   // six roughness levels of 256 x 128, four bytes a pixel, stored plane by plane
  const raw = fs.readFileSync(process.argv[2]), px = 256 * 128, out = Buffer.alloc(raw.length);
  for (let l = 0; l < 6; l++) for (let k = 0; k < 4; k++) for (let i = 0; i < px; i++) out[(l * 4 + k) * px + i] = raw[l * px * 4 + i * 4 + k];
  fs.writeFileSync(`${dir}studio.bin`, zip(out));
}
const js = new URL('../js/viewer.js', import.meta.url).pathname, size = sizes.front + fs.statSync(`${dir}studio.bin`).size;
fs.writeFileSync(js, fs.readFileSync(js, 'utf8').replace(/const SIZE = \d+/, `const SIZE = ${size}`)); console.log('first load', size);
