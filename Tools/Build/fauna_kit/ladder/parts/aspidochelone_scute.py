"""AspidScute: one band of the world turtle's shell: a wide, low barrel of eight staves, skinned, with great scutes.

THE REAL ANIMAL: a sea turtle's carapace is bone (ribs and vertebrae fused into plates) under horny scutes: a row of
vertebral scutes down the middle, the costal scutes either side, a rim of marginals; wider than it is high, the
plastron flat below (from memory, not looked up).
THE HYPERSEA'S: a band of the shell, the same twice round its axis (no up): an oval barrel three times as wide as it
is high, its side staves flaring out into the marginal rim; each stave carries scutes, its plates. The colony stacks
bands nose to tail, widest in the middle, so from above the shell is an oval and from the side a lens; the mountain
range stands on it.
"""
from _env import K, member, staves, skin, math

N = 2
L = 40.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -10.0], [0, 0, -25.0], [0, 0, -L]], girth=(0.9, 0.7), design="core", step=2.4,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
TOP, SIDE = 60.0, 100.0


def _r(off):
    """The shell's radius at `off` degrees from straight out its top: an ellipse twice as wide as it is high."""
    t = math.radians(off)
    return TOP * SIDE / math.sqrt((SIDE * math.cos(t)) ** 2 + (TOP * math.sin(t)) ** 2)


def _stave(off, plates):
    r = _r(off)
    return (off, [(1.0, 2.4), (0.6 * r, 1.2), (0.97 * r, -6.0), (r, -21.0), (0.97 * r, -L)], plates)


# eight staves: the vertebral line (0), the costals (45 each side) and the marginal rim (90), on an ellipse (more
# staves would round the shell from ahead, but each skin panel costs about 200 vertices: 16 staves is 3,334)
SHAPES = [_stave(0.0, [0.74, 0.93]), _stave(45.0, [0.72, 0.92]), _stave(-45.0, [0.72, 0.92]), _stave(90.0, [0.82, 0.96])]
wall = staves(N, "Keel", SHAPES, prisms, plate=(1.2, 9.5, 10.0), design="rib", step=4.0, girth=(0.5, 0.3),
              sway={"dir": "radial", "amp": 0.4, "waves": 0.3})
# the vertebral scutes' copies on the plastron (180 degrees) lie low and small, flush with the skin: full-size they
# stood out below the shell in a row and read as legs
for pr in prisms:
    if pr["name"].startswith("Plate0_1_"):
        pr["size"] = [0.6, 4.0, 4.0]
skin(N, SHAPES, membranes, across=2)

PART = member("AspidScute", N, [keel] + wall, prisms, membranes,
              premise="A band of the world turtle's shell: a wide low barrel of great scutes, the ground its mountains stand on.",
              feel="Unmoving, like land.", rear=L, nest=7.0)
