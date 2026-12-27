"""The Oenanthe: thirty thousand kilometres on the weight of a letter.

THE REAL ANIMAL (Oenanthe oenanthe, the northern wheatear): it weighs twenty five grammes, and some of them fly from Alaska to east Africa and back every year. The name has nothing to do with wheat or ears. It is Old English for white arse,
which the Victorians tidied up.

THE HYPERSEA'S: N = 2, one cock seen from above, flying: a pale grey crown and back in one piece, all black wings, a blazing white rump, and a white tail with a black T drawn on it, upside down.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): it runs, stops, bobs, and shows you the T.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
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

for k, a in enumerate(K.angles(N)):
    P = K.aloft(a, 9.0)
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.8, -4.0), P(5.4, -8.0), P(7.0, -13.0), P(6.8, -19.0), P(9.0, -26.0), P(9.6, -36.0), P(7.4, -46.0), P(5.4, -50.0), P(9.4, -58.0), P(10.6, -73.0), P(0.6, -75.0)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(8.0, -23.4)), P(16.0, -16.0), P(27.0, -14.0), P(38.0, -19.0), P(47.0, -29.0), P(53.0, -42.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(9.6, -37.0)), P(18.0, -41.0), P(28.0, -43.0), P(39.0, -44.0), P(52.0, -43.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -7.0), P(2.6, -9.0), P(3.2, -14.0), P(4.0, -20.0), P(7.2, -25.6), P(7.6, -34.0), P(4.6, -39.6), P(0.6, -40.6), P(0.6, -24.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Cheek{k}", head, [near(head, P(3.4, -6.0)), P(4.6, -7.2), P(6.0, -10.0), P(5.6, -10.8), P(4.2, -8.6), P(3.2, -7.0)], (1.4, 1.1), 1.7))
    tail_ = shape(f"Hind{k}", core, [P(0.6, -44.0), P(5.6, -43.0), P(6.0, -49.0), P(8.4, -56.0), P(9.0, -65.0), P(6.0, -65.6), P(3.2, -65.4), P(3.0, -58.0), P(2.6, -53.6), P(0.6, -52.4)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)
for k in range(N):
    for part in (f"Mask{k}", f"Cheek{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it runs, stops, bobs, and shows you the T.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a beetle, on the run.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, before Africa.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "T wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Oenanthe",
    "premise": "A small grey bird with a very white behind. It has flown here from Africa. It was named by somebody honest and renamed by somebody embarrassed.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Oenanthe oenanthe (northern wheatear)", "kept": ["a white rump and tail with a black upside down T", "all black wings", "a pale back"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 82.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 12.0, "speed_ease": 0.3, "feel": "Run. Stop. Bob."},
}
