"""GreatMedusaWall: one of the eight panels of the Great Medusa's wall: the near-straight side of the bell, below the vault,
its foot cut into two scallops where two marginal lobes hang.

THE REAL ANIMAL: a scyphozoan bell is a dome of jelly crossed by radial canals that fan from the stomach at the
centre out to the margin (from memory, not looked up: Arai 1997, A Functional Biology of Scyphozoa).
THE HYPERSEA'S, deliberately bonkers: the dome is an octagonal vault, like a cathedral's: eight flat panels, each a
trapezium widening down the meridian, its canals fanned from its crystal at the top edge and skinned between. The
member lies in its own x-z plane (its x along the bell's girth), so it is the same twice round its axis.
"""
from _env import K, member

N = 2
L = 45.4                  # down the meridian, at scale 1 (564 u at the bell's scale)
TOP, FOOT = 29.0, 30.2    # half-widths at its top edge and its foot
prisms, membranes, limbs = [], [], []
heave = {"dir": [0, 1, 0], "amp": 0.8, "waves": 0.5}
keel = K.grown("Keel", None, [[0, 0, 2.0], [0, 0, -12.0], [0, 0, -30.0], [0, 0, -L]], girth=(0.9, 0.6), design="rib", step=2.4,
               sway={"dir": [0, 1, 0], "amp": 0.5, "waves": 0.4})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    edge = K.grown(f"Rim{k}", "Keel", [P(0.8, 0.6), P(TOP * 0.6, 0.2), P(TOP, -0.4), P(TOP + (FOOT - TOP) * 0.5, -L * 0.5), P(FOOT, -L)],
                   girth=(0.6, 0.4), design="rib", step=2.6, sway=heave)
    mid = K.grown(f"Canal{k}", "Keel", [P(0.8, -1.0), P(TOP * 0.36, -L * 0.3), P(FOOT * 0.36, -L)],
                  girth=(0.5, 0.3), design="rib", step=2.6, sway=dict(heave, phase=0.15))
    rib = K.grown(f"Vane{k}", "Keel", [P(0.8, -0.4), P(TOP * 0.72, -L * 0.25), P(FOOT * 0.72, -L)],
                  girth=(0.5, 0.3), design="rib", step=2.6, sway=dict(heave, phase=0.3))
    hem = K.grown(f"Hem{k}", "Keel", [P(0.6, -L + 0.4), P(FOOT * 0.25, -L - 3.2), P(FOOT * 0.5, -L - 4.4), P(FOOT * 0.75, -L - 3.2), P(FOOT, -L + 0.2)],
                  girth=(0.5, 0.4), design="frond", step=2.4, sway=dict(heave, phase=0.45),
                  barbs={"count": 10, "length": [2.0, 2.0], "angle": 80.0, "sides": 1, "flutter": 0.3, "from": 0.1, "to": 0.9})
    limbs += [edge, mid, rib, hem]
    membranes += [{"name": f"Jelly{k}_0", "a": "Keel", "b": f"Canal{k}", "across": 3},
                  {"name": f"Jelly{k}_1", "a": f"Canal{k}", "b": f"Vane{k}", "across": 3},
                  {"name": f"Jelly{k}_2", "a": f"Vane{k}", "b": f"Rim{k}", "across": 3}]
    for i, t in enumerate((0.3, 0.55, 0.8)):
        at, axis = K.along(mid, t)
        prisms.append({"name": f"Canal{k}_{i}", "spindle": f"Canal{k}", "kind": "health", "at": at, "size": [0.8, 4.4, 5.6], "axis": axis})
    for i, t in enumerate((0.38, 0.62, 0.86)):
        at, axis = K.along(rib, t)
        prisms.append({"name": f"Vane{k}_{i}", "spindle": f"Vane{k}", "kind": "health", "at": at, "size": [0.8, 4.4, 5.6], "axis": axis})

PART = member("GreatMedusaWall", N, [keel] + limbs, prisms, membranes,
              premise="A panel of the Great Medusa's bell wall: the cathedral's straight side, scalloped at its foot.",
              feel="The vault draws in, then swells.", rear=L)
