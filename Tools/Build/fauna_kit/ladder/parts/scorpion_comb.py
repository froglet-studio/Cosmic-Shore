"""ScorpionComb: a pecten, the scorpion's comb: a stalk with a long row of teeth that sweeps the ground.

THE REAL ANIMAL: scorpions alone carry pectines, a pair of comb-shaped organs under the second segment of the
mesosoma; each tooth bears thousands of chemical sensors (peg sensilla) that taste the ground as it sweeps, to find
prey, mates and their own trails.
THE HYPERSEA'S: a spar with a comb of teeth on both sides (N = 2; the comb design: a fine shaft, cilia both ways,
light running down it), plated at its root; the colony hangs two from under the body, swept back and out.
"""
from _env import K, member

N = 2
prisms = []
sweep = {"dir": [1, 0, 0], "amp": 1.6, "waves": 0.6, "pow": 1.0}
stalk = K.grown("Stalk", None, [[0, 0, 2.4], [0, 0, -10.0], [0, 0, -22.0], [0, 0, -34.0]], girth=(2.4, 1.2), design="spar", step=1.6, sway=sweep)
rows = []
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rows.append(K.grown(f"Comb{k}", "Stalk", [P(0.8, -4.0), P(4.0, -10.0), P(4.6, -22.0), P(3.0, -34.0)], girth=(0.4, 0.2), design="comb",
                        step=1.8, sway=dict(sweep, phase=0.4)))
    for i in range(2):
        prisms.append({"name": f"Pad{k}_{i}", "spindle": f"Comb{k}", "kind": "health", "at": P(4.4, -12.0 - i * 10.0), "size": [0.8, 2.4, 3.6], "axis": [0, 0, 1]})

PART = member("ScorpionComb", N, [stalk] + rows, prisms,
              premise="A pecten: the scorpion's comb that sweeps and tastes the ground.",
              feel="It sweeps, tasting.", rear=34.0)
