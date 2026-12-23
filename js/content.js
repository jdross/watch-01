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
  ['Every part', 'One zip with all the part files: STEP, DXF, STL, the parts list and the model source. 24 MB', 'ldor-vdor-parts.zip'],
  ['The specification', 'One PDF with every drawing, tolerance, assembly step and test. 4 MB', 'ldor-vdor-specification.pdf'],
];

export const LICENCE = 'The design is free to use, change, make and sell under CERN-OHL-P 2.0, and the site code under MIT, both without warranty. The Sellita movement is not included.';
