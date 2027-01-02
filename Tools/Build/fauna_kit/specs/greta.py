"""The Greta: a butterfly you look through.

THE REAL ANIMAL (Greta oto, the glasswing): its wings have almost no scales, and the clear skin is covered in tiny pillars of uneven height so it does not even shine. All you can see is a dark frame, thin veins and one white bar near the tip.

THE HYPERSEA'S: N = 2, one butterfly seen from above: two long knobbed feelers, a very thin body, long narrow front wings and round back wings that are only frames with a few thin veins, and one bright slanting bar near each front tip.

PRISMS: 5 along each wing (10) + 1 on each side of the body (2) + 1 sting = 13.
MOTION (science): flutter, vanish, land.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
COARSE = 1.7          # how far apart the points of a line are: more for big soft shapes, or the body is too heavy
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
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(4.0, -24.0)), P(16.0, -15.0), P(30.0, -8.0), P(45.0, -5.0), P(56.0, -8.0), P(59.0, -15.0), P(53.0, -25.0), P(44.0, -33.0), P(32.0, -38.0), P(20.0, -39.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(3.6, -37.0)), P(10.0, -42.0), P(20.0, -43.6), P(32.0, -45.0), P(39.0, -52.0), P(39.0, -62.0), P(32.0, -70.0), P(21.0, -71.0), P(11.0, -62.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Bar{k}", front, [P(41.0, -6.6), P(46.6, -6.6), P(48.0, -15.0), P(51.0, -24.0), P(46.6, -28.0), P(43.0, -18.0)]))
    limbs.append(shape(f"Vein{k}", front, [P(28.0, -9.4), P(29.4, -9.0), P(35.6, -34.0), P(34.0, -35.0)]))
    limbs.append(shape(f"Veinb{k}", front, [P(17.0, -15.4), P(18.4, -14.8), P(26.0, -36.0), P(24.4, -36.6)]))
    limbs.append(shape(f"Veinc{k}", hem, [P(17.0, -44.4), P(18.4, -44.4), P(23.0, -68.0), P(21.4, -68.4)]))
    limbs.append(shape(f"Veind{k}", hem, [P(27.0, -45.4), P(28.4, -45.6), P(33.6, -66.0), P(32.2, -67.0)]))
    limbs.append(rib(f"Claw0{k}", head["name"], [near(head, P(1.6, -11.0)), P(10.3, -5.6000000000000005), P(19.0, -1.4)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(0.6, -24.0), P(3.6, -25.6), P(3.6, -33.0), P(2.2, -39.0), P(2.6, -48.0), P(1.6, -58.0), P(0.6, -61.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Claw0{k}", f"Hind{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Bar{k}", f"Vein{k}", f"Veinb{k}", f"Veinc{k}", f"Veind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "flutter, vanish, land.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "on a white flower.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "wings shut, gone.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "only the frame.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Greta",
    "premise": "It took the glass out of its wings and kept the window frames. Birds fly at the view.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Greta oto (glasswing butterfly)", "kept": ["clear wings that are only frames and veins", "one bright slanting bar near each front tip", "a very thin body"],
              "changed": ["the heart between its feelers", "one butterfly made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 52.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.35, "feel": "Flutter, vanish, land."},
}
