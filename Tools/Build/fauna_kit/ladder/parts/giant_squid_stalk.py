"""GiantSquidStalk: one reach of a Giant Squid's feeding tentacle: a long bare elastic stalk, beaded.

THE REAL ANIMAL: a squid's two tentacles are long bare stalks that shoot out to seize prey; only the club at the end
carries suckers. A giant squid's are its longest limbs, together with the clubs most of its 12 m length.
THE HYPERSEA'S: a stinging-line spindle with two threads and a bead of plates at each knot; the colony lays two end
to end in the icon plane, then the club (parts/giant_squid_club.py).
"""
from _env import K, member

N = 2
L = 128.0
prisms = []
line = {"dir": [1, 0, 0], "amp": 3.6, "waves": 1.0, "pow": 1.0}
stalk = K.grown("Stalk", None, [[0, 0, 2.6], [0, 0, -32.0], [0, 0, -64.0], [0, 0, -96.0], [0, 0, -L]], girth=(2.6, 2.3), design="tendril", step=3.2,
                sway=line)
threads = []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    threads.append(K.grown(f"Thread{k}", "Stalk", [P(1.0, -1.0), P(2.6, -10.0), P(2.6, -64.0), P(2.6, -118.0), P(1.0, -L)], girth=(0.3, 0.2),
                           design="whip", step=3.2, sway=dict(line, phase=0.3)))
for i in range(10):
    prisms.append({"name": f"Bead{i}", "spindle": "Stalk", "kind": "health", "at": [0, 0, -8.0 - i * 12.4], "size": [2.0, 2.0, 3.2], "axis": [0, 0, 1]})

PART = member("GiantSquidStalk", N, [stalk] + threads, prisms,
              premise="A reach of the Giant Squid's feeding tentacle: a long elastic stalk that shoots out and draws back.",
              feel="A long fast line.", rear=L)
