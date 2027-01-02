"""The Cepphus: soot, with two headlamps.

THE REAL ANIMAL (Cepphus grylle, the black guillemot): a small round seabird of northern harbours, black all over in summer but for one big white oval in each wing and a pair of scarlet feet it uses as rudders. It flies underwater with the same short wings.

THE HYPERSEA'S: N = 2, one bird seen from above: a thin straight black bill, a round black head and a fat black body, short pointed wings beating hard, each with one large clean white oval on the inner half, a stub of a tail and two bright feet spread behind.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): whirr, whirr, splash, whirr.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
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
    P = K.aloft(a, 12.0)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.0, -6.0), P(1.6, -11.0), P(5.6, -14.0), P(7.4, -19.0), P(7.0, -24.0), P(10.6, -30.0), P(13.0, -38.0), P(12.6, -48.0), P(9.4, -56.0), P(5.0, -61.0), P(0.6, -62.6)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(9.8, -29.0)), P(17.0, -23.0), P(26.0, -22.0), P(35.0, -26.0), P(43.0, -34.0), P(49.0, -45.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(12.8, -42.0)), P(20.0, -45.0), P(29.0, -46.0), P(38.0, -46.6), P(48.0, -46.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Dome{k}", front, [P(17.4, -25.6), P(24.0, -24.0), P(31.0, -26.0), P(35.0, -31.6), P(33.0, -38.0), P(26.0, -41.6), P(18.0, -40.0), P(14.6, -33.0)]))
    limbs.append(shape(f"Puff{k}", core, [P(3.0, -63.0), P(7.0, -60.0), P(11.6, -67.0), P(10.0, -71.0), P(6.0, -70.0)]))
    rear = shape(f"Hind{k}", core, [P(0.6, -62.0), P(4.4, -61.0), P(5.0, -66.0), P(3.0, -69.6), P(0.6, -70.4)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Hind{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Dome{k}", f"Puff{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "whirr, whirr, splash.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "wings folded, still flying.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "two on the harbour wall.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "both headlamps lit.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Cepphus",
    "premise": "A small black seabird with a white headlamp on each wing. It flies underwater and does not see the difference.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cepphus grylle (black guillemot)", "kept": ["a whole black bird with one large white oval in each wing", "a fat body on short pointed wings", "two bright feet spread behind"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 80.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 10.0, "speed_ease": 0.35, "feel": "Whirr, whirr, splash."},
}
