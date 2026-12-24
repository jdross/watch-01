// Bundles js/site.js and what it uses from vendor/ into js/site.min.js, the one script the page loads, and marks the
// addresses of the script, the style sheet and the model files with their contents. A browser that kept some of the old
// files then fetches the new ones, and never mixes the two.
//   npm i esbuild && node tools/build.mjs
import fs from 'node:fs';
import { createHash } from 'node:crypto';
import { build } from 'esbuild';
const root = new URL('../', import.meta.url).pathname, mark = files => files.reduce((h, f) => h.update(fs.readFileSync(root + f)), createHash('sha256')).digest('hex').slice(0, 10);
const model = mark([...['front.bin', 'inside.bin', 'fine.bin', 'studio.bin', 'engraving.webp'].map(f => `assets/model/${f}`), 'assets/parts.json']);
await build({ entryPoints: [`${root}js/site.js`], outfile: `${root}js/site.min.js`, bundle: true, minify: true, format: 'esm', target: ['es2022', 'safari15'], legalComments: 'eof', define: { MODEL: JSON.stringify(model) } });
const page = `${root}index.html`, set = (html, file, v) => { if (!html.includes(file)) throw new Error(`${file} is not in index.html`); return html.replace(new RegExp(`${file.replaceAll('.', '\\.')}(\\?v=\\w+)?`, 'g'), `${file}?v=${v}`); };
let html = fs.readFileSync(page, 'utf8');
for (const f of ['js/site.min.js', 'css/site.css']) html = set(html, f, mark([f]));
for (const f of ['assets/model/front.bin', 'assets/model/studio.bin']) html = set(html, f, model);
for (const f of ['ldor-vdor.mp4', 'ldor-vdor-720.mp4', 'poster.webp'].map(f => `assets/film/${f}`)) html = set(html, f, mark([f]));
fs.writeFileSync(page, html);
