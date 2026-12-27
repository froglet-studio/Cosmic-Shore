"""The Xanthocephalus: a rusty gate with a golden head.

THE REAL ANIMAL (Xanthocephalus xanthocephalus, the yellow-headed blackbird): it nests in reeds over deep water in the American west. The cock is coal black with his whole head and breast dipped in yellow, and he sings like a gate that wants oil.

THE HYPERSEA'S: N = 2, one cock seen from below: a dark bill and a dark mask round the eye, the whole head and breast one bright hood with a clean lower edge, a black belly, black wings with one white patch at the bend, and a black tail.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): up from the reeds, hang, creak.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


def shape(name, parent, points, girth=(1.4, 1.1), step=1.7):
    """One closed outline, rooted on its parent where its first point falls. K.fill makes it solid afterwards."""
    root = near(parent, points[0])
    return rib(name, parent["name"], [root] + points[1:] + [root], girth, step)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.aloft(a, 12.0)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(2.0, -5.0), P(3.4, -9.4), P(6.8, -13.0), P(8.0, -18.0), P(8.2, -23.0), P(11.0, -29.0), P(12.6, -37.0), P(11.6, -46.0), P(8.4, -54.0), P(5.0, -59.0), P(0.6, -61.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(10.8, -28.6)), P(18.0, -22.0), P(28.0, -20.0), P(38.0, -23.0), P(46.0, -30.0), P(52.0, -41.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(11.8, -44.0)), P(20.0, -48.0), P(31.0, -50.0), P(42.0, -49.0), P(51.0, -42.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -10.6), P(2.6, -11.0), P(3.0, -15.6), P(6.6, -18.0), P(7.0, -23.0), P(9.4, -28.6), P(10.6, -34.0), P(7.6, -38.0), P(4.0, -40.0), P(0.6, -40.6)]))
    limbs.append(shape(f"Dome{k}", front, [P(27.0, -21.4), P(35.0, -23.0), P(36.6, -28.0), P(33.0, -32.0), P(27.0, -30.0), P(25.6, -25.6)]))
    rear = shape(f"Hind{k}", core, [P(0.6, -60.0), P(4.6, -57.0), P(6.6, -65.0), P(8.4, -74.0), P(8.0, -82.0), P(4.0, -84.0), P(0.6, -84.4)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Hind{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Mask{k}", f"Dome{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "up from the reeds.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "this reed is mine.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "puffed up to sing.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "hood, wings and all.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Xanthocephalus",
    "premise": "A black bird dipped to the chest in gold. It sings like a rusty gate and is very proud of it.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Xanthocephalus xanthocephalus (yellow-headed blackbird)", "kept": ["the whole head and breast one bright hood", "a black body, wings and tail", "one white patch at the bend of each wing"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 72.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 12.0, "speed_ease": 0.35, "feel": "Up, hang, creak."},
}
