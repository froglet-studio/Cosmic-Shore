"""The Macrodipteryx: a nightjar flying its own flags.

THE REAL ANIMAL (Macrodipteryx vexillarius, the pennant-winged nightjar): once a year the cock grows one flight feather in each wing to twice the length of his body. He shows them off at dusk for a few weeks, in slow circles, and then they fall out, and he goes back to being the colour of dead leaves.

THE HYPERSEA'S: N = 2, one cock seen from below, flying: a flat wide head with hardly a bill, a white throat bar, a barred dark body with a white belly, long dark wings crossed near the end by one broad white band, and from each band a white pennant that streams back far beyond the tail.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): slow circles, so that both flags fly.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 100.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(2.6, -1.4), P(6.0, -4.6), P(7.2, -9.6), P(6.6, -15.0), P(8.0, -22.0), P(8.4, -31.0), P(7.0, -41.0), P(5.0, -48.0), P(6.6, -64.0), P(0.6, -67.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(7.6, -19.0)), P(16.0, -13.0), P(27.0, -12.0), P(37.0, -17.0), P(46.0, -27.0), P(53.0, -40.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(8.4, -32.0)), P(17.0, -35.0), P(28.0, -36.0), P(39.0, -39.0), P(52.0, -41.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Rim{k}", core, [P(0.6, -12.0), P(4.6, -9.8), P(6.2, -10.8), P(5.4, -14.0), P(0.6, -16.6)]))
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -30.0), P(6.6, -30.0), P(5.6, -39.0), P(3.6, -46.0), P(0.6, -48.0)]))
    limbs.append(shape(f"Band{k}", front, [P(38.0, -18.0), P(43.0, -23.4), P(44.6, -30.0), P(44.0, -38.8), P(39.6, -37.6), P(38.4, -28.0)]))
    limbs.append(shape(f"Cheek{k}", hem, [P(46.0, -40.0), P(50.6, -40.6), P(56.0, -58.0), P(58.0, -78.0), P(54.0, -98.0), P(50.4, -104.0), P(52.6, -80.0), P(51.0, -60.0)]))
    rear = shape(f"Hind{k}", core, [P(0.6, -50.0), P(3.8, -49.0), P(5.4, -62.0), P(3.0, -64.0), P(0.6, -65.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # a dark wing's edges, wide enough to see
for k in range(N):
    for part in (f"Rim{k}", f"Mask{k}", f"Band{k}", f"Cheek{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "slow circles, both flags flying.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a moth, whole, mouth first.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "fluffier, on a warm road.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "both pennants, streaming.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Macrodipteryx",
    "premise": "A brown night bird that grows two long white flags once a year, flies them for a month, and drops them. It was worth it.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Macrodipteryx vexillarius (pennant-winged nightjar)", "kept": ["a long white pennant streaming from each wing", "one broad white band across each dark wing", "a flat wide head with hardly a bill"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 78.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 10.0, "speed_ease": 0.4, "feel": "Round. Slowly. With flags."},
}
