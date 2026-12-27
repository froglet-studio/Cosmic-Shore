"""The Leucogaster: dipped in chocolate as far as the chest.

THE REAL ANIMAL (Sula leucogaster, the brown booby): the line across its chest, where brown stops and white begins, is as straight as if it had been ruled. It flies low along the waves, dives at a slant, and likes to sit on buoys. Sailors ate
it, because it sat on them too.

THE HYPERSEA'S: N = 2, one seen from below, flying: a heavy pale cone of a bill, a dark head and neck cut off in a straight line, a solid white breast and belly down to under the tail, long narrow dark wings
with a white lining, and a dark wedge of a tail.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): low along a wave, up, and over the next.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 98.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(2.0, -5.0), P(5.0, -11.0), P(6.4, -17.0), P(7.4, -24.0), P(9.4, -32.0), P(9.8, -43.0), P(8.0, -54.0), P(5.8, -64.0), P(6.4, -74.0), P(0.6, -90.0)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(8.6, -29.6)), P(17.0, -23.0), P(29.0, -20.6), P(42.0, -25.0), P(54.0, -34.0), P(66.0, -48.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(9.6, -46.0)), P(18.0, -45.0), P(30.0, -43.0), P(43.0, -43.6), P(55.0, -46.0), P(65.0, -48.4)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Nose{k}", core, [P(0.4, -0.8), P(1.8, -3.0), P(3.2, -7.0), P(3.8, -10.6), P(0.4, -11.4)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -29.0), P(8.0, -29.0), P(8.8, -36.0), P(8.6, -43.0), P(7.0, -52.0), P(5.0, -61.0), P(4.6, -68.0), P(0.6, -73.0), P(0.6, -50.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Dome{k}", front, [near(front, P(14.0, -25.4)), P(21.0, -22.0), P(30.0, -20.8), P(40.0, -24.0), P(47.0, -28.6), P(40.0, -32.0), P(31.0, -31.0), P(22.0, -32.6), P(14.0, -36.0)], (1.4, 1.1), 1.7))
    tail_ = shape(f"Hind{k}", core, [P(0.6, -75.0), P(4.4, -71.0), P(5.0, -77.0), P(3.0, -83.0), P(0.6, -88.0)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)
for k in range(N):
    for part in (f"Nose{k}", f"Mask{k}", f"Dome{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "low along a wave, up, and over the next.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "at a slant, into the shoal.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, on a buoy.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wings all the way out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Leucogaster",
    "premise": "A large brown seabird with a white front and a very straight line between. It would like to sit on your boat. It is sitting on your boat.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sula leucogaster (brown booby)", "kept": ["a dark head and neck cut off in a straight line", "a solid white belly", "long dark wings with a white lining"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 88.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 9.0, "speed_ease": 0.45, "feel": "Low. Up. Over."},
}
