"""The Tadorna: a goose painted by a committee, and for once it worked.

THE REAL ANIMAL (Tadorna tadorna, the common shelduck): it nests underground in old rabbit burrows. When the ducklings hatch, most of the parents fly off to the Wadden Sea to change their feathers, and leave a few aunts in charge of a
hundred babies.

THE HYPERSEA'S: N = 2, one seen from above, flying: a dark head and neck, a white collar, a broad chestnut belt round the shoulders, a white back with two long black stripes, wings white in front and black
behind and at the tips, and a white tail with a black tip.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): slow beats, like a goose, and a whistle.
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

for k, a in enumerate(K.angles(N)):
    P = K.aloft(a, 9.0)
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(2.6, -2.0), P(3.0, -7.0), P(5.6, -11.0), P(5.6, -17.0), P(4.6, -23.0), P(8.6, -32.0), P(11.4, -42.0), P(10.6, -54.0), P(7.0, -66.0)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(9.2, -34.0)), P(17.0, -27.0), P(28.0, -24.0), P(40.0, -29.0), P(50.0, -39.0), P(57.0, -52.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(11.2, -46.0)), P(19.0, -49.0), P(30.0, -51.0), P(42.0, -52.6), P(56.0, -53.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -22.0), P(3.6, -22.0), P(5.6, -26.0), P(7.0, -29.6), P(3.6, -31.0), P(0.6, -31.6)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Dome{k}", front, [near(front, P(14.0, -29.6)), P(21.0, -25.4), P(28.0, -24.2), P(36.0, -26.8), P(35.0, -32.0), P(28.0, -33.6), P(21.0, -35.6), P(14.0, -38.6), P(12.4, -34.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Rim{k}", core, [P(0.6, -41.0), P(3.0, -41.6), P(3.6, -48.0), P(3.4, -55.0), P(4.4, -62.0), P(0.6, -65.0), P(0.6, -52.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Band{k}", head, [near(head, P(11.2, -43.0)), P(8.0, -42.0), P(7.0, -48.0), P(7.0, -55.0), P(6.4, -62.0), P(9.0, -59.4), P(10.8, -51.6)], (1.4, 1.1), 1.7))
    tail_ = shape(f"Hind{k}", core, [P(0.6, -68.0), P(5.4, -67.0), P(8.4, -73.0), P(8.0, -79.0), P(4.0, -80.0), P(0.6, -80.6)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)
for k in range(N):
    for part in (f"Mask{k}", f"Dome{k}", f"Rim{k}", f"Band{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "slow beats, like a goose, and a whistle.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a rabbit, evicted.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, underground.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wings wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Tadorna",
    "premise": "A large neat duck in white, black and chestnut. It lives in a rabbit hole. Its hundred children are with their aunt.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tadorna tadorna (common shelduck)", "kept": ["a dark head over a white collar and a dark belt", "wings white in front and black behind", "two long black stripes down a white back"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 78.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 9.0, "speed_ease": 0.45, "feel": "Beat. Beat. Whistle."},
}
