// Takes the photographs that show the watch on its strap, and the picture for shared links (assets/photos/), from the page's own renderer.
//   python3 -m http.server 8111   (in the root folder), then   node tools/photos.mjs [name ...]
// Needs: npm i playwright sharp
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright'), sharp = createRequire(import.meta.url)('sharp');
const out = new URL('../assets/photos/', import.meta.url).pathname;

const FRONT = { width: 1080, mm: 51.5, dist: 150, yaw: 5, pitch: -2, env: 6 };
// width in pixels, millimetres across the picture, and where the camera stands
const SHOTS = {
  canopy: { width: 2160, mm: 35.5, dist: 105, yaw: 12, pitch: -33, roll: 13, x: -.4, y: 3.6, z: 1.5, h: 16.2, env: -4 },
  'six-morning': { ...FRONT, h: 6.17 }, midday: { ...FRONT, h: 12.17 }, 'six-evening': { ...FRONT, h: 18.17 },
  roots: { width: 2160, mm: 26.5, dist: 100, yaw: 9, pitch: -29, roll: -5, x: .2, y: -12, z: .5, h: 20.2, env: 8 },
  crown: { width: 2160, mm: 34, dist: 100, yaw: 63, pitch: -30, roll: 80, x: 15, y: -1, z: -2.4, h: 18.2, env: 20 },
  drive: { width: 2160, mm: 33.5, dist: 92, yaw: 9, pitch: -31, roll: -14, x: 0, y: 3.4, z: 1.6, h: 18.2, env: 0, strap: 0, hide: ['ring', 'hands', 'glass', 'bezel', 'roots', 'trunk'] },
  share: { width: 640, high: 630, mm: 65, dist: 140, yaw: -14, pitch: -12, y: -4.6, h: 18.17, env: 4 },
  back: { ...FRONT, yaw: 186, pitch: 3, strap: 0, h: 18.17, env: 14 },
  name: { width: 2160, mm: 21.5, dist: 90, yaw: 201, pitch: 17, roll: 7, x: -5.6, y: 2.4, z: -2.5, strap: 0, h: 18.2, env: 4 },
  weave: { width: 2160, mm: 24, dist: 92, yaw: 163, pitch: 12, roll: -11, x: 6.6, y: 2.6, z: -2.5, strap: 0, h: 18.2, env: 40, rotor: -24 },
  angle: { width: 1080, mm: 57, dist: 140, yaw: 24, pitch: -31, roll: 19, y: -8, z: -7, h: 17.5, env: 10 },
};
const only = process.argv.slice(2), list = Object.entries(SHOTS).filter(([n]) => !only.length || only.includes(n));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
await Promise.all([0, 1, 2].map(async () => {
  const pg = await b.newPage({ viewport: { width: 540, height: 675 }, deviceScaleFactor: 2 }); pg.on('pageerror', e => console.log(e.message));
  await pg.addInitScript(() => { window.requestAnimationFrame = () => 0; });
  await pg.goto('http://127.0.0.1:8111/'); await pg.waitForFunction('window.watch?.viewer.whole', null, { timeout: 60000, polling: 200 });
  await pg.evaluate(() => { watch.viewer.asked || watch.viewer.refine(); }); await pg.waitForFunction('watch.viewer.fine', null, { timeout: 60000, polling: 200 });
  for (let s; s = list.shift();) {
    const [name, { width: W, high: H = 1350, mm, ...o }] = s;
    await pg.setViewportSize({ width: W / 2, height: H / 2 }); await pg.addStyleTag({ content: `#watch{width:${W / 2}px!important;height:${H / 2}px!important}` });
    const url = await pg.evaluate(async ([o, high]) => {
      const { LAYER_INDEX } = await import('/js/motion.js');
      const v = watch.viewer, s = watch.SCENES.end(0, { time: 0, dt: 0, tall: false, top: 0, high: 675, box: { left: 0, top: 0, width: 540, height: 675 } });
      Object.assign(s, { roll: 0, x: 0, y: 0, z: 0, sx: 0, sy: 0, strap: 1 }, o); for (const l of o.hide || []) s.fade[LAYER_INDEX[l]] = 0; delete s.hide; s.fov = 2 * Math.atan(high / 2 / s.dist) * 180 / Math.PI;
      v.pace = () => {}; v.budget = 48; v.resize(); v.key = ''; v.draw(s); while (v.turned || v.samples < 47) v.draw(s); v.draw(s); return document.querySelector('#watch').toDataURL('image/png');
    }, [o, mm * H / W]);
    if (name === 'share') {
      const card = await b.newPage({ viewport: { width: 1200, height: 630 } });
      await card.goto('http://127.0.0.1:8111/LICENSE.md');
      await card.setContent(`<style>@font-face{font-family:F;src:url(http://127.0.0.1:8111/assets/fonts/frank-ruhl-libre-latin-wght-normal.woff2);font-weight:300 900}body{margin:0;background:#080706;font-family:F;color:#f6f2ea}img{position:absolute;right:0;top:0;width:640px}div{position:absolute;left:72px;top:252px}h1{font-size:64px;font-weight:400;letter-spacing:.16em;white-space:nowrap;margin:0;line-height:1;color:transparent;background:linear-gradient(100deg,#f6cdb0,#dd9468 48%,#f0bd99 78%,#cf8a60);background-clip:text}i{font-style:normal;margin:0 -.06em 0 -.12em}p{font-size:30px;color:#cfc8bd;margin:24px 0 0}</style><img src="${url}"><div><h1>L<i>\u2019</i>DOR V<i>\u2019</i>DOR</h1><p>From generation to generation</p></div>`);
      await card.evaluate(() => document.fonts.ready); await card.waitForTimeout(500);
      await sharp(await card.screenshot({ timeout: 120000 })).jpeg({ quality: 88 }).toFile(`${out}share.jpg`); console.log(name); await card.close(); continue;
    }
    // a warm glow behind the watch
    const back = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><radialGradient id="g" cx=".5" cy=".48" r=".62"><stop offset="0" stop-color="#241711"/><stop offset=".55" stop-color="#110c09"/><stop offset="1" stop-color="#060505"/></radialGradient><rect width="100%" height="100%" fill="url(#g)"/></svg>`);
    const pic = await sharp(back).composite([{ input: Buffer.from(url.split(',')[1], 'base64') }]).removeAlpha().png().toBuffer();
    for (const w of [W, W / 2]) await sharp(pic).resize(w).webp({ quality: w === W ? 84 : 78, effort: 6, smartSubsample: true }).toFile(`${out}${name}-${w}.webp`);
    console.log(name);
  }
}));
await b.close();
