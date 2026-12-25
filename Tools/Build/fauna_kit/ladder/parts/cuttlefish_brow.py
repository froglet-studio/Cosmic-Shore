"""CuttlefishBrow: the Lantern Cuttle's neck and crown-bearer: a short broad barrel set into the shield's collar, and
on each side a great lens with the W-shaped slit a cuttlefish is known by.

THE REAL ANIMAL (Sepia officinalis): the head is short and broad, nearly as wide as the mantle's collar, with a large
eye high on each side whose pupil closes to a W in bright light (Mathger, Hanlon et al. 2013, Vision Res.; the W
pupil is the textbook mark of Sepia, from memory, not looked up). The eight arms and two tentacles ring the mouth at
its front.
THE HYPERSEA'S (exaggerated): the lenses stand out past the neck's sides in the icon plane, rings as wide as the neck
is long, each crossed by a bold W; they are the creature's lanterns. Prisms behind the crystal ride the staves and
the lens rims.
"""
import math

from _env import K, member, staves, skin

N = 2
L = 34.0
prisms, membranes, extra = [], [], []
keel = K.grown("Keel", None, [[0, 0, 0.0], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -L]], girth=(0.9, 0.7), design="core", step=4.5,
               sway={"dir": [0, 1, 0], "amp": 0.6, "waves": 0.3})
SHAPES = [
    (-90.0, [(1.0, 0.0), (15.0, -1.5), (19.0, -9.0), (20.0, -18.0), (16.0, -27.0), (11.0, -L)], []),     # the flank, in the icon plane
    (-45.0, [(1.0, 0.0), (11.0, -1.5), (13.5, -9.0), (14.0, -18.0), (11.5, -27.0), (8.5, -L)], []),
    (45.0, [(1.0, 0.0), (11.0, -1.5), (13.5, -9.0), (14.0, -18.0), (11.5, -27.0), (8.5, -L)], []),
    (0.0, [(1.0, 0.0), (7.0, -1.5), (9.0, -9.0), (9.6, -18.0), (8.4, -27.0), (7.0, -L)], []),              # the face
]
wall = staves(N, "Keel", SHAPES, prisms, design="vein", girth=(0.5, 0.3), step=4.0, sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
skin(N, SHAPES, membranes, across=2)
R, CX, CZ = 10.5, 29.0, -15.5          # each lens: radius, how far out its centre stands, and how deep
glint = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.3}
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    flank = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(flank, 0.45)[0])
    th0 = math.atan2(z0 - CZ, r0 - CX)
    ring = [P(CX + R * math.cos(th0 + 2 * math.pi * i / 16), CZ + R * math.sin(th0 + 2 * math.pi * i / 16)) for i in range(17)]
    ring[0] = P(r0, z0)
    ring[-1] = P(r0, z0 - 0.3)
    lens = K.grown(f"Lens{k}", flank["name"], ring, girth=(1.1, 1.1), design="spar", step=2.4, sway=glint)
    # the W slit, across the lens along the travel axis
    w0 = (CX - 0.5 * R, CZ + 0.8 * R)
    wpts = [(CX - 0.5 * R, CZ + 0.8 * R), (CX + 2.6, CZ + 0.45 * R), (CX - 1.0, CZ + 0.1), (CX + 2.6, CZ - 0.45 * R), (CX - 0.5 * R, CZ - 0.8 * R)]
    # start the slit on the rim: the rim point nearest w0
    rim = min(ring, key=lambda p: (math.hypot(p[0], p[1]) - w0[0]) ** 2 + (p[2] - w0[1]) ** 2)
    slit = K.grown(f"Slit{k}", f"Lens{k}", [rim] + [P(r, z) for r, z in wpts[1:]], girth=(0.8, 0.8), design="rib", step=2.0, sway=glint)
    extra += [lens, slit]
    membranes.append({"name": f"Iris{k}", "a": f"Lens{k}", "b": f"Slit{k}", "across": 2})
    for i, t in enumerate((0.3, 0.55, 0.8)):
        at, axis = K.along(lens, t)
        prisms.append({"name": f"Rim{k}_{i}", "spindle": f"Lens{k}", "kind": "health", "at": at, "size": [0.6, 2.4, 3.4], "axis": axis})
    for j, t in ((1, 0.55), (2, 0.55), (3, 0.5), (3, 0.85)):
        limb = K.find(wall, f"Stave{j}_{k}")
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Spot{j}_{k}_{int(t * 100)}", "spindle": limb["name"], "kind": "health", "at": at, "size": [0.6, 2.8, 4.0], "axis": axis})

PART = member("CuttlefishBrow", N, [keel] + wall + extra, prisms, membranes,
              premise="The Lantern Cuttle's neck, with a great lens on each side crossed by the W that names it.",
              feel="It watches as it hovers.", rear=L)
