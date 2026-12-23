// The words and lists on the page. Figures come from the specification, revision F.

export const MAKING = [
  { layers: ['movement'], title: 'Start with a proven movement', text: 'A Sellita SW300-1 automatic, 3.6 mm thick and beating at 28,800 an hour, sits in a brass holder. The tree is a module added on top, so the timekeeping stays standard and serviceable.', how: 'Holder: milled and turned brass, black rhodium' },
  { layers: ['plate', 'drive'], title: 'The module plate', text: 'It locates on the holes meant for a dial, so the movement needs no new ones. The reduction wheel sits on a fixed stud.', how: 'Milled brass, 0.45 mm thick' },
  { layers: ['cam'], title: 'The 24-hour cam', text: 'The whole growth program is one closed groove, 0.62 mm wide. Its walls stay bare and polished for the roller.', how: 'Beryllium copper, groove polished to Ra 0.1' },
  { layers: ['bridge'], title: 'The tree bridge', text: 'The backbone of the module. It carries the slideway and the two fixed racks.', how: 'Milled brass, slot and racks cut by wire erosion' },
  { layers: ['slide', 'roller'], title: 'Slide, arbors and roller', text: 'The slide wings are 0.12 mm thick. Two arbors stand in it, flattened on one side so that every pinion turns with them.', how: 'Hardened steel arbors on 0.12 mm pivots, ruby roller' },
  { layers: BOUGHS(), title: 'Fifteen moving pieces, eight layers', text: 'Seven pairs of boughs and a center shoot, 0.12 mm thick, with 254 leaves between them. Each layer has its own guide plate, 0.19 mm deep. The layers clear each other by 0.07 mm.', how: 'Titanium, cut by femtosecond laser and gold coated. Guide plates grown in nickel by UV-LIGA' },
  { layers: ['trunk'], title: 'The trunk', text: 'Twisting strands of bark, up to 0.15 mm in relief. It is the front plate of the carriage and travels with it.', how: '18k rose gold, engraved by hand' },
  { layers: ['roots'], title: 'Earth and roots', text: 'The roots are let into a black steel plate and welded from behind. The trunk slides 0.05 mm behind them.', how: '18k rose gold, engraved by hand' },
  { layers: ['ring', 'hands'], title: 'Ring and hands', text: 'The ring carries the only lettering on the front, L\u2019dor v\u2019dor: from generation to generation. The hands are slim so the tree stays in view.', how: 'Yellow gold letters inlaid in blackened silver, white gold hands' },
  { layers: ['case', 'bezel', 'glass'], title: 'Into the case, from the front', text: 'The finished module drops in through the front, and the bezel screws down over it. The joint is meant to show only as a hairline.', how: '316L steel, mirror polished by hand' },
  { layers: ['back'], title: 'The back', text: 'Six screws, sunk below the surface. The same words are engraved around the window in Hebrew: \u05dc\u05d3\u05d5\u05e8 \u05d5\u05d3\u05d5\u05e8.', how: '316L steel, engraved on five axes, smoked sapphire' },
];
function BOUGHS() { return [0, 1, 2, 3, 4, 5, 6, 7].map(k => `b${k}`); }

// front to back; the figures add up to 9.40
export const HEIGHTS = [
  ['Front glass', .90, '#c9ced1', '#191714'], ['Hands and gaps', .59, '#f7f5f0', '#191714'], ['Tree and its drive', 3.36, '#c9835c', '#1c0f07'],
  ['Movement', 3.60, '#2a2826', '#f3f0ea'], ['Rotor gap', .37, '#f7f5f0', '#191714'], ['Back glass', .58, '#8b9196', '#0d0c0b'],
];

export const PHOTOS = [
  ['canopy.jpg', 2160, 1350, 'The canopy, late afternoon'], ['six-morning.jpg', 1080, 1350, 'Six in the morning'], ['midday.jpg', 1080, 1350, 'Midday'], ['six-evening.jpg', 1080, 1350, 'Six in the evening'],
  ['roots.jpg', 2160, 1350, 'Roots, and the lettering at six'], ['crown.jpg', 2160, 1350, 'The rope-edged crown'], ['drive.jpg', 2160, 1350, 'With the trunk lifted off'],
  ['back.jpg', 2160, 1350, 'The back, with Hebrew lettering'], ['angle.jpg', 1080, 1350, 'Half past five, almost full'],
];

export const BUNDLES = [
  ['Specification', '81 pages. How it works, tolerances, assembly, tests, open values and 67 drawing sheets. PDF', 'growing-tree-specification.pdf'],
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

export const LICENCE = 'Use, change, make and sell the design under CERN-OHL-P 2.0. The site code is MIT. Keep the notices. There is no warranty, and the Sellita movement is not included.';
