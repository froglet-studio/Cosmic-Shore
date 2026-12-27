"""The Tachymarptis: it has not landed since spring.

THE REAL ANIMAL (Tachymarptis melba, the alpine swift): one that wore a recorder stayed in the air for two hundred days without a stop, over the Sahara, and slept up there. Its legs are so short that it can hardly walk, and it does not need to.

THE HYPERSEA'S: N = 2, one seen from below, flying: long dark wings bent like a scythe, a small white throat, a dark band across the breast, a solid white oval of a belly, a dark vent, and a short dark forked tail.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): long flat glides, a flicker, and round again.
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(2.4, -2.4), P(5.0, -6.0), P(6.0, -11.0), P(6.8, -17.0), P(7.8, -25.0), P(7.2, -34.0), P(5.0, -43.0), P(4.0, -49.0), P(7.4, -62.0), P(3.8, -57.6), P(0.6, -55.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(6.8, -15.0)), P(14.0, -10.0), P(24.0, -9.0), P(38.0, -17.0), P(54.0, -33.0), P(70.0, -56.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(7.6, -26.0)), P(15.0, -25.6), P(25.0, -24.0), P(39.0, -31.0), P(54.0, -43.0), P(69.0, -57.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Nose{k}", core, [P(0.6, -4.6), P(3.4, -6.0), P(4.2, -9.6), P(3.0, -12.0), P(0.6, -12.6)]))
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -19.0), P(5.0, -19.0), P(6.8, -25.0), P(6.0, -32.0), P(3.6, -37.0), P(0.6, -39.0)]))
    rear = shape(f"Hind{k}", core, [P(0.6, -49.0), P(3.2, -49.0), P(5.6, -58.0), P(3.2, -55.0), P(0.6, -53.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)          # a dark wing's edges, wide enough to see
for k in range(N):
    for part in (f"Nose{k}", f"Mask{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "long flat glides, a flicker, round again.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a fly, at full speed.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, asleep, still flying.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "both scythes, wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Tachymarptis",
    "premise": "A big swift with a white belly and wings like two scythes. It sleeps in the air. It eats in the air. Ask it about the ground and it changes the subject.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tachymarptis melba (alpine swift)", "kept": ["a white throat and a white belly with a dark band between", "long wings bent like a scythe", "a short dark forked tail"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 96.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 12.0, "speed_ease": 0.3, "feel": "Glide. Flick. Round."},
}
