"""PlesiosaurTail: one reach of the plesiosaur's short tail: a smooth tube tapering toward the point.

THE REAL ANIMAL: a plesiosaur's tail was short, a quarter of its length or less, tapering from the hips (from memory,
not looked up).
THE HYPERSEA'S: like the neck, a smooth tube of eight long staves, nested deep in the reach ahead; it narrows along
itself so a chain of reaches runs on as one cone.
"""
from _env import K, member

N = 2
L = 28.0
NEST = 6.0
prisms, membranes = [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -L]], girth=(0.7, 0.5), design="core", step=3.0,
               sway={"dir": [1, 0, 0], "amp": 0.6, "waves": 0.4})
PROF = {90.0: (11.0, 8.4), 0.0: (9.0, 7.0), 45.0: (10.0, 7.7), 135.0: (10.0, 7.7)}      # radius at the front and the rear
plates = {90.0: [0.5, 0.85], 0.0: [0.7], 45.0: [], 135.0: []}
staves_ = []
for off, (r0, r1) in PROF.items():
    for k, a in enumerate(K.angles(N, phase=90.0 + off)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        name = f"Line{int(off)}_{k}"
        st = K.grown(name, "Keel", [P(0.8, 2.0), P(0.6 * r0, 1.0), P(r0 * 0.95, -3.0), P(r0, -8.0), P(0.5 * (r0 + r1), -18.0), P(r1, -L)],
                     girth=(0.34, 0.2), design="rib", step=3.0, sway={"dir": "radial", "amp": 0.5, "waves": 0.4})
        staves_.append((off + 180.0 * k, st))
        for i, t in enumerate(plates[off]):
            at, axis = K.along(st, t)
            prisms.append({"name": f"Plate{int(off)}_{k}_{i}", "spindle": name, "kind": "health", "at": at, "size": [0.5, 2.6, 5.4], "axis": axis})
ring = sorted(staves_, key=lambda x: x[0] % 360.0)
for i, (_, st) in enumerate(ring):
    membranes.append({"name": f"Skin{i}", "a": st["name"], "b": ring[(i + 1) % len(ring)][1]["name"], "across": 2})

PART = member("PlesiosaurTail", N, [keel] + [s for _, s in staves_], prisms, membranes,
              premise="A reach of the plesiosaur's short tail: a smooth tapering tube.",
              feel="It trims and steers.", rear=L, nest=NEST)
