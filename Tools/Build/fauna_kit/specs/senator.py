"""The Senator: a songbird with a butcher's shop.

THE REAL ANIMAL (Lanius senator, the woodchat shrike): it sings sweetly, with bits of other birds' songs in it. It weighs as much as a letter. It catches beetles, lizards and small birds, and it hangs them on thorns, in a row, for later.

THE HYPERSEA'S: N = 2, one seen from above, flying: a bright crown and nape between two broad black bands that run from the bill through the eyes, a black back, a long white oval on each shoulder, a white patch in each dark wing, a white
rump, and a long narrow black tail with white edges.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): low, then a sudden swoop up to a perch.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.8, -3.0), P(6.0, -5.4), P(9.4, -11.0), P(8.8, -17.0), P(9.6, -23.0), P(9.8, -32.0), P(8.0, -42.0), P(4.8, -49.0), P(6.2, -66.0), P(6.0, -84.0), P(0.6, -86.0)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(8.6, -21.6)), P(16.0, -15.0), P(26.0, -13.0), P(36.0, -17.0), P(44.0, -26.0), P(50.0, -38.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(9.6, -33.0)), P(17.0, -39.0), P(27.0, -42.0), P(38.0, -42.0), P(49.0, -39.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -7.0), P(4.0, -7.6), P(5.6, -11.0), P(5.4, -16.0), P(6.4, -22.0), P(0.6, -24.6)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Rim{k}", head, [near(head, P(9.6, -25.6)), P(13.4, -23.0), P(17.0, -25.0), P(15.6, -31.0), P(11.0, -37.0), P(6.4, -40.6), P(5.0, -38.0), P(7.6, -32.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Dome{k}", front, [near(front, P(35.0, -17.0)), P(38.0, -19.6), P(38.4, -25.0), P(36.4, -29.0), P(34.0, -29.4), P(34.0, -23.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Band{k}", core, [P(0.6, -45.0), P(4.4, -44.6), P(4.4, -47.6), P(3.4, -51.0), P(0.6, -52.0)], (1.4, 1.1), 1.7))
    tail_ = shape(f"Hind{k}", core, [P(3.4, -53.0), P(4.8, -52.0), P(5.6, -66.0), P(5.4, -82.0), P(3.6, -83.0), P(4.0, -67.0)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)
for k in range(N):
    for part in (f"Mask{k}", f"Rim{k}", f"Dome{k}", f"Band{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "low, then a swoop up to a perch.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "onto a thorn. Next.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, over its larder.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "both white shoulders, wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Senator",
    "premise": "A pretty songbird with a black bandit's mask and two white shoulders. It keeps a pantry on a thorn bush. Do not ask what is in it.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lanius senator (woodchat shrike)", "kept": ["a bright crown and nape inside a broad black mask", "a long white oval on each shoulder", "a long black tail with white edges"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 82.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 13.0, "speed_ease": 0.3, "feel": "Low. Low. Up. Thorn."},
}
