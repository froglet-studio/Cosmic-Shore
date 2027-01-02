"""The Chlidonias: a photograph of a tern, and its negative.

THE REAL ANIMAL (Chlidonias leucopterus, the white-winged tern): in its spring dress the body and the lining of the wing are coal black, and the tail and the flight feathers are white. It does not dive for fish. It dips over a marsh
and picks insects off the water without getting wet.

THE HYPERSEA'S: N = 2, one seen from below, flying: a slim black body from bill to belly, long pointed wings whose front half is black and whose back half and tips are bright, and a bright white tail with a shallow notch.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): dip, pick, lift. It never quite touches.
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.2, -9.0), P(4.0, -12.0), P(5.2, -16.0), P(4.8, -21.0), P(6.4, -28.0), P(6.6, -37.0), P(5.2, -46.0), P(3.8, -53.0), P(9.0, -76.0), P(4.6, -70.0), P(0.6, -66.0)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(6.0, -25.6)), P(15.0, -19.0), P(28.0, -15.0), P(42.0, -20.0), P(57.0, -34.0), P(72.0, -55.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(6.5, -39.0)), P(16.0, -40.0), P(28.0, -37.6), P(42.0, -38.6), P(57.0, -45.6), P(71.0, -56.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Dome{k}", hem, [near(hem, P(9.0, -32.0)), P(17.0, -29.4), P(28.0, -27.0), P(39.0, -28.6), P(49.0, -32.6), P(59.0, -39.0), P(69.0, -54.0), P(57.0, -45.2), P(42.0, -38.4), P(28.0, -37.4), P(16.0, -39.8), P(9.0, -39.4)], (1.4, 1.1), 1.7))
    tail_ = shape(f"Hind{k}", core, [P(0.6, -50.0), P(3.4, -50.4), P(5.6, -61.0), P(8.2, -73.4), P(4.2, -68.0), P(0.6, -64.4)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=5.0)
for k in range(N):
    for part in (f"Dome{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "dip, pick, lift.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a dragonfly, off the top.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, fluffed on a post.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the whole white of the wing.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Chlidonias",
    "premise": "A small black bird on white wings. It fishes a marsh without ever getting its feet wet. It considers diving to be showing off.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Chlidonias leucopterus (white-winged tern)", "kept": ["a coal black body and black wing lining", "bright flight feathers", "a bright white tail"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 84.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 13.0, "speed_ease": 0.3, "feel": "Dip. Pick. Lift."},
}
