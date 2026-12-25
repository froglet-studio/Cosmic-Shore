"""GreatAmmoniteArm: one reach of one of the great ammonite's ten arms: a tapering rope with a row of hooked plates
down each side and fine cirri between.

THE REAL ANIMAL: no ammonite's soft body has been found whole; as a cephalopod it is reconstructed with a ring of
arms round the mouth (ten, by its kin the coleoids, whose common ancestor with ammonites is thought to have had ten;
Klug and Lehmann 2015, Swiss J. Palaeontol. 134:187, from memory, not looked up), a beak (the aptychus and
anaptychus are its jaws) and eyes. A child draws: a bunch of wiggly lines out of the shell's mouth.
THE HYPERSEA'S: a three-strand rope tapering to its end, fringed with cirri both ways, a row of plates down each side
(no up, so no underside). The colony strings three reaches end to end into each of ten arms, fanned in the shell's
own plane like a comet's tail.
"""
from _env import K, member

N = 2
L = 60.0
prisms = []
curl = {"dir": [1, 0, 0], "amp": 2.4, "waves": 0.8, "pow": 1.2}
rope = K.grown("Rope", None, [[0, 0, 2.4], [0, 0, -15.0], [0, 0, -30.0], [0, 0, -45.0], [0, 0, -L]], girth=(4.4, 2.6), design="spar", step=1.8,
               barbs={"count": 20, "length": [5.0, 3.0], "angle": 72.0, "sides": 2, "dir": [1, 0, 0], "flutter": 0.15, "from": 0.06, "to": 0.98},
               sway=curl)
rows = []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rows.append(K.grown(f"Row{k}", "Rope", [P(0.8, -1.0), P(3.6, -5.0), P(3.6, -25.0), P(3.0, -45.0), P(2.2, -L)], girth=(0.45, 0.28), design="frond",
                        step=1.8, sway=dict(curl, phase=0.4)))
    for i in range(6):
        z = -8.0 - i * 9.0
        prisms.append({"name": f"Hook{k}_{i}", "spindle": f"Row{k}", "kind": "health", "at": P(3.6 - 0.14 * i, z), "size": [1.5, 3.0 - 0.2 * i, 4.4], "axis": [0, 0, 1]})

PART = member("GreatAmmoniteArm", N, [rope] + rows, prisms,
              premise="A reach of one of the great ammonite's ten arms: a tapering rope, hooked plates down both sides.",
              feel="It streams, then grasps.", rear=L)
