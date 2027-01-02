"""The Phaethon: named for a boy who could not drive the sun.

THE REAL ANIMAL (Phaethon lepturus, the white-tailed tropicbird): it lives over the open ocean and comes to land only to nest, where it can barely walk. Pairs court in the air by flying one above the other, and the upper one bends its two
long tail feathers down to touch the lower.

THE HYPERSEA'S: N = 2, one seen from above: a solid white body and wings, a dark slanting bar along each inner wing and a dark wedge at each wing tip, a dark comma through the eye, and two tail streamers as long as
the rest of the bird, close together.

PRISMS: 5 along each wing (10) + 1 on each streamer (2) + 1 sting = 13.
MOTION (science): quick shallow beats, and the streamers bend down to touch.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 112.0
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
    P = K.aloft(a)
    body = shape(f"Pad{k}", core, [P(0.5, -0.4), P(1.8, -3.0), P(5.0, -7.0), P(6.4, -12.0), P(7.6, -20.0), P(8.4, -30.0), P(6.6, -40.0), P(4.0, -48.0), P(0.6, -52.0), P(0.6, -36.0), P(0.6, -20.0), P(0.6, -8.0)], (1.9, 1.6), 1.8, sway=BOB)
    limbs.append(body)
    front = rib(f"Side{k}", f"Pad{k}", [near(body, P(7.0, -16.4)), P(16.0, -11.0), P(27.0, -11.0), P(39.0, -18.0), P(48.0, -28.0), P(56.0, -42.0)], (1.9, 1.6), 2.0)
    limbs.append(front)
    limbs.append(shape(f"Dome{k}", front, [near(front, P(13.0, -12.6)), P(20.0, -10.8), P(28.0, -11.6), P(38.0, -17.4), P(34.0, -21.6), P(27.0, -20.0), P(20.0, -20.0), P(13.0, -24.0), P(10.6, -19.0)], (1.4, 1.1), 1.8))
    hem = rib(f"Fan{k}", f"Pad{k}", [near(body, P(8.2, -32.0)), P(18.0, -31.6), P(29.0, -32.0), P(41.0, -34.6), P(55.6, -42.0)], (1.6, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Rim{k}", hem, [near(hem, P(14.0, -31.6)), P(19.0, -26.0), P(27.0, -25.0), P(35.0, -26.6), P(43.0, -30.6), P(53.0, -40.4), P(42.0, -34.6), P(30.0, -31.6), P(22.0, -31.0)], (1.4, 1.1), 1.8))
    stream = shape(f"Hind{k}", core, [P(0.8, -54.0), P(3.0, -50.0), P(4.6, -58.0), P(5.2, -72.0), P(6.0, -88.0), P(7.4, -108.0), P(4.0, -88.0), P(2.4, -72.0)], (1.5, 1.2), 1.9)
    limbs.append(stream)
    K.stout([f"Side{k}"], limbs, membranes, a, (0.9, 0.6), every=2.6)
    prisms += K.plates(front, (0.30, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(stream, (0.3,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Pad{k}", f"Dome{k}", f"Rim{k}", f"Hind{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the streamers bend down to touch.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a dive from thirty metres.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, over deep water.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wings and streamers wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Phaethon",
    "premise": "A white bird with two tail feathers longer than itself. It lives over the ocean, where nobody is looking, and keeps them perfect anyway.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Phaethon lepturus (white-tailed tropicbird)", "kept": ["two very long white tail streamers", "a dark slanting bar on each inner wing", "a dark wedge at each wing tip"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 88.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 10.0, "speed_ease": 0.4, "feel": "Flutter, flutter, trail."},
}
