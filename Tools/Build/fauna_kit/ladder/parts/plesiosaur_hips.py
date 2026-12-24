"""PlesiosaurHips: the rear of the plesiosaur's teardrop body, narrowing to the tail, with the inner reach of the two
hind flippers.

THE REAL ANIMAL: a plesiosaur's hind flippers were nearly as large as its fore flippers, and all four flew; the body
narrowed fast behind the hips into a short tail (from memory, not looked up).
THE HYPERSEA'S: broad in the icon plane, slim across it; the hind flippers leave the hips where the body is still
widest, swept back further than the fore pair, and the colony hangs two more reaches on each (SOCKET).
"""
from _env import K, member, staves, skin

N = 2
L = 40.0
NEST = 7.0
prisms, membranes, fins = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -12.0], [0, 0, -26.0], [0, 0, -L]], girth=(1.0, 0.8), design="core", step=4.5,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
WIDE = [(0.8, 2.4), (14.0, 1.4), (29.0, -4.0), (31.0, -10.0), (27.0, -22.0), (17.0, -32.0), (10.0, -L)]
SLIM = [(0.8, 2.0), (8.0, 1.0), (14.0, -4.0), (15.2, -11.0), (13.5, -22.0), (10.0, -32.0), (8.0, -L)]
DIAG = [(0.8, 1.8), (10.0, 0.8), (20.0, -4.0), (22.0, -11.0), (19.5, -22.0), (13.0, -32.0), (9.0, -L)]
SHAPES = [(90.0, WIDE, [0.86]), (0.0, SLIM, [0.55, 0.85]), (45.0, DIAG, [0.62]), (135.0, DIAG, [0.62])]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 3.4, 6.0), design="rib", step=3.6, sway={"dir": "radial", "amp": 0.3, "waves": 0.3})
skin(N, SHAPES, membranes, across=2)

SPAN, SWEEP, CHORD = 72.0, 18.0, 16.0


def at_z(limb, z):
    """The share along a limb where it first passes z (the limb runs tailward)."""
    return next(t / 100 for t in range(101) if K.along(limb, t / 100)[0][2] <= z)


beat = {"dir": [0, 1, 0], "amp": 1.2, "waves": 0.4, "pow": 1.4}
for k, a in enumerate(K.angles(N, phase=180.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    flank = K.find(wall, f"Stave0_{k}")
    ra, za = K.rz(K.along(flank, at_z(flank, -6.0))[0])
    rm, zm = K.rz(K.along(flank, at_z(flank, -13.0))[0])
    rb, zb = K.rz(K.along(flank, at_z(flank, -20.0))[0])
    zl = za - SWEEP
    lead = K.grown(f"Spar{k}", flank["name"], [P(ra, za), P(ra + 14.0, za - 2.0), P(ra + 30.0, za - 4.0), P(SPAN, zl)],
                   girth=(1.1, 0.8), design="spar", step=4.0, sway=beat)
    hind = K.grown(f"Trail{k}", flank["name"], [P(rb, zb), P(rb + 12.0, zb - 4.0), P(rb + 26.0, zl - CHORD + 1.0), P(SPAN, zl - CHORD)],
                   girth=(0.5, 0.4), design="vein", step=3.6, sway=dict(beat, phase=0.5))
    ray = K.grown(f"Ray{k}", flank["name"], [P(rm, zm), P(rm + 20.0, zm - 3.0), P(SPAN, zl - CHORD / 2)],
                  girth=(0.6, 0.5), design="vein", step=3.6, sway=dict(beat, phase=0.25))
    cap = K.grown(f"Cap{k}", f"Spar{k}", [P(SPAN, zl), P(SPAN + 4.0, zl - 0.25 * CHORD), P(SPAN + 5.5, zl - 0.5 * CHORD), P(SPAN + 4.0, zl - 0.75 * CHORD), P(SPAN, zl - CHORD)],
                  girth=(0.6, 0.4), design="vein", step=2.0, sway=dict(beat, phase=0.6))     # the rounded end of the reach (inside the paddle once it grows)
    fins += [lead, hind, ray, cap]
    membranes.append({"name": f"Web{k}0", "a": f"Spar{k}", "b": f"Ray{k}", "across": 2})
    membranes.append({"name": f"Web{k}1", "a": f"Ray{k}", "b": f"Trail{k}", "across": 2})
    for i, t in enumerate((0.42, 0.64, 0.86)):
        at, axis = K.along(ray, t)
        prisms.append({"name": f"Scale{k}{i}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.8, 6.4, 8.4], "axis": axis})

SOCKET = {"r": SPAN, "z": round(zl - CHORD / 2, 3), "chord": CHORD}

PART = member("PlesiosaurHips", N, [keel] + wall + fins, prisms, membranes,
              premise="The rear of the plesiosaur's body, narrowing to the tail, and the inner reach of its two hind flippers.",
              feel="The hind pair flies a beat behind the fore.", rear=L, nest=NEST)
