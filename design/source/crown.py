"""Crown 610: a full, rounded twisted-rope edge, a smooth rounded shoulder, a groove and a raised, slightly domed center. Axis along x at y = 0, z = CY."""
import math
import numpy as np
CY=-1.20; N=30; X0,X1=20.01,20.95; RM=2.75; TW=1.5      # strands, rope band from x to x, largest radius, twist across the band in strands
def rc(t): return RM-.34*abs(2*t-1)**2.2                  # rounded rope section, t = 0 to 1 across the band
def rad(t,a): u=(a*N/(2*math.pi)-TW*t)%1; return rc(t)-.15*(1-math.sqrt(max(0,1-(2*u-1)**2*.97)))   # each strand is a round ridge
def ring(t,per=6):
    A=[2*math.pi*(i/per+TW*t)/N for i in range(N*per)]; return [(SC*rad(t,a)*math.cos(a),CY+SC*rad(t,a)*math.sin(a)) for a in A]
BODY=[(19.770, 0), (19.770, 1.95), (19.950, 2.05), (20.010, 2.25), (20.950, 2.25), (20.950, 2.42), (21.048, 2.409), (21.140, 2.377), (21.219, 2.326), (21.279, 2.26), (21.317, 2.183), (21.330, 2.111), (21.330, 2.02), (21.220, 1.98), (21.220, 1.84), (21.500, 1.84), (21.590, 1.8), (21.640, 1.7), (21.686, 1.3), (21.723, 0.85), (21.744, 0.4), (21.750, 0)]   # x, radius: collar, core, rounded shoulder, groove, raised center
SC=.84; BODY=[(x,r*SC) for x,r in BODY]      # 4.6 mm across, so that it stays above the case back
CAP=14   # first point of the raised center
def partdown(FR):
    T=[0,.12,.3,.5,.7,.88,1]; s='partdown 2\npart "Crown and stem" {\n  material "18k rose gold" (density: 15 g/cm3)\n  color "#dda184"\n  made by turn then mill\n  // The body: collar, shoulder, groove and raised center\n'
    s+=f"  sketch half on xz {{ half = polygon([{', '.join(f'[{x:.3f}, {CY+r:.3f}]' for x,r in BODY)}]) }}\n  disc = revolve(half, axis: x, at: {CY})\n  // The twisted rope edge\n"
    for i,t in enumerate(T): s+=f"  sketch rope_{i} on yz({X0+(X1-X0)*t:.3f}) {{ outline = polygon([{', '.join(f'[{y:.4f}, {z:.4f}]' for y,z in ring(t))}]) }}\n"
    s+=f"  rope = loft([{', '.join(f'rope_{i}' for i in range(len(T)))}])\n  sketch stem_plan on yz(12.9) {{ stem = circle(r: 0.45, center: [0, {CY}]) }}\n  stem = extrude(stem_plan, 7.1)\n"
    return s+FR+'}\n'
