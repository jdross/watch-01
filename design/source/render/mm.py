# Stand-in for the bought-in Vaucher VMF 5501: a plain envelope from its published size, 30.00 x 2.60 mm.
# The detailed look used in the renders was redrawn from photographs and is not part of the open files.
from shapely.geometry import Point

D = lambda r, x=0, y=0: Point(x, y).buffer(r, quad_segs=90)
NMS = ('plate',)
M = lambda n, t, l, c, mat='Brass': dict(name='movement_' + n, title='VMF 5501 envelope: ' + t, mat=mat, proc='Bought', color=c, layers=l)
MV = [M('plate', 'body', [(D(15.), -1.85, 0.), (D(14.75), -2.60, -1.85), (D(.74).difference(D(.45)), 0., .35), (D(.445), -.1, .65)], '#b4b8be')]
PIV = {'rotor': (0, 0), 'balance': (0, 0)}
