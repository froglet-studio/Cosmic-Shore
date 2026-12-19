"""OarfishSeg: one length of the oarfish's ribbon: a flat silver blade of body with the red dorsal fin along its edge.

THE REAL ANIMAL: the giant oarfish (Regalecus glesne) is the longest bony fish, up to about 8 m: a body so
compressed it is a ribbon, deep but only a few centimetres thick, silver with dark streaks, and ONE dorsal fin of
some 400 red rays running from the crest on its head to the tip of its tail. It swims by passing waves down that fin
(amiiform swimming) while the body stays straight (Benfield et al. 2013, J. Fish Biol. 83:28).
THE HYPERSEA'S: with no up, the fin runs along BOTH edges of the ribbon (N = 2): a keel, two flanks that make the
blade, a skin between keel and flank, and outside each flank a fin of rays to a rim that ripples. The colony lays
these end to end, each a little slimmer than the one before, so the ribbon runs on with no waist.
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

PART = member("OarfishSeg", N, limbs, prisms, membranes,
              premise="A length of the oarfish's ribbon: a flat silver blade edged with a red fin that ripples.",
              feel="A long blade that does not bend; only its fringe moves.", rear=L, nest=NEST)
