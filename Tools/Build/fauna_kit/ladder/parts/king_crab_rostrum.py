"""KingCrabRostrum: the king crab's brow: the long forked spike (the rostrum) that leads its shell, with two short
eyestalks either side of it.

THE REAL ANIMAL: a king crab's carapace ends in front in a rostrum, a stout spike with a pair of spines at its root
and often a forked tip; the two stalked compound eyes sit in notches either side of it (from memory, not looked up).
THE HYPERSEA'S: a member set facing the tail (so its prisms trail its own crystal, the Atlas beetle's lesson), its
crystal at the shell's front point and the spike reaching ahead; the two side spines and the two stalks are each the
same thing twice (N = 2), the stalks ending in a bulb of plates.
"""
from _env import K, member

N = 2
L = 30.0
prisms, limbs = [], []
lead = {"dir": "radial", "amp": 0.4, "waves": 0.3}
spike = K.grown("Spike", None, [[0, 0, 2.4], [0, 0, -10.0], [0, 0, -22.0], [0, 0, -L]], girth=(3.0, 0.1), design="spar", step=1.8,
                sway={"dir": [1, 0, 0], "amp": 0.4, "waves": 0.3},
                barbs={"count": 6, "length": [3.0, 1.5], "angle": 55.0, "sides": 2, "dir": [1, 0, 0], "flutter": 0.1, "from": 0.2, "to": 0.85})
limbs.append(spike)
for t in (0.4, 0.6, 0.8):
    at, ax = K.along(spike, t)
    prisms.append({"name": f"Ridge{int(t * 100)}", "spindle": "Spike", "kind": "health", "at": at, "size": [1.4, 1.4, 4.0], "axis": ax})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    limbs.append(K.grown(f"Prong{k}", "Spike", [P(0.6, -2.0), P(5.0, -7.0), P(9.0, -14.0)], girth=(1.4, 0.05), design="spar", step=2.0,
                         sway=dict(lead, phase=0.3 * k)))
    stalk = K.grown(f"Stalk{k}", "Spike", [P(0.6, -1.0), P(7.0, -3.0), P(12.0, -6.0), P(14.0, -8.0)], girth=(1.6, 1.0), design="rib", step=2.0,
                    sway=dict(lead, phase=0.5 + 0.3 * k))
    limbs.append(stalk)
    for i, t in enumerate((0.55, 0.95)):
        at, ax = K.along(stalk, t)
        prisms.append({"name": f"Bulb{k}_{i}", "spindle": f"Stalk{k}", "kind": "health", "at": at, "size": [2.6, 2.6, 2.6] if i else [1.2, 1.2, 2.4], "axis": ax})

PART = member("KingCrabRostrum", N, limbs, prisms,
              premise="The king crab's brow: a long spined spike leading the shell, two stalked bulbs beside it.",
              feel="It points the way the crab goes.", rear=L)
