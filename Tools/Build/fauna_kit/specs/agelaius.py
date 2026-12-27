"""The Agelaius: look at my shoulders.

THE REAL ANIMAL (Agelaius phoeniceus, the red-winged blackbird): the cock can hide his scarlet shoulders or flash them. Researchers once painted them black, and he lost his marsh to the neighbours. He will attack a hawk, a horse or a
postman, and rides on the hawk's back.

THE HYPERSEA'S: N = 2, one seen from above, flying: an all dark bird with a short pointed bill, dark rounded wings and a long dark fan of a tail, and at the bend of each wing one blazing patch with a
pale bar under it.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): it leans forward, opens its shoulders, and shouts.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.6, -5.0), P(5.4, -9.0), P(7.4, -14.0), P(6.8, -19.0), P(9.4, -26.0), P(9.8, -37.0), P(7.4, -47.0), P(5.0, -54.0)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(8.6, -23.6)), P(17.0, -17.0), P(28.0, -15.0), P(39.0, -20.0), P(48.0, -30.0), P(52.0, -42.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(9.6, -39.0)), P(18.0, -43.0), P(29.0, -46.0), P(40.0, -47.0), P(51.0, -43.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Dome{k}", front, [near(front, P(18.0, -17.2)), P(23.0, -15.4), P(28.0, -15.2), P(31.0, -17.4), P(29.0, -21.6), P(23.0, -23.4), P(18.0, -24.0), P(16.0, -21.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Band{k}", front, [near(front, P(33.4, -17.0)), P(30.6, -22.6), P(23.0, -25.0), P(15.0, -25.6), P(15.4, -27.8), P(23.6, -27.4), P(32.0, -25.0), P(35.2, -18.2)], (1.4, 1.1), 1.7))
    tail_ = shape(f"Hind{k}", core, [P(0.6, -60.0), P(4.6, -56.0), P(6.4, -64.0), P(8.0, -73.0), P(7.6, -80.0), P(4.0, -83.0), P(0.6, -84.0)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Hind{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)
for k in range(N):
    for part in (f"Dome{k}", f"Band{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it leans forward, opens its shoulders, and shouts.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "down on a hawk.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, on a reed.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "shoulders blazing.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Agelaius",
    "premise": "A black bird with a blazing patch on each shoulder. This is its marsh. That is also its marsh. It has a list.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Agelaius phoeniceus (red-winged blackbird)", "kept": ["one blazing patch at the bend of each dark wing", "a pale bar under the patch", "an all dark body"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 78.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 11.0, "speed_ease": 0.35, "feel": "Lean. Shoulders. Shout."},
}
