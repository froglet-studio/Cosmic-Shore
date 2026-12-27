"""The Saxicola: two pebbles, knocked together, from the top of a gorse bush.

THE REAL ANIMAL (Saxicola rubicola, the stonechat): its alarm is exactly the noise of two stones struck together, and it is alarmed most of the day. It always sits on the very top of the bush, in full view, and complains about being
seen.

THE HYPERSEA'S: N = 2, one from in front, perched: a whole round head left dark with two bright eyes and a fine dark bill, a big white half collar on each side of the neck, a solid glowing breast that
fades to a pale belly, dark wings, thin legs and a sprig of gorse.

PRISMS: 5 on each side (10) + 1 on each wing (2) + 1 sting = 13.
MOTION (science): it flicks its wings and its tail at every word.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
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
    head = rib(f"Pad{k}", core["name"], [P(0.5, -0.2), P(7.0, 0.4), P(12.6, -3.6), P(14.4, -10.6), P(12.4, -18.0), P(8.0, -23.0), P(0.6, -24.6)], (2.4, 2.0), 1.6, sway=BOB)
    limbs.append(head)
    eye = ring(f"Lamp{k}", head, 7.6, -9.4, 1.7, a, (2.0, 2.0), step=0.6)
    limbs.append(eye)
    bill = shape(f"Nose{k}", core, [P(0.4, -10.4), P(1.8, -11.4), P(1.5, -14.6), P(0.4, -18.0)], (1.6, 1.3), 1.2, sway=BOB)
    limbs.append(bill)
    collar = shape(f"Rim{k}", head, [near(head, P(12.0, -18.6)), P(17.0, -18.0), P(21.4, -23.0), P(21.6, -29.6), P(17.0, -32.6), P(13.0, -28.0), near(head, P(10.0, -21.0))], (2.0, 1.7), 1.6)
    limbs.append(collar)
    breast = rib(f"Dome{k}", core["name"], [P(0.5, -27.4), P(7.0, -26.6), P(12.0, -30.4), P(17.4, -36.4), P(18.6, -46.0), P(15.6, -56.0), P(8.6, -63.0), P(0.6, -65.0)], (1.9, 1.6), 2.0)
    axis = rib(f"Mask{k}", core["name"], [P(0.5, -27.4), P(0.8, -32.0), P(0.8, -38.0), P(0.8, -44.0), P(0.8, -50.0), P(0.8, -57.0), P(0.5, -64.6)], (1.3, 1.1), 2.0)
    limbs += [breast, axis]
    membranes.append(K.web(breast, axis, 2, every=1.6))
    wing = rib(f"Side{k}", f"Rim{k}", [near(collar, P(20.6, -30.0)), P(24.6, -36.0), P(25.6, -46.0), P(22.6, -57.0), P(17.0, -67.0)], (1.9, 1.6), 1.9)
    limbs.append(wing)
    leg = shape(f"Claw{k}", breast, [near(breast, P(8.4, -62.8)), P(8.6, -68.0), P(9.6, -74.0), P(5.6, -74.0), P(6.0, -68.0), near(breast, P(5.0, -64.0))], (1.4, 1.1), 1.4)
    limbs.append(leg)
    stem = shape(f"Fore{k}", core, [P(0.6, -73.4), P(9.0, -72.6), P(17.0, -73.0), P(26.0, -71.6), P(36.0, -73.0), P(26.0, -75.0), P(17.0, -76.6), P(9.0, -76.4), P(0.6, -77.4)], (1.5, 1.2), 1.8)
    limbs.append(stem)
    limbs.append(shape(f"Fan{k}", core, [P(0.5, -80.0), P(4.6, -80.4), P(6.0, -88.0), P(6.4, -96.0), P(3.0, -94.6), P(0.5, -95.0), P(0.5, -88.0)], (1.4, 1.1), 1.7))
    prisms += K.plates(wing, (0.18, 0.34, 0.50, 0.66, 0.82), (0.5, 1.5, 2.8)) + K.plates(collar, (0.3,), (0.5, 1.4, 2.6))
for k in range(N):
    for part in (f"Rim{k}", f"Claw{k}", f"Fore{k}", f"Fan{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}"]

K.stout_all(["Side#", "Pad#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it flicks its wings and its tail at every word.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "tchak.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "rounder, and still cross.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wings out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Saxicola",
    "premise": "A small round bird with a black head and a white collar, on the very top of a bush. It is telling you off. It has been telling you off since the car park.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Saxicola rubicola (European stonechat)", "kept": ["a whole dark head", "a big white patch on each side of the neck", "a glowing breast"],
              "changed": ["the heart on its crown", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 72.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 11.0, "speed_ease": 0.3, "feel": "Flick. Tchak. Flick."},
}
