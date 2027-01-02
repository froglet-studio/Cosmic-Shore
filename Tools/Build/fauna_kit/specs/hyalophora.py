"""The Hyalophora: a moth with no mouth and one week.

THE REAL ANIMAL (Hyalophora cecropia, the cecropia moth): the largest moth of North America, wide as an open hand. It has no mouth. It hatches in June with a week of fat in its belly, and the male spends it flying upwind for miles on the scent of one female.

THE HYPERSEA'S: N = 2, one moth seen from above: two broad combed feelers, a fat furred body ringed with white, four huge round wings, a pale crescent in the middle of each and one pale band running all the way round outside them.

PRISMS: 5 along each wing (10) + 1 on each side of the body (2) + 1 sting = 13.
MOTION (science): slow, wide, upwind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
COARSE = 2.3          # how far apart the points of a line are: more for big soft shapes, or the body is too heavy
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
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(5.0, -23.0)), P(14.0, -12.0), P(27.0, -5.0), P(42.0, -3.0), P(54.0, -6.0), P(59.0, -13.0), P(56.0, -24.0), P(52.0, -34.0), P(46.0, -44.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(4.4, -38.0)), P(8.0, -56.0), P(16.0, -72.0), P(27.0, -79.0), P(38.0, -77.0), P(47.0, -68.0), P(50.0, -56.0), P(46.0, -45.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Dome{k}", front, [P(26.0, -15.0), P(30.0, -17.0), P(33.0, -23.0), P(31.0, -29.0), P(26.0, -31.0), P(28.4, -27.0), P(28.6, -21.0)]))
    limbs.append(shape(f"Band{k}", front, [P(43.0, -4.0), P(47.6, -4.0), P(48.0, -15.0), P(46.0, -27.0), P(42.0, -39.0), P(38.0, -39.0), P(41.6, -27.0), P(43.4, -15.0)]))
    limbs.append(shape(f"Cheek{k}", hem, [P(20.0, -51.0), P(25.0, -51.6), P(30.0, -55.6), P(29.0, -61.0), P(24.0, -63.0), P(26.0, -58.0), P(24.6, -54.6)]))
    limbs.append(shape(f"Rim{k}", hem, [P(41.0, -46.0), P(44.6, -46.0), P(43.0, -56.0), P(38.0, -65.0), P(28.0, -71.0), P(18.0, -68.0), P(12.0, -61.0), P(16.0, -61.4), P(24.0, -66.0), P(33.0, -63.0), P(39.0, -55.0)]))
    limbs.append(shape(f"Dot{k}", front, [P(56.0, -9.0), P(56.4, -13.0), P(53.0, -15.0), P(51.6, -10.6)]))
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -17.0), P(3.2, -17.6), P(3.6, -21.0), P(0.6, -22.0)]))
    limbs.append(shape(f"Belt{k}", core, [P(0.6, -41.0), P(3.0, -41.0), P(3.0, -44.6), P(0.6, -45.0)]))
    limbs.append(shape(f"Belta{k}", core, [P(0.6, -49.0), P(2.8, -49.0), P(2.6, -52.4), P(0.6, -53.0)]))
    limbs.append(rib(f"Claw0{k}", head["name"], [near(head, P(2.2, -12.0)), P(6.6, -6.2), P(11.0, -1.6)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw1{k}", head["name"], [near(head, P(2.4, -12.6)), P(8.2, -8.4), P(14.0, -5.4)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(0.6, -24.0), P(3.6, -25.6), P(3.6, -33.0), P(2.2, -39.0), P(2.6, -48.0), P(1.6, -58.0), P(0.6, -61.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Claw0{k}", f"Claw1{k}", f"Hind{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Dome{k}", f"Band{k}", f"Cheek{k}", f"Rim{k}", f"Dot{k}", f"Mask{k}", f"Belt{k}", f"Belta{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "slow, wide, upwind.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "seven days. all of them.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "on the bark, wings flat.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "as wide as your hand.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Hyalophora",
    "premise": "The biggest moth of its country has no mouth. It has a week, and one errand.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hyalophora cecropia (cecropia moth)", "kept": ["a pale crescent in the middle of each wing", "one pale band running round all four wings", "a fat body ringed with white"],
              "changed": ["the heart between its feelers", "one butterfly made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 44.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.35, "feel": "Slow, wide, upwind."},
}
