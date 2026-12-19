"""CentipedeAntenna: one reach of a giant centipede's antenna: a long jointed whip of beaded annuli, bristled.

THE REAL ANIMAL: Scolopendra's antennae are 17 to 20 short articles, about a sixth of the body long, held forward
and out in a V, always tapping. A child draws two long feelers at the front.
THE HYPERSEA'S: the colony hangs two reaches per antenna off the head's front corners, forward and out. EXAGGERATED:
the two reaches run a third of the trunk long (twice the real share). Three strands round a core (N = 3), each
bristled, beaded with article knots: it reads as a jointed whip from every side.
"""
from _env import K, member

N = 3
L = 48.0
prisms, strands = [], []
tap = {"dir": [1, 0, 0], "amp": 1.6, "waves": 0.6, "pow": 1.3}
core = K.grown("Core", None, [[0, 0, 2.4], [0, 0, -12.0], [0, 0, -26.0], [0, 0, -40.0], [0, 0, -L]], girth=(1.2, 0.7), design="spar", step=2.4, sway=tap)
for i in range(5):
    prisms.append({"name": f"Article{i}", "spindle": "Core", "kind": "health", "at": [0, 0, -6.0 - i * 9.5], "size": [2.4, 2.4, 2.6], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    strands.append(K.grown(f"Bristle{k}", "Core", [P(0.5, -2.0), P(2.6, -10.0), P(2.6, -28.0), P(1.8, -L)], girth=(0.3, 0.15), design="frond",
                           step=2.4, sway=dict(tap, phase=0.3 * k),
                           barbs={"count": 8, "length": [2.6, 1.4], "angle": 55.0, "sides": 1, "dir": [0, 0, -1], "flutter": 0.1, "from": 0.1, "to": 0.95}))

PART = member("CentipedeAntenna", N, [core] + strands, prisms,
              premise="A reach of the giant centipede's antenna: a long bristled whip of beaded joints.",
              feel="It taps and sweeps ahead of the body.", rear=L)
