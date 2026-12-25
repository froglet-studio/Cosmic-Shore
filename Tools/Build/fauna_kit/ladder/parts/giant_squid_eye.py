"""GiantSquidEye: one of the Giant Squid's two great eyes: a globe with an iris ring and a lens at its pole.

THE REAL ANIMAL: the giant squid has the largest eyes of any animal, up to 27 cm across, set one on each side of the
head; they see the glow of a sperm whale's wake far off in the dark (Nilsson et al. 2012, Current Biology 22:683).
THE HYPERSEA'S (exaggerated): a closed globe of eight meridian staves and skin, nearly as wide as the head; the colony
sets it on the head's flank, its crystal at the outer pole, so the globe stands out from the head in every view. An
iris ring of plates circles the pole and a broad lens plate lies just behind the crystal.
"""
import math

from _env import K, member, staves, skin

N = 4
R = 13.0                      # the globe's radius at scale 1
CZ = 2.6 - R                  # its centre, along its own axis
prisms, membranes, extra = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, CZ], [0, 0, CZ - R + 0.4]], girth=(0.9, 0.7), design="core", step=3.0,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
GLOBE = [(R * math.sin(math.radians(t)), CZ + R * math.cos(math.radians(t))) for t in (5, 30, 55, 80, 105, 130, 155, 177)]
SHAPES = [(0.0, GLOBE, [0.36]), (45.0, GLOBE, [])]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 3.2, 3.2), design="rib", girth=(0.4, 0.4), step=3.0,
              sway={"dir": "radial", "amp": 0.4, "waves": 0.3})
skin(N, SHAPES, membranes, across=2)
glint = {"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3}
ZI = -2.4                     # the iris and lens plane, just behind the crystal's back face
RI = math.sqrt(R * R - (ZI - CZ) ** 2) * 0.62
for k, a in enumerate(K.angles(N, phase=0.0)):
    arc = [K.polar(0.0, a, ZI)] + [K.polar(RI, a + math.radians(90.0 * i / 6), ZI) for i in range(7)]
    extra.append(K.grown(f"Iris{k}", "Keel", arc, girth=(0.5, 0.5), design="rib", step=1.6, sway=glint))
    at, axis = K.along(extra[-1], 0.75)
    prisms.append({"name": f"Ring{k}", "spindle": f"Iris{k}", "kind": "health", "at": at, "size": [0.6, 2.2, 3.0], "axis": axis})
prisms.append({"name": "Lens", "spindle": "Keel", "kind": "health", "at": [0, 0, -5.0], "size": [7.0, 7.0, 0.8], "axis": [0, 0, 1]})

PART = member("GiantSquidEye", N, [keel] + wall + extra, prisms, membranes,
              premise="One of the Giant Squid's two great eyes: a globe as wide as the head, an iris ring and a lens.",
              feel="It sees the faintest glow.", rear=2 * R - 2.6)
