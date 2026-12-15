"""CentipedeFang: the giant centipede's forcipules: two great venom claws that wrap round the head and hook in to
meet ahead of it, each a curved, plated sickle ending in a sting.

THE REAL ANIMAL: in every centipede the first trunk segment's legs are not legs: they are forcipules, curved claws
with a venom gland inside and the duct opening near the tip; they curl forward under the head and close like
tongs. A child draws two curved pincers at the front.
THE HYPERSEA'S: N = 2 about the member's travel axis: the two claws are one claw turned half round. The colony sets
this member FACING BACK, rooted behind the head shield, so its wire, which trails its crystal, reaches forward past
the head (as the antennae's chains do). EXAGGERATED: each claw reaches a head and a half forward, swings wide of the
shield and hooks in so the tips nearly meet: the front reads as tongs from above and from the side. Each claw is a
sickle: an outer spar and an inner blade line with a membrane between, plated, and its tip is the colony's sting.
"""
from _env import K, member

N = 2
prisms, membranes, claws = [], [], []
snap = {"dir": "radial", "amp": 1.4, "waves": 0.5, "pow": 1.2}
base = K.grown("Base", None, [[0, 0, 2.4], [0, 0, -5.0], [0, 0, -10.0]], girth=(1.6, 1.2), design="spar", step=2.0,
               sway={"dir": [1, 0, 0], "amp": 0.4, "waves": 0.4})
prisms.append({"name": "Gland", "spindle": "Base", "kind": "health", "at": [0, 0, -7.0], "size": [3.0, 3.0, 3.6], "axis": [0, 0, 1]})
for k, a in enumerate(K.angles(N, phase=0.0)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    outer = K.grown(f"Claw{k}", "Base", [P(0.6, -6.0), P(12.0, -9.0), P(22.0, -18.0), P(26.0, -32.0), P(22.0, -46.0), P(12.0, -55.0), P(4.0, -58.0)],
                    girth=(1.6, 0.4), design="spar", step=2.0, sway=snap)
    inner = K.grown(f"Blade{k}", "Base", [P(0.6, -8.0), P(9.0, -12.0), P(17.0, -20.0), P(20.0, -32.0), P(17.0, -43.0), P(12.0, -55.0)],
                    girth=(0.6, 0.25), design="frond", step=2.0, sway=dict(snap, phase=0.3))
    claws += [outer, inner]
    membranes.append({"name": f"Sickle{k}", "a": f"Claw{k}", "b": f"Blade{k}", "across": 3})
    for i, t in enumerate((0.22, 0.42, 0.62, 0.8)):
        at, axis = K.along(outer, t)
        prisms.append({"name": f"Plate{k}_{i}", "spindle": f"Claw{k}", "kind": "health", "at": at, "size": [1.2, 3.0, 4.4], "axis": axis})
    at, axis = K.along(outer, 0.96)
    prisms.append({"name": f"Sting{k}", "spindle": f"Claw{k}", "kind": "danger", "role": "stinger", "at": at, "size": [0.5, 0.5, 6.0], "axis": axis})

PART = member("CentipedeFang", N, [base] + claws, prisms, membranes,
              premise="The giant centipede's venom claws: two sickles that wrap the head and close like tongs.",
              feel="They snap shut on whatever the feelers touch.", rear=10.0)
