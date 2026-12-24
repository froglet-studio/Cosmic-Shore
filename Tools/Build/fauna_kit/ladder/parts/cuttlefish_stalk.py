"""CuttlefishStalk: the bare stalk of one of the Lantern Cuttle's two club tentacles.

THE REAL ANIMAL (Sepia): the two tentacles are kept in pockets under the eyes and shot out in a strike that takes
tens of milliseconds (Messenger 1968, Anim. Behav. 16:342 on the cuttlefish's tentacle strike; timing from memory,
not looked up); only the club at the end bears suckers.
THE HYPERSEA'S: here they are always out, trailing beyond the arms, a bright elastic line beaded with plates.
"""
from _env import K, member

N = 2
L = 66.0
prisms = []
lash = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.9, "pow": 1.0}
stalk = K.grown("Stalk", None, [[0, 0, 0.0], [0, 0, -22.0], [0, 0, -44.0], [0, 0, -L]], girth=(2.6, 2.2), design="tendril", step=2.2, sway=lash)
threads = []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    threads.append(K.grown(f"Thread{k}", "Stalk", [P(0.8, -1.0), P(2.4, -8.0), P(2.4, -36.0), P(2.2, -60.0), P(0.8, -L)], girth=(0.3, 0.2),
                           design="whip", step=2.4, sway=dict(lash, phase=0.3)))
for i in range(6):
    prisms.append({"name": f"Bead{i}", "spindle": "Stalk", "kind": "health", "at": [0, 0, -8.0 - i * 10.0], "size": [2.0, 2.0, 3.4], "axis": [0, 0, 1]})

PART = member("CuttlefishStalk", N, [stalk] + threads, prisms,
              premise="The stalk of the Lantern Cuttle's club tentacle: an elastic line it shoots out and draws back.",
              feel="A long slow line.", rear=L)
