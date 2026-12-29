"""DragonHead: the dragon's skull: two long jaws held open ahead of its crystal, a ridged brow, two great lenses.

THE REAL ANIMAL: none (deliberately bonkers, see dragon_seg.py). A child draws a lung's head as a long snout with
gaping jaws, a heavy brow, round staring lenses; the antlers, whiskers and mane are other members of the colony.
THE HYPERSEA'S: N = 2 about its travel axis: the two jaws are the same jaw turned half round (no up), each an outer
line and a gum line with a membrane between and a row of teeth (barbs). The skull is a barrel of staves behind.
"""
from _env import K, member, staves, skin

N = 2
prisms, membranes, jaws = [], [], []
snap = {"dir": "radial", "amp": 1.2, "waves": 0.5}
stem = K.grown("Stem", None, [[0, 0, 2.6], [0, 0, -10.0], [0, 0, -24.0], [0, 0, -37.0]], girth=(1.0, 0.8), design="core", step=1.8,
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.4})
# the skull: the brow staves in the jaws' plane, the cheek staves at right angles to it (they carry the lenses)
BROW = [(1.0, 2.6), (10.0, 1.0), (15.0, -8.0), (16.0, -20.0), (13.0, -32.0)]
CHEEK = [(1.0, 2.0), (13.0, 0.0), (19.0, -9.0), (18.0, -21.0), (13.0, -32.0)]
SHAPES = [(90.0, BROW, [0.4, 0.62, 0.84]), (0.0, CHEEK, [0.8]), (45.0, BROW, [0.55, 0.85]), (135.0, BROW, [0.55, 0.85])]
wall = staves(N, "Stem", SHAPES, prisms, plate=(0.8, 4.2, 5.6), step=2.4, sway={"dir": "radial", "amp": 0.6, "waves": 0.4})
skin(N, SHAPES, membranes, across=2, every=1)
for k, a in enumerate(K.angles(N, phase=90.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    outer = K.grown(f"Jaw{k}", "Stem", [P(1.0, 2.0), P(10.0, 7.0), P(16.0, 18.0), P(18.0, 27.0), P(14.0, 36.0)],
                    girth=(0.7, 0.3), design="spar", step=1.6, sway=snap)
    gum = K.grown(f"Gum{k}", "Stem", [P(1.0, 2.2), P(3.0, 12.0), P(6.0, 24.0), P(10.0, 31.0), P(14.0, 36.0)],
                  girth=(0.3, 0.12), design="frond", step=1.6, sway=dict(snap, phase=0.4),
                  barbs={"count": 9, "length": [3.4, 2.2], "angle": 70.0, "sides": 1, "dir": [0, 0, 0], "flutter": 0.05, "from": 0.2, "to": 0.95})
    jaws += [outer, gum]
    membranes.append({"name": f"Lip{k}", "a": f"Jaw{k}", "b": f"Gum{k}", "across": 3})
for k, a in enumerate(K.angles(N, phase=0.0)):
    side = K.find(wall, f"Stave1_{k}")
    at, axis = K.along(side, 0.5)
    prisms.append({"name": f"Lens{k}", "spindle": side["name"], "kind": "health", "at": at, "size": [1.0, 10.0, 10.0], "axis": axis})

PART = member("DragonHead", N, [stem] + wall + jaws, prisms, membranes,
              premise="The dragon's skull: two long jaws held open, a heavy brow, two staring lenses.",
              feel="It bites at the dance's lead.", rear=37.0)
