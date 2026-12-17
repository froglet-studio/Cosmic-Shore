"""OarfishTail: the end of the ribbon: the blade and its fin narrowing to a point, a sting trailing from the tip.

THE REAL ANIMAL: an oarfish's body tapers to a thin point with no real tail fin; the dorsal fin runs on to the very
end. Many are found with the tail end gone and healed over: they shed it (Roberts 2012, Systematics, Biology and
Distribution of the Species of the Oceanic Oarfish Genus Regalecus, Zoosystema 34:1).
THE HYPERSEA'S: the last length of the blade, flank and fin rim both closing to the keel, then a fine whip with the
oarfish's sting on it: the body's last point.
"""
from _env import K, member

N = 2
L = 60.0         # the taper's length: long and slow, as the real fish's
H = 4.5
F = 10.0
NEST = 4.0
prisms, membranes, limbs = [], [], []
keel = K.grown("Keel", None, [[0, 0, 2.4], [0, 0, -20.0], [0, 0, -40.0], [0, 0, -L]], girth=(0.6, 0.3), design="spar", step=2.0,
               sway={"dir": [1, 0, 0], "amp": 0.8, "waves": 0.5})
lash = K.grown("Lash", "Keel", [[0, 0, -L + 1.0], [0, 0, -L - 6.0], [0, 0, -L - 13.0]], girth=(0.25, 0.08), design="whip", step=1.4,
               sway={"dir": [1, 0, 0], "amp": 2.0, "waves": 0.5, "pow": 1.4})
limbs += [keel, lash]
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    out = K.polar(1.0, a, 0.0)
    flank = K.grown(f"Flank{k}", "Keel", [P(0.7, 2.0), P(H, NEST), P(H * 0.88, -14.0), P(H * 0.6, -32.0), P(H * 0.28, -48.0), P(0.6, -L)], girth=(0.4, 0.2), design="vein", step=2.0,
                    sway={"dir": [1, 0, 0], "amp": 0.6, "waves": 0.5},
                    barbs={"count": 14, "length": [F * 1.3, 2.0], "angle": 62.0, "sides": 1, "dir": out, "flutter": 0.2, "from": 0.12, "to": 0.9})
    rim = K.grown(f"Rim{k}", f"Flank{k}", [P(H, NEST), P(H + F * 0.9, NEST - 1.0), P((H + F) * 0.86, -14.0), P((H + F) * 0.56, -32.0), P((H + F) * 0.26, -48.0), P(0.6, -L - 1.0)],
                  girth=(0.3, 0.15), design="vein", step=2.0, sway={"dir": [1, 0, 0], "amp": 1.8, "waves": 1.0})
    limbs += [flank, rim]
    membranes.append({"name": f"Blade{k}", "a": "Keel", "b": f"Flank{k}", "across": 3})
    membranes.append({"name": f"Fin{k}", "a": f"Flank{k}", "b": f"Rim{k}", "across": 3})
    for i, t in enumerate((0.4, 0.62)):
        at, axis = K.along(flank, t)
        prisms.append({"name": f"Scale{k}_{i}", "spindle": f"Flank{k}", "kind": "health", "at": [at[0] * 0.8, at[1] * 0.8, at[2]], "size": [0.5, 2.2, 4.0], "axis": axis})
    at, axis = K.along(rim, 0.35)
    prisms.append({"name": f"Ray{k}", "spindle": f"Rim{k}", "kind": "health", "at": at, "size": [0.5, 1.6, 4.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Lash", "kind": "danger", "role": "stinger", "at": [0, 0, -L - 15.0], "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

PART = member("OarfishTail", N, limbs, prisms, membranes,
              premise="The end of the oarfish's ribbon: blade and fin narrowing to a point, the sting trailing from it.",
              feel="A fine point that flicks.", rear=L, nest=NEST)
