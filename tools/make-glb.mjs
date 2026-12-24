// Turns the render mesh (watch.bin + watch.json, written by design/source/render/export.py)
// into the two compact GLB files the site loads.
//   node tools/make-glb.mjs <folder with watch.bin> <output folder>
// Needs: npm i @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer
import fs from 'node:fs';
import { Document, NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { compactPrimitive, meshopt, prune, weld } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from 'meshoptimizer';
import { isPlate, plate } from './plate.mjs';

const [src, out] = process.argv.slice(2);
const list = JSON.parse(fs.readFileSync(`${src}/watch.json`)); for (const m of list) m.mat = { skyC: 'sky', sig1: 'signature' }[m.mat] || m.mat;
const file = fs.readFileSync(`${src}/watch.bin`);
const bin = file.buffer.slice(file.byteOffset, file.byteOffset + file.length);

// Plain colours, so the files also look right in any other glTF viewer.
const COLOR = {
  rose: [.84, .385, .215, .3], rosebough: [.86, .4, .225, .4], yellow: [1, .67, .2, .2], mottogold: [1, .76, .34, .5],
  black: [.05, .053, .06, .38], blackring: [.026, .028, .033, .42], earth: [.034, .034, .038, .5], cam: [.13, .137, .155, .27],
  camtrack: [.95, .62, .36, .2], steel: [.74, .75, .77, .17], casepolish: [.86, .47, .30, .1], casesatin: [.78, .42, .265, .3],
  white: [.88, .88, .87, .15], cube: [.92, .62, .35, .23], nip: [.55, .47, .39, .27], rhod: [.5, .51, .53, .36],
  rhodb: [.74, .75, .77, .3], dksteel: [.27, .28, .31, .24], ink: [.006, .006, .007, .6, 0], rubber: [.02, .02, .02, .6, 0],
  enggold: [.88, .47, .29, .15], rotgold: [.86, .46, .285, .22],
  engraved: [.55, .55, .55, .3], engravedrotor: [.6, .32, .2, .25], perlage: [.23, .23, .245, .33],
  sky: [.1, .07, .05, .34], sund: [.95, .6, .3, .2], sunr: [.95, .62, .33, .22], moon: [.82, .83, .85, .22], starm: [.85, .86, .88, .25],
  hillfar: [.06, .06, .066, .42], hillnear: [.036, .036, .041, .46], signature: [.062, .061, .064, .5],
  ruby: [.55, .01, .05, .08, 0], sapphire: [1, 1, 1, .04, 0], smoked: [.8, .82, .85, .04, 0],
};

await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });

// Drops triangles only where neither the shape nor the shading changes visibly.
function lighten(doc) {
  for (const mesh of doc.getRoot().listMeshes()) for (const p of mesh.listPrimitives()) {
    if (/^signature_/.test(mesh.getName())) continue;
    const bark = /^(trunk|roots)_/.test(mesh.getName());     // its grain needs more
    const pos = p.getAttribute('POSITION').getArray(), nor = p.getAttribute('NORMAL').getArray(), ix = new Uint32Array(p.getIndices().getArray());
    const [keep] = MeshoptSimplifier.simplifyWithAttributes(ix, pos, 3, nor, 3, [1, 1, 1], null, Math.ceil(ix.length * (bark ? .1 : .3) / 3) * 3, bark ? .0025 : .006, ['ErrorAbsolute']);
    p.getIndices().setArray(keep); compactPrimitive(p);
  }
}

async function write(name, meshes) {
  const doc = new Document(), buffer = doc.createBuffer(), scene = doc.createScene(name);
  // The design is z-up in millimetres; glTF is y-up in metres.
  const root = doc.createNode('z_up_mm').setRotation([-Math.SQRT1_2, 0, 0, Math.SQRT1_2]).setScale([.001, .001, .001]);
  scene.addChild(root);
  const mats = {};
  meshes.forEach((m, i) => {
    const [r, g, b, rough, metal = 1] = COLOR[m.mat];
    mats[m.mat] ??= doc.createMaterial(m.mat).setBaseColorFactor([r, g, b, metal || m.mat === 'ink' ? 1 : m.mat === 'sapphire' ? .12 : m.mat === 'smoked' ? .3 : 1])
      .setRoughnessFactor(rough).setMetallicFactor(metal).setDoubleSided(true)
      .setAlphaMode(m.mat === 'sapphire' || m.mat === 'smoked' ? 'BLEND' : 'OPAQUE');
    const prim = doc.createPrimitive().setMaterial(mats[m.mat])
      .setAttribute('POSITION', doc.createAccessor().setType('VEC3').setBuffer(buffer).setArray(new Float32Array(bin, m.off, m.v * 3)))
      .setAttribute('NORMAL', doc.createAccessor().setType('VEC3').setBuffer(buffer).setArray(new Float32Array(bin, m.off + m.v * 12, m.v * 3)))
      .setIndices(doc.createAccessor().setType('SCALAR').setBuffer(buffer).setArray(new Uint32Array(bin, m.off + m.v * 24, m.i)));
    const id = `${m.part}__${i}`;
    if (isPlate(m.part, m.mat)) {
      const [pos, nor] = plate(prim.getAttribute('POSITION').getArray(), prim.getIndices().getArray(), .0015);
      prim.getAttribute('POSITION').setArray(pos); prim.getAttribute('NORMAL').setArray(nor); prim.getIndices().setArray(Uint32Array.from({ length: pos.length / 3 }, (_, k) => k));
    }
    root.addChild(doc.createNode(id).setMesh(doc.createMesh(id).addPrimitive(prim)).setExtras({ part: m.part, group: m.grp, material: m.mat }));
  });
  await doc.transform(
    weld(),
    lighten,
    prune(), meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: 14, quantizeNormal: 10 }),
  );
  await io.write(`${out}/${name}.glb`, doc);
  const tris = doc.getRoot().listMeshes().reduce((n, m) => n + m.listPrimitives()[0].getIndices().getCount() / 3, 0);
  console.log(name, tris | 0, 'triangles', (fs.statSync(`${out}/${name}.glb`).size / 1e6).toFixed(2), 'MB');
}

// The bought-in movement is a visual stand-in and stays in its own file: see NOTICE.md.
const isMovement = m => /^movement_(?!holder)/.test(m.part);
await write('watch', list.filter(m => !isMovement(m)));
await write('movement', list.filter(isMovement));
