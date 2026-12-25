"""PterosaurWingtip: the end of the pterosaur's wing: the last joints of the fourth finger, the skin closing to a point.

THE REAL ANIMAL: the wing-finger of a pterosaur (four long phalanges of digit IV) runs out to the wing's tip, and the
membrane narrows along it to a sharp point; in Pteranodon the finger is about half the wing's length (Bennett 2001,
Palaeontographica A 260:1, from memory, not looked up).
THE HYPERSEA'S: the wing chain ends in this: the skin (N = 2) starts as wide as the last panel's end and its rims curve
in to one point on the finger bone, a long tip drawn out past where the straight rims would meet (exaggerated: the tip
is the wing's longest piece, a spear-point to answer the beak).
"""
from _env import K, member

N = 2
L = 150.0
R = 30.0
NEST = 4.0
prisms, membranes, limbs = [], [], []
flap = {"dir": [0, 1, 0], "amp": 2.2, "waves": 0.5, "pow": 1.6}
bone = K.grown("Finger", None, [[0, 0, 2.6], [0, 0, -40.0], [0, 0, -95.0], [0, 0, -L]], girth=(1.3, 0.3), design="spar", step=4.0, sway=flap)
limbs.append(bone)
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    fib = K.grown(f"Fibre{k}", "Finger", [[0, 0, 0.6], P(0.3 * R, 1.6), P(0.5 * R, 0.6), P(0.36 * R, -L * 0.4), P(0.14 * R, -L * 0.75), P(0, -L)],
                  girth=(0.45, 0.2), design="vein", step=4.0, sway=dict(flap, phase=0.4))
    rim = K.grown(f"Rim{k}", "Finger", [[0, 0, 2.4], P(R * 0.55, NEST), P(R, NEST), P(R * 0.78, -L * 0.3), P(R * 0.4, -L * 0.62), P(0, -L)],
                  girth=(0.6, 0.15), design="vein", step=4.0, sway=dict(flap, phase=0.8))
    limbs += [fib, rim]
    membranes.append({"name": f"Skin{k}0", "a": "Finger", "b": f"Fibre{k}", "across": 2})
    membranes.append({"name": f"Skin{k}1", "a": f"Fibre{k}", "b": f"Rim{k}", "across": 2})
    for i, t in enumerate((0.3, 0.46, 0.62)):
        at, axis = K.along(fib, t)
        prisms.append({"name": f"Scale{k}{i}", "spindle": fib["name"], "kind": "health", "at": at, "size": [0.6, 3.6, 9.0], "axis": axis})
    for i, t in enumerate((0.4, 0.58, 0.76)):
        at, axis = K.along(rim, t)
        prisms.append({"name": f"Edge{k}{i}", "spindle": rim["name"], "kind": "health", "at": at, "size": [0.5, 2.4, 8.0], "axis": axis})
for i, t in enumerate((0.72, 0.86)):
    at, axis = K.along(bone, t)
    prisms.append({"name": f"Point{i}", "spindle": "Finger", "kind": "health", "at": at, "size": [1.0, 1.0, 9.0], "axis": axis})

PART = member("PterosaurWingtip", N, limbs, prisms, membranes,
              premise="The end of the pterosaur's wing: the skin closing to one long point on the finger bone.",
              feel="The beat is widest here.", rear=L, nest=NEST)
