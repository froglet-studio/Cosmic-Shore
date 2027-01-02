"""The Bucephala: a very small duck with a very big head.

THE REAL ANIMAL (Bucephala albeola, the bufflehead): the name is short for buffalo head. It is so small that it nests in holes made by a flicker, a woodpecker the size of a pigeon, and no other duck can fit in after it. The ducklings jump
out when they are a day old.

THE HYPERSEA'S: N = 2, one drake seen from above, flying: a big round dark head with one great white wedge over the back of it from eye to eye, a white collar, a black back between white sides, small dark
wings with a broad white band right across the inner half, and a short grey tail.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): it bounces up off the water like a cork.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 82.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(3.0, -1.6), P(3.2, -7.0), P(7.8, -10.6), P(10.0, -16.0), P(9.0, -23.0), P(5.6, -28.0), P(9.0, -36.0), P(12.4, -46.0), P(11.0, -57.0), P(6.0, -66.0)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(9.6, -37.6)), P(18.0, -30.0), P(28.0, -28.0), P(38.0, -32.0), P(46.0, -41.0), P(51.0, -52.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(12.2, -49.0)), P(20.0, -53.0), P(29.0, -55.0), P(39.0, -55.0), P(50.0, -53.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Nose{k}", core, [P(0.4, -0.6), P(2.4, -1.4), P(2.6, -5.0), P(2.6, -8.4), P(0.4, -8.8)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -13.6), P(4.6, -13.0), P(8.4, -13.6), P(8.4, -18.0), P(6.4, -22.6), P(3.4, -25.0), P(0.6, -25.6)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Rim{k}", core, [P(0.6, -30.0), P(5.0, -29.6), P(7.6, -34.0), P(4.0, -35.6), P(0.6, -36.4)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Band{k}", head, [near(head, P(9.8, -38.0)), P(12.0, -45.0), P(10.6, -56.0), P(6.6, -64.0), P(6.4, -56.0), P(7.6, -47.0), P(7.4, -40.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Dome{k}", front, [near(front, P(17.0, -30.8)), P(22.0, -28.6), P(26.0, -28.0), P(27.6, -36.0), P(27.6, -45.0), P(26.0, -54.0), P(20.0, -53.0), P(15.0, -50.6), P(16.0, -41.0)], (1.4, 1.1), 1.7))
    tail_ = shape(f"Hind{k}", core, [P(0.6, -68.0), P(4.6, -66.0), P(7.6, -73.0), P(6.0, -80.0), P(0.6, -83.0)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Hind{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)
for k in range(N):
    for part in (f"Nose{k}", f"Mask{k}", f"Rim{k}", f"Band{k}", f"Dome{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it bounces up off the water like a cork.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "under, for a snail.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "fluffier in the head.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wings wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Bucephala",
    "premise": "A tiny duck with an enormous white patch on an enormous head. It lives in a hole that a woodpecker had finished with. It fits. It checked.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bucephala albeola (bufflehead)", "kept": ["a great white wedge over the back of a big dark head", "a black back between white sides", "a broad white band across each inner wing"],
              "changed": ["the heart at its bill", "one duck made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 82.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 12.0, "speed_ease": 0.3, "feel": "Bob. Under. Pop."},
}
