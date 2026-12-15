"""OarfishOar: the length of ribbon behind the head that carries the two oars: the long pelvic rays with paddle tips.

THE REAL ANIMAL: the oarfish is named for its pelvic fins: each a single very long ray, just behind the head, ending
in a flattened, paddle-like tip (the "oar"). They are not used to row; held out, they may taste or feel the water.
THE HYPERSEA'S: exaggerated: each oar is twice the body's depth and swept back, a paddle of membrane and two
plates at its end. With no up, the two oars stand out of the blade's plane, one each way (N = 2), so the flat ribbon
shows them from the side and from above alike. The rest is a segment of the ribbon (OarfishSeg's own numbers).
"""
from _env import K, member

N = 2
L = 30.0         # the segment's length: the next one's crystal sits this far behind
H = 4.5          # the blade's half-depth (keel to flank)
F = 10.0         # the fin's height outside the flank
NEST = 4.0
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -L]], girth=(0.7, 0.6), design="spar", step=2.0,
               sway={"dir": [1, 0, 0], "amp": 0.3, "waves": 0.4})
limbs.append(keel)
ripple = {"dir": [1, 0, 0], "amp": 1.6, "waves": 1.0}          # the fin's wave runs across the blade's flat (x)
for k, a in enumerate(K.angles(N, phase=90.0)):                  # the blade stands in the y-z plane
    P = lambda r, z, a=a: K.polar(r, a, z)
    out = K.polar(1.0, a, 0.0)
    flank = K.grown(f"Flank{k}", "Keel", [P(0.7, 2.0), P(H, NEST), P(H, -8.0), P(H, -19.0), P(H, -L)], girth=(0.45, 0.4), design="vein", step=2.0,
                    sway={"dir": [1, 0, 0], "amp": 0.5, "waves": 0.5},
                    barbs={"count": 11, "length": [F * 1.3, F * 1.3], "angle": 62.0, "sides": 1, "dir": out, "flutter": 0.2, "from": 0.16, "to": 0.98})
    rim = K.grown(f"Rim{k}", f"Flank{k}", [P(H, NEST), P(H + F * 0.9, NEST - 1.0), P(H + F, -10.0), P(H + F, -20.0), P(H + F, -L - 3.0)],
                  girth=(0.35, 0.3), design="vein", step=2.0, sway=ripple)
    limbs += [flank, rim]
    membranes.append({"name": f"Blade{k}", "a": "Keel", "b": f"Flank{k}", "across": 3})
    membranes.append({"name": f"Fin{k}", "a": f"Flank{k}", "b": f"Rim{k}", "across": 3})
    for i, t in enumerate((0.45, 0.72, 0.95)):
        at, axis = K.along(flank, t)
        prisms.append({"name": f"Scale{k}_{i}", "spindle": f"Flank{k}", "kind": "health", "at": [at[0] * 0.8, at[1] * 0.8, at[2]], "size": [0.5, 2.6, 4.2], "axis": axis})
    for i, t in enumerate((0.55, 0.9)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Ray{k}_{i}", "spindle": f"Rim{k}", "kind": "health", "at": at, "size": [0.5, 1.6, 4.0], "axis": axis})

OAR = 50.0       # the oar's angle round the travel axis from the blade's flat (degrees): out of the blade plane
for k, a in enumerate(K.angles(N, phase=OAR)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    oar = K.grown(f"Oar{k}", "Keel", [[0, 0, -2.0], P(3.0, -4.0), P(20.0, -14.0), P(38.0, -32.0), P(47.0, -50.0), P(52.0, -72.0)],
                  girth=(0.5, 0.25), design="spar", step=2.4, sway={"dir": "radial", "amp": 2.4, "waves": 0.5, "pow": 1.5})
    fore = K.grown(f"Paddle{k}", f"Oar{k}", [P(47.0, -50.0), P(54.0, -60.0), P(59.0, -72.0), P(56.0, -84.0)],
                   girth=(0.3, 0.2), design="vein", step=2.0, sway={"dir": "radial", "amp": 2.6, "waves": 0.5, "phase": 0.4})
    aft = K.grown(f"Spoon{k}", f"Oar{k}", [P(47.0, -50.0), P(46.0, -62.0), P(49.0, -76.0), P(56.0, -84.0)],
                  girth=(0.3, 0.2), design="vein", step=2.0, sway={"dir": "radial", "amp": 2.6, "waves": 0.5, "phase": 0.5})
    limbs += [oar, fore, aft]
    membranes.append({"name": f"PaddleWeb{k}", "a": f"Paddle{k}", "b": f"Spoon{k}", "across": 3})     # the paddle at the oar's tip only
    for i, t in enumerate((0.45, 0.8)):
        at, axis = K.along(fore, t)
        prisms.append({"name": f"Spoon{k}_{i}", "spindle": f"Paddle{k}", "kind": "health", "at": at, "size": [0.6, 2.4, 4.6], "axis": axis})

PART = member("OarfishOar", N, limbs, prisms, membranes,
              premise="The ribbon behind the oarfish's head, with the two long oars: single rays ending in paddles.",
              feel="Two long feelers held out like oars.", rear=L, nest=NEST)
