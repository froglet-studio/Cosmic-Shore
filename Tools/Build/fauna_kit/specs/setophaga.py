"""The Setophaga: it opens its tail to frighten the furniture.

THE REAL ANIMAL (Setophaga ruticilla, the American redstart): a tiny black warbler with flame patches. It fans its tail and drops its wings all day long, to startle flies out of the leaves, and then chases them. In the Caribbean, where it winters,
they call it the little candle.

THE HYPERSEA'S: N = 2, one cock seen from above, fanned: a small coal black bird with a flame patch on each side of the breast, one bright flame band across each wing, and a wide fanned tail with a flame panel on each
side of a black T.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): fan, shut, pirouette, fan.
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.6, -4.0), P(5.0, -7.6), P(6.8, -12.0), P(6.6, -17.0), P(9.0, -24.0), P(9.4, -33.0), P(6.6, -42.0), P(5.4, -47.0), P(12.0, -60.0), P(20.0, -76.0), P(11.0, -81.0), P(0.6, -83.0)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(8.2, -21.8)), P(16.0, -15.0), P(26.0, -13.0), P(36.0, -18.0), P(44.0, -27.0), P(49.0, -38.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(9.4, -34.0)), P(17.0, -39.0), P(27.0, -42.0), P(37.0, -42.0), P(48.0, -39.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Cheek{k}", head, [near(head, P(8.8, -23.0)), P(5.6, -22.0), P(5.0, -26.0), P(6.0, -31.0), P(9.2, -31.6)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Dome{k}", front, [near(front, P(24.0, -13.2)), P(30.0, -14.6), P(33.0, -22.0), P(34.6, -30.0), P(35.0, -41.8), P(30.0, -42.0), P(28.0, -33.0), P(26.0, -24.0)], (1.4, 1.1), 1.7))
    tail_ = shape(f"Hind{k}", core, [P(3.0, -50.0), P(5.8, -48.6), P(11.0, -58.0), P(16.6, -69.0), P(12.0, -71.4), P(5.0, -72.6), P(3.6, -62.0)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)
for k in range(N):
    for part in (f"Cheek{k}", f"Dome{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "fan, shut, pirouette, fan.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a fly, startled.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, in the Caribbean.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "all of the fan.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Setophaga",
    "premise": "A tiny black bird with flame patches. It keeps opening its tail at you like a card trick. It is for the flies. You are welcome to watch.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Setophaga ruticilla (American redstart)", "kept": ["a flame band across each black wing", "a flame patch on each side of the breast", "a fanned tail with a flame panel on each side"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 80.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 14.0, "speed_ease": 0.25, "feel": "Fan. Shut. Spin."},
}
