"""AnkylosaurDome: one segment of the ankylosaur's armoured dome: a low, wide barrel of rib staves (an ellipse twice as
wide as it is deep), skinned, its two broad faces paved with osteoderm plates.

THE REAL ANIMAL: an ankylosaurid's body is wide and low, its back a continuous shield of osteoderms (bony plates set
in the skin) in transverse bands, the plates keeled; the trunk is broader than it is tall (Arbour and Currie 2016,
J. Syst. Palaeontol. 14:385; Scheyer and Sander 2004, J. Vertebr. Paleontol. 24:874: osteoderm histology).
THE HYPERSEA'S: with no up, the shield is on both broad faces: a lens, wide across (x) and thin (y). Each segment is
one transverse band; the colony scales them by place so the bands swell to a dome in the middle and taper at the ends.
Plates sit on the four face staves; the rim staves (x) carry none, so the flank spikes can root there.
"""
from _env import K, member, staves, skin, math

N = 2
A, B = 26.0, 12.0          # the band's half-width across (x) and half-depth (y) at its widest (chosen: a lens 2.6:1)


def ell(deg):
    """The ellipse's radius at polar angle deg (0 = +x)."""
    t = math.radians(deg)
    return A * B / math.sqrt((B * math.cos(t)) ** 2 + (A * math.sin(t)) ** 2)


prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -6.0], [0, 0, -13.0], [0, 0, -20.0]], girth=(0.9, 0.7), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
PROFILE = [(0.0, 2.2), (0.6, 1.2), (0.97, -3.5), (1.0, -10.0), (0.9, -15.0), (0.72, -19.6)]      # share of the ellipse radius, z
SHAPES = []
for off, plates in ((0.0, [0.49, 0.68]), (45.0, [0.52]), (90.0, []), (135.0, [0.52])):
    r = ell(90.0 + off)
    SHAPES.append((off, [(max(1.0, f * r), z) for f, z in PROFILE], plates))
wall = staves(N, "Keel", SHAPES, prisms, plate=(5.0, 1.0, 4.6), design="rib", girth=(0.4, 0.24), step=2.0,
              sway={"dir": "radial", "amp": 0.5, "waves": 0.3})
skin(N, SHAPES, membranes, across=3)

PART = member("AnkylosaurDome", N, [keel] + wall, prisms, membranes,
              premise="A band of the ankylosaur's dome: a low wide lens of ribs paved with bony plates.",
              feel="A shield that barely moves.", rear=19.0, nest=8.0)
