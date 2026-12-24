"""SunfishDisc: the Moon Mola's body: one great round, flat disc that ends in a straight cut behind, a small pursed
mouth at its front and a ringed lens on each flat face.

THE REAL ANIMAL (Mola mola): the heaviest bony fish, to about 2,300 kg (from memory, not looked up); its body is a
deep, laterally flattened disc about as tall as it is long, truncated behind the dorsal and anal fins where a tail
should be (the caudal fin never grows; the clavus forms in its place from dorsal and anal fin rays: Johnson and Britz
2005, Biol. Bull. 209:6). The mouth is small, at the front, a fused parrot-like beak; the eye sits just behind it.
A child draws: a round plate with a small round mouth and a dot of an eye.
THE HYPERSEA'S: the disc lies in ONE plane, the icon plane (the member's own y and z). It is a full moon in profile:
a circular front, a near-flat cut behind (the clavus closes it). Its plates ride the rim behind the crystal, so the
weight sits on the outline. The lens (one ring each flat face) and the pout lead the crystal, unplated.
"""
from _env import K, member, skin, math

N = 2
R = 20.0          # the disc's radius in the icon plane, at scale 1
ZC = -6.0         # the disc's centre, behind the crystal
CUT = -24.0       # where the disc is cut off behind (the clavus closes it)
THICK = 0.31      # the disc's thickness across the icon plane, as a share of its height (a mola is slab-sided)


def major(z):
    """The disc's half-height at z: a circle ahead of its centre, held almost full to the cut behind it."""
    if z >= ZC:
        return math.sqrt(max(0.0, R * R - (z - ZC) ** 2))
    u = (ZC - z) / (ZC - CUT)
    return R * (1.0 - 0.13 * u * u)


def minor(z):
    """The disc's half-thickness at z: fullest a little ahead of the centre, thinning toward the cut."""
    base = THICK * R * (1.0 - 0.25 * max(0.0, (ZC - z) / (ZC - CUT)) ** 1.5)
    return min(base, 1.15 * major(z) + 0.6)


ZS = [13.6, 12.6, 10.0, 5.0, -1.0, -6.0, -12.0, -18.0, -22.0, CUT]


def ring(theta):
    """Points (r, z) of the stave at theta degrees from the icon plane, on the disc's elliptical section."""
    t = math.radians(theta)
    pts = [(1.0, 14.2)]
    for z in ZS[1:]:
        a, b = max(1.0, major(z)), max(1.0, minor(z))
        pts.append((round(max(1.0, a * b / math.sqrt((b * math.cos(t)) ** 2 + (a * math.sin(t)) ** 2)), 3), z))
    return pts


keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, 8.0], [0, 0, 14.4]], girth=(0.8, 1.0), design="core", step=1.8,
               sway={"dir": [1, 0, 0], "amp": 0.4, "waves": 0.3})      # the prow: from the crystal forward to the mouth
stock = K.grown("Stock", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, CUT + 1.0]], girth=(1.0, 0.6), design="core", step=1.8,
                sway={"dir": [1, 0, 0], "amp": 0.5, "waves": 0.3})   # and back from it to the cut
# (offset from the icon plane in degrees, path, plate shares along it): rim plates only behind the crystal (z <= -1.775)
SHAPES = [
    (0.0, ring(0.0), [0.6, 0.7]),                     # the rim in the icon plane: the moon's outline (the fins root behind)
    (35.0, ring(35.0), [0.62, 0.78, 0.94]),
    (-35.0, ring(35.0), [0.62, 0.78, 0.94]),
    (90.0, ring(90.0), [0.8]),                        # the flat face, across it
]
prisms, membranes, wall = [], [], []
for j, (off, pts, plates) in enumerate(SHAPES):
    for k, a in enumerate(K.angles(N, phase=90.0 + off)):
        name = f"Stave{j}_{k}"
        limb = K.grown(name, "Keel", [K.polar(r, a, z) for r, z in pts], girth=(0.5, 0.3) if j == 0 else (0.32, 0.2),
                       design="spar" if j == 0 else "rib", step=1.6 if j == 0 else 1.9,
                       sway={"dir": "radial", "amp": 0.7, "waves": 0.4, "phase": 0.5 * j})
        wall.append(limb)
        for i, t in enumerate(plates):
            at, axis = K.along(limb, t)
            size = [0.7, 3.2, 4.6] if j == 0 else [0.6, 2.6, 3.8]
            prisms.append({"name": f"Plate{j}_{k}_{i}", "spindle": name, "kind": "health", "at": at, "size": size, "axis": axis})
skin(N, [(off, pts, pl) for off, pts, pl in SHAPES], membranes, across=3)

extra = []
# the pout: four short lips round the front of the keel, a small round mouth that leads the crystal
for k, a in enumerate(K.angles(4, phase=45.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    extra.append(K.grown(f"Lip{k}", "Keel", [P(0.6, 14.2), P(1.8, 15.2), P(2.2, 16.4), P(1.6, 17.4)],
                         girth=(0.45, 0.3), design="rib", step=1.0, sway={"dir": "radial", "amp": 0.5, "waves": 0.3, "phase": 0.25 * k}))
# the lip ring: a small closed hoop round the pout's ends, the mouth seen from any side
for k in range(N):
    arc = [K.polar(1.7, math.radians(45.0 + 180.0 * k + 22.5 * i), 16.9) for i in range(9)]
    extra.append(K.grown(f"Hoop{k}", f"Lip{2 * k}", arc, girth=(0.4, 0.4), design="rib", step=0.8,
                         sway={"dir": "radial", "amp": 0.3, "waves": 0.2}))
# the lens: a ring on each flat face just behind the mouth, a little toward one rim (one each side; the turn makes the pair)
for k, a in enumerate(K.angles(N, phase=0.0)):
    face = K.find(wall, f"Stave3_{k}")
    c = min((K.along(face, i / 40.0)[0] for i in range(41)), key=lambda q: abs(q[2] - 5.6))
    up = K.polar(1.0, a + math.pi / 2, 0.0)      # the ring is centred on the face's stave and starts where it crosses it
    pts = []
    for i in range(10):
        th = 2 * math.pi * i / 9
        dy, dz = 2.9 * math.sin(th), 2.9 * math.cos(th)
        pts.append([round(c[0] + up[0] * dy, 4), round(c[1] + up[1] * dy, 4), round(c[2] + dz, 4)])
    extra.append(K.grown(f"Lens{k}", face["name"], pts, girth=(0.55, 0.55), design="rib", step=0.9,
                         sway={"dir": "radial", "amp": 0.3, "waves": 0.2}))

PART = member("SunfishDisc", N, [keel, stock] + wall + extra, prisms, membranes,
              premise="The Moon Mola's body: a full moon of a disc cut off behind, a small pursed mouth and a ringed lens at its front.",
              feel="A slow, heavy drift.", rear=17.0)
