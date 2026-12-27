"""The Morus: a white spear with a bird on the end.

THE REAL ANIMAL (Morus bassanus, the northern gannet): it folds up at thirty metres and goes into the sea at a hundred kilometres an hour. It has no outside nostrils, its eyes look straight ahead, and there are air bags under the skin of its face, like the ones in a car.

THE HYPERSEA'S: N = 2, one seen from below, flying: a long pale dagger of a bill, a white head, neck and body pointed at both ends, very long narrow white wings with solid black tips, and a white pointed tail.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): a few stiff beats, a long glide, and then it folds.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 97.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.9, -5.7), P(3.2, -11.5), P(5.0, -14.3), P(5.5, -19.1), P(5.3, -25.8), P(7.8, -32.5), P(8.6, -42.0), P(7.3, -52.5), P(5.3, -61.1), P(5.2, -70.7), P(0.6, -87.9)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(7.3, -30.6)), P(15.3, -23.9), P(27.7, -21.0), P(41.1, -24.8), P(55.4, -34.4), P(70.7, -49.7)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(8.4, -43.9)), P(16.2, -43.0), P(28.6, -40.1), P(42.0, -41.1), P(55.4, -44.9), P(69.7, -50.6)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Nose{k}", core, [P(0.4, -0.8), P(1.3, -5.7), P(2.3, -10.5), P(0.4, -11.5)]))
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -12.0), P(4.8, -15.7), P(5.2, -20.1), P(5.0, -25.8), P(7.4, -33.0), P(8.2, -42.0), P(6.9, -52.5), P(4.8, -61.1), P(0.6, -66.8)]))
    limbs.append(shape(f"Dome{k}", front, [P(10.5, -28.1), P(16.2, -23.7), P(27.7, -21.4), P(41.1, -25.2), P(51.6, -31.9), P(47.8, -42.0), P(41.1, -40.5), P(28.6, -39.5), P(16.2, -42.4), P(10.5, -42.6)]))
    rear = shape(f"Hind{k}", core, [P(0.6, -67.8), P(4.0, -64.9), P(4.0, -71.6), P(0.6, -83.1)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # a dark wing's edges, wide enough to see
for k in range(N):
    for part in (f"Nose{k}", f"Mask{k}", f"Dome{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "a few stiff beats and a long glide.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it folds. Look out below.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, on a crowded rock.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wingtip to wingtip.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Morus",
    "premise": "A long white seabird dipped in black at both wing tips. It enters the water like a dropped spear. It has air bags. You do not.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Morus bassanus (northern gannet)", "kept": ["very long white wings with solid black tips", "a body pointed at both ends", "a long pale dagger of a bill"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 92.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 0.45, "feel": "Beat, beat, glide, fold."},
}
