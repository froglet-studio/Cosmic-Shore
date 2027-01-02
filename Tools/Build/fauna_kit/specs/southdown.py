"""The Southdown: a teddy bear that eats grass.

THE REAL ANIMAL (Ovis aries, the babydoll Southdown): the old small sheep of the chalk hills of Sussex, no higher than a person's
knee. It has wool over its cheeks and down to its feet, and a muzzle whose corners turn up, so it always looks pleased. By 1986 only
a few hundred were left. They are kept in orchards and vineyards now, because they mow between the rows and are too short to reach
the grapes.

THE HYPERSEA'S: N = 2, one sheep from in front: a round woolly cap and woolly cheeks right round a small wide face, little ears held
out sideways, two dark eyes, a wide smile, a body like a cloud, and four short woolly legs.

PRISMS: 1 on each ear (2) + 4 down each side of the fleece (8) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): the wool goes up and down.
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

import math as m
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def arc(cz, rx, rz, a0, a1, n, deep=0.9):
        return [P(max(0.5, rx * (1.0 if j % 2 else deep) * m.sin(m.radians(a0 + (a1 - a0) * j / n))), cz + rz * (1.0 if j % 2 else deep) * m.cos(m.radians(a0 + (a1 - a0) * j / n))) for j in range(n + 1)]
    wool = rib(f"Pad{k}", None, [P(0.4, 2.0)] + arc(-17.0, 25.0, 20.0, 12, 168, 11), (2.0, 1.6), 2.4, sway=BOB)
    face = rib(f"Mask{k}", f"Pad{k}", [P(0.4, 2.0)] + arc(-18.0, 15.0, 11.4, 6, 174, 7, 1.0), (1.6, 1.3), 2.4, sway=BOB)
    limbs += [wool, face]
    membranes.append(K.web(wool, face, 2, every=2.4))
    ear = shape(f"Horn{k}", wool, [near(wool, P(21.6, -8.0)), P(28.0, -5.0), P(36.0, -8.0), P(38.0, -13.0), P(31.0, -15.6), near(wool, P(24.0, -14.0))], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(ear)
    cheek = shape(f"Dome{k}", core, [P(0.4, -9.0), P(6.0, -8.8), P(11.4, -12.0), P(13.2, -17.0), P(12.0, -20.0), P(7.0, -23.4), P(2.4, -22.6), P(0.4, -21.0)], (2.0, 1.6), 2.0, sway=BOB)
    limbs.append(cheek)
    limbs.append(ring(f"Lamp{k}", cheek, 7.6, -13.8, 1.9, a, (2.1, 2.1), step=1.0))
    chin = shape(f"Chin{k}", core, [P(0.4, -23.6), P(3.0, -25.0), P(7.6, -25.6), P(12.0, -22.6), P(10.0, -26.4), P(5.0, -28.4), P(0.4, -28.6)], (2.0, 1.6), 1.8, sway=BOB)
    limbs.append(chin)
    body = shape(f"Side{k}", core, [P(0.5, -42.4)] + arc(-61.0, 34.0, 20.0, 24, 150, 9) + [P(0.5, -79.0)], (2.0, 1.6), 3.0)
    limbs.append(body)
    leg = shape(f"Fore{k}", core, [P(5.0, -79.6), P(12.0, -79.4), P(19.6, -78.0), P(18.0, -84.0), P(19.0, -90.6), P(12.0, -92.0), P(6.0, -91.0), P(7.0, -85.0)], (2.0, 1.6), 2.4)
    limbs.append(leg)
    prisms += K.plates(ear, (0.62,), (0.6, 1.6, 3.2)) + K.plates(wool, (0.62, 0.78), (0.6, 1.8, 3.6)) + K.plates(body, (0.34, 0.48), (0.6, 2.0, 4.0)) + K.plates(leg, (0.4,), (0.6, 1.6, 3.2))
for k in range(N):
    for part in (f"Horn{k}", f"Dome{k}", f"Chin{k}", f"Side{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Dome{k}", "Chin{k}", "Mask{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the wool goes up and down.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a small stamp.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "all wool.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "more wool.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Southdown",
    "premise": "A very small round sheep with a smile. It will mow your vineyard and is too short to take the grapes. It would take them if it could.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 5.4,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ovis aries (babydoll Southdown)", "kept": ["wool right round the face", "a smiling muzzle", "short woolly legs"],
              "changed": ["the heart on its brow", "one sheep made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 42.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.2, "feel": "Small quick steps under a great deal of wool."},
}
