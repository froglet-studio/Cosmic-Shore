"""KingCrabLobe: one half of the king crab's heart-shaped carapace: a broad, domed egg of armour, narrow at its front
point and swelling to a rounded rear lobe, its rim and crown studded with spines.

THE REAL ANIMAL: Paralithodes camtschaticus's carapace is a broad shield, wider behind than in front, its two hind
lobes (over the gill chambers, the branchial regions) bulging to either side of the heart (cardiac) region, so from
above the shell is heart shaped with its point at the rostrum; the whole surface is set with stout spines, longest
round the rim (Stevens 2014, King Crabs of the World, CRC; from memory, not looked up).
THE HYPERSEA'S: with no up, a lobe is a lens, the same dome on both faces (N = 2), built with the horseshoe crab's
`shell`. The colony sets two of these from one front point, splayed apart, so together they draw the heart and the
notch between its lobes. The rim carries no plates, so the two lobes' inner edges can run into one another and the
heart reads as one shell. EXAGGERATED (chosen): the rim spines, long thorns standing out of the outline in the plane
of the shell so the heart's edge reads spiny from above, and a row standing off the crown so it reads from the side.
"""
from _env import K, member, math
from horseshoe_crab_dome import shell

N = 2
W, H, ZF, ZM, ZR = 19.0, 8.5, 8.0, -12.0, -52.0


def width(z):
    """A teardrop: a broad rounded lobe at the front (the heart's hind lobe: the colony sets it facing the tail), drawn
    out behind to the heart's point."""
    if z > ZM:
        u = (z - ZM) / (ZF - ZM)
        return W * max(0.0, 1.0 - u ** 2) ** 0.5
    u = (ZM - z) / (ZM - ZR)
    return W * max(0.0, 1.0 - u) ** 0.75


def height(z):
    return H * width(z) / W


prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -16.0], [0, 0, -34.0], [0, 0, ZR + 4.0]], girth=(0.8, 0.5), design="spar", step=3.0,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
prow = K.grown("Prow", "Keel", [[0, 0, 2.6], [0, 0, ZF]], girth=(0.6, 0.5), design="vein", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
shell(width, height, ZF, ZR, prisms, membranes, limbs, parent="Prow", fs=(0.55,), steps=8, rib_design="vein",
      plates={"Ridge": [0.3, 0.5, 0.7, 0.88], "RibR0": [0.32, 0.56, 0.8], "RibL0": [0.32, 0.56, 0.8]}, plate=(0.8, 3.0, 4.6))

# the spines: thorns out of the rim, in the shell's plane, and off the crown's ridge (each turned once more by N = 2)
thorn = {"dir": "radial", "amp": 0.3, "waves": 0.3}
RIM_T = [0.12, 0.25, 0.4, 0.56, 0.74]
RIDGE_T = [0.25, 0.55]
for k in range(N):
    rim = K.find(limbs, f"Rim_{k}")
    for i, t in enumerate(RIM_T):
        at, ax = K.along(rim, t)
        out = [(-1) ** k * 1.0, 0.0, 0.0]
        long = 8.0 if t < 0.6 else 5.5
        tip = [at[0] + out[0] * long, at[1], at[2] - 2.5]
        limbs.append(K.grown(f"Thorn{k}_{i}", f"Rim_{k}", [at, [at[0] + out[0] * long * 0.5, at[1], at[2] - 1.0], tip],
                             girth=(1.2, 0.05), design="spar", step=2.6, sway=dict(thorn, phase=0.2 * i)))
    ridge = K.find(limbs, f"Ridge_{k}")
    for i, t in enumerate(RIDGE_T):
        at, ax = K.along(ridge, t)
        up = (-1) ** k
        limbs.append(K.grown(f"Crest{k}_{i}", f"Ridge_{k}", [at, [at[0], at[1] + up * 2.5, at[2] - 0.8], [at[0], at[1] + up * 5.0, at[2] - 2.2]],
                             girth=(1.0, 0.05), design="rib", step=2.6, sway=dict(thorn, phase=0.3 * i)))

PART = member("KingCrabLobe", N, [keel, prow] + limbs, prisms, membranes,
              premise="One lobe of the king crab's heart-shaped shell: a broad domed egg of armour, spined round its rim.",
              feel="A spiked shield, heavy and sure.", rear=-ZR, nest=0.0)
