"""The Willet: a grey bird with a flag in each wing.

THE REAL ANIMAL (Tringa semipalmata, the willet): on the beach it is the plainest wader there is. Then it flies, shouting its own name, and each wing opens on a broad white stripe between two black ones.

THE HYPERSEA'S: N = 2, one bird seen from above: a long straight stout bill, a plain dark back, one broad white stripe running the whole length of each black wing, a white rump, a pale tail and two feet trailing behind it.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): will, will, willet.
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
    P = K.aloft(a, 10.0)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.2, -8.0), P(1.8, -16.0), P(4.8, -19.0), P(6.0, -23.0), P(5.4, -28.0), P(8.4, -34.0), P(10.0, -41.0), P(9.4, -49.0), P(7.0, -56.0), P(5.0, -60.0), P(0.6, -62.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(8.0, -33.0)), P(16.0, -26.0), P(27.0, -23.0), P(39.0, -27.0), P(50.0, -37.0), P(59.0, -52.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(9.8, -46.0)), P(18.0, -50.0), P(30.0, -51.0), P(43.0, -52.0), P(57.0, -53.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Dome{k}", hem, [P(15.0, -48.4), P(17.0, -41.0), P(28.0, -36.0), P(39.0, -36.6), P(50.0, -43.0), P(55.0, -50.0), P(47.0, -47.0), P(38.0, -44.0), P(28.0, -44.4)]))
    limbs.append(shape(f"Band{k}", core, [P(0.6, -50.0), P(5.6, -50.0), P(6.4, -54.0), P(4.0, -58.6), P(0.6, -60.0)]))
    limbs.append(rib(f"Claw0{k}", head["name"], [near(head, P(3.0, -61.0)), P(2.7, -71.9), P(2.4, -84.0)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(0.6, -62.0), P(4.8, -60.4), P(7.0, -67.0), P(6.4, -73.0), P(0.6, -75.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Claw0{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Dome{k}", f"Band{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "will, will, willet.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "off my beach.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "one leg, eyes shut.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "both flags out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Willet",
    "premise": "The plainest bird on the beach, until it flies. Then it is all flags and shouting.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tringa semipalmata (willet)", "kept": ["one broad white stripe down each black wing", "a long straight stout bill", "a white rump and trailing feet"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 78.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 11.0, "speed_ease": 0.35, "feel": "Will, will, willet."},
}
