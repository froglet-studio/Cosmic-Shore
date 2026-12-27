"""The Gypohierax: a vulture that went off meat.

THE REAL ANIMAL (Gypohierax angolensis, the palm-nut vulture): most of what it eats is the husk of oil palm nuts. It will also take a crab, or a fish, but it would rather have the fruit. It is the lightest vulture there is and the only one
that is mostly vegetarian.

THE HYPERSEA'S: N = 2, one seen from below, soaring: a solid white head and body, white wing linings, a great white block at the end of each wing with small black tips beyond, black along the rear of
the inner wing, and a short black tail with a white end.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): a slow circle over the palms.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 74.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(2.4, -2.6), P(5.6, -6.0), P(7.0, -11.0), P(7.4, -16.0), P(9.4, -23.0), P(9.4, -33.0), P(7.4, -42.0), P(7.0, -50.0), P(10.6, -61.0)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(8.0, -18.4)), P(16.0, -11.0), P(28.0, -7.6), P(41.0, -11.0), P(53.0, -18.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(9.6, -30.0)), P(17.0, -40.0), P(29.0, -44.0), P(42.0, -43.0), P(52.0, -38.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -2.6), P(4.0, -5.0), P(5.6, -11.0), P(7.6, -22.0), P(7.6, -32.0), P(5.0, -42.0), P(0.6, -47.0), P(0.6, -30.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Dome{k}", front, [near(front, P(13.0, -13.8)), P(20.0, -9.8), P(28.0, -7.8), P(37.0, -9.8), P(36.0, -17.0), P(28.0, -18.0), P(20.0, -20.0), P(12.0, -26.0), P(11.0, -19.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Rim{k}", front, [near(front, P(39.0, -10.4)), P(46.0, -13.8), P(52.0, -17.6), P(53.6, -27.0), P(51.0, -37.0), P(42.0, -40.0), P(39.0, -28.0), P(38.4, -18.0)], (1.4, 1.1), 1.7))
    limbs.append(rib(f"Claw0{k}", front["name"], [near(front, P(51.0, -16.8)), P(58.5, -16.299999999999997), P(66.0, -17.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw1{k}", front["name"], [near(front, P(52.8, -17.8)), P(60.9, -20.299999999999997), P(69.0, -24.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw2{k}", hem["name"], [near(hem, P(51.6, -38.2)), P(60.3, -34.5), P(69.0, -32.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw3{k}", hem["name"], [near(hem, P(51.0, -38.4)), P(58.5, -38.6), P(66.0, -40.0)], (2.0, 1.2), 1.8))
    limbs.append(rib(f"Claw4{k}", hem["name"], [near(hem, P(48.0, -40.0)), P(53.5, -42.9), P(59.0, -47.0)], (2.0, 1.2), 1.8))
    tail_ = shape(f"Hind{k}", core, [P(0.6, -61.0), P(5.0, -61.0), P(10.0, -59.0), P(11.4, -64.0), P(6.0, -66.4), P(0.6, -67.0)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)
for k in range(N):
    for part in (f"Mask{k}", f"Dome{k}", f"Rim{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "a slow circle over the palms.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a crab, for a change.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, after the nuts.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "fingers wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Gypohierax",
    "premise": "A small white and black vulture that mostly eats fruit. The other vultures do not mention it. It does not mention what they eat either.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Gypohierax angolensis (palm-nut vulture)", "kept": ["a white head and body", "a great white block in each outer wing with black tips", "a short black tail with a white end"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 78.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 9.0, "speed_ease": 0.55, "feel": "Circle. Nut. Circle."},
}
