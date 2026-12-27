"""The Milvus: it will have your washing.

THE REAL ANIMAL (Milvus milvus, the red kite): it lines its nest with whatever it can find: socks, gloves, teddy bears, a flag. Shakespeare warned people to mind their linen. There were a handful left in Wales, and now they circle over
motorways.

THE HYPERSEA'S: N = 2, one seen from below, soaring: a pale streaked head, a dark body, long dark wings with a bright window near each tip and dark spread fingers beyond, and a long pale tail with a
shallow fork, twisting.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): the wings keep still and the tail steers.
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
    P = K.aloft(a)
    head = shape(f"Mask{k}", core, [P(0.5, -0.4), P(3.0, -1.6), P(5.0, -6.0), P(5.2, -11.0), P(4.0, -15.0), P(0.6, -17.0), P(0.6, -9.0)], (1.7, 1.4), 1.6, sway=BOB)
    limbs.append(head)
    body = rib(f"Pad{k}", f"Mask{k}", [near(head, P(5.0, -12.0)), P(8.0, -19.0), P(9.0, -28.0), P(7.8, -39.0), P(5.4, -50.0)], (2.2, 1.9), 1.8)
    limbs.append(body)
    front = rib(f"Side{k}", f"Pad{k}", [near(body, P(7.4, -17.6)), P(16.0, -11.0), P(27.0, -8.6), P(39.0, -14.0), P(50.0, -22.0)], (2.2, 1.9), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(body, P(8.8, -31.0)), P(17.0, -33.0), P(28.0, -33.0), P(38.0, -34.0), P(47.0, -37.0)], (2.0, 1.6), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Dome{k}", front, [near(front, P(37.0, -12.8)), P(44.0, -17.4), P(49.0, -22.0), P(48.0, -29.0), P(44.0, -33.6), P(38.0, -31.0), P(36.0, -25.0), P(35.0, -18.0)], (1.5, 1.2), 1.8))
    for j, (u, v) in enumerate(((62.0, -27.0), (64.0, -35.0), (62.0, -43.0), (56.0, -49.0))):
        r, z = (49.4, 48.4, 47.0, 46.0)[j], (-21.6, -21.0, -36.8, -36.6)[j]
        limbs.append(rib(f"Claw{j}{k}", f"Side{k}" if j < 2 else f"Fan{k}", [near(front if j < 2 else hem, P(r, z)), P((r + u) / 2 + 0.6, (z + v) / 2 + 0.4), P(u, v)], (2.0, 1.1), 1.8))
    tail_ = shape(f"Hind{k}", core, [P(0.6, -52.0), P(4.6, -50.0), P(7.0, -58.0), P(10.0, -70.0), P(15.0, -84.0), P(8.0, -80.0), P(0.6, -76.0), P(0.6, -64.0)], (1.8, 1.5), 1.9)
    limbs.append(tail_)
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)
    prisms += K.plates(front, (0.30, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.35,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Mask{k}", f"Dome{k}", f"Hind{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the wings keep still and the tail steers.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "somebody's sock.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder over the motorway.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "fork and fingers wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Milvus",
    "premise": "A large bird of prey with a forked tail and a window in each wing. There is a sock in its nest. There are two. They do not match.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Milvus milvus (red kite)", "kept": ["a long pale forked tail", "a bright window near each wing tip", "dark spread fingers"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 82.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 10.0, "speed_ease": 0.55, "feel": "Still. Twist. Still."},
}
