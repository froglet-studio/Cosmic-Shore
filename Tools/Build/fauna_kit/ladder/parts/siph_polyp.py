"""SiphPolyp: a station of the feeding stem (a cormidium): two feeding polyps, each with one long stinging tentacle.

THE REAL ANIMAL: behind the bells the stem repeats one unit again and again: a feeding polyp (a mouth on a stalk,
which eats for the whole colony), its single long tentacle hung with side branches of stinging cells, and leaf-like
bracts. Spread out, the tentacles make a curtain of fishing lines.
THE HYPERSEA'S: the two polyps are the body's N = 2: a ruffled trumpet each, and from its root a line that trails
far behind with side branches, a sting at its end. The colony turns each station a sixth round, so the curtain
goes all the way round.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
drift = {"dir": "tangent", "amp": 3.5, "waves": 1.2, "pow": 1.2}
stem = K.grown("Stem", None, [[0, 0, 2.6], [0, 0, -6.0], [0, 0, -14.0], [0, 0, -22.0]], girth=(0.7, 0.6), design="core", step=1.6,
               sway={"dir": [1, 0, 0], "amp": 0.8, "waves": 0.5})
for i, z in enumerate((-7.0, -11.6, -16.2, -20.0)):
    prisms.append({"name": f"Node{i}", "spindle": "Stem", "kind": "health", "at": [0, 0, z], "size": [1.2, 1.2, 3.0], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    mouth = K.grown(f"Mouth{k}", "Stem", [P(1.0, -4.0), P(6.0, -6.0), P(10.0, -11.0), P(12.0, -18.0)], girth=(1.6, 3.4), design="frill", step=1.5,
                    sway={"dir": "radial", "amp": 1.2, "waves": 0.6})
    line = K.grown(f"Line{k}", "Stem", [P(1.0, -9.0), P(9.0, -14.0), P(22.0, -26.0), P(33.0, -46.0), P(40.0, -70.0), P(44.0, -96.0), P(45.0, -118.0)],
                   girth=(0.5, 0.14), design="whip", step=2.0,
                   barbs={"count": 18, "length": [8.0, 3.0], "angle": 70.0, "sides": 2, "flutter": 0.2, "from": 0.2, "to": 0.96},
                   sway=drift)
    limbs += [mouth, line]
    for i, t in enumerate((0.4, 0.66, 0.92)):
        at, axis = K.along(mouth, t)
        prisms.append({"name": f"Bract{k}_{i}", "spindle": f"Mouth{k}", "kind": "health", "at": at, "size": [0.6, 2.4, 3.0], "axis": axis})
    for i, t in enumerate((0.34, 0.5, 0.66, 0.82)):
        at, axis = K.along(line, t)
        prisms.append({"name": f"Knot{k}_{i}", "spindle": f"Line{k}", "kind": "health", "at": at, "size": [0.8, 0.8, 2.6], "axis": axis})
    prisms.append({"name": f"Sting{k}", "spindle": f"Line{k}", "kind": "danger", "role": "stinger", "at": P(45.0, -122.0),
                   "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

PART = member("SiphPolyp", N, [stem] + limbs, prisms, membranes,
              premise="A station of the siphonophore's feeding stem: two mouths and two long stinging lines.",
              feel="A slow curtain of lines.", rear=22.0)
