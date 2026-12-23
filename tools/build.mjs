// Bundles js/site.js and what it uses from vendor/ into js/site.min.js, the one script the page loads.
//   npm i esbuild && node tools/build.mjs
import { build } from 'esbuild';
const root = new URL('../', import.meta.url).pathname;
await build({ entryPoints: [`${root}js/site.js`], outfile: `${root}js/site.min.js`, bundle: true, minify: true, format: 'esm', target: ['es2022', 'safari15'], legalComments: 'eof' });
