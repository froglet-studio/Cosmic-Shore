"""The Dutch: whoever painted it stopped for lunch halfway.

THE REAL ANIMAL (Oryctolagus cuniculus, the Dutch rabbit): one of the oldest fancy rabbits, already in the pictures of the
fifteenth century. The front half is white and the back half is dark, with a line round the middle as straight as a belt. On the
face it is the other way about: two dark cheeks with ears to match, and a white wedge running up between them to a point.

THE HYPERSEA'S: N = 2, one rabbit from in front, sitting up, drawn by its marks: two long dark ears with a bright rim, two dark
cheeks with lit eyes in them, the white wedge between, wide at the nose, white shoulders and paws, and dark haunches behind.

PRISMS: 2 on each cheek (4) + 2 on each shoulder (4) + 2 on each haunch (4) + 1 sting = 13.
MOTION (science): the nose. Only the nose.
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
    P = lambda r, z, a=a: K.polar(r, a, z)
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(6.0, 1.2), P(11.6, -2.0), P(16.0, -8.6), P(18.0, -17.0), P(16.6, -25.6), P(11.6, -32.0)], (2.0, 1.7), 2.4, sway=BOB)
    inner = rib(f"Mask{k}", None, [P(0.4, -0.8), P(5.4, -1.2), P(10.0, -4.0), P(13.8, -9.6), P(15.6, -17.0), P(14.4, -24.4), P(10.2, -29.8)], (1.6, 1.3), 2.4, sway=BOB)
    limbs += [head, inner]
    membranes.append(K.web(head, inner, 2, every=2.4))
    ear = shape(f"Horn{k}", head, [near(head, P(3.4, 1.4)), P(2.8, 9.0), P(3.6, 17.6), P(6.6, 24.6), P(11.0, 26.4), P(13.6, 20.0), P(13.0, 9.0), near(head, P(10.4, -1.0))], (2.0, 1.6), 2.4, sway=BOB)
    limbs.append(ear)
    cx = [sum(q[c] for q in ear["path"]) / len(ear["path"]) for c in range(3)]
    rim = rib(f"Rim{k}", f"Horn{k}", [near(ear, ear["path"][0])] + [[cx[c] + (q[c] - cx[c]) * 0.6 for c in range(3)] for q in ear["path"][1:-1]] + [near(ear, ear["path"][-1])], (1.5, 1.2), 2.4, sway=BOB)
    limbs.append(rim)
    membranes.append(K.web(ear, rim, 2, every=2.4))
    eye_ = shape(f"Bead{k}", inner, [near(inner, P(14.6, -12.0)), P(11.6, -11.0), P(8.6, -13.6), P(9.0, -17.0), P(12.0, -18.4), near(inner, P(15.4, -17.0))], (2.4, 1.9), 1.6, sway=BOB)
    limbs.append(eye_)
    wedge = shape(f"Dome{k}", core, [P(0.4, -4.0), P(1.6, -6.0), P(3.0, -13.0), P(5.4, -20.0), P(9.6, -25.0), P(10.6, -31.0), P(6.0, -35.6), P(0.4, -36.6)], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(wedge)
    limbs.append(ring(f"LampNose{k}", wedge, 1.9, -24.6, 1.4, a, (1.6, 1.6), step=0.9))
    chest = shape(f"Side{k}", core, [P(0.5, -40.0), P(9.0, -38.6), P(16.0, -42.0), P(20.0, -50.0), P(19.0, -59.0), P(14.0, -66.0), P(14.0, -75.0), P(9.0, -80.0), P(2.0, -79.0), P(0.5, -68.0)], (2.0, 1.6), 2.8)
    limbs.append(chest)
    out = rib(f"Fore{k}", f"Side{k}", [near(chest, P(20.0, -50.4)), P(27.0, -53.0), P(32.0, -61.0), P(32.6, -71.0), P(27.0, -79.0), P(17.6, -81.0)], (2.0, 1.6), 2.6)
    hem = rib(f"Hem{k}", f"Side{k}", [near(chest, P(19.6, -54.0)), P(25.0, -56.0), P(28.8, -62.4), P(29.2, -70.4), P(25.0, -76.0), P(17.6, -77.6)], (1.6, 1.3), 2.6)
    limbs += [out, hem]
    membranes.append(K.web(out, hem, 2, every=2.6))
    prisms += K.plates(head, (0.50, 0.66), (0.6, 1.8, 3.4)) + K.plates(chest, (0.24, 0.32), (0.6, 1.8, 3.4)) + K.plates(out, (0.40, 0.62), (0.6, 2.0, 3.8))
for k in range(N):
    for part in (f"Bead{k}", f"Dome{k}", f"Side{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Bead{k}", "LampNose{k}", "Dome{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the nose.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "long front teeth.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a rounder haunch.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "one jump.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Dutch",
    "premise": "A rabbit painted white in front and dark behind, with a white wedge between two dark cheeks. It is holding quite still. Its nose has not stopped once.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 27.0,
    "sway_hz": 2.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Oryctolagus cuniculus (Dutch rabbit)", "kept": ["a white wedge between dark cheeks", "dark ears", "white shoulders and dark haunches"],
              "changed": ["the heart on its brow", "one rabbit made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 60.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 7.4, "speed_ease": 0.7, "feel": "Still. Then three quick jumps."},
}
