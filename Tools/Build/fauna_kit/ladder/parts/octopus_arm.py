"""OctopusArm: the root reach of one of the veil octopus's arms: a thick rope of muscle, suckers down two sides, and
the web running on along it as two flaps.

THE REAL ANIMAL: an octopus arm is a muscular hydrostat with no bone, lined along its oral face with one or two rows
of suckers (two in Octopus), thickest at the root; the web's skin runs down its sides for a third of its length or
more (from memory, not looked up: Wells 1978, Octopus).
THE HYPERSEA'S: the rope is a three-strand spar; the suckers stand in pairs on both sides of it (no up, so no oral
face); the web goes on as two flaps across it, each a membrane from the rope to a frond edge, so the veil seems to
run unbroken from arm to arm.
"""
from _env import K, member

N = 2
L = 70.0
prisms, membranes, limbs = [], [], []
curl = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.6, "pow": 1.2}
rope = K.grown("Rope", None, [[0, 0, 2.6], [0, 0, -16.0], [0, 0, -34.0], [0, 0, -52.0], [0, 0, -L]], girth=(7.0, 5.0), design="spar", step=1.5,
               barbs={"count": 22, "length": [4.4, 3.6], "angle": 76.0, "sides": 2, "dir": [1, 0, 0], "flutter": 0.1, "from": 0.06, "to": 0.98},
               sway=curl)
limbs.append(rope)
for k, a in enumerate(K.angles(N, phase=90.0)):            # the flaps lie across the arm, toward its neighbours
    P = lambda r, z, a=a: K.polar(r, a, z)
    flap = K.grown(f"Flap{k}", "Rope", [P(0.8, 0.0), P(22.0, -2.0), P(30.0, -15.0), P(28.0, -31.0), P(19.0, -48.0), P(7.0, -62.0), P(1.6, -69.0)],
                   girth=(0.45, 0.2), design="frond", step=2.2, sway=dict(curl, phase=0.3))
    limbs.append(flap)
    membranes.append({"name": f"Veil{k}", "a": "Rope", "b": f"Flap{k}", "across": 3})
for k, a in enumerate(K.angles(N, phase=0.0)):              # the sucker rows, along the arm's own plane
    P = lambda r, z, a=a: K.polar(r, a, z)
    for i in range(8):
        z = -7.0 - i * 8.0
        prisms.append({"name": f"Cup{k}_{i}", "spindle": "Rope", "kind": "health", "at": P(3.6, z), "size": [1.6, 4.0, 4.4], "axis": [0, 0, 1]})

PART = member("OctopusArm", N, limbs, prisms, membranes,
              premise="The root of a veil octopus's arm: muscle against muscle, suckers down both sides, the web running on.",
              feel="It spreads, then folds in.", rear=L)
