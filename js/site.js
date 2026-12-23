import { Viewer } from './viewer.js';
import { LAYERS, LAYER_INDEX, grow, clock, dayHour } from './motion.js';
import { MAKING, HEIGHTS, PHOTOS, BUNDLES, GROUPS, LICENCE } from './content.js';

const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t;
const ease = x => (x = clamp(x), x * x * (3 - 2 * x)), out = x => 1 - (1 - clamp(x)) ** 3;
const still = matchMedia('(prefers-reduced-motion: reduce)');
const FILES = document.documentElement.dataset.files || 'design/';

/* ---------- words and lists ---------- */
$('#makecards').append(...MAKING.map(m => el('li', {}, el('h3', { textContent: m.title }), el('p', { textContent: m.text }), el('p', { className: 'how', textContent: m.how }))));
$('#heights').append(...HEIGHTS.map(([name, h, c, t]) => { const li = el('li', {}, el('span', { textContent: name }), el('b', { textContent: h.toFixed(2) })); li.style.cssText = `--h:${h};--c:${c};--t:${t}`; return li; }));
$('#reel').append(...PHOTOS.map(([src, w, h, text]) => el('figure', {}, el('img', { src: `assets/photos/${src}`, width: w, height: h, alt: text, loading: 'lazy' }), el('figcaption', { textContent: text }))));
$('#bundles').append(...BUNDLES.map(([name, text, href]) => el('a', { href: /^http/.test(href) ? href : FILES + href }, el('b', { textContent: name }), el('span', { textContent: text }))));
$('#licence').textContent = LICENCE;
const reel = $('#reel'), slide = d => { const f = $$('figure', reel), x = reel.scrollLeft, at = f.reduce((b, e, i) => Math.abs(e.offsetLeft - f[0].offsetLeft - x) < Math.abs(f[b].offsetLeft - f[0].offsetLeft - x) ? i : b, 0); reel.scrollTo({ left: f[clamp(at + d, 0, f.length - 1)].offsetLeft - f[0].offsetLeft, behavior: still.matches ? 'auto' : 'smooth' }); };
$$('[data-go]').forEach(b => b.onclick = () => slide(+b.dataset.go));
reel.onkeydown = e => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (d) { e.preventDefault(); slide(d); } };
const movie = $('#movie');
$('#play').onclick = () => { movie.play(); movie.scrollIntoView({ block: 'center', behavior: still.matches ? 'auto' : 'smooth' }); };
if (!still.matches) new IntersectionObserver(([e]) => { if (e.isIntersecting) movie.play().catch(() => {}); else movie.pause(); }, { threshold: .45 }).observe(movie);

/* ---------- the growth curve under the day ---------- */
const pts = Array.from({ length: 121 }, (_, i) => [i / 120 * 1000, 116 - 110 * grow(6 + i / 5)]);
$('#curve .track').setAttribute('d', 'M' + pts.map(p => p.map(v => v.toFixed(1)).join()).join('L'));
function curveTo(h) { const x = (h - 6) / 24 * 1000; $('#curve .done').setAttribute('d', 'M' + [...pts.filter(p => p[0] < x), [x, 116 - 110 * grow(h)]].map(p => p.map(v => v.toFixed(1)).join()).join('L')); }

/* ---------- scenes: each returns what the camera sees at progress p (0 to 1) ---------- */
const N = LAYERS.length, idx = LAYER_INDEX, zeros = () => Array(N).fill(0), ones = () => Array(N).fill(1);
const NIGHT = [8, 7, 6];
const view = o => ({ h: 18, sec: 0, rotor: 20, off: zeros(), fade: ones(), yaw: 0, pitch: 0, roll: 0, dist: 140, x: 0, y: 0, z: 0, fov: 22, sx: 0, sy: 0, env: 6, amb: [0, 0, 0], gain: 1, wide: .92, bg: NIGHT, ...o });
const hide = (...ids) => { const f = ones(); ids.forEach(i => f[idx[i]] = 0); return f; };
const BOUGHS = ['b0', 'b1', 'b2', 'b3', 'b4', 'b5', 'b6', 'b7'];
const local = () => { const d = new Date(); return dayHour(d.getHours() + d.getMinutes() / 60 + d.getSeconds() / 3600); };

// The sky over the page through 24 hours.
const SKY = [[6, 29, 33, 46], [7.4, 120, 116, 124], [8.6, 214, 205, 196], [11, 236, 237, 234], [14.5, 238, 233, 221], [17, 232, 208, 176], [18.4, 214, 158, 114], [19.4, 128, 70, 50], [20.4, 46, 31, 36], [21.8, 20, 20, 31], [24, 10, 10, 15], [28, 12, 13, 21], [30, 29, 33, 46]];
const sky = h => { let i = 1; while (i < SKY.length - 1 && SKY[i][0] < h) i++; const a = SKY[i - 1], b = SKY[i], t = clamp((h - a[0]) / (b[0] - a[0])); return [1, 2, 3].map(k => mix(a[k], b[k], t)); };
const lin = c => c.map(v => (v / 255) ** 2.2);

const pointer = { x: 0, y: 0 };
if (matchMedia('(hover:hover)').matches && !still.matches) addEventListener('pointermove', e => { pointer.x = e.clientX / innerWidth - .5; pointer.y = e.clientY / innerHeight - .5; }, { passive: true });

let born = 0;                                       // when the model arrived; the hero then grows to the present hour
const SCENES = {
  hero(p, c) {
    const now = local(), t = still.matches ? 1 : ease((c.time - born - .3) / 3.2);
    return view({ h: mix(6, now, t), yaw: -20 + pointer.x * 12, pitch: -17 + pointer.y * 8, roll: -7, dist: c.tall ? 142 : 112, y: c.tall ? 0 : -.8, sx: c.tall ? 0 : .215, sy: c.tall ? -.17 : .03, env: -6 + pointer.x * 24 });
  },
  day(p, c) {
    const h = 6 + 24 * clamp((p - .03) / .94), bg = sky(h);
    return view({ h, dist: c.tall ? 150 : 162, y: -.3, sy: c.tall ? -.02 : -.04, bg, amb: lin(bg).map(v => v * .5), env: -14 + 30 * p });
  },
  mechanism(p, c) {
    const run = still.matches ? 15 : 6 + (c.time / 18 % 1) * 24, sx = c.tall ? 0 : .17, sy = c.tall ? -.13 : 0;
    const top = ['ring', 'hands', 'glass', 'bezel', 'roots', 'trunk'];
    const S = [
      view({ h: run, sx, sy, yaw: 18, pitch: -34, roll: 0, dist: 96, z: .6, env: -20, wide: 1, fade: hide(...top, ...BOUGHS, 'bridge', 'slide', 'roller') }),
      view({ h: run, sx, sy, yaw: 10, pitch: -26, dist: 62, y: -2.4, z: .6, env: 6, wide: .95, fade: hide(...top, ...BOUGHS, 'bridge', 'slide') }),
      view({ h: run, sx, sy, yaw: -16, pitch: -30, dist: 40, y: -3.4, z: 1, env: 14, wide: .8, fade: hide(...top, ...BOUGHS) }),
      view({ h: run, sx, sy, yaw: -12, pitch: -24, dist: 92, y: .6, z: 1.6, env: 0, wide: .95, fade: hide(...top) }),
      view({ h: run, sx, sy, yaw: -8, pitch: -12, dist: 132, y: -.4, env: 6 }),
    ];
    return along(S, p);
  },
  making(p, c) {
    const n = MAKING.length, t = clamp(p) * n, off = zeros(), fade = zeros();
    MAKING.forEach((m, i) => m.layers.forEach((id, j) => {
      const x = i === 0 ? 1 : clamp((t - i - j * .055 + .12) / .5), from = id === 'case' || id === 'back' ? -30 : 24;
      off[idx[id]] = (1 - out(x)) * from; fade[idx[id]] = clamp(x * 5);
    }));
    const q = ease(p), turn = ease((t - n + 1.25) / .75);      // the last step turns the watch over
    return view({ off, fade, sx: c.tall ? 0 : .17, sy: c.tall ? -.13 : 0, yaw: mix(30, -22, q) + 200 * turn, pitch: mix(mix(-46, -24, q), 10, turn), roll: 0, dist: mix(112, 140, ease(p * 1.6 - .6)), y: -.8, z: 1, env: -20 + 50 * p, wide: 1 });
  },
  explore(p, c) {
    const a = ease(E.apart / 100), off = LAYERS.map(l => l[2] * .74 * a), r = c.explore, mid = ((r.top + r.bottom) / 2) / innerHeight - .5;
    return view({ h: E.h, off, yaw: E.yaw, pitch: E.pitch, gain: 1 + .3 * a, roll: c.tall ? E.apart * .9 * E.lay : 0, dist: (c.tall ? 158 : 150) * E.zoom * (1 + (c.tall ? .55 : .24) * a), x: E.x, y: E.y - .5, z: E.z + 4 * a, sx: 0, sy: mid - (c.tall ? .1 : .05), env: 6 + (E.yaw % 360) * .16, rotor: E.yaw * .4 + 20, wide: mix(.92, c.tall ? .8 : 1.25, a) });
  },
};
function blend(a, b, t) {
  const o = {};
  for (const k in a) o[k] = Array.isArray(a[k]) ? a[k].map((v, i) => mix(v, b[k][i], t)) : mix(a[k], b[k], t);
  return o;
}
function along(S, p) { const x = clamp(p) * S.length - .5, i = clamp(Math.floor(x), 0, S.length - 2); return blend(S[i], S[i + 1], ease((x - i - .3) / .4)); }

/* ---------- take it apart: the visitor holds the watch ---------- */
const E = { h: 18, apart: 0, yaw: -24, pitch: -14, zoom: 1, x: 0, y: 0, z: 0, lay: 1, run: false };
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

const canvas = $('#watch'), stage = $('#stage'), viewer = new Viewer(canvas);
let held = null; const fingers = new Map();
const spread = () => { const [a, b] = [...fingers.values()]; return Math.hypot(a.x - b.x, a.y - b.y); };
stage.onpointerdown = e => { fingers.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (fingers.size === 2) { held = null; stage.gap = spread(); stage.from = goal.zoom; return; } held = { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, id: e.pointerId, moved: 0 }; if (e.pointerType === 'mouse') stage.setPointerCapture(e.pointerId); };
stage.onpointermove = e => { if (fingers.has(e.pointerId)) fingers.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (fingers.size === 2) { goal.zoom = clamp(stage.from * stage.gap / spread(), .16, 1.3); return; } if (!held || e.pointerId !== held.id) return; const dx = e.clientX - held.x, dy = e.clientY - held.y; held.moved += Math.abs(dx) + Math.abs(dy); held.x = e.clientX; held.y = e.clientY; if (held.moved < 5) return; if (e.pointerType !== 'mouse') stage.setPointerCapture(e.pointerId); goal.yaw -= dx * .42; goal.pitch = clamp(goal.pitch + dy * .34, -85, 85); press(''); };
stage.onpointerup = e => { fingers.delete(e.pointerId); if (held && held.moved < 6 && viewer.rt) { const r = canvas.getBoundingClientRect(); choose(viewer.pick(e.clientX - r.left, e.clientY - r.top)); } held = null; };
stage.onpointercancel = e => { fingers.delete(e.pointerId); held = null; };

let parts = [];
const partOf = key => parts.find(p => p.keys.includes(key)) || (key?.startsWith('movement_') && key !== 'movement_holder' ? parts.find(p => p.no === 1) : null);
const pair = p => p.keys[0] === 'movement' ? LAYERS[idx.movement][1].filter(k => k.startsWith('movement_') && k !== 'movement_holder') : p.keys;
function links(p) {
  const L = [];
  if (p.step) L.push(el('a', { href: `${FILES}step/${p.step}`, textContent: 'STEP' })); if (p.dxf) L.push(el('a', { href: `${FILES}dxf/${p.dxf}`, textContent: 'DXF' }));
  return L;
}
function choose(key) {
  const p = key && partOf(key), box = $('#part'); viewer.key = ''; box.hidden = !p; viewer.dimmed = p ? new Set(pair(p)) : null; if (!p) return;
  $('h3', box).textContent = p.name; $('.mat', box).textContent = [p.material, p.qty > 1 && `${p.qty} pieces`].filter(Boolean).join(', ');
  $('dl', box).replaceChildren(...[['Made by', p.process], ['Finish', p.finish], ...p.dims].filter(d => d[1]).flatMap(([a, b]) => [el('dt', { textContent: a }), el('dd', { textContent: b })]));
  $('.links', box).replaceChildren(...links(p), ...(p.sheet ? [el('a', { href: `${FILES}growing-tree-specification.pdf#page=${p.sheet + 14}`, textContent: `Sheet ${p.sheet}` })] : []));
}
$('#unpick').onclick = () => choose(null);

fetch('assets/parts.json').then(r => r.json()).then(d => {
  parts = d;
  const list = $('#parts');
  const row = p => {
    const e = el('div', { className: 'item' }, el('i', { textContent: p.no }), el('span', { textContent: p.name + (p.qty > 1 ? ` (${p.qty})` : '') }), el('span', { className: 'm', textContent: [p.material, p.process].filter(Boolean).join('. ') }), el('div', {}, ...links(p)));
    if (p.keys.length) e.lastChild.prepend(el('button', { type: 'button', textContent: 'Show', ariaLabel: `Show ${p.name} on the watch`, onclick: () => { choose(p.keys[0] === 'movement' ? 'movement_plate' : p.keys[0]); $('[data-view=apart]').click(); $('#explore').scrollIntoView({ behavior: still.matches ? 'auto' : 'smooth' }); } }));
    e.words = `${p.no} ${p.name} ${p.material} ${p.process} ${p.finish}`.toLowerCase(); return e;
  };
  GROUPS.forEach(([name, test], i) => { const P = d.filter(p => test(p.no)); list.append(el('details', { open: i === 3 }, el('summary', {}, name, el('span', { textContent: `${P.length} parts` })), ...P.map(row))); });
  const all = $$('details', list), was = all.map(x => x.open);
  $('#find').oninput = e => { const q = e.target.value.trim().toLowerCase(); all.forEach((g, i) => { let n = 0; $$('.item', g).forEach(r => { r.hidden = !!q && !r.words.includes(q); r.style.display = r.hidden ? 'none' : ''; n += !r.hidden; }); g.style.display = n ? '' : 'none'; g.open = q ? true : was[i]; }); };
});

/* ---------- one loop ---------- */
const scenes = $$('.scene').map(e => ({ e, fn: SCENES[e.dataset.scene], name: e.dataset.scene }));
const phases = $$('#phases p'), cards = { mechanism: $$('#mechcards li'), making: $$('#makecards li') };
const sheets = $$('main > section'); let dayBright = false;
const onLight = e => !!e && (e.classList.contains('paper') || e.id === 'day' && dayBright);
let shown = null, last = 0, painted = '';
function frame(ms) {
  requestAnimationFrame(frame);
  const time = ms / 1000, dt = Math.min(.1, time - last); last = time;
  const vh = innerHeight, tall = innerWidth < 861 && innerWidth / vh < 1.05, c = { time, tall, explore: scenes.at(-1).e.getBoundingClientRect() };
  let S = null, seen = false, main = null;
  for (const s of scenes) {
    const r = s.e.getBoundingClientRect(), enter = clamp((vh - r.top) / vh); if (enter <= 0) break;
    const near = r.bottom > 0; seen ||= near; if (!near && !S && s !== scenes.at(-1)) { S = 'skip'; continue; }
    const p = r.height > vh * 1.2 ? clamp(-r.top / (r.height - vh)) : 0;
    if (near) { s.p = p; if (enter > .5) main = s; }
    if (s.name === 'explore' && near) held || relax(dt);
    const v = s.fn(p, c); S = !S || S === 'skip' || s.name === 'explore' || s.name === 'mechanism' ? v : blend(S, v, ease(enter));
  }
  $('#watch').style.visibility = seen ? '' : 'hidden';
  if (main) tell(main, c);
  $('#bar').classList.toggle('dark', onLight(sheets.find(e => { const r = e.getBoundingClientRect(); return r.top <= 28 && r.bottom > 28; })));
  if (!seen || !S || S === 'skip' || !viewer.rt) return;
  if (held) relax(dt);
  // ease towards where the page wants the camera, so a scroll wheel does not jerk the watch
  const jump = !shown || c.jumped !== undefined, k = still.matches || main?.name === 'explore' ? 1 : 1 - Math.exp(-dt * 8);
  shown = jump || Math.abs(S.h - shown.h) > 14 ? S : blend(shown, S, k);
  const bg = `rgb(${shown.bg.map(v => v.toFixed(1)).join()})`; if (bg !== painted) $('#sky').style.background = painted = bg;
  viewer.draw(shown);
}
function relax(dt) {
  if (E.run) { goal.h = goal.h >= 30 ? 6 : goal.h + dt * 24 / 14; if (goal.h >= 30) { goal.h -= 24; E.h -= 24; } $('#time').value = goal.h; }
  const k = still.matches ? 1 : 1 - Math.exp(-dt * 7);
  for (const n of ['h', 'yaw', 'pitch', 'zoom', 'apart', 'x', 'y', 'z']) E[n] = Math.abs(goal[n] - E[n]) < .002 ? goal[n] : mix(E[n], goal[n], n === 'h' && E.run ? 1 : k);
  $('#explore .intro').classList.toggle('away', goal.apart > 25 || goal.zoom < .8);
  $('#timeout').textContent = clock(goal.h); $('#apartout').textContent = `${Math.round(goal.apart)}%`;
}
let told = '';
function tell(s, c) {
  if (s.name === 'hero' && viewer.rt) { const h = local(), t = `It is ${clock(h)} where you are. The tree is ${Math.round(100 * grow(h))}% grown.`; if (t !== told) $('#now').textContent = told = t; }
  if (s.name === 'day') {
    const h = 6 + 24 * clamp((s.p - .03) / .94), g = Math.round(100 * grow(h)), [r, gg, b] = sky(h);
    $('#clock').textContent = clock(h); $('#grown').textContent = `${g}% grown, trunk raised ${(5 * grow(h)).toFixed(1)} mm`; curveTo(h);
    dayBright = .3 * r + .59 * gg + .11 * b > 118; s.e.style.setProperty('--dayink', dayBright ? '#16130f' : '#f6f2ea');
    let on = 0; phases.forEach((p, i) => { if (h >= +p.dataset.from - .01) on = i; }); phases.forEach((p, i) => p.classList.toggle('on', i === on));
  }
  const L = cards[s.name]; if (L) { const on = Math.min(L.length - 1, Math.floor(s.p * L.length)); L.forEach((li, i) => li.classList.toggle('on', i === on)); }
}

phases[0].classList.add('on'); Object.values(cards).forEach(L => L[0].classList.add('on')); curveTo(6);
addEventListener('resize', () => viewer.rt && viewer.resize());
requestAnimationFrame(frame);
const bar = $('#load i');
viewer.load('assets/model/', f => { bar.style.width = `${f * 100}%`; }).then(() => { $('#load').classList.add('done'); born = performance.now() / 1000; })
  .catch(e => { console.error(e); document.body.classList.add('no3d'); $('#now').textContent = 'The live 3D watch needs WebGL 2, which this browser does not offer. The film and photographs below show the same model.'; });
window.watch = { viewer, SCENES, E, goal };
