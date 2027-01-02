"""The Angoragoat: mostly hair.

THE REAL ANIMAL (Capra hircus, the Angora goat): from the high country round Ankara, and the source of mohair, which is not from a rabbit. The locks grow
about two centimetres a month, in ringlets, and the goat is shorn twice a year. For centuries sending one abroad was forbidden.

THE HYPERSEA'S: N = 2, one goat from in front: long flat horns sweeping out and back in a twist, ears hanging out sideways, a long bare face between
curls, a small beard, and a coat of long wavy ringlets to the ground with four small hooves lost under it.

PRISMS: 1 on each horn (2) + 1 on each ear (2) + 4 down each side of the fleece (8) + 1 sting = 13.
MOTION (science): the ringlets sway after it has stopped.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)



def ring(name, parent, r, z, size, a, girth=(1.0, 1.0), step=1.4):
    """A round outline at (r, z): an eye, a pupil."""
    pts = [K.polar(r + size * math.cos(t * math.pi / 4), a, z + size * math.sin(t * math.pi / 4)) for t in range(9)]
    return shape(name, parent, pts[:-1], girth, step)




def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

import math as m
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    head = rib(f"Pad{k}", None, [P(0.4, 2.6), P(5.0, 2.4), P(9.0, -1.0), P(9.6, -7.0), P(8.0, -14.0), P(6.6, -21.0), P(6.4, -26.0), P(3.6, -29.6), P(2.4, -36.0), P(0.5, -38.0)], (2.0, 1.6), 2.0, sway=BOB)
    face = rib(f"Mask{k}", None, [P(0.4, 1.6), P(0.8, -2.0), P(0.9, -7.2), P(3.6, -7.4), P(4.8, -5.8), P(7.0, -7.6), P(5.0, -9.8), P(3.6, -8.6), P(0.9, -8.3), P(0.8, -17.0), P(0.9, -22.0), P(3.0, -21.0), P(3.0, -24.0), P(0.9, -25.0), P(0.5, -36.0)], (1.4, 1.2), 2.0, sway=BOB)
    limbs += [head, face]
    membranes.append(K.web(head, face, 2, every=1.5))
    limbs.append(ring(f"Lamp{k}", face, 5.2, -7.8, 0.9, a, (1.5, 1.5), step=0.5))
    horn = shape(f"Horn{k}", head, [near(head, P(3.4, 2.4)), P(7.0, 2.6), P(14.0, 4.0), P(22.0, 2.6), P(29.0, -4.0), P(36.0, -6.4), P(43.0, -2.4), P(36.0, 0.4), P(30.0, 6.4), P(20.0, 10.6), P(9.0, 9.4), P(2.4, 5.6), near(head, P(0.8, 2.6))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(horn)
    ear = shape(f"Neck{k}", head, [near(head, P(9.2, -2.0)), P(16.0, -5.0), P(23.0, -11.0), P(27.0, -18.0), P(19.6, -17.0), P(13.0, -12.0), near(head, P(9.4, -7.0))], (2.0, 1.6), 2.0, sway=BOB)
    limbs.append(ear)
    pts = [near(head, P(9.0, -10.0))]
    for j in range(5):
        pts += [P(17.4 + 3.6 * j, -23.0 - 10.0 * j), P(15.4 + 3.4 * j, -26.4 - 10.0 * j)]
    pts += [P(35.0, -76.0)]
    for j in range(5):
        r = 34.0 - 7.0 * j
        pts += [P(r, -84.0 - 2.0 * (j % 2)), P(r - 3.0, -83.0), P(max(0.6, r - 4.6), -70.0)]
    fleece = rib(f"Side{k}", f"Pad{k}", pts, (1.8, 1.5), 2.6)
    inn = rib(f"Rim{k}", f"Pad{k}", [near(head, P(8.0, -15.0)), P(10.0, -22.0), P(9.4, -29.0), P(6.0, -35.0), P(4.0, -41.0), P(0.8, -42.0), P(0.8, -48.0), P(0.8, -54.0), P(0.8, -60.0), P(0.6, -68.0)], (1.4, 1.2), 2.6)
    limbs += [fleece, inn]
    membranes.append(K.web(fleece, inn, 2, every=1.8))
    prisms += K.plates(horn, (0.36,), (0.5, 1.5, 3.0)) + K.plates(ear, (0.62,), (0.5, 1.4, 2.8)) + K.plates(fleece, (0.10, 0.18, 0.26, 0.34), (0.6, 1.6, 3.0))
for k in range(N):
    for part in (f"Horn{k}", f"Neck{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Neck{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the ringlets sway after it has stopped.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "horns down, politely.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a great deal of coat.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "every lock out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Angoragoat",
    "premise": "A goat inside its own winter coat, in summer. It is waiting for somebody with scissors.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Capra hircus (Angora goat)", "kept": ["long twisted horns", "ears out sideways", "a coat of ringlets to the ground"],
              "changed": ["the heart on its brow", "one goat made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 44.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 0.6, "feel": "You stop. The coat does not."},
}
