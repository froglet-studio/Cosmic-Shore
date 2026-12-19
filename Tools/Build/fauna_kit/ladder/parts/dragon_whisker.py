"""DragonWhisker: one reach of a dragon's whisker: a long fine line streaming back, two threads wound round it.

THE REAL ANIMAL: none (deliberately bonkers). A lung's whiskers (its barbels) stream from the snout further than
its head is long; a child draws two long wavy lines.
THE HYPERSEA'S: a whip with two threads (N = 2) and beads of light; the colony strings two reaches on each side.
"""
from _env import K, member

N = 2
L = 90.0
prisms = []
stream = {"dir": [1, 0, 0], "amp": 4.0, "waves": 1.0, "pow": 1.2}
line = K.grown("Line", None, [[0, 0, 2.4], [0, 0, -22.0], [0, 0, -45.0], [0, 0, -68.0], [0, 0, -L]], girth=(1.4, 0.8), design="whip", step=1.8, sway=stream)
threads = []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    threads.append(K.grown(f"Thread{k}", "Line", [P(0.8, -1.0), P(2.6, -10.0), P(2.6, -45.0), P(2.6, -80.0), P(0.8, -L)], girth=(0.3, 0.15),
                           design="whip", step=2.0, sway=dict(stream, phase=0.25)))
for i in range(6):
    prisms.append({"name": f"Bead{i}", "spindle": "Line", "kind": "health", "at": [0, 0, -8.0 - i * 15.0], "size": [1.6, 1.6, 3.0], "axis": [0, 0, 1]})

PART = member("DragonWhisker", N, [line] + threads, prisms,
              premise="A reach of the dragon's whisker: a fine line that streams back further than its skull is long.",
              feel="It trails, it feels the water.", rear=L)
