"""The Pieris: the white one in every garden.

THE REAL ANIMAL (Pieris brassicae, the large white, the cabbage white): the plainest butterfly there is and the most met. White wings, black tips to the front pair as if dipped in ink, and on the female two round black spots on each front wing.

THE HYPERSEA'S: N = 2, one butterfly seen from above: two clubbed feelers, a slim body, and four broad solid rounded wings; the corners of the front pair are open and dark, and two round dark holes are left in each.

PRISMS: 5 along each wing (10) + 1 on each side of the body (2) + 1 sting = 13.
MOTION (science): up, over, down, cabbage.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
COARSE = 2.4          # how far apart the points of a line are: more for big soft shapes, or the body is too heavy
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
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(4.6, -22.0)), P(16.0, -13.0), P(30.0, -7.0), P(46.0, -5.0), P(57.0, -7.0), P(58.0, -14.0), P(53.0, -27.0), P(46.0, -35.0), P(32.0, -39.0), P(17.0, -39.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(4.4, -37.0)), P(16.0, -41.0), P(30.0, -42.0), P(41.0, -47.0), P(43.0, -57.0), P(37.0, -67.0), P(26.0, -71.0), P(14.0, -65.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Probe0{k}", head, [P(1.2, -10.0), P(12.18, -2.43), P(13.72, -0.27), P(16.0, -0.6), P(15.32, -2.81), P(12.72, -3.28)], (0.7, 0.5), 2.4))
    limbs.append(shape(f"Whitea{k}", front, [P(9.0, -20.6), P(20.0, -13.0), P(31.0, -8.4), P(38.5, -7.0), P(43.6, -11.0), P(46.5, -16.4), P(39.6, -16.6), P(39.0, -14.3), P(37.3, -12.6), P(35.0, -12.0), P(32.7, -12.6), P(31.0, -14.3), P(30.4, -16.6), P(20.0, -19.6), P(9.4, -22.2)]))
    limbs.append(shape(f"Whiteb{k}", front, [P(9.5, -22.4), P(20.0, -19.8), P(30.4, -16.6), P(31.0, -18.9), P(32.7, -20.6), P(35.0, -21.2), P(37.3, -20.6), P(39.0, -18.9), P(39.6, -16.6), P(46.6, -16.8), P(51.6, -20.4), P(50.4, -28.2), P(39.6, -28.4), P(39.0, -26.1), P(37.3, -24.4), P(35.0, -23.8), P(32.7, -24.4), P(31.0, -26.1), P(30.4, -28.4), P(18.0, -27.4), P(9.6, -24.6)]))
    limbs.append(shape(f"Whitec{k}", front, [P(9.7, -24.8), P(18.0, -27.6), P(30.4, -28.4), P(31.0, -30.7), P(32.7, -32.4), P(35.0, -33.0), P(37.3, -32.4), P(39.0, -30.7), P(39.6, -28.4), P(50.2, -28.6), P(45.0, -34.2), P(32.0, -37.4), P(17.0, -37.2)]))
    limbs.append(shape(f"Whited{k}", hem, [P(8.0, -39.4), P(17.0, -42.6), P(30.0, -43.6), P(39.4, -48.0), P(41.4, -56.0), P(36.0, -66.0), P(26.0, -69.4), P(15.0, -64.0), P(9.0, -52.0)]))
    limbs.append(rib(f"Claw0{k}", head["name"], [near(head, P(1.6, -11.0)), P(7.8, -5.7), P(14.0, -1.6)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(0.6, -24.0), P(3.6, -25.6), P(3.6, -33.0), P(2.2, -39.0), P(2.6, -48.0), P(1.6, -58.0), P(0.6, -61.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Hind{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Whitea{k}", f"Whiteb{k}", f"Whitec{k}", f"Whited{k}", f"Probe0{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "up, over, down, cabbage.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "chased, up in a spiral.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "on the cabbage. On your cabbage.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "ink on the corners.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Pieris",
    "premise": "The plainest thing in the garden, dipped in ink at two corners. It has read the seed packets. It knows which row is yours.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pieris brassicae (cabbage white butterfly)", "kept": ["plain bright rounded wings", "dark corners on the front pair", "two round dark spots on each front wing"],
              "changed": ["the heart between its feelers", "one butterfly made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 52.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.35, "feel": "Up, over, down, cabbage."},
}
