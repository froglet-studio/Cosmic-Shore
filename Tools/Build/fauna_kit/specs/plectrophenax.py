"""The Plectrophenax: the last bird before the North Pole.

THE REAL ANIMAL (Plectrophenax nivalis, the snow bunting): it nests farther north than any other small bird, deep in a crack in the rocks, and the cock feeds the hen there because if she left the eggs would freeze. In winter whole flocks
blow along the beach like snow.

THE HYPERSEA'S: N = 2, one cock seen from above, flying: a solid white head and shoulders, a dark back, wings white from the body to past the middle and then black to the tips, and a dark tail with white
edges.

PRISMS: 5 along each wing (10) + 1 on each side of the tail (2) + 1 sting = 13.
MOTION (science): a flutter, a dip, a flutter, like a flake.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 80.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(1.8, -3.0), P(5.6, -6.6), P(7.8, -12.0), P(7.8, -18.0), P(9.6, -25.0), P(9.8, -36.0), P(7.4, -45.0), P(4.8, -51.0)], (2.0, 1.7), 1.8, sway=BOB)
    limbs.append(head)
    front = rib(f"Side{k}", f"Pad{k}", [near(head, P(8.8, -22.0)), P(17.0, -15.0), P(28.0, -13.0), P(39.0, -18.0), P(48.0, -28.0), P(54.0, -41.0)], (2.0, 1.7), 2.0)
    limbs.append(front)
    hem = rib(f"Fan{k}", f"Pad{k}", [near(head, P(9.8, -35.0)), P(18.0, -37.0), P(28.0, -39.0), P(39.0, -41.0), P(53.0, -42.0)], (1.7, 1.3), 2.1)
    limbs.append(hem)
    limbs.append(shape(f"Mask{k}", core, [P(0.6, -3.0), P(3.6, -5.6), P(6.0, -10.0), P(6.2, -17.0), P(7.6, -23.0), P(4.0, -25.0), P(0.6, -26.0)], (1.4, 1.1), 1.7))
    limbs.append(shape(f"Dome{k}", front, [near(front, P(14.0, -17.2)), P(21.0, -14.0), P(29.0, -13.6), P(35.0, -16.0), P(34.0, -23.0), P(36.0, -30.0), P(35.0, -39.8), P(27.0, -38.4), P(18.0, -36.4), P(12.0, -35.0), P(12.0, -26.0)], (1.4, 1.1), 1.7))
    tail_ = shape(f"Hind{k}", core, [P(4.0, -53.0), P(6.4, -52.0), P(10.0, -61.0), P(13.0, -73.0), P(9.4, -72.4), P(6.4, -62.0)], (1.6, 1.3), 1.8)
    limbs.append(tail_)
    prisms += K.plates(front, (0.3, 0.44, 0.58, 0.72, 0.86), (0.5, 1.5, 2.8)) + K.plates(tail_, (0.3,), (0.5, 1.4, 2.6))
    K.stout([f"Pad{k}", f"Side{k}", f"Fan{k}"], limbs, membranes, a, (1.3, 0.9), every=2.6)
for k in range(N):
    for part in (f"Mask{k}", f"Dome{k}", f"Hind{k}",):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Side{k}", "Hind{k}"]
FORMS = {
    "Time": K.form(limbs, N, "a flutter, a dip, a flutter, like a flake.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a peck, for a seed.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "fluffed up in a crack.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "black tips wide.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Plectrophenax",
    "premise": "A small white bird with black wing tips. If it is snowing there may be forty of them here. If it is not snowing there are forty of them here.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Plectrophenax nivalis (snow bunting)", "kept": ["a white head and white inner wings", "black wing tips", "a dark back and a dark tail with white edges"],
              "changed": ["the heart at its bill", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 80.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 12.0, "speed_ease": 0.3, "feel": "Flutter. Dip. Flutter."},
}
