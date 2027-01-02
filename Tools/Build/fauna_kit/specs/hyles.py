"""The Hyles: a moth that thinks it is a hummingbird.

THE REAL ANIMAL (Hyles lineata, the white-lined sphinx): a hawkmoth as big as a hummingbird, and often taken for one. It hangs in front of a flower at dusk, unrolls a tongue as long as its body and drinks without landing, then leaves faster than you can turn your head.

THE HYPERSEA'S: N = 2, one moth seen from above: two thick feelers, a stout spindle of a body striped and barred with white, long narrow swept-back front wings with one pale stripe from the tip to the body, and two small back wings, each with one bright band.

PRISMS: 5 along each wing (10) + 1 on each side of the body (2) + 1 sting = 13.
MOTION (science): hang, drink, gone.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
COARSE = 1.4          # how far apart the points of a line are: more for big soft shapes, or the body is too heavy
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
    P = K.aloft(a, 8.0)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.0, -8.0), P(4.0, -11.0), P(5.2, -15.0), P(5.0, -18.6), P(8.0, -23.0), P(8.6, -30.0), P(7.2, -37.0), P(7.4, -46.0), P(6.0, -57.0), P(3.4, -67.0), P(0.6, -74.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(7.8, -22.0)), P(17.0, -16.0), P(29.0, -16.0), P(41.0, -21.0), P(52.0, -30.0), P(61.0, -42.0), P(52.0, -42.0), P(41.0, -41.0), P(30.0, -40.0), P(20.0, -37.6)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(7.6, -34.0)), P(18.0, -39.6), P(28.0, -44.0), P(35.0, -50.0), P(30.0, -57.0), P(21.0, -60.0), P(12.0, -57.0), P(7.4, -49.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Dome{k}", front, [P(59.0, -40.6), P(48.0, -35.0), P(37.0, -30.6), P(26.0, -28.0), P(12.0, -27.4), P(12.0, -31.4), P(26.0, -33.0), P(37.0, -36.0), P(48.0, -39.6)]))
    limbs.append(shape(f"Rim{k}", hem, [P(10.0, -43.0), P(18.0, -44.6), P(29.6, -49.6), P(26.0, -54.4), P(17.0, -52.4), P(9.4, -50.0)]))
    limbs.append(shape(f"Cheek{k}", core, [P(2.0, -13.0), P(3.6, -14.0), P(4.4, -19.0), P(6.4, -24.0), P(6.8, -31.0), P(4.6, -33.0), P(4.4, -26.0), P(2.4, -19.0)]))
    limbs.append(shape(f"Belt{k}", core, [P(1.6, -41.0), P(5.8, -40.6), P(5.8, -44.4), P(1.6, -45.0)]))
    limbs.append(shape(f"Belta{k}", core, [P(1.6, -49.0), P(5.2, -48.6), P(4.8, -52.6), P(1.6, -53.0)]))
    limbs.append(shape(f"Beltb{k}", core, [P(1.4, -57.0), P(4.2, -56.6), P(3.6, -60.6), P(1.4, -61.0)]))
    limbs.append(rib(f"Claw0{k}", head["name"], [near(head, P(3.0, -10.0)), P(9.0, -6.1000000000000005), P(15.0, -3.4)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(0.6, -65.0), P(2.6, -65.0), P(2.0, -69.6), P(0.6, -71.6)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Claw0{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Dome{k}", f"Rim{k}", f"Cheek{k}", f"Belt{k}", f"Belta{k}", f"Beltb{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "hang, drink, gone.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "at your flower.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "warming up on the wall.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "one long white line.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Hyles",
    "premise": "Everyone who sees it says hummingbird. It is a moth, it is drinking, and it has already left.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hyles lineata (white-lined sphinx, a hawkmoth)", "kept": ["one pale stripe down each long swept-back front wing", "a bright band on each small back wing", "a stout body striped and barred with white"],
              "changed": ["the heart between its feelers", "one moth made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 92.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.2, "feel": "Hang, drink, gone."},
}
