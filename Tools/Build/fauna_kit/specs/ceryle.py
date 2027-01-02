"""The Ceryle: a kingfisher that brought its own perch, and it is the air.

THE REAL ANIMAL (Ceryle rudis, the pied kingfisher): the largest bird that can truly hover in still air. Most kingfishers need a branch over the water. This one hangs there on its wings, looks straight down, and drops, so it can fish the
middle of a lake.

THE HYPERSEA'S: N = 2, one cock seen from below, hovering: a long black dagger of a bill, a ragged dark head, a solid white throat and belly crossed by two black breast bands, short wings with a white lining and black tips, and a
white tail with a broad black band.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): hang, hang, hang, drop.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 103.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(2.0, -9.0), P(3.2, -20.0), P(5.0, -22.6), P(9.4, -23.4), P(8.0, -26.0), P(11.4, -28.0), P(8.6, -31.0), P(11.6, -34.0), P(8.2, -35.6), P(9.6, -40.0), P(10.4, -47.0), P(9.0, -56.0), P(5.6, -63.0), P(8.0, -79.0), P(4.6, -82.0), P(0.6, -83.0)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(9.4, -38.4)), P(17.0, -31.0), P(27.0, -29.0), P(37.0, -33.0), P(45.0, -42.0), P(50.0, -54.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(10.2, -49.0)), P(18.0, -55.0), P(28.0, -58.0), P(39.0, -58.0), P(49.0, -55.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -24.0), P(3.0, -24.4), P(6.0, -27.0), P(7.0, -32.0), P(7.0, -36.0), P(8.0, -38.0), P(0.6, -38.6)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Rim{k}", core, [P(0.6, -43.0), P(8.6, -42.0), P(9.2, -45.4), P(0.6, -46.6)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Cheek{k}", core, [P(0.6, -48.0), P(9.0, -47.2), P(8.0, -55.0), P(5.0, -61.0), P(0.6, -63.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Dome{k}", front, [near(front, P(12.0, -36.4)), P(18.0, -31.4), P(27.0, -29.4), P(35.0, -32.4), P(38.0, -37.0), P(37.0, -46.0), P(34.0, -54.0), P(27.0, -54.4), P(18.0, -52.0), P(12.0, -47.6)], (1.4, 1.1), 1.7))
    tail_ = shape(f"Hind{k}", core, [P(0.6, -65.0), P(5.0, -64.0), P(6.2, -72.0), P(3.6, -72.6), P(0.6, -73.0)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)
for k in range(N):
    for part in (f"Mask{k}", f"Rim{k}", f"Cheek{k}", f"Dome{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "hang, hang, hang, drop.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "straight down, bill first.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, on a mooring post.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "both wings wide, hanging.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Ceryle",
    "premise": "A black and white bird with a dagger for a face, standing still in mid air. It is looking at a fish. The fish has not looked up.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ceryle rudis (pied kingfisher)", "kept": ["a long black dagger of a bill", "two black bands across a white breast", "a white tail with a black band"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 82.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 13.0, "speed_ease": 0.3, "feel": "Hang. Hang. Drop."},
}
