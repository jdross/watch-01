// How every part moves, taken from the design's own geometry (design/source/geo.py, check.py).
// Units are millimetres and degrees. Hours run from 6 (06:00) to 30 (06:00 the next day).

export const LIFT = 5, MODULE = .08, Z0 = 8, XP = 1.415, YP = -2.6;

const smooth = x => (x = Math.min(1, Math.max(0, x)), x * x * (3 - 2 * x));

/** Share of full growth: 0 at 06:00, 1 from 18:00 to 21:00, back to 0 at 06:00. */
export const grow = h => h < 18 ? smooth((h - 6) / 12) : h < 21 ? 1 : 1 - smooth((h - 21) / 9);

/** Clock time (0 to 24) to the 6..30 day the mechanism uses. */
export const dayHour = c => c < 6 ? c + 24 : c;

export const clock = h => {
  const m = Math.floor(((h % 24) * 60) + 1e-4);
  return `${String(Math.floor(m / 60) % 24).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`;
};

// Boughs: internal teeth, arc centre height, pinion teeth.
const BOUGH = {};
for (const [k, N, y0, z] of [[5, 144, -3.7, 15], [4, 198, -3.3, 14], [3, 282, -3.1, 13], [2, 448, -3, 12], [1, 1077, -3, 11]]) {
  const R = MODULE * N / 2, D = R - MODULE * z / 2, dy = YP - y0;
  BOUGH[k] = { y0, x: XP + Math.sqrt(D * D - dy * dy), turn: LIFT * z / Z0 / R * 180 / Math.PI };
}
export const ROTOR = [-6.2058, 4.1930];           // the pivot of the rotor, which hangs with its words upright at 0
const BALANCE = [-6.1721, -8.3550];

/** [angle in degrees, pivot x, pivot y, shift y] for a motion group. */
export function pose(group, h, seconds, rotor) {
  const u = LIFT * (1 - grow(h));
  switch (group) {
    case 'rotor': return [rotor, ...ROTOR, 0];
    case 'balance': return [135 * Math.sin(2 * Math.PI * 1.6 * seconds), ...BALANCE, 0];
    case 'carriage': return [0, 0, 0, -u];
    case 'shoot': return [0, 0, 0, -2 * u];
    case 'pinion1': return [u / (MODULE * Z0 / 2) * 180 / Math.PI, XP, YP, -u];
    case 'pinion-1': return [-u / (MODULE * Z0 / 2) * 180 / Math.PI, -XP, YP, -u];
    case 'cam': return [-15 * (h - 18), 0, 0, 0];
    case 'hour': return [-30 * (h - 18), 0, 0, 0];
    case 'minute': return [-360 * (h - 18), 0, 0, 0];
    case 'reduction': return [30 * (h - 18) * 28 / 42, 0, 2.8, 0];
  }
  const b = /^bough,(\d),(-?1)$/.exec(group);
  if (!b) return [0, 0, 0, 0];
  const a = BOUGH[b[1]], m = +b[2];
  return [a.turn * u / LIFT * m, m * a.x, a.y0, -u];
}

/** Assembly layers from the back of the watch to the glass: [id, parts, distance when taken apart]. */
export const LAYERS = [
  ['back', ['case_back', 'back_crystal', 'back_screw', 'back_gasket'], -42],
  ['case', ['case', 'crown'], -34],
  ['movement', ['plate', 'bridges', 'engraving', 'wheels', 'balance', 'steel', 'chatons', 'jewels', 'rotor', 'rotor_engraving', 'hub'].map(k => `movement_${k}`).concat('movement_holder', 'holder_screw'), -20],
  ['drive', ['hour_bell', 'minute_arbor'], -13],
  ['plate', ['module_plate', 'locating_pin', 'reduction_wheel', 'reduction_stud', 'support_low'], -8.5],
  ['cam', ['cam_wheel', 'sun', 'moon', 'stars'], -5],
  ['bridge', ['tree_bridge', 'center_tube', 'support_high', 'signature'], 1],
  ['slide', ['slide', 'carriage_screw', 'arbor_right', 'arbor_left', 'pinion_0_right', 'pinion_0_left'], 7],
  ['roller', ['cam_roller', 'cam_roller_pin'], 7],
  ...[0, 1, 2, 3, 4, 5].map(k => [`b${k}`, [`guide_${k}`, `pinion_${k + 1}_right`, `pinion_${k + 1}_left`, ...(k ? [`bough_${k}_right`, `bough_${k}_left`] : ['shoot'])], 10 + 3.8 * k]),
  ['trunk', ['trunk'], 32],
  ['roots', ['spacer_ring', 'earth_plate', 'roots', 'module_screw'], 36],
  ['ring', ['base_ring', 'motto'], 41],
  ['hands', ['hour_hand', 'minute_hand'], 45],
  ['bezel', ['bezel', 'bezel_gasket'], 48],
  ['glass', ['crystal', 'crystal_gasket'], 54],
];
export const LAYER_INDEX = Object.fromEntries(LAYERS.map(([id], i) => [id, i]));
export const LAYER_OF = Object.fromEntries(LAYERS.flatMap(([, parts], i) => parts.map(p => [p, i])));
