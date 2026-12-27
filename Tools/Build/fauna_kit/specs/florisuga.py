"""The Florisuga: a hummingbird in a white tail.

THE REAL ANIMAL (Florisuga mellivora, the white-necked jacobin): a big bold hummingbird of the forest canopy from Mexico to Brazil. The cock hovers with his tail thrown open, a snow white fan with a thin dark hem, and chases everything from a flowering tree.

THE HYPERSEA'S: N = 2, one cock seen from above, hovering: a long needle bill, a dark blue hood, a white half collar across the nape, a dark back, short narrow dark wings, and a white tail opened in a wide fan with a dark edge.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): hang, flare, dart.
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
    P = K.aloft(a, 9.0)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.0, -9.0), P(1.4, -18.0), P(5.4, -21.0), P(7.0, -26.0), P(6.4, -32.0), P(8.0, -37.0), P(9.0, -43.0), P(8.0, -50.0), P(5.6, -56.0), P(4.4, -59.0), P(0.6, -60.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(7.6, -36.0)), P(14.0, -31.0), P(24.0, -28.0), P(34.0, -29.0), P(44.0, -33.0), P(53.0, -40.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(8.8, -45.0)), P(15.0, -46.0), P(24.0, -45.0), P(34.0, -43.6), P(52.0, -41.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Band{k}", core, [P(0.6, -31.4), P(5.4, -31.0), P(7.0, -35.4), P(5.0, -37.4), P(0.6, -38.0)]))
    rear = shape(f"Hind{k}", core, [P(0.6, -60.0), P(4.4, -58.6), P(12.0, -66.0), P(20.0, -75.0), P(17.0, -81.0), P(9.0, -84.0), P(0.6, -85.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Band{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "hang, flare, dart.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "my tree. all of it.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "tail shut, on a twig.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the fan, wide open.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Florisuga",
    "premise": "A thumb of a bird with a snow white fan for a tail. It opens the fan and the whole tree is his.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Florisuga mellivora (white-necked jacobin)", "kept": ["a white tail opened in a wide fan", "a white half collar on a dark hood", "a long needle bill and short narrow wings"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 90.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 15.0, "speed_ease": 0.2, "feel": "Hang, flare, dart."},
}
