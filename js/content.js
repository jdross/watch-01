// The words and lists on the page. Figures come from the specification, revision F.

export const MAKING = [
  { layers: ['movement'], title: 'First, the movement', text: 'A Swiss automatic, the Sellita SW300-1, 3.6 mm thick and beating 28,800 times an hour. It keeps the time. Everything above it keeps the tree.', how: 'Holder: milled and turned brass, black rhodium' },
  { layers: ['plate', 'drive'], title: 'The module plate', text: 'The ground the tree is planted in. It takes the place of the dial, and the first wheel of the drive turns on a stud fixed to it.', how: 'Milled brass, 0.45 mm thick' },
  { layers: ['cam'], title: 'The 24-hour cam', text: 'A whole day, written as one closed groove 0.62 mm wide. Its walls are left bare and polished, so the roller glides.', how: 'Beryllium copper, groove polished to Ra 0.1' },
  { layers: ['bridge'], title: 'The tree bridge', text: 'The backbone of the module. It carries the slideway and the two fixed racks.', how: 'Milled brass, slot and racks cut by wire erosion' },
  { layers: ['slide', 'roller'], title: 'Slide, arbors and roller', text: 'The slide wings are 0.12 mm thick. Two arbors stand in it, flattened on one side so that every pinion turns with them.', how: 'Hardened steel arbors on 0.12 mm pivots, ruby roller' },
  { layers: BOUGHS(), title: 'Fifteen moving pieces', text: 'Seven pairs of boughs and a center shoot, 0.12 mm thick, carry 254 leaves. The layers clear each other by 0.07 mm.', how: 'Titanium, laser cut and gold coated, in nickel guide plates' },
  { layers: ['trunk'], title: 'The trunk', text: 'Twisting strands of bark, up to 0.15 mm in relief. It rises and falls with the boughs it carries.', how: '18k rose gold, engraved by hand' },
  { layers: ['roots'], title: 'Earth and roots', text: 'The roots are let into a black steel plate and welded from behind. The trunk slides 0.05 mm behind them.', how: '18k rose gold, engraved by hand' },
  { layers: ['ring', 'hands'], title: 'Ring and hands', text: 'The only words on the front sit at six o\u2019clock: L\u2019dor V\u2019dor. The hands are slim, and leave the stage to the tree.', how: 'Yellow gold letters inlaid in blackened silver, white gold hands' },
  { layers: ['case', 'bezel', 'glass'], title: 'Into the case, from the front', text: 'Everything enters through the front. The bezel screws down over it, and the joint is drawn as fine as a hairline.', how: '316L steel, mirror polished by hand' },
  { layers: ['back'], title: 'The back', text: 'Six screws, sunk below the surface. Around the window, where only the wearer knows them, the same words in Hebrew: \u05dc\u05d3\u05d5\u05e8 \u05d5\u05d3\u05d5\u05e8.', how: '316L steel, engraved on five axes, smoked sapphire' },
];
function BOUGHS() { return [0, 1, 2, 3, 4, 5, 6, 7].map(k => `b${k}`); }

// front to back; the figures add up to 9.40
export const HEIGHTS = [
  ['Front glass', .90, '#c9ced1', '#191714'], ['Hands and gaps', .59, '#f7f5f0', '#191714'], ['Tree and its drive', 3.36, '#c9835c', '#1c0f07'],
  ['Movement', 3.60, '#2a2826', '#f3f0ea'], ['Rotor gap', .37, '#f7f5f0', '#191714'], ['Back glass', .58, '#8b9196', '#0d0c0b'],
];

export const PHOTOS = [
  ['canopy.jpg', 2160, 1350, 'The canopy, late afternoon'], ['six-morning.jpg', 1080, 1350, 'Six in the morning'], ['midday.jpg', 1080, 1350, 'Midday'], ['six-evening.jpg', 1080, 1350, 'Six in the evening'],
  ['roots.jpg', 2160, 1350, 'The roots, and the name'], ['crown.jpg', 2160, 1350, 'The rope-edged crown'], ['drive.jpg', 2160, 1350, 'Beneath the trunk'],
  ['back.jpg', 2160, 1350, 'The same words, in Hebrew'], ['angle.jpg', 1080, 1350, 'Half past five, almost full'],
];

export const BUNDLES = [
  ['Specification', '81 pages with 67 drawing sheets, from tolerances to assembly and tests. PDF, in millimetres', 'growing-tree-specification.pdf'],
  ['Parts list', 'Every part with material, process, finish and drawing number. Excel', 'growing-tree-parts-list.xlsx'],
  ['CAD models', '68 part files in STEP, and the assembled watch without its movement', 'growing-tree-step.zip'],
  ['Flat profiles', 'Gears, boughs, plates and the cam groove in DXF, one layer for each height', 'growing-tree-dxf.zip'],
  ['3D-print model', 'The tree and its mechanism at eight times size, ready for a print service. STL', 'growing-tree-8x-print-files.zip'],
  ['Model source', 'The Python behind the geometry, collision checks, drawings and renders', 'growing-tree-source.zip'],
];

export const GROUPS = [
  ['Movement and drive', n => n < 200], ['Module frame, roots and ring', n => n >= 200 && n < 300], ['Slide, guides and pinions', n => n >= 300 && n < 400],
  ['Boughs and leaves', n => n >= 400 && n < 500], ['Hands', n => n >= 500 && n < 600], ['Case, glass and crown', n => n >= 600],
];

export const LICENCE = 'L\u2019dor V\u2019dor is a design and has not yet been built. Section 8 of the specification lists what a prototype still has to prove. The design is free to use, change, make and sell under CERN-OHL-P 2.0, and the site code under MIT, both without warranty. The Sellita movement is not included.';
