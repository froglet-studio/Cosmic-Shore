"""The Chrysiridia: a moth that forgot to be brown.

THE REAL ANIMAL (Chrysiridia rhipheus, the Madagascan sunset moth): flies by day and was first described as a butterfly. Its black wings carry bands of green, gold and red that are not pigment at all but light bent by curled scales, and each back wing ends in a comb of tails, no two the same length.

THE HYPERSEA'S: N = 2, one moth seen from above: two thin feelers, a slim body, dark front wings with narrow bright bars across them, and back wings with a wide bright patch and a comb of six tails along the hem.

PRISMS: 5 along each wing (10) + 1 on each side of the body (2) + 1 sting = 13.
MOTION (science): flap, glide, flare.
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
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(4.6, -23.0)), P(16.0, -13.0), P(30.0, -7.0), P(44.0, -5.0), P(53.0, -5.6), P(52.0, -13.0), P(47.0, -22.0), P(43.0, -34.0), P(38.0, -42.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(4.0, -38.0)), P(7.0, -54.0), P(10.0, -64.0), P(13.0, -75.0), P(16.4, -64.6), P(20.0, -83.0), P(23.4, -65.0), P(28.0, -88.0), P(30.4, -63.0), P(37.0, -79.0), P(36.4, -59.0), P(45.0, -69.0), P(41.0, -54.0), P(47.0, -55.0), P(41.0, -44.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Bar{k}", front, [P(17.0, -13.6), P(20.0, -11.8), P(18.0, -32.0), P(15.0, -32.0)]))
    limbs.append(shape(f"Barb{k}", front, [P(24.0, -10.6), P(27.4, -9.0), P(26.0, -35.0), P(22.6, -34.6)]))
    limbs.append(shape(f"Barc{k}", front, [P(32.0, -7.8), P(36.0, -6.8), P(35.4, -37.0), P(31.0, -36.4)]))
    limbs.append(shape(f"Bard{k}", front, [P(41.0, -6.4), P(44.6, -6.0), P(42.0, -23.0), P(39.0, -26.0)]))
    limbs.append(shape(f"Rim{k}", hem, [P(7.6, -49.0), P(17.0, -46.0), P(28.0, -46.6), P(36.0, -49.0), P(32.0, -56.0), P(24.0, -59.6), P(14.0, -59.0)]))
    limbs.append(rib(f"Claw0{k}", head["name"], [near(head, P(1.6, -11.0)), P(7.3, -5.7), P(13.0, -1.6)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(0.6, -24.0), P(3.6, -25.6), P(3.6, -33.0), P(2.2, -39.0), P(2.6, -48.0), P(1.6, -58.0), P(0.6, -61.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Claw0{k}", f"Hind{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Bar{k}", f"Barb{k}", f"Barc{k}", f"Bard{k}", f"Rim{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "flap, glide, flare.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "down the river road.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "wings up, shining.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "one long sunset.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Chrysiridia",
    "premise": "There is no colour in it anywhere. It only knows what to do with yours.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Chrysiridia rhipheus (Madagascan sunset moth)", "kept": ["narrow bright bars across dark front wings", "a wide bright patch on each back wing", "a comb of six uneven tails on each hem"],
              "changed": ["the heart between its feelers", "one butterfly made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 52.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.35, "feel": "Flap, glide, flare."},
}
