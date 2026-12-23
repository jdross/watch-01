"""Copies an assembly STEP file without the bought-in movement and clamps, which are not ours to publish.
usage: python3 tools/strip-movement.py full.step out.step"""
import re, sys
src, out = sys.argv[1:3]
text = open(src).read()
head, rest = text.split('DATA;', 1); body, tail = rest.split('ENDSEC;', 1)
ent = {int(m[1]): m[2] for m in re.finditer(r"#(\d+)\s*=\s*((?:'(?:[^']|'')*'|[^;'])*);", body)}
refs = {k: [int(x) for x in re.findall(r'#(\d+)', re.sub(r"'(?:[^']|'')*'", '', v))] for k, v in ent.items()}
kind = lambda k: re.match(r'\(?\s*([A-Z_0-9]*)', ent[k])[1]
back = {}
for k, r in refs.items():
    for x in r: back.setdefault(x, []).append(k)

bad = {k for k, v in ent.items() if v.startswith('PRODUCT(') and 'Sellita' in v}
names = [ent[k].split("'")[1] for k in bad]
# climb from the product to its definitions, shapes and placements, but never into the assembly itself
dead, todo = set(bad), list(bad)
CLIMB = {'PRODUCT_DEFINITION_FORMATION', 'PRODUCT_DEFINITION', 'PRODUCT_DEFINITION_SHAPE', 'SHAPE_DEFINITION_REPRESENTATION', 'NEXT_ASSEMBLY_USAGE_OCCURRENCE',
         'CONTEXT_DEPENDENT_SHAPE_REPRESENTATION', 'PRODUCT_RELATED_PRODUCT_CATEGORY'}
SHAPES = ('ADVANCED_BREP_SHAPE_REPRESENTATION', 'SHAPE_REPRESENTATION')
def kill(k):
    if k not in dead: dead.add(k); todo.append(k)
while todo:
    x = todo.pop()
    for k in back.get(x, []):
        if kind(k) == 'NEXT_ASSEMBLY_USAGE_OCCURRENCE' and refs[k][0] == x: kill(refs[k][1])   # bodies inside a removed part
        if kind(k) in CLIMB: kill(k)
    if kind(x) == 'PRODUCT_DEFINITION': [kill(r) for r in refs[x] if kind(r).startswith('PRODUCT_DEFINITION_FORMATION')]
    if kind(x).startswith('PRODUCT_DEFINITION_FORMATION'): [kill(r) for r in refs[x] if kind(r) == 'PRODUCT']
    if kind(x) == 'SHAPE_DEFINITION_REPRESENTATION': [kill(r) for r in refs[x] if kind(r) in SHAPES]
    if kind(x) == 'CONTEXT_DEPENDENT_SHAPE_REPRESENTATION': kill(refs[x][0])
    if kind(x) in SHAPES: [kill(r) for r in refs[x] if 'SOLID' in kind(r)]
changed = True
while changed:                                              # anything that needs a removed entity goes too, except shared lists
    changed = False
    for k in list(dead):
        for b in back.get(k, []):
            if b not in dead and 'ASSEMBLY' not in kind(b) and kind(b) not in ('MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION', 'PRESENTATION_LAYER_ASSIGNMENT'): dead.add(b); changed = True
for k in ent:                                               # colour lists that only held removed solids
    if kind(k) == 'MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION' and all(r in dead for r in refs[k] if kind(r) == 'STYLED_ITEM'): dead.add(k)
roots = [k for k in ent if k not in back and k not in dead]
keep, todo = set(roots), list(roots)
while todo:
    for r in refs[todo.pop()]:
        if r not in keep and r not in dead: keep.add(r); todo.append(r)
lines = []
for k in sorted(keep):
    v = ent[k]
    if any(r in dead for r in refs[k]):                     # shared lists lose the removed members
        for r in refs[k]:
            if r in dead: v = re.sub(rf'#{r}\b,?', '', v)
        v = v.replace(',)', ')')
    lines.append(f'#{k}={v};\n')
open(out, 'w').write(head + 'DATA;\n' + ''.join(lines) + 'ENDSEC;' + tail)
print('removed', names, len(ent), '->', len(keep), 'entities')
left = {k for k in keep if any(r not in keep for r in refs[k] if r not in dead)}
print('dangling', len(left))
