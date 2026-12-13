"""HorseshoeCrabAbdomen: the opisthosoma: a hexagonal plate hinged behind the dome, its edges set with movable spines.

THE REAL ANIMAL: behind the prosoma, on a hinge, the opisthosoma is one hexagonal plate tapering to the telson's
socket; along each side it carries six movable marginal spines between fixed teeth (Shuster, Barlow and Brockmann
2003). A child draws: a smaller spiky shield behind the big one.
THE HYPERSEA'S: the colony hangs two of these plates one behind the other, each on its own hinge, so the abdomen
flexes where the real one only bends once (exaggerated: more hinge, more spines). The marginal spines stand out of
the rim, raked back like a comb's teeth: the abdomen's stings-in-waiting. Built with the dome's `shell`.
"""
from _env import K, member, math
from horseshoe_crab_dome import shell

N = 2
W, H, ZF, ZM, ZR = 17.0, 4.6, 4.0, -3.0, -20.0
WR = 6.5            # the half-width at the rear, where the next plate or the telson's socket sits


def width(z):       # a hexagon's half: a short steep front shoulder, then straight sides closing to the socket
    if z > ZM:
        return W * min(1.0, 0.35 + 0.65 * (ZF - z) / (ZF - ZM)) * math.sqrt(max(0.0, 1.0 - ((z - ZM) / (ZF - ZM)) ** 4))
    return W + (WR - W) * (ZM - z) / (ZM - ZR)


def height(z):
    if z > ZM:
        return H * math.sqrt(max(0.0, 1.0 - ((z - ZM) / (ZF - ZM)) ** 2))
    return H * (1.0 - 0.45 * (ZM - z) / (ZM - ZR))


prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -13.0], [0, 0, ZR]], girth=(0.8, 0.6), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.3})
prow = K.grown("Prow", "Keel", [[0, 0, 2.6], [0, 0, ZF]], girth=(0.6, 0.5), design="vein", step=1.8, sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
ring = shell(width, height, ZF, ZR, prisms, membranes, limbs, parent="Prow", fs=(0.6,), steps=6,
             plates={"Ridge": [0.5, 0.8], "RibR0": [0.45, 0.8], "RibL0": [0.45, 0.8]}, plate=(0.55, 2.4, 3.2))
rim = [K.find(limbs, "Rim_0"), K.find(limbs, "Rim_1")]
spines = []
for k, r in enumerate(rim):
    sx = 1 if k == 0 else -1
    for i, t in enumerate((0.42, 0.56, 0.7, 0.84)):
        at, _ = K.along(r, t)
        x, y, z = at
        tip = [x + sx * 7.0, y, z - 5.5]
        name = f"Spine{k}_{i}"
        sp = K.grown(name, r["name"], [at, [x + sx * 3.5, y, z - 2.2], tip], girth=(0.4, 0.08), design="whip", step=1.4,
                     sway={"dir": [0, 1, 0], "amp": 0.8, "waves": 0.4, "phase": 0.2 * i})
        spines.append(sp)
        if i in (1, 3):
            a2, ax = K.along(sp, 0.55)
            prisms.append({"name": f"Barb{k}_{i}", "spindle": name, "kind": "health", "at": a2, "size": [0.55, 0.55, 2.6], "axis": ax})

PART = member("HorseshoeCrabAbdomen", N, [keel, prow] + limbs + spines, prisms, membranes,
              premise="The hinged abdomen: a hexagonal plate behind the dome, its rims raked with movable spines.",
              feel="A spiked hinge that flexes.", rear=-ZR, nest=1.5)
