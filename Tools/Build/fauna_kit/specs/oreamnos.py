"""The Oreamnos: how it got up there is its own business.

THE REAL ANIMAL (Oreamnos americanus): the mountain goat of the Rockies, which is not a goat. It wears a white coat of wool under
hair as long as a hand, trousers to the knee, a beard, and two short black horns like thorns. Its hooves are rubber inside and it
stands on a ledge the width of a book with a mile of air on both sides.

THE HYPERSEA'S: N = 2, one of them from in front, on its peak: a long narrow face, thorns of horns, ears out, a beard, a great
shaggy coat that ends in trousers, thin shins and hooves together on the point of a rock.

PRISMS: 1 on each cheek (2) + 4 down each side of the coat (8) + 1 on each side of the rock (2) + 1 sting = 13.
MOTION (science): it looks down. It isn't worried.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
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


WOOL = {"dir": [0, 1, 0], "amp": 2.4, "waves": 0.4, "pow": 1.6}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = shape(f"Pad{k}", core, [P(0.4, 0.4), P(6.0, 0.0), P(9.6, -5.0), P(9.0, -13.0), P(6.4, -22.0), P(6.8, -29.0), P(5.0, -33.4), P(0.4, -34.0)], (2.0, 1.7), 2.4)          # long and narrow
    limbs.append(face)
    limbs.append(ring(f"Lamp{k}", face, 6.4, -10.0, 1.4, a, (1.7, 1.7), step=1.0))
    limbs.append(ring(f"LampNose{k}", face, 3.4, -30.0, 1.0, a, (1.5, 1.5), step=1.0))
    limbs.append(shape(f"Horn{k}", face, [P(2.6, 0.4), P(4.6, 9.0), P(9.0, 18.0), P(9.0, 9.0), P(7.4, -0.6)], (2.0, 1.5), 2.6))          # like thorns
    limbs.append(shape(f"Ear{k}", face, [P(9.0, -3.6), P(15.0, -1.0), P(22.0, -3.0), P(16.0, -7.0), P(9.8, -7.6)], (1.7, 1.4), 2.2))
    limbs.append(shape(f"Lock{k}", core, [P(0.4, -35.4), P(4.4, -35.0), P(4.0, -43.0), P(0.4, -51.0)], (1.8, 1.4), 2.6, sway=WOOL))          # the beard
    coat = rib(f"Side{k}", "Core", [near(core, P(0.0, -24.0)), P(8.4, -20.0), P(16.0, -20.0), P(23.0, -27.0), P(28.0, -38.0), P(24.0, -41.0), P(31.0, -53.0), P(25.0, -54.0), P(30.0, -68.0), P(23.0, -67.0), P(24.0, -81.0), P(17.0, -76.0)], (2.0, 1.6), 2.8, sway=WOOL)
    lap = rib(f"Fore{k}", "Core", [near(core, P(0.0, -35.0)), P(8.0, -34.0), P(7.0, -44.0), P(2.0, -55.0), P(2.0, -62.0), P(4.0, -80.0), P(8.0, -74.0), P(12.0, -82.0), P(15.6, -76.0)], (1.7, 1.4), 2.8, sway=WOOL)          # and trousers
    limbs += [coat, lap]
    membranes.append(K.web(coat, lap, 4, every=2.8))
    for j, pts in enumerate((((8.0, -36.0), (14.0, -43.0), (18.0, -52.0)), ((6.0, -47.0), (12.0, -57.0), (16.0, -68.0)))):
        limbs.append(rib(f"Hair{k}_{j}", f"Fore{k}", [near(lap, P(*pts[0]))] + [P(*p) for p in pts[1:]], (3.0, 1.6), 3.6, sway=WOOL))
    leg = shape(f"Stride{k}", lap, [P(5.0, -78.0), P(12.0, -78.0), P(9.6, -88.0), P(9.6, -95.0), P(11.6, -99.0), P(3.0, -99.0), P(4.6, -94.0), P(5.0, -88.0)], (1.8, 1.4), 2.6)
    limbs.append(leg)
    rock = shape(f"Peak{k}", core, [P(0.5, -101.0), P(13.0, -101.0), P(18.0, -107.0), P(27.0, -110.0), P(33.0, -119.0), P(42.0, -124.0), P(0.5, -124.0)], (1.9, 1.5), 3.6)
    limbs.append(rock)
    prisms += K.plates(face, (0.36,), (0.6, 2.0, 3.8)) + K.plates(coat, (0.36, 0.52, 0.68, 0.84), (0.6, 2.0, 4.0)) + K.plates(rock, (0.36,), (0.6, 2.0, 4.0))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Ear{k}", f"Lock{k}", f"Stride{k}", f"Peak{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "LampNose{k}", "Horn{k}", "Lock{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it looks down.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "two thorns.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a whole winter coat.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "a higher peak.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Oreamnos",
    "premise": "A white shaggy beast with a beard, black thorns for horns and trousers to the knee, standing on the point of a rock. It has always been there. Do not ask how.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Oreamnos americanus (mountain goat)", "kept": ["short thorns of horns", "a shaggy coat like trousers", "it stands on the point of a peak"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 38.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 2.0, "feel": "Sure. Very sure. Steps off sideways."},
}
