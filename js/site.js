import { Viewer, VERSION } from './viewer.js';
import { LAYERS, LAYER_INDEX, grow, clock, dayHour } from './motion.js';
import { GROUND, MAKING, PHOTOS, BUNDLES, LICENCE } from './content.js';

const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t;
const ease = x => (x = clamp(x), x * x * (3 - 2 * x)), out = x => 1 - (1 - clamp(x)) ** 3;
const still = matchMedia('(prefers-reduced-motion: reduce)');
const phone = matchMedia('(max-width: 860px) and (orientation: portrait)');
let ready = false;                               // true once the model is on the canvas
const FILES = document.documentElement.dataset.files || 'design/';

/* ---------- words and lists ---------- */
$('#makecards').append(...MAKING.map(m => el('li', {}, el('h3', { textContent: m.title }), el('p', { textContent: m.text }))));
$('#reel').append(...PHOTOS.map(([src, w, h, text]) => el('figure', {}, el('img', { loading: 'lazy', decoding: 'async', width: w, height: h, alt: text, sizes: `min(86vw, ${(70 * w / h).toFixed()}vh, ${(56 * w / h).toFixed()}vw)`, srcset: [w / 2, w].map(x => `assets/photos/${src}-${x}.webp ${x}w`).join(), src: `assets/photos/${src}-${w}.webp` }), el('figcaption', { textContent: text }))));
// Inside another page's frame a download is blocked, so there it opens in a tab of its own.
$('#bundles').append(...BUNDLES.map(([name, text, href]) => el('a', { href: /^http/.test(href) ? href : FILES + href, download: '', ...(self !== top && { target: '_blank' }) }, el('b', { textContent: name }), el('span', { textContent: text }))));
// The browsers inside these apps often ignore a download without a word.
if (/Twitter|Instagram|FBA[NV]|LinkedInApp|Snapchat|TikTok|musical_ly|BytedanceWebview|Line\/|Slack|; wv\)/.test(navigator.userAgent)) $('#bundles').before(el('p', { className: 'aside', textContent: 'To download, open this page in Safari or Chrome.' }));
$('#licence').textContent = LICENCE;
const reel = $('#reel'), slide = d => { const f = $$('figure', reel), x = reel.scrollLeft, at = f.reduce((b, e, i) => Math.abs(e.offsetLeft - f[0].offsetLeft - x) < Math.abs(f[b].offsetLeft - f[0].offsetLeft - x) ? i : b, 0); reel.scrollTo({ left: f[clamp(at + d, 0, f.length - 1)].offsetLeft - f[0].offsetLeft, behavior: still.matches ? 'auto' : 'smooth' }); };
$$('[data-go]').forEach(b => b.onclick = () => slide(+b.dataset.go));
reel.onkeydown = e => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { e.preventDefault(); slide(d); } };
const send = $('#send'), sent = $('#sent'), address = document.documentElement.dataset.share || $('link[rel=canonical]')?.href || location.origin + location.pathname;
send.onclick = async () => {                     // the phone's own share sheet; elsewhere the link is copied, or shown to copy
  try { return await navigator.share({ title: document.title, text: 'It starts with roots. Through time, branches grow.', url: address }); } catch (e) { if (e.name === 'AbortError') return; }
  try { await navigator.clipboard.writeText(address); sent.textContent = 'Link copied.'; } catch { sent.textContent = address; }
};
const movie = $('#movie');                       // plays only when asked, and stops when it leaves the screen
const toggle = () => { if (movie.paused) movie.play().catch(() => {}); else movie.pause(); };
$('#play').onclick = movie.onclick = toggle;
movie.onplay = movie.onpause = () => { $('#play').textContent = movie.paused ? 'Play' : 'Pause'; };
$('#full').onclick = () => {
  movie.play().catch(() => {});
  if (movie.requestFullscreen) movie.requestFullscreen().catch(() => { movie.controls = true; }); else if (movie.webkitEnterFullscreen) movie.webkitEnterFullscreen(); else movie.controls = true;
};
document.addEventListener('fullscreenchange', () => { movie.controls = document.fullscreenElement === movie; });
new IntersectionObserver(([e]) => { if (!e.isIntersecting) movie.pause(); }, { threshold: .1 }).observe(movie);
// the film's cover waits until the visitor is a few screens away
const cover = new IntersectionObserver(([e]) => { if (e.isIntersecting) { movie.poster = movie.dataset.poster; cover.disconnect(); } }, { rootMargin: '250% 0px' }); cover.observe(movie);

/* ---------- the growth curve under the day ---------- */
const pts = Array.from({ length: 121 }, (_, i) => [i / 120 * 1000, 116 - 110 * grow(6 + i / 5)]);
$('#curve .track').setAttribute('d', 'M' + pts.map(p => p.map(v => v.toFixed(1)).join()).join('L'));
function curveTo(h) { const x = (h - 6) / 24 * 1000; $('#curve .done').setAttribute('d', 'M' + [...pts.filter(p => p[0] < x), [x, 116 - 110 * grow(h)]].map(p => p.map(v => v.toFixed(1)).join()).join('L')); }

/* ---------- scenes: each returns what the camera sees at progress p (0 to 1) ---------- */
const N = LAYERS.length, idx = LAYER_INDEX, zeros = () => Array(N).fill(0), ones = () => Array(N).fill(1);
const NIGHT = [8, 7, 6];
const view = o => ({ h: 18, sec: 0, rotor: 0, rush: 0, off: zeros(), fade: ones(), yaw: 0, pitch: 0, roll: 0, dist: 140, x: 0, y: 0, z: 0, env: 6, amb: [0, 0, 0], gain: 1, strap: 0, wide: 0, bg: NIGHT, ...o });
// Each scene leaves an empty box between its words. Aim the camera so that mm = [width, height] of the watch just fits
// that box: the angle changes, never the distance, so the perspective is the same on every screen.
const frameIn = (b, [w, h], s) => {
  const W = canvas.clientWidth, H = canvas.clientHeight, px = Math.min(b.width / w, b.height / h);
  return Object.assign(s, { fov: 2 * Math.atan(H / (2 * s.dist * px)) * 180 / Math.PI, sx: (b.left + b.width / 2) / W - .5, sy: (b.top + b.height / 2) / H - .5 });
};
const WORN = [46, 63];                            // the watch on its strap, in millimetres
const hide = (...ids) => { const f = ones(); ids.forEach(i => f[idx[i]] = 0); return f; };
const BOUGHS = ['b0', 'b1', 'b2', 'b3', 'b4', 'b5'];
const local = () => { const d = new Date(); return dayHour(d.getHours() + d.getMinutes() / 60 + Math.floor(d.getSeconds() / 10) / 360); };   // the hands creep on every ten seconds

// The sky over the page through 24 hours.
const SKY = [[6, 29, 33, 46], [7.4, 120, 116, 124], [8.6, 214, 205, 196], [11, 236, 237, 234], [14.5, 238, 233, 221], [17, 232, 208, 176], [18.4, 214, 158, 114], [19.4, 128, 70, 50], [20.4, 46, 31, 36], [21.8, 20, 20, 31], [24, 10, 10, 15], [28, 12, 13, 21], [30, 29, 33, 46]];
const sky = h => { let i = 1; while (i < SKY.length - 1 && SKY[i][0] < h) i++; const a = SKY[i - 1], b = SKY[i], t = clamp((h - a[0]) / (b[0] - a[0])); return [1, 2, 3].map(k => mix(a[k], b[k], t)); };
const lin = c => c.map(v => (v / 255) ** 2.2);

const pointer = { x: 0, y: 0 };
if (matchMedia('(hover:hover)').matches && !still.matches) addEventListener('pointermove', e => { pointer.x = e.clientX / innerWidth - .5; pointer.y = e.clientY / innerHeight - .5; }, { passive: true });

// The opening: dawn to full height, a short hold, then back (or on) to the visitor's own hour.
// The clock counts only while the hero is on screen, so nobody arrives to find it already over.
const GROW = 2.9, HOLD = .6, SETTLE = 1.7, OPENING = .3 + GROW + HOLD + SETTLE;
let played = 0;
const say = () => $$('.hero [data-at]').forEach(e => e.classList.add('said')), lines = $$('.hero [data-at]');                 // the words arrive with the tree: the second as the boughs spread, the name at full height
const opening = t => {
  if (still.matches || t >= OPENING) return local();
  if ((t -= .3) < GROW) return 6 + 12 * mix(clamp(t / GROW), ease(t / GROW), .5);
  return mix(18, local(), ease((t - GROW - HOLD) / SETTLE));
};
// Someone who has not scrolled 1.5 seconds after the name appears is shown the way on. Any scroll puts the hint away for good.
const cue = $('#cue'); let waiting = 0, moved = false;
const CUE = 1.5, invite = () => { waiting ||= setTimeout(() => { if (!moved && scrollY < 8) cue.hidden = false; }, CUE * 1000); };
addEventListener('scroll', () => { if (scrollY >= 8 && !moved) { moved = true; cue.classList.add('gone'); setTimeout(() => { cue.hidden = true; }, 500); } }, { passive: true });
cue.onclick = e => { e.preventDefault(); $('#day').scrollIntoView({ behavior: still.matches ? 'auto' : 'smooth' }); };
const SCENES = {
  hero(p, c) {
    if (ready && lines.at(-1).matches('.said') || still.matches && ready) invite();
    if (ready && played < OPENING) { played += c.dt; lines.forEach(e => { if (played > +e.dataset.at) e.classList.add('said'); }); }
    const h = opening(played), speed = Math.abs(opening(played + .02) - h) / .02;      // hours a second
    return frameIn(c.box, WORN, view({ strap: 1, y: -5.2, h, rush: ease((speed - .5) / 2), yaw: -20 + pointer.x * 12, pitch: -17 + pointer.y * 8, roll: -7, dist: 125, env: -6 + pointer.x * 24 }));
  },
  day(p, c) {
    const h = 6 + 24 * clamp((p - .03) / .94), bg = sky(h);
    return frameIn(c.box, [44, 50], view({ h, dist: 155, bg, amb: lin(bg).map(v => v * .5), env: -14 + 30 * p }));
  },
  mechanism(p, c) {
    const run = still.matches ? 15 : 6 + (c.time / 18 % 1) * 24, shot = (mm, o) => frameIn(c.box, mm, view({ h: run, ...o }));
    const top = ['ring', 'hands', 'glass', 'bezel', 'roots', 'trunk'];
    const S = [
      shot([46, 46], { yaw: 18, pitch: -34, dist: 96, z: .6, env: -20, fade: hide(...top, ...BOUGHS, 'bridge', 'slide', 'roller') }),
      shot([22, 20], { yaw: 10, pitch: -26, dist: 62, y: -2.4, z: .6, env: 6, fade: hide(...top, ...BOUGHS, 'bridge', 'slide') }),
      shot([13, 13], { yaw: -16, pitch: -30, dist: 40, y: -3.4, z: 1, env: 14, fade: hide(...top, ...BOUGHS) }),
      shot([37, 34], { yaw: -12, pitch: -24, dist: 92, y: .6, z: 1.6, env: 0, fade: hide(...top) }),
      shot([45, 50], { yaw: -8, pitch: -12, dist: 132, env: 6 }),
    ];
    return along(S, p);
  },
  making(p, c) {
    const n = MAKING.length, t = clamp(p) * n, off = zeros(), fade = zeros();
    GROUND.forEach(id => { fade[idx[id]] = 1; });
    // the parts of a step appear together and settle one after another
    MAKING.forEach((m, i) => { const at = t - i + (i ? .12 : .4); m.layers.forEach((id, j) => {
      const x = clamp((at - j * .055) / .5), from = id === 'case' || id === 'back' ? -30 : 24;
      off[idx[id]] = (1 - out(x)) * from; fade[idx[id]] = clamp(at * 10);
    }); });
    const q = ease(p);
    const whole = ease(p * 1.6 - .6);
    return frameIn(c.box, [mix(42, 45, whole), mix(38, 50, whole)], view({ off, fade, yaw: mix(30, -22, q), pitch: mix(-46, -14, q), roll: 0, dist: mix(112, 140, whole), y: mix(-.8, 0, whole), z: 1, env: -20 + 50 * p }));
  },
  // the watch turns over, then the camera goes to the weave and to the name. The rotor swings as it would in the hand.
  back(p, c) {
    const turn = ease((p - .02) / .26), swing = 58 * Math.sin((p - .06) * 21) * Math.exp(-3.4 * Math.max(0, p - .1)) * ease(p * 9);
    const S = { yaw: mix(-22, 172, turn), pitch: mix(-14, 5, turn), env: mix(30, 14, turn), rotor: swing };
    const a = frameIn(c.box, [45, 50], view({ ...S, dist: 140, z: mix(1, -1, turn) }));
    const b = frameIn(c.box, [19, 17], view({ ...S, yaw: 160, pitch: 14, dist: 92, x: 7.6, y: 2.6, z: -2.5, env: 34 }));
    const d = frameIn(c.box, [16, 14], view({ ...S, yaw: 194, pitch: 9, dist: 84, x: -6, y: 1.8, z: -2.5, env: 4 }));
    return p < .5 ? blend(a, b, ease((p - .33) / .14)) : blend(b, d, ease((p - .62) / .14));
  },
  end(p, c) { return frameIn(c.box, WORN, view({ strap: 1, y: -5.2, h: local(), yaw: -14, pitch: -12, dist: 140, env: 4 })); },
  explore(p, c) {
    const a = ease(E.apart / 100), off = LAYERS.map(l => l[2] * .74 * a), b = c.box, size = E.zoom * (1 + (c.tall ? .55 : .24) * a);
    // the words above give way when the watch comes apart, and a part's sheet covers the controls on a phone
    const top = mix(b.top, c.top + 12, E.clear), base = c.tall ? mix(b.bottom, c.top + c.high - E.sheet - 8, E.lift) : b.bottom;
    return frameIn({ left: b.left, width: b.width, top, height: base - top }, [45 * size, 51 * size], view({ h: E.h, off, yaw: E.yaw, pitch: E.pitch, gain: 1 + .3 * a, roll: c.tall ? E.apart * .9 * E.lay : 0, dist: 150, x: E.x, y: E.y, z: E.z + 4 * a, env: 6 + (E.yaw % 360) * .16, rotor: E.sway }));
  },
};
function blend(a, b, t) {
  const o = {};
  for (const k in a) o[k] = Array.isArray(a[k]) ? a[k].map((v, i) => mix(v, b[k][i], t)) : mix(a[k], b[k], t);
  return o;
}
function along(S, p) { const x = clamp(p) * S.length - .5, i = clamp(Math.floor(x), 0, S.length - 2); return blend(S[i], S[i + 1], ease((x - i - .3) / .4)); }

/* ---------- take it apart: the visitor holds the watch ---------- */
const E = { h: 18, apart: 0, yaw: -24, pitch: -14, zoom: 1, x: 0, y: 0, z: 0, lay: 1, clear: 0, lift: 0, sheet: 0, run: false, sway: 0, push: 0 };
const goal = { ...E }, VIEWS = {
  front: { yaw: 0, pitch: 0, zoom: 1, apart: 0, x: 0, z: 0 }, back: { yaw: 180, pitch: 0, zoom: 1, apart: 0, x: 0, z: 0 }, side: { yaw: 14, pitch: -80, zoom: 1, apart: 0, x: 0, z: 0 },
  crown: { yaw: 66, pitch: -16, zoom: .44, apart: 0, x: 18.5, z: -1 }, apart: { yaw: 62, pitch: -16, zoom: 1, apart: 100, x: 0, z: 0 },
};
const press = name => $$('[data-view]').forEach(b => b.setAttribute('aria-pressed', b.dataset.view === name));
$$('[data-view]').forEach(b => b.onclick = () => { const v = VIEWS[b.dataset.view]; Object.assign(goal, v, { yaw: v.yaw + 360 * Math.round((goal.yaw - v.yaw) / 360) }); $('#apart').value = v.apart; press(b.dataset.view); });
$('#closer').onclick = () => { goal.zoom = Math.max(.16, goal.zoom * .75); }; $('#further').onclick = () => { goal.zoom = Math.min(1.3, goal.zoom / .75); };
$('#time').oninput = e => { E.run = false; $('#run').setAttribute('aria-pressed', false); goal.h = +e.target.value; };
$('#apart').oninput = e => { goal.apart = +e.target.value; press(''); };
$('#run').onclick = e => { E.run = !E.run; e.currentTarget.setAttribute('aria-pressed', E.run); };

const stage = $('#stage'); let canvas = $('#watch'), viewer = new Viewer(canvas);
let held = null; const fingers = new Map();
const spread = () => { const [a, b] = [...fingers.values()]; return Math.hypot(a.x - b.x, a.y - b.y); };
stage.onpointerdown = e => { fingers.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (fingers.size === 2) { held = null; stage.gap = spread(); stage.from = goal.zoom; return; } held = { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, id: e.pointerId, moved: 0 }; if (e.pointerType === 'mouse') stage.setPointerCapture(e.pointerId); };
stage.onpointermove = e => { if (fingers.has(e.pointerId)) fingers.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (fingers.size === 2) { goal.zoom = clamp(stage.from * stage.gap / spread(), .16, 1.3); return; } if (!held || e.pointerId !== held.id) return; const dx = e.clientX - held.x, dy = e.clientY - held.y; held.moved += Math.abs(dx) + Math.abs(dy); held.x = e.clientX; held.y = e.clientY; if (held.moved < 5) return; if (e.pointerType !== 'mouse') stage.setPointerCapture(e.pointerId); goal.yaw -= dx * .42; goal.pitch = clamp(goal.pitch + dy * .34, -85, 85); press(''); };
stage.onpointerup = e => { fingers.delete(e.pointerId); if (held && held.moved < 6 && ready) { const r = canvas.getBoundingClientRect(); choose(viewer.pick(e.clientX - r.left, e.clientY - r.top)); } held = null; };
stage.onpointercancel = e => { fingers.delete(e.pointerId); held = null; };

let parts = [], picked = null;
const partOf = key => parts.find(p => p.keys.includes(key)) || (key?.startsWith('movement_') && key !== 'movement_holder' ? parts.find(p => p.no === 1) : null);
const pair = p => p.keys[0] === 'movement' ? LAYERS[idx.movement][1].filter(k => k.startsWith('movement_') && k !== 'movement_holder') : p.keys;
function choose(key) {
  const p = key && partOf(key), box = $('#part'); viewer.key = ''; box.hidden = !p; picked = p ? new Set(pair(p)) : null; goal.lift = p ? 1 : 0; $('#explore').classList.toggle('picked', !!p); if (!p) return;
  $('h3', box).textContent = p.name; $('.mat', box).textContent = [p.material, p.qty > 1 && `${p.qty} pieces`].filter(Boolean).join(', ');
  $('dl', box).replaceChildren(...[['Made by', p.process], ['Finish', p.finish], ...p.dims].filter(d => d[1]).flatMap(([a, b]) => [el('dt', { textContent: a }), el('dd', { textContent: b })]));
  box.scrollTop = 0; goal.sheet = box.offsetHeight; if (!E.lift) E.sheet = goal.sheet;
}
$('#unpick').onclick = () => choose(null);

/* ---------- stills ---------- */
// Each scene has pictures of itself, taken in the same pose (tools/stills.mjs). They stand in until the model
// is on the canvas, and stay where the browser cannot draw in 3D. Only the ones a visitor reaches are fetched.
const STILLS = {
  hero: () => document.body.classList.contains('no3d') ? 0 : -1,
  day: p => Math.round(clamp((p - .03) / .94) * 8), mechanism: p => Math.min(4, Math.floor(p * 5)), making: p => Math.min(4, Math.floor(p * 5)), back: p => Math.min(2, Math.floor(p * 3)),
  explore: () => 0, end: () => 0,
};
function picture(s) {
  const i = STILLS[s.name](s.p); if (i < 0 || s.at === i) return; s.at = i; s.stills ??= [];
  const img = s.stills[i] ??= s.box.appendChild(el('img', { className: 'still', alt: '', decoding: 'async', src: `assets/stills/${s.name}-${i}.webp` }));
  img.decode().then(() => { if (s.at === i) s.stills.forEach(x => x.classList.toggle('on', x === img)); }).catch(() => {});   // the last picture stays until the next is ready to show
}
function live() {                                 // the canvas has the watch: let the pictures go
  ready = true; document.body.classList.add('live');
  setTimeout(() => { if (ready) $$('.still').forEach(e => e.remove()); scenes.forEach(s => { s.at = s.stills = undefined; }); }, 700);
}

/* ---------- one loop ---------- */
const scenes = $$('.scene').map(e => ({ e, fn: SCENES[e.dataset.scene], name: e.dataset.scene, pin: $('.pin', e), box: $('.box', e), alone: [e.previousElementSibling, e.nextElementSibling].map(x => !x?.classList.contains('scene')) }));
const phases = $$('#phases p'), cards = { mechanism: $$('#mechcards li'), making: $$('#makecards li'), back: $$('#backcards li') };
let shown = null, last = 0, painted = '', drawn = 0;
function frame(ms) {
  requestAnimationFrame(frame);
  if (ms - drawn < 10.5) return;                  // a 120 Hz screen gets an even 60 frames a second
  drawn = ms;
  const time = ms / 1000, dt = Math.min(.1, time - last); last = time;
  // the canvas keeps its height while a phone's address bar comes and goes, so nothing jumps
  const vh = canvas.clientHeight, c = { time, dt, tall: phone.matches };
  // the page is laid out for the screen with the browser's bars showing, which is lower than the canvas: at rest the next scene has not begun
  const low = scenes[0].pin.clientHeight || vh;
  let S = null, seen = false, main = null, direct = false, fixed = false; const R = scenes.map(s => s.e.getBoundingClientRect());
  // Words never travel over the watch. They stand still, and fade out before the next scene's words fade in;
  // where a solid section is next, it slides over the words and the watch together.
  scenes.forEach((s, i) => {
    s.p = R[i].height > vh * 1.2 ? clamp(-R[i].top / (R[i].height - vh)) : 0;
    if (!s.pin) return;
    const come = s.alone[0] ? 1 : clamp(((vh - R[i].top) / vh - .78) / .2), go = s.alone[1] ? 1 : 1 - clamp((low - R[i + 1].top) / low / .18);
    const o = R[i].bottom > 0 && R[i].top < vh ? Math.min(come, go) : 0;
    if (o !== s.o) s.pin.style.opacity = s.o = o; if (o) tell(s);
  });
  for (const [i, s] of scenes.entries()) {
    const r = R[i], high = s.alone[0] ? vh : low, enter = clamp((high - r.top) / high); if (enter <= 0) break;
    const near = r.bottom > 0; seen ||= near; if (!near && !S && s !== scenes.at(-1)) { S = 'skip'; continue; }
    if (near && enter > .5) main = s;
    if (s.name === 'explore' && near) { held || relax(dt); direct = true; }
    if (s.name === 'end' && near) fixed = true;        // here the watch scrolls with its section
    if (!ready && near && s.name in STILLS) picture(s);
    c.box = s.box.getBoundingClientRect(); c.top = r.top; c.high = r.height;
    const v = s.fn(s.p, c); S = !S || S === 'skip' || s.alone[0] ? v : blend(S, v, ease(enter));
  }
  if (!seen || !S || S === 'skip') return;
  if (held) relax(dt);
  // ease towards where the page wants the camera, so a scroll wheel does not jerk the watch
  const jump = !shown || c.jumped !== undefined, k = still.matches || direct || fixed ? 1 : 1 - Math.exp(-dt * 8);
  shown = jump || Math.abs(S.h - shown.h) > 14 ? S : blend(shown, S, k);
  const bg = `rgb(${shown.bg.map(v => v.toFixed(1)).join()})`; if (bg !== painted) $('#sky').style.background = document.body.style.background = $('meta[name=theme-color]').content = painted = bg;   // the last two colour the phone's own bars
  // until every part is here, the live watch shows only where it is whole; elsewhere the pictures stand in
  if (!viewer.lit || !viewer.whole && !(viewer.closed(shown) && viewer.facing(shown))) { if (ready) { ready = false; document.body.classList.remove('live'); } return; }
  viewer.dimmed = direct ? picked : null;                     // a chosen part stands out only where it was chosen
  viewer.draw(shown); if (!ready) live();
}
function relax(dt) {
  if (E.run) { goal.h = goal.h >= 30 ? 6 : goal.h + dt * 24 / 14; if (goal.h >= 30) { goal.h -= 24; E.h -= 24; } $('#time').value = goal.h; }
  const k = still.matches ? 1 : 1 - Math.exp(-dt * 7);
  goal.clear = goal.apart > 25 || goal.zoom < .8 || phone.matches && goal.lift ? 1 : 0;
  for (const n of ['h', 'yaw', 'pitch', 'zoom', 'apart', 'x', 'y', 'z', 'clear', 'lift', 'sheet']) E[n] = Math.abs(goal[n] - E[n]) < .002 ? goal[n] : mix(E[n], goal[n], n === 'h' && E.run ? 1 : k);
  // the rotor hangs, and swings when the watch is turned
  const turned = E.yaw - (relax.yaw ?? E.yaw); relax.yaw = E.yaw;
  if (still.matches) E.sway = 0; else { E.push = clamp(E.push + clamp(turned, -12, 12) * 5, -330, 330) - (E.sway * 30 + E.push * 1.7) * dt; E.sway += E.push * dt; if (Math.abs(E.sway) + Math.abs(E.push) < .12) E.sway = E.push = 0; }
  $('#explore .intro').classList.toggle('away', !!goal.clear);
  $('#timeout').textContent = clock(goal.h);
}
function tell(s) {
  if (s.name === 'day') {
    const h = 6 + 24 * clamp((s.p - .03) / .94), [r, gg, b] = sky(h);
    $('#clock').textContent = clock(h); curveTo(h);
    s.e.style.setProperty('--dayink', .3 * r + .59 * gg + .11 * b > 118 ? '#16130f' : '#f6f2ea');
    let on = 0; phases.forEach((p, i) => { if (h >= +p.dataset.from - .01) on = i; }); phases.forEach((p, i) => p.classList.toggle('on', i === on));
  }
  const L = cards[s.name]; if (L) { const on = Math.min(L.length - 1, Math.floor(s.p * L.length)); if (s.on !== on) { s.on = on; L.forEach((li, i) => li.classList.toggle('on', i === on)); } }
}

phases[0].classList.add('on'); Object.values(cards).forEach(L => L[0].classList.add('on')); curveTo(6);
addEventListener('resize', () => viewer.rt && viewer.resize());
requestAnimationFrame(frame);

/* ---------- loading: the pictures stand in for as long as it takes, and the model takes over whenever it is ready ---------- */
const loaded = $('#load i'), idle = window.requestIdleCallback || (f => setTimeout(f, 300)), later = s => new Promise(f => setTimeout(f, s * 1000));
const WAITS = [.5, 2, 5, 10, 20, 40];             // seconds before each new try, after a lost connection or a graphics chip that says no
let attempt = 0;
async function begin(tries = 0) {
  const me = ++attempt, v = viewer; if (tries) v.reload = true;
  try {
    await v.load('assets/model/', f => { loaded.style.width = `${f * 100}%`; });
    if (me !== attempt) return;
    v.lit = true; $('#load').classList.add('done'); document.body.classList.remove('no3d');
  } catch (e) {
    if (me !== attempt) return;
    console.error(e); document.body.classList.add('no3d'); $('#load').classList.add('done'); say(); invite();
    if (tries < WAITS.length) { await later(WAITS[tries]); if (me === attempt) { renew(); begin(tries + 1); } }
    return;
  }
  for (let i = 0; me === attempt; i = Math.min(i + 1, WAITS.length - 1)) try {
    if (!parts.length) parts = await fetch(`assets/parts.json${VERSION}`).then(r => r.json());
    await v.more('assets/model/'); return;
  } catch (e) { console.error(e); v.reload = true; await later(WAITS[i]); }
}
// A new canvas, because one that has lost its graphics, or never got them, cannot be used again.
function renew() {
  viewer.lit = ready = false; document.body.classList.remove('live');
  try { viewer.r?.dispose(); viewer.r?.forceContextLoss(); } catch { /* already gone */ }
  const next = canvas.cloneNode(); next.removeAttribute('width'); next.removeAttribute('height'); canvas.replaceWith(next); canvas = next; viewer = new Viewer(canvas); guard();
}
// A phone may take the graphics memory back, above all while the page is in the background. If it does not return it, start over.
function guard() {
  const mine = canvas, v = viewer; let lost = false;
  const over = async () => { await later(1.5); if (lost && mine === canvas && !document.hidden) { renew(); begin(1); } };
  mine.addEventListener('webglcontextlost', e => { if (mine !== canvas) return; e.preventDefault(); lost = true; v.lit = ready = false; document.body.classList.remove('live'); over(); });
  mine.addEventListener('webglcontextrestored', () => { if (mine !== canvas) return; if (!v.whole) return; lost = false; v.key = ''; v.lit = true; });
  document.addEventListener('visibilitychange', () => { if (lost && mine === canvas) over(); });
}
guard(); begin();
if (document.readyState === 'complete') idle(() => { new Image().src = 'assets/stills/day-0.webp'; }); else addEventListener('load', () => idle(() => { if (!ready) new Image().src = 'assets/stills/day-0.webp'; }));
window.watch = { get viewer() { return viewer; }, SCENES, E, goal };
