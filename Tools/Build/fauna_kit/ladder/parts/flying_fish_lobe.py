"""FlyingFishLobe: the long lower lobe of the flying fish's tail: a slim blade that runs on past the fork.

THE REAL ANIMAL (Exocoetidae): the tail is hypocercal: its LOWER lobe is much longer and stiffer than the upper, and it
is the last thing left in the water at take-off, sculling up to 50 to 70 beats a second while the spread wings already
lift the fish clear (Davenport 1994, Rev. Fish Biol. Fish. 4:184; from memory, not looked up). A child draws the fork
with one long prong.
THE HYPERSEA'S: a member is the same N times round its axis, so a lopsided fork cannot be one member; the colony lays
this blade along ONE lobe of the body's equal fork, so that lobe runs on about twice as far (the colony is lopsided,
the members are not). A slim leaf: a spar, a ray and a rim either side (N = 2), skin between.
"""
from _env import K, member

N = 2
LONG = 80.0
prisms, membranes, limbs = [], [], []
scull = {"dir": [0, 1, 0], "amp": 2.6, "waves": 0.5, "pow": 1.6}
spar = K.grown("Spar", None, [[0, 0, 2.4], [0, 0, -0.35 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(0.8, 0.25), design="spar",
               step=2.6, sway=scull)
limbs.append(spar)
for i, s in enumerate((0.68, 0.8, 0.92)):
    at, axis = K.along(spar, s)
    prisms.append({"name": f"Blade{i}", "spindle": "Spar", "kind": "health", "at": at, "size": [0.6, 1.4, 4.0], "axis": axis})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rim = K.grown(f"Rim{k}", "Spar", [[0, 0, 2.0], P(3.0, -4.0), P(3.4, -0.3 * LONG), P(2.8, -0.6 * LONG), P(1.6, -0.86 * LONG), [0, 0, -LONG - 3.0]],
                  girth=(0.4, 0.2), design="frond", step=2.6, sway=dict(scull, phase=0.6))
    limbs.append(rim)
    membranes.append({"name": f"Web{k}", "a": "Spar", "b": rim["name"], "across": 2})
    at, axis = K.along(rim, 0.7)
    prisms.append({"name": f"Edge{k}", "spindle": rim["name"], "kind": "health", "at": at, "size": [0.5, 1.4, 3.4], "axis": axis})

PART = member("FlyingFishLobe", N, limbs, prisms, membranes,
              premise="The long lower lobe of the flying fish's tail: the blade that sculls last, when the wings already lift.",
              feel="A fast scull.", sway_hz=1.4, rear=LONG, nest=1.0)
