"""ScorpionLimb: one reach of a scorpion's leg (and of its long pedipalp arm): a slim armoured rope, keeled and
bristled down two sides.

THE REAL ANIMAL: a scorpion walks on eight legs of seven jointed segments each (coxa, trochanter, femur, patella,
tibia, basitarsus, tarsus), and reaches with two pedipalps, long jointed arms that end in the pincers. Each segment
is a tube of armour, lined with fine sensory hairs (trichobothria) that feel the air move.
THE HYPERSEA'S: a three-strand rope with a keel of plates down two sides (N = 2) and a row of bristles; the colony
strings reaches end to end, each turned by its place, so a leg arches up to its knee and down to its foot.
"""
from _env import K, member

N = 2
L = 40.0
prisms = []
stride = {"dir": [0, 1, 0], "amp": 1.6, "waves": 0.6, "pow": 1.0}
rope = K.grown("Rope", None, [[0, 0, 2.4], [0, 0, -12.0], [0, 0, -26.0], [0, 0, -L]], girth=(4.6, 3.6), design="spar", step=1.6,
               barbs={"count": 12, "length": [4.0, 3.0], "angle": 70.0, "sides": 2, "dir": [1, 0, 0], "flutter": 0.1, "from": 0.1, "to": 0.95},
               sway=stride)
rows = []
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    rows.append(K.grown(f"Keel{k}", "Rope", [P(1.0, -1.0), P(5.0, -6.0), P(5.4, -20.0), P(4.4, -L)], girth=(0.5, 0.3), design="frond",
                        step=1.8, sway=dict(stride, phase=0.4)))
    for i in range(5):
        prisms.append({"name": f"Plate{k}_{i}", "spindle": f"Keel{k}", "kind": "health", "at": P(5.0, -6.0 - i * 7.6), "size": [1.0, 2.8, 4.0], "axis": [0, 0, 1]})

PART = member("ScorpionLimb", N, [rope] + rows, prisms,
              premise="A reach of the scorpion's leg or arm: an armoured rope, keeled and bristled.",
              feel="It steps, and feels the water move.", rear=L)
