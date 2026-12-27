"""The Ourapteryx: a pale kite at the kitchen window.

THE REAL ANIMAL (Ourapteryx sambucaria, the swallow-tailed moth): a big thin lemon-pale moth of July nights that flutters up out of the hedge like torn paper and is gone by the end of the month. Two fine brown lines slant across each front wing, one across each back wing, and each back wing ends in one short pointed tail.

THE HYPERSEA'S: N = 2, one moth seen from above: two long thin feelers, a slim body, wide sharp-cornered pale wings cut by slanting dark lines, two in front and one behind, and one short sharp tail on each back wing.

PRISMS: 5 along each wing (10) + 1 on each side of the body (2) + 1 sting = 13.
MOTION (science): flutter, tilt, vanish.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
COARSE = 2.2          # how far apart the points of a line are: more for big soft shapes, or the body is too heavy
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
    P = K.aloft(a, 5.6)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(0.8, -9.0), P(2.8, -13.0), P(3.4, -17.0), P(3.0, -20.0), P(5.0, -25.0), P(5.0, -33.0), P(3.4, -39.0), P(3.8, -48.0), P(2.6, -60.0), P(0.6, -65.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(4.6, -22.0)), P(16.0, -14.0), P(30.0, -8.6), P(46.0, -5.6), P(59.0, -5.0), P(55.0, -15.0), P(50.0, -25.0), P(44.0, -34.0), P(31.0, -38.0), P(17.0, -38.6)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(4.4, -36.6)), P(16.0, -41.0), P(30.0, -42.0), P(43.0, -43.0), P(42.0, -53.0), P(38.0, -62.0), P(37.0, -76.0), P(30.0, -68.0), P(21.0, -67.0), P(11.0, -58.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Probe0{k}", head, [P(1.2, -10.0), P(12.18, -2.43), P(14.2, -1.03), P(16.0, -0.6), P(14.84, -2.05), P(12.72, -3.28)], (0.7, 0.5), 2.4))
    limbs.append(shape(f"Palea{k}", front, [P(8.0, -21.0), P(17.0, -14.6), P(26.0, -10.8), P(25.4, -22.0), P(22.0, -37.2), P(16.0, -36.8), P(9.6, -28.0)]))
    limbs.append(shape(f"Paleb{k}", front, [P(29.6, -9.6), P(41.2, -7.4), P(38.4, -20.0), P(32.8, -36.0), P(24.2, -37.0), P(27.6, -22.0)]))
    limbs.append(shape(f"Palec{k}", front, [P(43.6, -7.0), P(56.0, -6.4), P(52.4, -15.0), P(47.6, -25.0), P(42.4, -32.8), P(35.0, -35.4), P(40.6, -20.0)]))
    limbs.append(shape(f"Paled{k}", hem, [P(8.0, -39.4), P(16.0, -42.4), P(27.2, -43.4), P(24.4, -54.0), P(20.0, -63.6), P(12.0, -57.0)]))
    limbs.append(shape(f"Palee{k}", hem, [P(29.6, -43.4), P(41.0, -44.4), P(40.4, -53.0), P(36.6, -62.0), P(36.0, -72.0), P(30.6, -66.6), P(22.0, -65.4), P(26.6, -54.0)]))
    rear = shape(f"Hind{k}", core, [P(0.6, -24.0), P(3.6, -25.6), P(3.6, -33.0), P(2.2, -39.0), P(2.6, -48.0), P(1.6, -58.0), P(0.6, -61.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Hind{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Palea{k}", f"Paleb{k}", f"Palec{k}", f"Paled{k}", f"Palee{k}", f"Probe0{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "flutter, tilt, vanish.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "round and round the porch light.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "torn paper in the hedge.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "two lines and a tail.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Ourapteryx",
    "premise": "It looks like a page torn out of a pale notebook, two lines ruled on it and nothing written. July only.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ourapteryx sambucaria (swallow-tailed moth)", "kept": ["pale sharp-cornered wings", "two slanting lines on the front wing and one on the back", "one short pointed tail each side"],
              "changed": ["the heart between its feelers", "one butterfly made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 44.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.35, "feel": "Flutter, tilt, vanish."},
}
