# Stand-in for the bought-in Sellita SW300-1: a plain envelope from its published dimensions.
# The detailed look used in the renders was redrawn from Sellita's documents and is not part of the open files.
import math
from shapely.geometry import Point, box

D = lambda r, x=0, y=0: Point(x, y).buffer(r, quad_segs=90)
FEET = [(11.60, 3.78), (-11.60, -3.78)]
holes = D(.39, *FEET[0]).union(D(.39, *FEET[1]))
NMS = ('plate', 'rotor_weight')
M = lambda n, t, l, c, mat='Brass': dict(name='movement_' + n, title='SW300-1 envelope: ' + t, mat=mat, proc='Bought', color=c, layers=l)
MV = [M('plate', 'body', [(D(12.8).difference(holes), -.80, 0.), (D(13.1), -1.10, -.80), (D(12.8), -2.95, -1.10), (D(.74).difference(D(.45)), 0., .35), (D(.445), -.1, .65)], '#b4b8be'),
      M('rotor_weight', 'rotor', [(D(12.65).intersection(box(-14, -14, 14, -.4)).union(D(6.45)), -3.60, -3.0)], '#4c4f55')]
PIV = {'rotor': (0, 0), 'balance': (0, 0)}
