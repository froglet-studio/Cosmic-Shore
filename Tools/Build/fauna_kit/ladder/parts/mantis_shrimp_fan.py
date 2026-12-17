"""MantisShrimpFan: the tail fan: the telson down the middle and two pairs of uropod blades spread either side.

THE REAL ANIMAL: a stomatopod's abdomen ends in a broad telson flanked by the uropods; together they make the tail
fan, which it spreads to brake and steer and uses as a shield when it fights (a peacock mantis shrimp's is ringed
with colour). A child draws: a fan, or a spread hand, at the end of the tail.
THE HYPERSEA'S: N = 2 in the flukes' plane: each side an outer and an inner blade (a spar and a frond edge with a web
between) spread wide from the keel, and the keel itself the plated telson. Exaggerated: the fan as wide as the
carapace is long.
"""
from _env import K, member

N = 2
prisms, membranes, limbs = [], [], []
fan = {"dir": [0, 1, 0], "amp": 2.4, "waves": 0.5, "pow": 1.4}
keel = K.grown("Keel", None, [[0, 0, 2.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -30.0]], girth=(1.2, 0.5), design="spar", step=1.6,
               sway={"dir": [0, 1, 0], "amp": 1.0, "waves": 0.5})
for i, z in enumerate((-8.0, -15.0, -22.0, -28.0)):
    prisms.append({"name": f"Telson{i}", "spindle": "Keel", "kind": "health", "at": [0, 0, z], "size": [1.4, 2.6, 3.6], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    outer = K.grown(f"Outer{k}", "Keel", [P(0.8, -4.0), P(10.0, -8.0), P(22.0, -14.0), P(32.0, -22.0), P(36.0, -30.0)],
                    girth=(0.6, 0.18), design="spar", step=1.4, sway=fan)
    inner = K.grown(f"Inner{k}", "Keel", [P(0.8, -7.0), P(7.0, -14.0), P(14.0, -24.0), P(18.0, -34.0)],
                    girth=(0.5, 0.16), design="spar", step=1.4, sway=dict(fan, phase=0.4))
    edge = K.grown(f"Edge{k}", "Keel", [P(0.8, -12.0), P(3.0, -22.0), P(4.0, -32.0)], girth=(0.32, 0.1), design="frond", step=1.4,
                   sway=dict(fan, phase=0.8))
    limbs += [outer, inner, edge]
    membranes.append({"name": f"WebO{k}", "a": f"Outer{k}", "b": f"Inner{k}", "across": 5})
    membranes.append({"name": f"WebI{k}", "a": f"Inner{k}", "b": f"Edge{k}", "across": 4})
    for i, t in enumerate((0.45, 0.7, 0.95)):
        at, axis = K.along(outer, t)
        prisms.append({"name": f"Outer{k}_{i}", "spindle": f"Outer{k}", "kind": "health", "at": at, "size": [0.6, 2.6, 3.4], "axis": axis})
    for i, t in enumerate((0.6, 0.95)):
        at, axis = K.along(inner, t)
        prisms.append({"name": f"Inner{k}_{i}", "spindle": f"Inner{k}", "kind": "health", "at": at, "size": [0.6, 2.2, 3.0], "axis": axis})

PART = member("MantisShrimpFan", N, [keel] + limbs, prisms, membranes,
              premise="The mantis shrimp's tail fan: telson and spread uropods, a rudder and a shield.",
              feel="A fan snapped open.", rear=30.0, nest=3.0)
