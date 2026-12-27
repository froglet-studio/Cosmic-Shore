"""The Abdimii: a stork that brings the rain, or so it is told.

THE REAL ANIMAL (Ciconia abdimii, Abdim's stork): the smallest stork. It arrives over the Sahel just as the rains do, so villages take it for the one who brings them, and nobody harms it. It nests on hut roofs. It eats locusts by the
thousand, which is the other reason nobody harms it.

THE HYPERSEA'S: N = 2, one seen from below, soaring: a long bill, a dark head and neck, a solid white belly, broad wings with a white lining and dark flight feathers all along the rear and round the tip, a short dark tail, and long legs
behind.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): up a pillar of warm air, no beat at all.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 108.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.6, -8.0), P(2.4, -15.0), P(4.4, -18.0), P(4.8, -22.0), P(3.2, -27.0), P(3.2, -34.0), P(6.0, -40.0), P(8.8, -47.0), P(8.8, -57.0), P(6.0, -66.0), P(6.0, -73.0), P(0.6, -75.0)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(8.0, -45.0)), P(17.0, -38.0), P(30.0, -35.0), P(44.0, -37.0), P(56.0, -43.0), P(66.0, -53.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(9.0, -56.0)), P(18.0, -62.0), P(31.0, -65.0), P(45.0, -64.0), P(56.0, -61.0), P(64.0, -58.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -39.0), P(4.6, -39.6), P(7.8, -46.4), P(7.8, -56.0), P(5.0, -64.0), P(0.6, -66.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Dome{k}", front, [near(front, P(11.0, -43.4)), P(18.0, -38.4), P(30.0, -35.6), P(43.0, -37.4), P(51.0, -41.6), P(43.0, -46.6), P(31.0, -50.0), P(19.0, -51.0), P(11.0, -51.6)], (1.4, 1.1), 1.7))
    limbs.append(rib(f"Claw0{k}", front["name"], [near(front, P(58.0, -44.6)), P(65.0, -46.199999999999996), P(72.0, -49.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw1{k}", front["name"], [near(front, P(62.0, -48.4)), P(68.0, -51.1), P(74.0, -55.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw2{k}", hem["name"], [near(hem, P(61.0, -59.0)), P(66.5, -59.4), P(72.0, -61.0)], (2.0, 1.2), 1.8))
    tail_ = shape(f"Hind{k}", core, [P(1.6, -76.0), P(3.0, -76.0), P(3.2, -88.0), P(4.4, -98.0), P(3.0, -99.4), P(1.8, -89.0)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)
for k in range(N):
    for part in (f"Mask{k}", f"Dome{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "up a pillar of warm air.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a locust. Another locust.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, on the roof of a hut.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "all the white of the wings.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Abdimii",
    "premise": "A small dark stork with a white belly. It turns up just before the rain and takes the credit. Everybody lets it.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ciconia abdimii (Abdim's stork)", "kept": ["a dark head and neck over a white belly", "a white wing lining with dark flight feathers", "long legs behind"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 74.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 7.0, "speed_ease": 0.55, "feel": "Up, and round, and up."},
}
