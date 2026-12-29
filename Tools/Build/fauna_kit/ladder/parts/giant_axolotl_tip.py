"""GiantAxolotlTip: the tail's end: the fin closing to a point, and the axolotl's two stings trailing from it.

THE HYPERSEA'S: the last leaf of fin narrows to the point each side; a sting trails from each corner (the body's last
points), so a hunter that bites the tail is stung.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
wave = {"dir": [0, 1, 0], "amp": 2.4, "waves": 0.5, "pow": 1.4}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -8.0], [0, 0, -18.0], [0, 0, -28.0]], girth=(0.6, 0.2), design="core", step=1.6, sway=wave)
for i, z in enumerate((-6.6, -10.0, -13.4, -16.8, -20.2)):
    prisms.append({"name": f"Spine{i}", "spindle": "Keel", "kind": "health", "at": [0, 0, z], "size": [0.9, 0.9, 3.0], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    edge = K.grown(f"Edge{k}", "Keel", [P(0.8, -3.0), P(17.0, -5.0), P(16.0, -14.0), P(9.0, -24.0), P(2.0, -31.0)], girth=(0.3, 0.12), design="frond", step=1.3, sway=wave)
    tip = K.grown(f"Whip{k}", f"Edge{k}", [P(2.0, -31.0), P(3.0, -35.0), P(3.4, -39.0)], girth=(0.2, 0.06), design="whip", step=1.2, sway=dict(wave, amp=1.0))
    limbs += [edge, tip]
    membranes.append({"name": f"Fin{k}", "a": f"Edge{k}", "b": "Keel", "across": 4})
    for i, t in enumerate((0.3, 0.5, 0.7)):
        at, axis = K.along(edge, t)
        prisms.append({"name": f"Leaf{k}_{i}", "spindle": edge["name"], "kind": "health", "at": at, "size": [0.5, 1.8, 2.6], "axis": axis})
    prisms.append({"name": f"Sting{k}", "spindle": f"Whip{k}", "kind": "danger", "role": "stinger", "at": P(3.4, -41.6), "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

PART = member("GiantAxolotlTip", N, [keel] + limbs, prisms, membranes,
              premise="The end of the giant axolotl's tail: the fin closing to a point, a sting trailing from each side.",
              feel="A last flick.", rear=28.0, nest=0.5)
