"""PlesiosaurChest: the front of the plesiosaur's broad teardrop body, widening from the neck, with the inner reach of
the two fore flippers.

THE REAL ANIMAL: a plesiosaur's trunk was short, broad and stiff, flattened top to bottom and boxed in by a belly
basket of gastralia; the great flipper girdles were plates of bone under the body (from memory, not looked up).
THE HYPERSEA'S: the body is broad in the icon plane (the plane of the flippers) and slim across it, so from above it
is a wide teardrop and edge-on a lens. N = 2: the two fore flippers are one flipper turned half round, each a leading
spar swept back from the shoulder and a hind edge, webbed, carrying four scales; the colony hangs two more reaches on
the end of each (SOCKET), so the flipper runs on far beyond the body.
"""
from _env import K, member, staves, skin

N = 2
L = 40.0
NEST = 6.0
prisms, membranes, fins = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -12.0], [0, 0, -26.0], [0, 0, -L]], girth=(1.0, 0.9), design="core", step=3.0,
               sway={"dir": [0, 1, 0], "amp": 0.3, "waves": 0.3})
# (off, profile, plates): off 90 = the icon plane (wide), off 0 = across it (slim)
WIDE = [(0.8, 2.4), (7.0, 1.4), (10.0, -4.0), (17.0, -12.0), (26.0, -24.0), (31.0, -33.0), (33.0, -L)]
SLIM = [(0.8, 2.0), (6.0, 1.0), (8.5, -4.0), (11.0, -14.0), (14.0, -26.0), (15.5, -L)]
DIAG = [(0.8, 1.8), (6.4, 0.8), (9.0, -4.0), (14.0, -13.0), (20.0, -25.0), (23.0, -L)]
SHAPES = [(90.0, WIDE, [0.84]), (0.0, SLIM, [0.6, 0.85]), (45.0, DIAG, [0.8]), (135.0, DIAG, [0.8])]
wall = staves(N, "Keel", SHAPES, prisms, plate=(0.6, 3.4, 6.0), design="rib", step=3.0, sway={"dir": "radial", "amp": 0.3, "waves": 0.3})
skin(N, SHAPES, membranes, across=3)

# the fore flipper's inner reach: out from the shoulder, swept back, ending in a chord the next reach takes up
SPAN, SWEEP, CHORD = 78.0, 12.0, 18.0
beat = {"dir": [0, 1, 0], "amp": 1.2, "waves": 0.4, "pow": 1.4}
for k, a in enumerate(K.angles(N, phase=180.0)):          # the same angles as the WIDE staves
    P = lambda r, z, a=a: K.polar(r, a, z)
    shoulder = K.find(wall, f"Stave0_{k}")
    ra, za = K.rz(K.along(shoulder, 0.5)[0])
    rb, zb = K.rz(K.along(shoulder, 0.86)[0])
    zl = za + 2.0 - SWEEP                                   # the leading edge's end
    lead = K.grown(f"Spar{k}", shoulder["name"], [P(ra, za), P(ra + 14.0, za), P(ra + 34.0, za + 1.0), P(SPAN, zl)],
                   girth=(1.1, 0.8), design="spar", step=3.4, sway=beat)
    hind = K.grown(f"Trail{k}", shoulder["name"], [P(rb, zb), P(rb + 12.0, zb - 3.0), P(rb + 30.0, zl - CHORD + 2.0), P(SPAN, zl - CHORD)],
                   girth=(0.5, 0.4), design="vein", step=3.0, sway=dict(beat, phase=0.5))
    rm, zm = K.rz(K.along(shoulder, 0.68)[0])
    ray = K.grown(f"Ray{k}", shoulder["name"], [P(rm, zm), P(rm + 22.0, zm - 2.0), P(SPAN, zl - CHORD / 2)],
                  girth=(0.6, 0.5), design="vein", step=3.0, sway=dict(beat, phase=0.25))
    cap = K.grown(f"Cap{k}", f"Spar{k}", [P(SPAN, zl), P(SPAN + 4.0, zl - 0.25 * CHORD), P(SPAN + 5.5, zl - 0.5 * CHORD), P(SPAN + 4.0, zl - 0.75 * CHORD), P(SPAN, zl - CHORD)],
                  girth=(0.6, 0.4), design="vein", step=2.0, sway=dict(beat, phase=0.6))     # the rounded end of the reach (inside the paddle once it grows)
    fins += [lead, hind, ray, cap]
    membranes.append({"name": f"Web{k}0", "a": f"Spar{k}", "b": f"Ray{k}", "across": 2})
    membranes.append({"name": f"Web{k}1", "a": f"Ray{k}", "b": f"Trail{k}", "across": 2})
    for i, t in enumerate((0.4, 0.62, 0.84)):
        at, axis = K.along(ray, t)
        prisms.append({"name": f"Scale{k}{i}", "spindle": ray["name"], "kind": "health", "at": at, "size": [0.8, 7.0, 9.0], "axis": axis})

# where the next reach of each flipper joins (the end of the ray), and the way it carries on (outward, swept back)
SOCKET = {"r": SPAN, "z": round(zl - CHORD / 2, 3), "chord": CHORD}

PART = member("PlesiosaurChest", N, [keel] + wall + fins, prisms, membranes,
              premise="The front of the plesiosaur's broad body, and the inner reach of its two great fore flippers.",
              feel="A broad body that flies on its flippers.", rear=L, nest=NEST)
