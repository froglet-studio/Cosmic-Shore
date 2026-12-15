"""NautilusFunnel: the jet funnel (hyponome): a muscular tube flaring to a mouth, the jet streaming out of it.

THE REAL ANIMAL: a nautilus breathes and swims through one funnel under its head: the mantle cavity fills, then the
head retracts into the shell and squeezes it, and the water leaves the funnel as a jet. It points the funnel toward
its tentacles to go shell-first (its usual way) or bends it back to go the other way.
THE HYPERSEA'S: exaggerated into a trumpet: four staves from a narrow throat out to a wide bell, skinned, and four
long jet lines streaming out of the bell behind it, the water made visible.
"""
from _env import K, member, staves, skin

N = 4
prisms, membranes, limbs = [], [], []
pump = {"dir": "radial", "amp": 0.8, "waves": 0.4}
keel = K.grown("Throat", None, [[0, 0, 0], [0, 0, -6.0], [0, 0, -12.0], [0, 0, -18.0]], girth=(0.7, 0.5), design="core", step=1.8, sway=pump)
SHAPES = [(0.0, [(0.9, -1.0), (3.4, -4.0), (3.6, -10.0), (5.4, -16.0), (8.6, -20.0)], [0.38, 0.86]),
          (45.0, [(0.9, -1.0), (3.2, -4.4), (3.4, -10.4), (5.0, -16.4), (8.0, -20.4)], [])]
wall = staves(N, "Throat", SHAPES, prisms, plate=(0.6, 1.6, 3.2), design="rib", girth=(0.36, 0.26), sway=pump, step=1.8)
skin(N, SHAPES, membranes, across=3)
for k, a in enumerate(K.angles(N, phase=112.5)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    limbs.append(K.grown(f"Jet{k}", "Throat", [[0, 0, -18.0], P(1.6, -24.0), P(3.0, -32.0), P(3.6, -40.0)], girth=(0.26, 0.05), design="whip",
                         step=1.8, sway={"dir": "radial", "amp": 1.6, "waves": 0.8, "pow": 1.4, "phase": 0.25 * k}))

PART = member("NautilusFunnel", N, [keel] + wall + limbs, prisms, membranes,
              premise="The nautilus's jet funnel: a trumpet the mantle squeezes water out of, the jet streaming behind.",
              feel="A slow pulse, then a push.", rear=20.0)
