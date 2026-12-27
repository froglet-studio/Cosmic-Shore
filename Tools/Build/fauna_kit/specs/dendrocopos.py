"""The Dendrocopos: twenty knocks a second, and no headache.

THE REAL ANIMAL (Dendrocopos major, the great spotted woodpecker): it does not sing. It finds a dead branch that rings and drums on it, up to twenty blows a second. Its tongue is so long that it is wound right round the back of its skull
when it is not in use.

THE HYPERSEA'S: N = 2, one seen from above, flying: a black crown with a bright nape, white cheeks, a black back with a long white oval on each shoulder, round black wings crossed by rows of white bars, and a black
tail with bright under it.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): four beats and a swoop, like a wave.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 86.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.4, -6.0), P(5.6, -10.0), P(7.6, -15.0), P(7.4, -21.0), P(10.0, -28.0), P(10.6, -39.0), P(8.0, -49.0), P(5.0, -57.0)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(9.0, -25.4)), P(17.0, -18.0), P(28.0, -15.0), P(39.0, -19.0), P(48.0, -29.0), P(52.0, -41.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(10.4, -42.0)), P(18.0, -48.0), P(28.0, -51.0), P(39.0, -50.0), P(51.0, -42.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -18.0), P(3.4, -17.4), P(4.6, -20.0), P(3.0, -23.0), P(0.6, -23.6)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Cheek{k}", head, [near(head, P(6.4, -11.6)), P(4.6, -11.4), P(4.4, -14.0), P(5.6, -16.0), P(7.4, -17.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Dome{k}", head, [near(head, P(10.0, -28.0)), P(14.0, -24.6), P(18.0, -27.0), P(18.6, -34.0), P(16.4, -41.0), P(12.4, -42.6), P(10.6, -36.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Band0{k}", front, [near(front, P(24.0, -15.8)), P(27.4, -15.2), P(28.6, -22.0), P(27.6, -30.0), P(25.4, -37.0), P(23.0, -36.0), P(24.0, -29.0), P(24.6, -22.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Band1{k}", front, [near(front, P(33.0, -16.4)), P(36.4, -17.8), P(37.4, -25.0), P(36.0, -33.0), P(33.0, -41.0), P(30.6, -39.6), P(32.4, -32.0), P(33.6, -24.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Band2{k}", front, [near(front, P(42.0, -22.0)), P(44.6, -24.8), P(45.0, -31.0), P(43.6, -38.0), P(40.4, -44.0), P(38.4, -42.0), P(40.6, -36.0), P(41.8, -29.0)], (1.4, 1.1), 1.7))
    tail_ = shape(f"Hind{k}", core, [P(0.6, -60.0), P(5.0, -58.0), P(8.4, -66.0), P(8.4, -74.0), P(5.0, -82.0), P(0.6, -86.0)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}", f"Hind{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)
for k in range(N):
    for part in (f"Mask{k}", f"Cheek{k}", f"Dome{k}", f"Band0{k}", f"Band1{k}", f"Band2{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "four beats and a swoop, like a wave.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "knock knock.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, against a trunk.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "bars wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Dendrocopos",
    "premise": "A black and white woodpecker that knocks. If you answer, it stops. If you go away, it knocks. It keeps its tongue round the back.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Dendrocopos major (great spotted woodpecker)", "kept": ["a long white oval on each shoulder", "rows of white bars across round black wings", "a bright nape on a black crown"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 74.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 10.0, "speed_ease": 0.35, "feel": "Knock knock. Swoop."},
}
