"""The Balearica: a crane in a gold crown that dances for no reason.

THE REAL ANIMAL (Balearica regulorum, the grey crowned crane): the crown is stiff golden bristles. They bow, jump, run in circles and throw sticks, in pairs or by the dozen, in any season. It is the only crane that sleeps in trees. It is on the flag of Uganda.

THE HYPERSEA'S: N = 2, one seen from above, flying: a fan of bright bristles behind a dark head with a white cheek, a long pale neck, a pale back, the whole front half of each broad wing white with dark fingers behind and beyond, a short dark tail, and long dark legs.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): slow down, quick up, neck a little low.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 116.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.6, -5.0), P(4.0, -8.0), P(4.8, -12.0), P(3.4, -17.0), P(3.2, -32.0), P(5.4, -39.0), P(8.6, -46.0), P(9.4, -56.0), P(7.8, -66.0), P(5.4, -72.0), P(5.6, -80.0), P(0.6, -83.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(8.0, -44.0)), P(17.0, -36.0), P(30.0, -32.0), P(44.0, -34.0), P(56.0, -40.0), P(64.0, -49.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(9.2, -58.0)), P(18.0, -65.0), P(31.0, -68.0), P(45.0, -66.0), P(55.0, -62.0), P(62.0, -56.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Cheek{k}", head, [P(4.2, -10.0), P(2.4, -9.0), P(1.6, -11.6), P(2.6, -14.0), P(4.2, -13.0)]))
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -19.0), P(2.4, -19.0), P(2.4, -32.0), P(4.4, -39.4), P(7.4, -46.4), P(8.0, -56.0), P(6.4, -64.0), P(0.6, -68.0), P(0.6, -44.0)]))
    limbs.append(shape(f"Dome{k}", front, [P(11.0, -41.4), P(18.0, -35.4), P(30.0, -32.4), P(43.0, -34.4), P(50.0, -37.6), P(47.0, -48.0), P(38.0, -51.6), P(26.0, -53.0), P(11.0, -53.0)]))
    limbs.append(rib(f"Claw0{k}", front["name"], [near(front, P(58.0, -42.0)), P(65.0, -43.4), P(72.0, -46.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw1{k}", hem["name"], [near(hem, P(58.0, -60.0)), P(64.0, -59.4), P(70.0, -60.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw2{k}", head["name"], [near(head, P(3.6, -7.4)), P(6.8, -6.6000000000000005), P(10.0, -7.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw3{k}", head["name"], [near(head, P(4.6, -10.6)), P(8.0, -11.200000000000001), P(11.4, -13.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw4{k}", head["name"], [near(head, P(4.0, -14.0)), P(6.8, -15.700000000000001), P(9.6, -18.6)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(1.4, -82.0), P(2.8, -82.0), P(3.0, -96.0), P(4.4, -107.0), P(3.0, -108.6), P(1.6, -97.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # a dark wing's edges, wide enough to see
for k in range(N):
    for part in (f"Cheek{k}", f"Mask{k}", f"Dome{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "slow down, quick up.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a stamp, for the insects.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, asleep in a tree.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the whole dance.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Balearica",
    "premise": "A tall crane in a gold crown. It bows, it jumps, it throws a stick. You are not sure whether to clap. Clap.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Balearica regulorum (grey crowned crane)", "kept": ["a stiff gold crown of bristles", "the whole front half of each broad wing white", "a long neck and long legs"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 76.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.55, "feel": "Bow. Jump. Bow."},
}
