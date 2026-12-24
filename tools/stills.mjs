// Takes the pictures that stand in for each 3D scene while the model loads (assets/stills/), and the very first one,
// the watch at dawn (assets/photos/first-*), from the page's own renderer.
//   python3 -m http.server 8111   (in the root folder), then   node tools/stills.mjs [scene ...]
// Needs: npm i playwright sharp
import fs from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright'), sharp = createRequire(import.meta.url)('sharp');
const out = new URL('../assets/stills/', import.meta.url).pathname; fs.mkdirSync(out, { recursive: true });

// [width, height in mm of the frame, progress through the scene], as SCENES in js/site.js frames them
const SHOTS = {
  first: [[46, 63, 0]], hero: [[46, 63, 0]],
  day: Array.from({ length: 9 }, (_, i) => [44, 50, .03 + .94 * i / 8]),
  mechanism: [[46, 46], [22, 20], [13, 13], [37, 34], [45, 50]].map((b, i) => [...b, (i + .5) / 5]),
  making: [0, 1, 2, 3, 4].map(i => { const p = (i + .85) / 5, x = Math.min(1, Math.max(0, p * 1.6 - .6)), w = x * x * (3 - 2 * x); return [42 + 3 * w, 38 + 12 * w, p]; }),
  back: [[45, 50, .3], [19, 17, .55], [16, 14, .9]],
  explore: [[45, 51, 0]], end: [[46, 63, 0]],
};
const soften = async (pic, W, H) => {
  const d = await pic.ensureAlpha().raw().toBuffer(), f = (x, n) => { const t = Math.min(1, Math.min(x, n - 1 - x) / (n * .12)); return t * t * (3 - 2 * t); };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) d[(y * W + x) * 4 + 3] *= f(x, W) * f(y, H);
  return sharp(d, { raw: { width: W, height: H, channels: 4 } });
};
const only = process.argv.slice(2), list = Object.entries(SHOTS).filter(([n]) => !only.length || only.includes(n)).flatMap(([n, a]) => a.map((s, i) => [n, i, ...s]));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
await Promise.all([0, 1, 2].map(async () => {
  const pg = await b.newPage({ viewport: { width: 900, height: 900 } }); pg.on('pageerror', e => console.log(e.message));
  await pg.addInitScript(() => { Date.prototype.getHours = () => 18; Date.prototype.getMinutes = () => 9; });
  await pg.addInitScript(() => { window.requestAnimationFrame = () => 0; });
  await pg.goto('http://127.0.0.1:8111/'); await pg.waitForFunction('window.watch?.viewer.whole', null, { timeout: 60000, polling: 200 });
  await pg.evaluate(() => { window.requestAnimationFrame = () => 0; });
  for (let s; s = list.shift();) {
    const [name, i, w, h, p] = s, k = (name === 'first' ? 1512 : 800) / Math.max(w, h), W = Math.round(w * k), H = Math.round(h * k);
    await pg.setViewportSize({ width: W, height: H }); await pg.addStyleTag({ content: `#watch{width:${W}px!important;height:${H}px!important}` });
    const url = await pg.evaluate(([name, p, W, H]) => {
      const v = watch.viewer, c = document.querySelector('#watch'), s = watch.SCENES[name === 'first' ? 'hero' : name](p, { time: 6.75, dt: 0, tall: false, top: 0, high: H, box: { left: 0, top: 0, right: W, bottom: H, width: W, height: H } });
      if (name === 'hero') s.h = 18.15; if (name === 'first') s.h = 6; s.rush = 0;
      v.pace = () => {}; v.budget = 16; v.resize(); v.key = ''; v.draw(s); while (v.turned || v.samples < 15) v.draw(s); v.draw(s); return c.toDataURL('image/png');
    }, [name, p, W, H]);
    let pic = sharp(Buffer.from(url.split(',')[1], 'base64'));
    if (name === 'first') { const b = await pic.png().toBuffer(); for (const w of [640, 1104]) await sharp(b).resize(w).webp({ quality: 74, alphaQuality: 80, effort: 6, smartSubsample: true }).toFile(`${out}../photos/first-${w}.webp`); console.log(name); continue; }
    if (name === 'mechanism' && i > 0 && i < 4 || name === 'back' && i) pic = await soften(pic, W, H);      // close-ups: let the edges fade out
    const r = await pic.webp({ quality: 74, alphaQuality: 80, effort: 6, smartSubsample: true }).toFile(`${out}${name}-${i}.webp`);
    console.log(name, i, W, H, (r.size / 1024).toFixed(), 'KB');
  }
}));
await b.close();
