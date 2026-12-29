"""AtlasBeetleShield: the pronotum: a broad low dome of armour, squared at the shoulders where the two great horns root.

THE REAL ANIMAL: Chalcosoma atlas's pronotum is a wide polished shield behind the head, and in a big male it is drawn
forward into two long curved horns (from memory, not looked up). A child draws: a round hard hump the horns grow out of.
THE HYPERSEA'S: a lens, the same on both faces (no up). Built with the horseshoe crab's `shell`.
"""
from _env import K, member, math
from horseshoe_crab_dome import shell

N = 2
W, H, ZF, ZM, ZR = 19.0, 10.0, 9.0, -3.0, -17.0


def width(z):       # broad square shoulders in front, a gentle waist at the hinge
    if z > ZM:
        return W * max(0.0, 1.0 - ((z - ZM) / (ZF - ZM)) ** 4) ** 0.5
    return W * (1.0 - 0.14 * ((ZM - z) / (ZM - ZR)) ** 2)


def height(z):
    if z > ZM:
        return H * math.sqrt(max(0.0, 1.0 - ((z - ZM) / (ZF - ZM)) ** 2))
    return H * (1.0 - 0.25 * (ZM - z) / (ZM - ZR))


prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -12.0], [0, 0, ZR]], girth=(0.9, 0.7), design="spar", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
prow = K.grown("Prow", "Keel", [[0, 0, 2.6], [0, 0, ZF]], girth=(0.7, 0.5), design="vein", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
shell(width, height, ZF, ZR, prisms, membranes, limbs, parent="Prow", fs=(0.62,), steps=8,
      plates={"Ridge": [0.7, 0.9], "RibR0": [0.72, 0.9], "RibL0": [0.72, 0.9], "Rim": [0.78, 0.92]}, plate=(0.7, 2.6, 3.8))

PART = member("AtlasBeetleShield", N, [keel, prow] + limbs, prisms, membranes,
              premise="The atlas beetle's shield: a broad hump of armour, the horns' root.", feel="A battering ram's block.",
              rear=-ZR, nest=0.0)
