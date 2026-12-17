"""CentipedeSeg: one trunk segment of the giant centipede: a flat armoured ring (a tergite) and ONE pair of very long
curved walking limbs, splayed straight out to the sides and sweeping back to hooked tips.

THE REAL ANIMAL: Scolopendra: 21 to 23 trunk segments, each with one pair of legs; each segment is a flat plate
(tergite above, sternite below) and the legs splay out wide and curve down and back. A child draws: a long flat
striped stick with a comb of curved lines out both sides.
THE HYPERSEA'S: N = 2 about the travel axis, so the pair is the same limb turned half round; with no up the limbs
splay IN the plate's own plane (out and back), the way a child draws them from above. EXAGGERATED: a limb reaches
three and a half times the plate's half-width (a real leg is about one and a half), and hooks back at the tip, so the
comb of legs is the first thing a stranger sees. Each limb is a spurred spar with a hind line close behind it and a web between
(a flat blade of a limb: its surface), three plates and a hooked tarsal claw.
"""
from _env import K, member, staves, skin

N = 2
L = 20.0
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -13.0], [0, 0, -L]], girth=(0.8, 0.7), design="core", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
# a flat plate: wide where the limbs root (x), thin across (y); phase 90 + off: off 90 is the side (x), off 0 the thin face (y)
SHAPES = [
    (90.0, [(1.0, 2.2), (10.0, 1.0), (15.0, -4.0), (15.4, -12.0), (14.6, -L)], [0.55, 0.85]),
    (0.0, [(1.0, 2.0), (6.0, 1.0), (8.0, -4.0), (8.4, -12.0), (7.8, -L)], [0.6]),
    (45.0, [(1.0, 2.0), (8.0, 0.8), (12.0, -4.0), (12.4, -12.0), (11.6, -L)], []),
    (135.0, [(1.0, 2.0), (8.0, 0.8), (12.0, -4.0), (12.4, -12.0), (11.6, -L)], []),
]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.7, 4.0, 5.0), step=2.6, sway={"dir": "radial", "amp": 0.5, "waves": 0.4})
skin(N, SHAPES, membranes, across=2)
stride = {"dir": [0, 0, 1], "amp": 1.8, "waves": 0.5, "pow": 1.3}
for k, a in enumerate(K.angles(N, phase=180.0)):      # the same angles as the side staves (phase 90 + 90)
    P = lambda r, z, a=a: K.polar(r, a, z)
    side = K.find(wall, f"Stave0_{k}")
    r0, z0 = K.rz(K.along(side, 0.45)[0])
    limb = K.grown(f"Limb{k}", side["name"], [P(r0, z0), P(r0 + 15.0, z0 - 2.0), P(r0 + 28.0, z0 - 8.0), P(r0 + 38.0, z0 - 17.0),
                                              P(r0 + 45.0, z0 - 28.0), P(r0 + 48.0, z0 - 38.0), P(r0 + 46.0, z0 - 44.0)],
                   girth=(1.5, 0.35), design="spar", step=2.2, sway=stride,
                   barbs={"count": 5, "length": [3.0, 1.6], "angle": 60.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.05, "from": 0.15, "to": 0.7})
    r1, z1 = K.rz(K.along(side, 0.85)[0])
    tendon = K.grown(f"Tendon{k}", side["name"], [P(r1, z1), P(r0 + 14.0, z0 - 4.6), P(r0 + 27.0, z0 - 10.6), P(r0 + 36.6, z0 - 19.4), P(r0 + 43.4, z0 - 30.0), P(r0 + 46.0, z0 - 44.0)],
                     girth=(0.5, 0.2), design="vein", step=2.4, sway=dict(stride, phase=0.3))
    limbs += [limb, tendon]
    membranes.append({"name": f"Web{k}", "a": f"Limb{k}", "b": f"Tendon{k}", "across": 2})
    for i, t in enumerate((0.2, 0.45, 0.68)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Joint{k}_{i}", "spindle": f"Limb{k}", "kind": "health", "at": at, "size": [1.2, 2.6, 3.6], "axis": axis})
    at, axis = K.along(limb, 0.95)
    prisms.append({"name": f"Tarsus{k}", "spindle": f"Limb{k}", "kind": "health", "at": at, "size": [0.8, 1.4, 4.2], "axis": axis})

PART = member("CentipedeSeg", N, [keel] + wall + limbs, prisms, membranes,
              premise="A trunk segment of the giant centipede: a flat armoured plate and one pair of very long curved limbs.",
              feel="Its limbs swing a beat after the pair ahead: a wave running forward.", rear=L, nest=3.6)
