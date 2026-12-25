"""GreatMedusaArm: a reach of one of the Great Medusa's four oral arms: a broad ribbon of jelly ruffled at both edges.

THE REAL ANIMAL: the oral arms of a sea nettle (Chrysaora) or a lion's mane (Cyanea) are long curtains folded and
frilled along their edges, hanging from the mouth and spiralling as the medusa swims; prey caught on the tentacles
is passed to them (from memory, not looked up: Arai 1997).
THE HYPERSEA'S: a ribbon (N = 2) round a strong core: each edge a frill that ruffles in and out of the ribbon's
plane (the other edge ruffles the opposite way, so the ribbon twists like a spiralled curtain), skinned to the core,
with a second frill inside; four reaches make an arm, each narrower than the one before.
"""
from _env import K, member

N = 2
L = 60.0
W = 13.0
TAPER = 0.28              # the ribbon narrows down the reach to 0.72 of its width: the next reach (0.72 the scale) starts there
prisms, membranes, limbs = [], [], []
billow = {"dir": "tangent", "amp": 2.0, "waves": 0.8, "pow": 1.0}
core = K.grown("Core", None, [[0, 0, 2.4], [0, 0, -16.0], [0, 0, -36.0], [0, 0, -L]], girth=(1.2, 0.8), design="core", step=2.4,
               sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.5})
for k, a in enumerate(K.angles(N, phase=0.0)):
    Q = lambda r, z, d, a=a: K.polar(r, a + d, z)
    # the ruffled edge: a long slow wave in and out of the ribbon's plane, two crests a reach, full width at the top
    zs = (6.0, 13.0, 20.0, 27.0, 34.0, 41.0, 48.0, 55.0)
    wave = [Q(0.8, 2.0, 0.0), Q(W, 1.0, 0.0)] + [Q(W * (1.0 - TAPER * z / L) * (1.06 if i % 2 else 0.94), -z, 0.22 if i % 2 else -0.22) for i, z in enumerate(zs)]
    wave.append(Q(W * (1.0 - TAPER), -L + 1.0, 0.0))
    edge = K.grown(f"Ruffle{k}", "Core", wave, girth=(1.0, 1.4), design="frill", step=2.6, sway=billow)
    inner = K.grown(f"Fold{k}", "Core", [Q(0.8, -1.0, 0.0), Q(W * 0.5, -6.0, -0.12), Q(W * 0.55, -22.0, 0.12), Q(W * 0.5, -40.0, -0.12), Q(W * 0.45, -L + 2.0, 0.0)],
                    girth=(0.5, 0.4), design="rib", step=2.6, sway=dict(billow, phase=0.4))
    limbs += [edge, inner]
    membranes += [{"name": f"Curtain{k}_0", "a": "Core", "b": f"Fold{k}", "across": 3},
                  {"name": f"Curtain{k}_1", "a": f"Fold{k}", "b": f"Ruffle{k}", "across": 4}]
    for i, t in enumerate((0.22, 0.38, 0.54, 0.7, 0.86)):
        at, axis = K.along(edge, t)
        prisms.append({"name": f"Ruffle{k}_{i}", "spindle": f"Ruffle{k}", "kind": "health", "at": at, "size": [0.8, 3.4, 5.0], "axis": axis})
    for i, t in enumerate((0.3, 0.6, 0.88)):
        at, axis = K.along(inner, t)
        prisms.append({"name": f"Fold{k}_{i}", "spindle": f"Fold{k}", "kind": "health", "at": at, "size": [0.8, 2.6, 4.4], "axis": axis})

PART = member("GreatMedusaArm", N, [core] + limbs, prisms, membranes,
              premise="A reach of the Great Medusa's oral arm: a broad ruffled curtain spiralling under the bell.",
              feel="A slow billow of frilled curtains.", rear=L, nest=3.0)
