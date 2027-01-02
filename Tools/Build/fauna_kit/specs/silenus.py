"""The Silenus: a small face in a very large frame.

THE REAL ANIMAL (Macaca silenus): the lion-tailed macaque of the wet hill forests of south-west India, one of the rarest monkeys
there is. It is glossy black all over, except for a silver mane that goes the whole way round a bare black face like a sunflower
round its middle, and a tuft at the end of its tail. It stores fruit in its cheeks and seldom comes down to the ground.

THE HYPERSEA'S: N = 2, one of them from in front, sitting on a bough, drawn by its marks alone: a great ragged silver mane, a dark
face in it with two lit eyes and a thin line of a mouth, a thin bright edge to a black body, and a tufted tail hanging down.

PRISMS: 3 round each side of the mane (6) + 2 down each arm (4) + 1 on each side of the bough (2) + 1 sting = 13.
MOTION (science): it yawns, and it is not tired.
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


MANE = {"dir": [0, 1, 0], "amp": 2.2, "waves": 0.5, "pow": 1.4}


def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

import math as m
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    pts = []
    for j in range(17):
        w = m.radians(14 + 9.6 * j); R = 27.0 if j % 2 else 22.0
        pts.append(P(max(0.5, R * m.sin(w)), -21.0 + R * m.cos(w) * (1.0 if j < 9 else 1.25)))
    mane = rib(f"Pad{k}", None, [P(0.3, 1.8)] + pts, (1.9, 1.5), 2.2, sway=MANE)
    face = rib(f"Mask{k}", None, [P(0.4, -3.0), P(3.0, -6.0), P(8.0, -7.4), P(12.6, -11.0), P(13.6, -17.0), P(10.6, -23.0), P(9.4, -30.0), P(5.6, -35.0), P(0.5, -36.4)], (1.7, 1.4), 2.4, sway=BOB)
    limbs += [mane, face]
    membranes.append(K.web(mane, face, 3, every=2.6))
    eye_ = shape(f"Bead{k}", face, [near(face, P(12.6, -12.6)), P(8.4, -12.0), P(4.0, -14.0), P(6.6, -17.0), P(10.0, -17.0), near(face, P(13.2, -15.4))], (2.4, 1.9), 1.6, sway=BOB)
    limbs.append(eye_)
    nose = shape(f"Nose{k}", core, [P(0.4, -21.0), P(1.8, -22.0), P(2.8, -25.4), P(0.4, -26.0)], (2.6, 2.0), 1.6, sway=BOB)
    limbs.append(nose)
    lip = shape(f"Lip{k}", core, [P(0.4, -28.6), P(4.0, -29.0), P(6.6, -28.0), P(4.0, -31.0), P(0.4, -31.0)], (2.4, 1.9), 1.6, sway=BOB)
    limbs.append(lip)
    out = rib(f"Side{k}", f"Pad{k}", [near(mane, P(14.0, -42.6)), P(20.0, -47.0), P(27.0, -55.0), P(30.0, -67.0), P(28.0, -79.0), P(22.0, -87.0)], (2.0, 1.6), 3.0)
    hem = rib(f"Hem{k}", f"Pad{k}", [near(mane, P(11.0, -45.0)), P(17.6, -50.0), P(23.6, -57.0), P(26.2, -67.0), P(24.4, -77.6), P(18.6, -84.6)], (1.6, 1.3), 3.0)
    limbs += [out, hem]
    membranes.append(K.web(out, hem, 2, every=2.8))
    bough = shape(f"Bough{k}", core, [P(0.5, -89.0), P(20.0, -89.6), P(38.0, -88.0), P(50.0, -84.0), P(45.0, -92.0), P(28.0, -97.0), P(0.5, -97.0)], (2.0, 1.6), 3.8)
    limbs.append(bough)
    tuft = shape(f"Train{k}", core, [P(0.5, -99.0), P(1.8, -99.0), P(2.0, -112.0), P(6.0, -119.0), P(5.0, -127.0), P(0.5, -132.0)], (1.8, 1.4), 2.8)
    limbs.append(tuft)
    prisms += K.plates(mane, (0.34, 0.50, 0.66), (0.6, 2.0, 3.6)) + K.plates(out, (0.44, 0.64), (0.6, 2.0, 3.8)) + K.plates(bough, (0.42,), (0.6, 2.0, 4.0))
for k in range(N):
    for part in (f"Bead{k}", f"Nose{k}", f"Lip{k}", f"Bough{k}", f"Train{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "Nose{k}", "Lip{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it yawns.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "long teeth.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a wider mane.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the next tree.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Silenus",
    "premise": "A black monkey with a silver mane all the way round its face, like a sunflower gone dark in the middle. It yawns at you. It is showing you its teeth.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 6.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Macaca silenus (lion-tailed macaque)", "kept": ["a silver mane round a black face", "a black body", "a tufted tail"],
              "changed": ["the heart on its brow", "one animal made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 48.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.6, "speed_ease": 1.4, "feel": "Bough to bough, in no hurry."},
}
