"""The Pterophorus: five feathers a side and a ghost to carry them.

THE REAL ANIMAL (Pterophorus pentadactyla, the white plume moth): a small pure white moth of bindweed and hedges. Each front wing is split into two feathers and each back wing into three, so it looks less like a moth than like something a bird dropped.

THE HYPERSEA'S: N = 2, one moth seen from above: two thin feelers, a long thin body, and on each side five separate solid feathers with open sky between them, two forward and three swept back.

PRISMS: 5 along each wing (10) + 1 on each side of the body (2) + 1 sting = 13.
MOTION (science): float, settle, be a T.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
COARSE = 2.9          # how far apart the points of a line are: more for big soft shapes, or the body is too heavy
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
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(3.6, -21.0)), P(20.0, -15.0), P(40.0, -9.6), P(57.0, -6.0), P(62.0, -9.0), P(48.0, -14.2), P(24.0, -21.6), P(42.0, -21.2), P(59.0, -20.0), P(60.0, -24.4), P(40.0, -27.8), P(14.0, -28.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(4.0, -30.0)), P(28.0, -32.8), P(50.0, -34.4), P(53.0, -38.0), P(36.0, -40.0), P(15.0, -37.4), P(32.0, -46.2), P(45.0, -56.0), P(42.0, -59.4), P(28.0, -52.8), P(11.0, -41.4), P(21.0, -56.0), P(28.0, -70.0), P(24.0, -72.4), P(14.0, -59.0), P(5.6, -42.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Plumea{k}", front, [P(10.0, -19.4), P(36.0, -11.6), P(58.0, -7.4), P(59.0, -9.6), P(20.0, -21.0)]))
    limbs.append(shape(f"Plumeb{k}", front, [P(12.0, -24.4), P(40.0, -22.6), P(57.6, -21.6), P(57.6, -23.8), P(14.0, -27.0)]))
    limbs.append(shape(f"Plumec{k}", hem, [P(8.0, -32.0), P(34.0, -34.4), P(50.6, -35.8), P(50.0, -37.8), P(12.0, -35.4)]))
    limbs.append(shape(f"Plumed{k}", hem, [P(10.0, -38.4), P(30.0, -46.8), P(43.4, -56.2), P(41.6, -58.0), P(11.0, -40.4)]))
    limbs.append(shape(f"Plumee{k}", hem, [P(6.4, -41.6), P(18.6, -54.6), P(26.6, -69.6), P(24.2, -70.8), P(7.6, -45.0)]))
    limbs.append(rib(f"Claw0{k}", head["name"], [near(head, P(1.4, -11.0)), P(7.7, -7.6), P(14.0, -5.4)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(0.6, -24.0), P(3.6, -25.6), P(3.6, -33.0), P(2.2, -39.0), P(2.6, -48.0), P(1.6, -58.0), P(0.6, -61.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Claw0{k}", f"Hind{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Plumea{k}", f"Plumeb{k}", f"Plumec{k}", f"Plumed{k}", f"Plumee{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "float, settle, be a T.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "in at the lit window.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "flat on the wall, five feathers.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "all plume.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Pterophorus",
    "premise": "It has cut its wings into feathers, five a side, and folds them into a letter T. Nobody has worked out what it is spelling.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pterophorus pentadactyla (white plume moth)", "kept": ["wings split into separate feathers, two in front and three behind", "a long thin body", "all of it white"],
              "changed": ["the heart between its feelers", "one butterfly made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 36.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.35, "feel": "Float, settle, be a T."},
}
