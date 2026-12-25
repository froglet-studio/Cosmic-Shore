"""OctopusSiphon: the veil octopus's funnel: a tube from the mantle opening, its jet streaming behind.

THE REAL ANIMAL: water drawn into the octopus's mantle leaves through a single muscular funnel (the siphon) under
the head; aimed toward the arms, the jet drives the animal mantle first (from memory, not looked up: Wells and O'Dor
1991, Bull. Mar. Sci. 49:419, on jet propulsion in cephalopods).
THE HYPERSEA'S: four staves from a throat to a flared mouth, skinned, and the jet drawn as lines streaming out.
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes, limbs = [], [], []
pump = {"dir": "radial", "amp": 0.8, "waves": 0.4}
keel = K.grown("Throat", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -12.0], [0, 0, -18.0]], girth=(0.7, 0.5), design="core", step=1.8, sway=pump)
SHAPES = [(0.0, [(0.9, 0.0), (3.6, -4.0), (3.4, -10.0), (5.0, -15.0), (7.6, -19.0)], [0.5, 0.86]),
          (45.0, [(0.9, 0.0), (3.4, -4.4), (3.2, -10.4), (4.6, -15.4), (7.0, -19.4)], [])]
wall = staves(N, "Throat", SHAPES, prisms, plate=(0.6, 1.6, 3.0), design="rib", girth=(0.36, 0.26), sway=pump, step=1.8)
skin(N, SHAPES, membranes, across=3)
for k, a in enumerate(K.angles(N, phase=112.5)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    limbs.append(K.grown(f"Jet{k}", "Throat", [[0, 0, -18.0], P(1.6, -24.0), P(3.0, -32.0), P(3.6, -40.0)], girth=(0.26, 0.05), design="whip",
                         step=1.8, sway={"dir": "radial", "amp": 1.6, "waves": 0.8, "pow": 1.4, "phase": 0.25 * k}))

PART = member("OctopusSiphon", N, [keel] + wall + limbs, prisms, membranes,
              premise="The veil octopus's funnel: the jet that drives it mantle first.",
              feel="A pulse, then a push.", rear=20.0)
