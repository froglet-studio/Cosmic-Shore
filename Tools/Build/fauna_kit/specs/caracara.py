"""The Caracara: a falcon that would rather walk.

THE REAL ANIMAL (Caracara plancus, the crested caracara): it is a falcon, and does nothing a falcon should. It struts about on long legs, turns over stones and cow pats, bullies vultures until they give their dinner back, and throws its
head right over backwards to rattle at you.

THE HYPERSEA'S: N = 2, one seen from above, flying: a black cap, a broad white neck, a black back, long flat black wings with a white window at the end of each and black fingers beyond, and a long white tail with
a broad black band at the end.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): it strides, stops, and throws its head back.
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(2.6, -3.0), P(5.4, -7.0), P(6.4, -13.0), P(7.4, -19.0), P(9.6, -27.0), P(9.8, -38.0), P(7.6, -48.0), P(7.0, -58.0), P(10.6, -78.0), P(0.6, -80.0)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(8.6, -23.0)), P(17.0, -17.0), P(29.0, -15.0), P(42.0, -18.0), P(53.0, -23.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(9.8, -37.0)), P(18.0, -41.0), P(30.0, -42.0), P(42.0, -42.0), P(52.0, -39.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -10.0), P(4.4, -9.6), P(5.4, -14.0), P(6.6, -20.0), P(8.0, -24.6), P(4.0, -26.4), P(0.6, -27.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Dome{k}", front, [near(front, P(43.0, -18.2)), P(48.0, -20.4), P(52.6, -22.8), P(54.0, -31.0), P(51.0, -38.6), P(45.0, -40.0), P(42.4, -34.0), P(42.0, -26.0)], (1.4, 1.1), 1.7))
    limbs.append(rib(f"Claw0{k}", front["name"], [near(front, P(51.0, -22.0)), P(58.5, -21.4), P(66.0, -22.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw1{k}", front["name"], [near(front, P(52.8, -23.0)), P(60.9, -25.4), P(69.0, -29.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw2{k}", hem["name"], [near(hem, P(51.6, -39.2)), P(60.3, -37.0), P(69.0, -36.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw3{k}", hem["name"], [near(hem, P(51.0, -39.4)), P(58.0, -41.1), P(65.0, -44.0)], (2.0, 1.2), 1.8))
    tail_ = shape(f"Hind{k}", core, [P(0.6, -51.0), P(5.0, -50.0), P(6.4, -58.0), P(7.8, -67.6), P(4.0, -68.6), P(0.6, -69.0)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)
for k in range(N):
    for part in (f"Mask{k}", f"Dome{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it strides, stops, and throws its head back.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "your dinner, vulture.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, after breakfast.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "fingers wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Caracara",
    "premise": "A long-legged falcon with a bad toupee. It walks everywhere. It would like that vulture's lunch, and the vulture is about to agree.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Caracara plancus (crested caracara)", "kept": ["a black cap over a white neck", "a white window at the end of each black wing", "a white tail with a broad black band"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 74.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 10.0, "speed_ease": 0.4, "feel": "Stride. Stop. Rattle."},
}
