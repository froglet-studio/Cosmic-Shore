"""The Urocissa: a magpie with a train.

THE REAL ANIMAL (Urocissa erythroryncha, the red-billed blue magpie): the longest tail of any crow. It crosses a valley one behind the other in a line, a few flaps and a long glide, with the two middle feathers streaming and every feather tipped in white.

THE HYPERSEA'S: N = 2, one bird seen from above: a bright stout bill, a black head with a pale stripe down the nape, a solid blue back, broad blue wings with a dark hem, and an enormous stepped tail, each feather black and then white at its tip, the middle pair longest.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): four flaps, one glide, follow the one in front.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 114.3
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
    P = K.aloft(a, 10.0)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.19), P(2.08, -3.78), P(2.83, -7.56), P(5.67, -10.02), P(6.99, -14.17), P(6.43, -18.9), P(8.13, -24.57), P(9.83, -31.18), P(9.26, -38.74), P(6.61, -45.36), P(4.35, -49.14), P(0.6, -51.03)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(8.32, -24.57)), P(15.12, -18.9), P(24.57, -17.01), P(34.02, -18.9), P(42.52, -24.57), P(48.2, -34.02)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(9.07, -38.74)), P(17.01, -43.47), P(28.35, -45.36), P(38.74, -43.47), P(47.25, -34.96)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Nose{k}", core, [P(0.6, -0.94), P(2.08, -3.78), P(3.02, -8.13), P(0.6, -9.45)]))
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -13.23), P(2.27, -14.17), P(2.83, -18.9), P(1.89, -21.73), P(0.6, -22.3)]))
    limbs.append(shape(f"Dome{k}", core, [P(0.6, -24.57), P(6.05, -25.51), P(7.94, -32.13), P(7.37, -38.74), P(4.72, -44.79), P(0.6, -46.87)]))
    limbs.append(shape(f"Fold{k}", front, [P(13.23, -21.73), P(23.62, -18.33), P(34.02, -20.22), P(41.58, -25.51), P(44.41, -32.13), P(35.91, -36.85), P(25.51, -37.8), P(14.17, -34.96)]))
    limbs.append(shape(f"Rima{k}", core, [P(4.54, -62.37), P(10.96, -62.37), P(11.91, -68.04), P(8.13, -69.55)]))
    limbs.append(shape(f"Rimb{k}", core, [P(4.54, -78.44), P(9.45, -78.44), P(10.02, -85.05), P(5.67, -85.99)]))
    limbs.append(rib(f"Claw0{k}", head["name"], [near(head, P(2.83, -50.09)), P(4.535, -75.0), P(6.24, -101.11)], (2.0, 1.2), 1.8))
    rear = shape(f"Hind{k}", core, [P(1.2, -100.17), P(4.72, -99.22), P(5.86, -107.73), P(3.78, -112.45), P(1.32, -111.51)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Claw0{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Nose{k}", f"Mask{k}", f"Dome{k}", f"Fold{k}", f"Rima{k}", f"Rimb{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "four flaps and a glide.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "it robs the nest.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "fluffed on the bare branch.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the whole train.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Urocissa",
    "premise": "The longest tail of any crow, every feather dipped in white. They cross valleys in single file.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Urocissa erythroryncha (red-billed blue magpie)", "kept": ["an enormous stepped tail with white tips", "a bright stout bill on a black head", "a pale stripe down the nape"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 70.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 11.0, "speed_ease": 0.35, "feel": "Flap, flap, flap, flap, glide."},
}
