"""CombJellyAuricle: a pair of the comb jelly's auricles: two small fringed flaps that curl out beside the mouth,
between the great lobes.

THE REAL ANIMAL: Mnemiopsis and Bolinopsis carry four auricles, narrow ciliated flaps beside the mouth between the
oral lobes; their cilia beat to drive a feeding current over the lobes (from memory, not looked up: Mayer 1912;
Colin et al. 2010, PNAS 107:17223).
THE HYPERSEA'S: one member carries two auricles (N = 2): hooked fingers curling out and back from its crystal,
each fringed with cilia and webbed to a short keel. Two members: four auricles.
"""
from _env import K, member

N = 2
L = 16.0
prisms, membranes, limbs = [], [], []
beat = {"dir": [1, 0, 0], "amp": 1.4, "waves": 0.8}
keel = K.grown("Keel", None, [[0, 0, 1.2], [0, 0, -4.0], [0, 0, -9.0], [0, 0, -12.0]], girth=(0.6, 0.4), design="rib", step=2.0,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.3})
limbs.append(keel)
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    hook = K.grown(f"Hook{k}", "Keel", [P(0.6, -0.8), P(4.5, -2.5), P(8.0, -6.5), P(8.5, -11.5), P(5.5, -L), P(2.5, -13.0)], girth=(0.45, 0.2),
                   design="frond", step=2.0,
                   barbs={"count": 12, "length": [1.6, 2.8], "angle": 75.0, "sides": 2, "flutter": 0.4, "from": 0.1, "to": 0.95},
                   sway=dict(beat, phase=0.5 * k))
    limbs.append(hook)
    membranes.append({"name": f"Web{k}", "a": "Keel", "b": f"Hook{k}", "across": 2})
    for i, t in enumerate((0.45, 0.72)):
        at, axis = K.along(hook, t)
        prisms.append({"name": f"Flap{k}_{i}", "spindle": f"Hook{k}", "kind": "health", "at": at, "size": [0.8, 2.2, 3.0], "axis": axis})

PART = member("CombJellyAuricle", N, limbs, prisms, membranes,
              premise="Two of the comb jelly's auricles: fringed hooks beside the mouth that whip up its feeding current.",
              feel="They flicker, never still.", rear=12.0)
