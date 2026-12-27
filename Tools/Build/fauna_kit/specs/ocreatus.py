"""The Ocreatus: two flags and a pair of boots.

THE REAL ANIMAL (Ocreatus underwoodii, the booted racket-tail): a hummingbird of the Andes no longer than your finger without its tail. The two outer tail feathers are bare wires that end in blue paddles, and it wears white powder puffs on both legs.

THE HYPERSEA'S: N = 2, one cock seen from below, hovering: a short needle bill, a solid glittering throat, a dark belly, two white puffs at the legs, short narrow wings held straight out, and two long bare wires that cross open and end in round bright paddles.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): hang, tick, hang, tick.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 108.0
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
    P = K.aloft(a, 8.0)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.0, -7.0), P(1.4, -12.0), P(5.4, -15.0), P(6.8, -20.0), P(6.0, -26.0), P(7.6, -32.0), P(8.6, -39.0), P(7.4, -46.0), P(5.0, -52.0), P(3.4, -55.0), P(0.6, -56.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(7.4, -31.0)), P(14.0, -27.0), P(23.0, -25.0), P(32.0, -26.0), P(41.0, -29.0), P(49.0, -34.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(8.4, -40.0)), P(14.0, -41.0), P(22.0, -40.0), P(31.0, -38.6), P(48.0, -35.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -15.0), P(3.8, -16.0), P(5.2, -20.0), P(4.6, -26.0), P(6.0, -32.0), P(4.0, -35.4), P(0.6, -36.4)]))
    limbs.append(shape(f"Puff{k}", core, [P(2.0, -44.0), P(5.0, -43.4), P(6.0, -46.4), P(4.6, -50.0), P(2.0, -50.0)]))
    rear = shape(f"Hind{k}", core, [P(2.4, -54.6), P(4.4, -54.0), P(11.0, -70.0), P(17.4, -86.0), P(21.6, -89.6), P(23.4, -95.0), P(21.0, -100.6), P(16.6, -102.0), P(13.0, -98.6), P(12.6, -93.0), P(15.2, -87.0), P(9.2, -71.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Mask{k}", f"Puff{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "hang, tick, hang.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "paddles up, bill first.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "boots off, asleep.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "both flags at full stretch.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Ocreatus",
    "premise": "A hummingbird in white boots, towing two blue flags on wires. It is the size of your finger.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ocreatus underwoodii (booted racket-tail)", "kept": ["two bare tail wires ending in round paddles", "white puffs at the legs", "a solid glittering throat"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 90.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 15.0, "speed_ease": 0.2, "feel": "Hang, tick, hang, tick."},
}
