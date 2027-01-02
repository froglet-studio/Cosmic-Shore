"""The Colaptes: a woodpecker that prefers ants.

THE REAL ANIMAL (Colaptes auratus, the northern flicker): it hops about on lawns, licking up ants with a tongue as long as its head. Brown and quiet on the ground; then it opens its wings and the whole underside is gold.

THE HYPERSEA'S: N = 2, one bird seen from below: a long bill, a pale throat, a dark half moon across the breast, a belly of round spots, wings lit gold from root to near the tip, and a tail lit gold with a dark pointed end.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): flap, flap, fold, drop. Flap, flap, fold, drop.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 100.0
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
    P = K.aloft(a, 11.0)          # it banks, so it is not a sheet of paper from the side
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.4, -7.0), P(2.0, -12.0), P(5.6, -15.0), P(7.0, -20.0), P(7.0, -25.0), P(10.0, -31.0), P(11.6, -38.0), P(11.0, -47.0), P(8.0, -55.0), P(5.0, -60.0), P(0.6, -62.0)], (2.0, 1.7), 1.8, sway=BOB)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(9.8, -30.6)), P(17.0, -24.0), P(27.0, -22.0), P(37.0, -25.0), P(46.0, -32.0), P(52.0, -42.0)], (2.0, 1.7), 2.0)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(11.0, -46.0)), P(19.0, -50.0), P(30.0, -52.0), P(41.0, -50.0), P(51.0, -43.0)], (1.7, 1.3), 2.1)
    limbs += [head, front, hem]
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -14.6), P(4.6, -16.0), P(6.0, -21.0), P(6.4, -26.0), P(9.0, -31.0), P(6.0, -30.0), P(3.0, -28.6), P(0.6, -28.2)]))
    limbs.append(shape(f"Dome{k}", front, [P(16.0, -25.0), P(27.0, -23.4), P(37.0, -26.4), P(40.0, -34.0), P(38.0, -45.0), P(28.0, -48.0), P(18.0, -46.0), P(14.0, -36.0)]))
    limbs.append(shape(f"Band{k}", core, [P(0.6, -38.6), P(2.8, -38.8), P(2.8, -41.8), P(0.6, -42.0)]))
    limbs.append(shape(f"Dot{k}", core, [P(4.9, -38.0), P(8.4, -37.6), P(8.4, -41.4), P(4.9, -41.6)]))
    limbs.append(shape(f"Spot{k}", core, [P(3.0, -44.6), P(6.6, -44.6), P(6.4, -48.4), P(3.0, -48.4)]))
    limbs.append(shape(f"Fleck{k}", core, [P(0.6, -51.0), P(3.0, -51.2), P(3.0, -54.6), P(0.6, -54.8)]))
    rear = shape(f"Hind{k}", core, [P(0.6, -61.0), P(5.0, -60.0), P(8.0, -68.0), P(8.6, -75.0), P(4.4, -81.0), P(0.6, -86.0)], (1.6, 1.3), 1.8)
    limbs.append(rear)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(rear, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)          # the body's and the wings' edges, wide enough to see
for k in range(N):
    for part in (f"Mask{k}", f"Dome{k}", f"Band{k}", f"Dot{k}", f"Spot{k}", f"Fleck{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "flap, flap, fold, drop.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "drumming on a tin roof.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "face down in the ant hill.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "every gold feather open.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Colaptes",
    "premise": "A brown bird on the lawn eating ants. Then it opens its wings and it is made of gold.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Colaptes auratus (northern flicker)", "kept": ["a dark half moon across the breast", "a belly of round spots", "wings lit gold from below"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 74.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 11.0, "speed_ease": 0.35, "feel": "Flap, flap, fold, drop."},
}
