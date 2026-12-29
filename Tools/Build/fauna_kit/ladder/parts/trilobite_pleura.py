"""TrilobitePleura: one pleura of a trilobite's thoracic segment: a flat blade of armour from the axial furrow out
to a pointed pleural spine.

THE REAL ANIMAL: either side of each axial ring a pleura reaches out flat, its front and rear edges overlapping the
pleurae ahead and behind, its tip often drawn into a short spine swept back (Olenellus, Paradoxides).
THE HYPERSEA'S: the blade runs along the member's own axis (the colony turns it outward, swept further back toward
the tail): a spar from the furrow to the tip, a rim either side (N = 2: fore and aft are alike), a rib between, all
skinned, the rims closing to a point.
"""
from _env import K, member

N = 2
L = 100.0          # out from the axial furrow to the pleural spine's tip
R = 26.0           # half its width across the body at the furrow
prisms, membranes, limbs = [], [], []
wave = {"dir": [0, 1, 0], "amp": 0.8, "waves": 0.4, "pow": 1.4}
spar = K.grown("Spar", None, [[0, 0, 2.6], [0, 0, -30.0], [0, 0, -65.0], [0, 0, -L]], girth=(1.2, 0.5), design="spar", step=4.0, sway=wave)
limbs.append(spar)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rib = K.grown(f"Rib{k}", "Spar", [[0, 0, 1.0], P(8.0, 0.0), P(8.0, -30.0), P(6.7, -60.0), P(1.5, -0.9 * L)],
                  girth=(0.6, 0.4), design="rib", step=4.0, sway=dict(wave, phase=0.3))
    rim = K.grown(f"Rim{k}", "Spar", [[0, 0, 2.4], P(R, 1.0), P(R, -30.0), P(0.72 * R, -60.0), P(0.34 * R, -0.8 * L), P(0.1 * R, -0.93 * L), [0, 0, -L]],
                  girth=(0.5, 0.3), design="vein", step=4.0, sway=dict(wave, phase=0.6))
    limbs += [rib, rim]
    membranes.append({"name": f"Inner{k}", "a": "Spar", "b": f"Rib{k}", "across": 2})
    membranes.append({"name": f"Outer{k}", "a": f"Rib{k}", "b": f"Rim{k}", "across": 2})
    for i, t in enumerate((0.2, 0.36, 0.52, 0.68, 0.8)):
        at, axis = K.along(rib, t)
        prisms.append({"name": f"Plate{k}{i}", "spindle": rib["name"], "kind": "health", "at": at, "size": [1.2, 7.0, 10.0], "axis": axis})

PART = member("TrilobitePleura", N, limbs, prisms, membranes,
              premise="A pleura of the trilobite: a flat blade of armour from the furrow to a swept-back point.",
              feel="Overlapping blades, like a fan of knives.", rear=L, nest=2.0)
