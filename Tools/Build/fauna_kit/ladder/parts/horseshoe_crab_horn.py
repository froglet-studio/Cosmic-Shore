"""HorseshoeCrabHorn: one rear corner of the prosoma: a flat lobe of armour drawn back into a long genal spine.

THE REAL ANIMAL: the prosoma's rear corners run back past the hinge as the genal spines, so from above the shield is
a U, a horseshoe, its two arms reaching back on either side of the abdomen (Shuster, Barlow and Brockmann 2003).
THE HYPERSEA'S: the colony sets one horn at each rear corner of the dome, turned out and back, so the two arms of the
U are their own crystals. Exaggerated: the arms run on into spines half again as long as the real animal's.
Built by the dome's own `shell`: the same lens of ridges, here a leaf that tapers to a point and runs on as a spike.
"""
from _env import K, member, math
from horseshoe_crab_dome import shell

N = 2
W, H, ZF, ZM, ZR = 11.0, 4.2, 6.0, -4.0, -30.0


def width(z):          # a leaf: round in front, widest at ZM, tapering straight to the spine's root
    if z > ZM:
        return W * math.sqrt(max(0.0, 1.0 - ((z - ZM) / (ZF - ZM)) ** 2))
    return W * (z - ZR) / (ZM - ZR) * 0.85 + W * 0.15 * ((z - ZR) / (ZM - ZR)) ** 3


def height(z):
    if z > ZM:
        return H * math.sqrt(max(0.0, 1.0 - ((z - ZM) / (ZF - ZM)) ** 2))
    return H * max(0.0, (z - ZR) / (ZM - ZR)) ** 0.8


prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -8.0], [0, 0, -18.0], [0, 0, ZR]], girth=(0.8, 0.5), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.3})
prow = K.grown("Prow", "Keel", [[0, 0, 2.6], [0, 0, ZF]], girth=(0.6, 0.5), design="vein", step=1.8, sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
shell(width, height, ZF, ZR, prisms, membranes, limbs, parent="Prow", fs=(0.55,), steps=7,
      plates={"Ridge": [0.4, 0.62], "RibR0": [0.42, 0.66], "RibL0": [0.42, 0.66], "Rim": [0.45]}, plate=(0.5, 2.2, 3.2))
spine = K.grown("Spine", "Keel", [[0, 0, ZR], [0, 0, ZR - 8.0], [0, 0, ZR - 16.0], [0, 0, ZR - 22.0]], girth=(0.7, 0.12), design="spar",
                step=1.6, sway={"dir": [1, 0, 0], "amp": 1.2, "waves": 0.4, "pow": 1.3})
for i, t in enumerate((0.25, 0.6)):
    at, axis = K.along(spine, t)
    prisms.append({"name": f"Spike{i}", "spindle": "Spine", "kind": "health", "at": at, "size": [0.6, 0.6, 3.4], "axis": axis})

PART = member("HorseshoeCrabHorn", N, [keel, prow] + limbs + [spine], prisms, membranes,
              premise="One arm of the horseshoe: a flat lobe of armour drawn back into a long genal spine.",
              feel="A blade at each shoulder.", rear=-ZR, nest=0.0)
