// The words and lists on the page. Figures come from the specification, revision J.

// What the tree is set upon, in place before the first step.
export const GROUND = ['movement', 'plate', 'drive', 'cam', 'bridge', 'slide', 'roller'];
export const MAKING = [
  { layers: BOUGHS(), title: 'The boughs', text: 'Crafted from titanium and gold, each one thinner than a playing card. Layered together, they move as one tree.' },
  { layers: ['trunk'], title: 'The trunk', text: 'Rose gold, engraved by hand. As it rises, every bough rises with it.' },
  { layers: ['roots'], title: 'The roots', text: 'Carved from the same gold. Everything above them moves. They hold steady.' },
  { layers: ['ring', 'hands'], title: 'The hands', text: 'Two slim lines of white gold to tell the time.' },
  { layers: ['case', 'back', 'bezel', 'glass'], title: 'The case', text: 'Rose gold, polished by hand into a single soft curve.' },
];
function BOUGHS() { return [0, 1, 2, 3, 4, 5].map(k => `b${k}`); }

export const PHOTOS = [
  ['canopy', 2160, 1350, 'The canopy, late afternoon'], ['six-morning', 1080, 1350, 'Six in the morning'], ['midday', 1080, 1350, 'Midday'], ['six-evening', 1080, 1350, 'Six in the evening'],
  ['roots', 2160, 1350, 'The roots, and the name'], ['crown', 2160, 1350, 'The rope-edged crown'], ['drive', 2160, 1350, 'Beneath the trunk'], ['angle', 1080, 1350, 'Half past five, almost full'], ['back', 1080, 1350, 'The reverse'], ['name', 2160, 1350, 'The winder'], ['weave', 2160, 1350, 'The weave'],
];

export const BUNDLES = [
  ['Every part', 'One zip with all the part files: STEP, DXF, STL, the parts list and the model source. 43 MB', 'ldor-vdor-parts.zip'],
  ['The STL files', 'One zip for 3D printing the mechanism at six times size, with the assembly guide. 4 MB', 'https://www.fortheboys.com/ldor-vdor/files/ldor-vdor-6x-print-files.zip'],
  ['The specification', 'One PDF with every drawing, tolerance, assembly step and test. 11 MB', 'ldor-vdor-specification.pdf'],
];

export const LICENCE = 'The design is free to use, change, make and sell under CERN-OHL-P 2.0, and the site code under MIT, both without warranty. The Vaucher movement is not included.';
