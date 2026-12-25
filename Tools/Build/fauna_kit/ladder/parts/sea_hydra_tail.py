"""SeaHydraTail: one reach of the Ruby Hydra's long tail: a smooth tube that tapers only a little along itself, so a
chain of twenty-five reaches runs on as one long whip.

THE REAL ANIMAL: none (a creature of story); sea serpents of old charts trail tails as long as their bodies.
THE HYPERSEA'S: like the necks, a smooth tube of eight staves, nested deep in the reach ahead, plated down its sides.
"""
from _env import K, member

N = 2
L = 30.0
NEST = 6.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -L]], girth=(0.7, 0.5), design="core", step=3.0,
               sway={"dir": [1, 0, 0], "amp": 0.6, "waves": 0.4})
PROF = {0.0: (10.4, 9.6), 90.0: (9.0, 8.3), 45.0: (9.8, 9.0), 135.0: (9.8, 9.0)}      # radius at the front and the rear
plates = {0.0: [0.42, 0.62, 0.84], 90.0: [0.42, 0.8], 45.0: [0.55], 135.0: []}
staves_ = []
for off, (r0, r1) in PROF.items():
    for k, a in enumerate(K.angles(N, phase=90.0 + off)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        name = f"Line{int(off)}_{k}"
        st = K.grown(name, "Keel", [P(0.8, 2.0), P(0.6 * r0, 1.0), P(r0 * 0.97, -3.0), P(r0, -8.0), P(0.5 * (r0 + r1), -18.0), P(r1, -L)],
                     girth=(0.34, 0.2), design="rib", step=3.0, sway={"dir": "radial", "amp": 0.5, "waves": 0.4})
        staves_.append((off + 180.0 * k, st))
        for i, t in enumerate(plates[off]):
            at, axis = K.along(st, t)
            prisms.append({"name": f"Plate{int(off)}_{k}_{i}", "spindle": name, "kind": "health", "at": at, "size": [0.5, 2.6, 5.0], "axis": axis})
ring = sorted(staves_, key=lambda x: x[0] % 360.0)
for i, (_, st) in enumerate(ring):
    membranes.append({"name": f"Skin{i}", "a": st["name"], "b": ring[(i + 1) % len(ring)][1]["name"], "across": 2})

PART = member("SeaHydraTail", N, [keel] + [s for _, s in staves_], prisms, membranes,
              premise="A reach of the hydra's long tail: a smooth tube, tapering a little.",
              feel="It drives the whole beast in slow waves.", rear=L, nest=NEST)
