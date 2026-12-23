// The words and lists on the page. Figures come from the specification, revision F.

// What the tree is set upon, in place before the first step.
export const GROUND = ['movement', 'plate', 'drive', 'cam', 'bridge', 'slide', 'roller'];
export const MAKING = [
  { layers: BOUGHS(), title: 'Fifteen moving pieces', text: 'Seven pairs of boughs and a single shoot at the crown, each finer than a sheet of card. They pass over one another like leaves in still air, and never touch.', how: 'Titanium, laser cut and gold coated, in nickel guide plates' },
  { layers: ['trunk'], title: 'The trunk', text: 'Strands of bark twist upward, cut deep enough to hold a shadow. It rises and falls with the boughs it carries.', how: '18k rose gold, engraved by hand' },
  { layers: ['roots'], title: 'Earth and roots', text: 'The roots are let into a black steel plate and welded from behind. The trunk rises from behind them, as if out of the ground.', how: '18k rose gold, engraved by hand' },
  { layers: ['ring', 'hands'], title: 'Ring and hands', text: 'The only words on the front sit at six o\u2019clock: L\u2019dor V\u2019dor. The hands are slim, and leave the stage to the tree.', how: 'Yellow gold letters inlaid in blackened silver, white gold hands' },
  { layers: ['case', 'back', 'bezel', 'glass'], title: 'Into the case, from the front', text: 'Everything enters through the front. The bezel screws down over it, and the joint is as fine as a hairline.', how: '316L steel, mirror polished by hand' },
];
function BOUGHS() { return [0, 1, 2, 3, 4, 5, 6, 7].map(k => `b${k}`); }

export const PHOTOS = [
  ['canopy.jpg', 2160, 1350, 'The canopy, late afternoon'], ['six-morning.jpg', 1080, 1350, 'Six in the morning'], ['midday.jpg', 1080, 1350, 'Midday'], ['six-evening.jpg', 1080, 1350, 'Six in the evening'],
  ['roots.jpg', 2160, 1350, 'The roots, and the name'], ['crown.jpg', 2160, 1350, 'The rope-edged crown'], ['drive.jpg', 2160, 1350, 'Beneath the trunk'], ['angle.jpg', 1080, 1350, 'Half past five, almost full'],
];

export const BUNDLES = [
  ['Specification', '81 pages with 67 drawing sheets, from tolerances to assembly and tests. PDF, in millimetres', 'ldor-vdor-specification.pdf'],
  ['Parts list', 'Every part with material, process, finish and drawing number. Excel', 'ldor-vdor-parts-list.xlsx'],
  ['CAD models', '68 part files in STEP, and the assembled watch without its movement', 'ldor-vdor-step.zip'],
  ['Flat profiles', 'Gears, boughs, plates and the cam groove in DXF, one layer for each height', 'ldor-vdor-dxf.zip'],
  ['3D-print model', 'The tree and its mechanism at eight times size, ready for a print service. STL', 'ldor-vdor-8x-print-files.zip'],
  ['Model source', 'The Python behind the geometry, collision checks, drawings and renders', 'ldor-vdor-source.zip'],
];

export const GROUPS = [
  ['Movement and drive', n => n < 200], ['Module frame, roots and ring', n => n >= 200 && n < 300], ['Slide, guides and pinions', n => n >= 300 && n < 400],
  ['Boughs and leaves', n => n >= 400 && n < 500], ['Hands', n => n >= 500 && n < 600], ['Case, glass and crown', n => n >= 600],
];

export const LICENCE = 'The design is free to use, change, make and sell under CERN-OHL-P 2.0, and the site code under MIT, both without warranty. The Sellita movement is not included.';
