"""KrakenStalk: one reach of a kraken's tentacle: a bare elastic stalk, beaded.

THE REAL ANIMAL: a squid's two tentacles are long bare stalks that shoot out to seize prey; only the club at the
end has suckers. A giant squid's are two to three times its mantle.
THE HYPERSEA'S: two ribbons and short side lines with light pulsing down them; a bead of plates at each knot.
"""
from _env import K, member

N = 2
L = 92.0
prisms = []
stalk = K.grown("Stalk", None, [[0, 0, 2.6], [0, 0, -22.0], [0, 0, -46.0], [0, 0, -70.0], [0, 0, -L]], girth=(4.2, 3.8), design="tendril", step=1.6,
                sway={"dir": [1, 0, 0], "amp": 4.0, "waves": 1.0, "pow": 1.0})
threads = []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    threads.append(K.grown(f"Thread{k}", "Stalk", [P(1.0, -1.0), P(3.4, -8.0), P(3.4, -46.0), P(3.4, -84.0), P(1.0, -L)], girth=(0.3, 0.2), design="whip",
                           step=1.8, sway={"dir": [1, 0, 0], "amp": 4.0, "waves": 1.0, "pow": 1.0, "phase": 0.3}))
for i in range(12):
    prisms.append({"name": f"Bead{i}", "spindle": "Stalk", "kind": "health", "at": [0, 0, -7.0 - i * 7.3], "size": [2.4, 2.4, 3.6], "axis": [0, 0, 1]})

PART = member("KrakenStalk", N, [stalk] + threads, prisms,
              premise="A reach of the kraken's tentacle: an elastic stalk that shoots out and draws back.",
              feel="A long slow line.", rear=L)
