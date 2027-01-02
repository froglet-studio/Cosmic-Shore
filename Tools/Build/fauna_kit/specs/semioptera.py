"""The Semioptera: a bird of paradise with two spare pairs of flags.

THE REAL ANIMAL (Semioptera wallacii, the standardwing): Alfred Wallace saw it first in 1858 and wrote home that it was the finest thing he had found. Two long white plumes stand up from the bend of each wing. The cock leaps straight up from a branch, opens everything, and floats down like a parachute.

THE HYPERSEA'S: N = 2, one cock seen from in front, parachuting: a dark head, a glittering breast shield that spreads into two long points at the sides, short round pale wings, and from the bend of each wing two long narrow white plumes that stand up and out.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): up like a cork, down like a leaf.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 82.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.8, -6.0), P(4.8, -9.0), P(6.2, -14.0), P(5.6, -19.0), P(7.6, -25.0), P(8.4, -33.0), P(7.0, -43.0), P(4.8, -51.0), P(6.6, -64.0), P(0.6, -66.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(7.4, -24.0)), P(14.0, -17.0), P(23.0, -15.0), P(32.0, -20.0), P(39.0, -29.0), P(43.0, -41.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(8.0, -38.0)), P(15.0, -45.0), P(24.0, -48.0), P(34.0, -47.6), P(42.0, -42.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -20.0), P(4.4, -20.0), P(8.0, -26.0), P(14.0, -35.0), P(20.0, -49.0), P(12.0, -43.0), P(6.0, -37.0), P(2.4, -37.6), P(0.6, -39.0)]))
    limbs.append(shape(f"Cheek{k}", front, [P(23.0, -15.4), P(27.0, -9.0), P(34.0, -4.0), P(45.0, -1.0), P(58.0, -1.0), P(58.6, -3.4), P(46.0, -4.0), P(36.0, -7.4), P(30.0, -12.4), P(27.0, -17.0)]))
    limbs.append(shape(f"Cheek0{k}", front, [P(32.0, -20.4), P(38.0, -16.6), P(48.0, -15.6), P(59.0, -18.0), P(69.0, -24.0), P(68.0, -26.4), P(58.0, -21.0), P(48.0, -18.8), P(39.0, -20.0), P(34.6, -23.6)]))
    rear = shape(f"Hind{k}", core, [P(0.6, -53.0), P(4.0, -53.0), P(5.2, -62.0), P(0.6, -64.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)          # a dark wing's edges, wide enough to see
for k in range(N):
    for part in (f"Mask{k}", f"Cheek{k}", f"Cheek0{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "up like a cork, down like a leaf.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a beetle, on the way down.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, on its own branch.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "all four plumes, up.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Semioptera",
    "premise": "A bird of paradise that jumps off a branch, opens a green shield and four white flags, and drifts down. It climbs back up. It does it again.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Semioptera wallacii (standardwing bird of paradise)", "kept": ["two long white plumes standing from the bend of each wing", "a glittering breast shield spread into two points", "short round wings"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 74.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 12.0, "speed_ease": 0.35, "feel": "Jump. Open. Drift."},
}
