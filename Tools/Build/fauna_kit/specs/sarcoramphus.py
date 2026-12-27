"""The Sarcoramphus: the white one the others wait for.

THE REAL ANIMAL (Sarcoramphus papa, the king vulture): a white vulture of the American rainforest with a bare head painted orange, yellow and purple. It cannot smell the dead. It circles high, watches the black vultures that can, and when it lands they step back and wait, because only its bill can open the hide.

THE HYPERSEA'S: N = 2, one vulture seen from below, soaring: a small bright hooked head on a dark ruff, a whole white belly, long broad wings white in front and black behind, and a short black fan of a tail.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): soar, flat winged, for an hour.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 80.0
COARSE = 1.3          # how far apart the points of a line are: more for big soft shapes, or the body is too heavy
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step * COARSE, **own)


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
    P = K.aloft(a, 11.0)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.6, -1.6), P(1.8, -4.4), P(4.6, -6.0), P(5.6, -9.6), P(4.6, -13.2), P(8.4, -15.6), P(9.8, -19.0), P(11.0, -26.0), P(11.6, -34.0), P(10.4, -44.0), P(7.4, -51.0), P(4.0, -55.0), P(0.6, -56.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(9.0, -22.0)), P(20.0, -15.0), P(34.0, -13.0), P(48.0, -15.0), P(60.0, -20.0), P(66.0, -27.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(10.4, -42.0)), P(22.0, -47.0), P(36.0, -47.0), P(48.0, -44.0), P(57.0, -38.0), P(65.0, -28.4)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Cheek{k}", core, [P(0.6, -5.6), P(3.4, -6.8), P(4.4, -9.6), P(3.4, -12.0), P(0.6, -12.8)]))
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -20.0), P(6.4, -20.6), P(8.6, -26.0), P(9.8, -34.0), P(8.8, -43.0), P(6.2, -49.4), P(0.6, -52.0)]))
    limbs.append(shape(f"Dome{k}", front, [P(11.0, -23.4), P(20.0, -17.4), P(34.0, -15.4), P(48.0, -17.4), P(57.0, -21.6), P(48.0, -25.0), P(34.0, -26.6), P(20.0, -29.6), P(11.6, -33.0)]))
    limbs.append(rib(f"Claw0{k}", front["name"], [near(front, P(58.0, -19.0)), P(62.5, -16.4), P(67.0, -15.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw1{k}", front["name"], [near(front, P(63.0, -24.0)), P(67.5, -22.2), P(72.0, -21.6)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw2{k}", front["name"], [near(front, P(65.0, -27.4)), P(69.5, -27.299999999999997), P(74.0, -28.4)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw3{k}", hem["name"], [near(hem, P(63.0, -31.0)), P(67.5, -32.4), P(72.0, -35.0)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(0.6, -54.0), P(5.0, -53.0), P(8.6, -61.0), P(9.4, -68.0), P(5.0, -70.6), P(0.6, -71.2)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Claw0{k}", f"Claw1{k}", f"Claw2{k}", f"Claw3{k}", f"Hind{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Cheek{k}", f"Mask{k}", f"Dome{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "soar, flat winged.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "down, and they step back.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "in the hollow, one egg.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the belly, whole and white.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Sarcoramphus",
    "premise": "It circles over the forest, white as a sheet. When it comes down, everything else at the table stands up.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sarcoramphus papa (king vulture)", "kept": ["wings white in front and black behind", "a whole white belly", "a small bright head on a dark ruff"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 64.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.35, "feel": "Soar, flat winged, for an hour."},
}
