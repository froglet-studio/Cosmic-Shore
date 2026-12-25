"""KingCrabBoss: the raised middle of the king crab's carapace (the gastric and cardiac regions): a round, high dome
of armour that sits between the two lobes, crowned with a ring of stout spines.

THE REAL ANIMAL: between the two branchial lobes of a king crab's shell the middle rises in a hump over the stomach
and the heart, its spines the stoutest on the back (from memory, not looked up).
THE HYPERSEA'S: a short, high lens (N = 2) with spines standing off its crown, so from the side the crab has a hump
and from above the heart has a raised middle.
"""
from _env import K, member, math
from horseshoe_crab_dome import shell

N = 2
W, H, ZF, ZM, ZR = 13.0, 9.0, 8.0, -6.0, -24.0


def width(z):
    if z > ZM:
        return W * math.sqrt(max(0.0, 1.0 - ((z - ZM) / (ZF - ZM)) ** 2))
    return W * max(0.0, 1.0 - ((ZM - z) / (ZM - ZR)) ** 2) ** 0.5


def height(z):
    return H * width(z) / W


prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -8.0], [0, 0, -16.0], [0, 0, ZR + 2.0]], girth=(0.8, 0.5), design="spar", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
prow = K.grown("Prow", "Keel", [[0, 0, 2.6], [0, 0, ZF]], girth=(0.6, 0.5), design="vein", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
shell(width, height, ZF, ZR, prisms, membranes, limbs, parent="Prow", fs=(0.5,), steps=8, rib_design="vein",
      plates={"Ridge": [0.52, 0.7, 0.88], "RibR0": [0.45, 0.75], "RibL0": [0.45, 0.75], "Rim": [0.5, 0.8]}, plate=(0.8, 2.8, 4.2))
thorn = {"dir": "radial", "amp": 0.3, "waves": 0.3}
for k in range(N):
    for nm in ("Ridge", "RibR0", "RibL0"):
        lim = K.find(limbs, f"{nm}_{k}")
        for i, t in enumerate((0.3, 0.6) if nm == "Ridge" else (0.55,)):
            at, ax = K.along(lim, t)
            n = math.sqrt(at[0] ** 2 + at[1] ** 2) or 1.0
            d = [at[0] / n, at[1] / n]
            long = 6.5 if nm == "Ridge" else 5.0
            limbs.append(K.grown(f"Crest{nm}{k}_{i}", f"{nm}_{k}", [at, [at[0] + d[0] * long * 0.5, at[1] + d[1] * long * 0.5, at[2] - 0.6],
                                 [at[0] + d[0] * long, at[1] + d[1] * long, at[2] - 1.8]], girth=(1.1, 0.05), design="rib", step=2.4,
                                 sway=dict(thorn, phase=0.25 * i)))

PART = member("KingCrabBoss", N, [keel, prow] + limbs, prisms, membranes,
              premise="The raised middle of the king crab's shell: a high round dome crowned with stout spines.",
              feel="A hump of armour over a slow heart.", rear=-ZR, nest=0.0)
