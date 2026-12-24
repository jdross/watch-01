"""Builds assets/parts.json: the catalogue the site shows, from the parts list and the critical dimensions.
usage: python3 tools/make-parts.py design/ldor-vdor-parts-list.xlsx design/source"""
import json, os, re, sys
import openpyxl
xlsx, src = sys.argv[1:3]
sys.path.insert(0, src)
from spec_data import TOL
rows = list(openpyxl.load_workbook(xlsx)['Parts list'].iter_rows(min_row=2, values_only=True))
out = []
for no, name, qty, mat, zh, proc, finish, sheet, dxf, step, *_ in rows:
    f = lambda v: None if not v or v in ('-', 'STEP only') else v
    dxf, step = f(dxf), f(step)
    stem = re.sub(r'^\d+_|\.\w+$', '', step or dxf or '') or {1: 'movement', 610: 'crown'}.get(no, '')
    keys = [stem + s for s in ('_right', '_left')] if re.match(r'pinion_\d$|arbor$', stem) else [stem] if stem else []
    if str(mat).startswith('Bought'): mat, proc, finish = '', 'Bought', ''
    # the engraving is on parts that come with the movement
    keys = {620: ['movement_engraving', 'movement_bridges'], 621: ['movement_rotor_engraving', 'movement_rotor', 'movement_hub']}.get(no, keys)
    if no == 202: keys.append('signature')
    if no in (620, 621): mat = {620: 'Bright silver-colored relief', 621: 'Rose gold relief'}[no]; proc = 'Engraved by hand'
    out.append(dict(no=no, name=name, qty=qty, material=mat or '', process=proc or '', finish=finish or '', sheet=sheet if sheet not in ('-', None) else '', dxf=dxf, step=step, keys=keys,
                    dims=[t[:2] for t in TOL.get(stem, [])][:4]))
json.dump(out, open('assets/parts.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'parts')
