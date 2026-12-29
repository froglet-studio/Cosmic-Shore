"""AtlasBeetleElytron: one half of the domed split shell: a long polished half-oval, ridged from shoulder to point.

THE REAL ANIMAL: a beetle's fore wings are hardened into two cases (elytra) that meet in one straight line down the back
and swing open on their shoulder hinges before it flies. A child draws: an oval with a line down the middle.
THE HYPERSEA'S: each case is its own crystal, a closed lens of armour, and the colony parks the two a little apart, so
the split is a dark seam a rider can see through. Built with the horseshoe crab's `shell`.
"""
from _env import K, member, math
from horseshoe_crab_dome import shell

N = 2
W, H, ZF, ZM, ZR = 12.5, 10.0, 7.0, -18.0, -58.0
TURN = 11.0          # degrees the colony turns a case in: the taper below matches it, so the seam runs straight


def width(z):
    if z > ZM:
        return W * max(0.0, 1.0 - ((z - ZM) / (ZF - ZM)) ** 3) ** 0.5
    u = (ZM - z) / (ZM - ZR)
    return (W - math.sin(math.radians(TURN)) * (ZM - z)) * max(0.0, 1.0 - u ** 5) ** 0.5


def height(z):
    return H * width(z) / W


prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -16.0], [0, 0, -36.0], [0, 0, ZR]], girth=(0.7, 0.4), design="core", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
prow = K.grown("Prow", "Keel", [[0, 0, 2.6], [0, 0, ZF]], girth=(0.6, 0.5), design="vein", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
shell(width, height, ZF, ZR, prisms, membranes, limbs, parent="Prow", fs=(0.6,), steps=9, rib_design="vein",
      plates={"Ridge": [0.4, 0.6, 0.8], "RibR0": [0.5, 0.7], "RibL0": [0.5, 0.7]}, plate=(0.7, 2.8, 4.6))

PART = member("AtlasBeetleElytron", N, [keel, prow] + limbs, prisms, membranes,
              premise="One case of the split shell: a long polished half-oval.", feel="A lacquered lid.", rear=-ZR, nest=0.0)
