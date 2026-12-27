"""The Suffolk: a cloud with somebody in it.

THE REAL ANIMAL (Ovis aries, the Suffolk sheep): from the east of England, where Norfolk ewes met Southdown rams. The head and legs are black and quite bare, with not
one lock of wool on them, and the ears are long and black and stand straight out.

THE HYPERSEA'S: N = 2, one sheep from in front: a smooth bare dark head with two lit eyes, long dark ears standing out
sideways and drooping at the tip, a great scalloped cloud of white wool behind and below it, and two thin bare dark legs.

PRISMS: 1 on each ear (2) + 3 down each side of the fleece (6) + 2 on each leg (4) + 1 sting = 13.
MOTION (science): it looks up, still chewing.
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
    P = lambda r, z, a=a: K.polar(r, a, z)
    head = rib(f"Pad{k}", None, [P(0.4, 2.4), P(5.6, 2.0), P(9.4, -2.0), P(9.6, -9.0), P(7.6, -17.0), P(7.0, -25.0), P(5.0, -30.6), P(0.5, -32.4)], (2.8, 2.4), 2.2, sway=BOB)
    limbs.append(head)
    limbs.append(ring(f"Lamp{k}", head, 6.0, -8.6, 1.6, a, (2.2, 2.2), step=0.8))
    ear = rib(f"Horn{k}", f"Pad{k}", [near(head, P(8.6, -0.6)), P(15.0, -3.0), P(23.0, -7.0), P(29.0, -14.0), P(22.0, -13.0), P(15.0, -10.0), near(head, P(9.6, -6.6))], (2.8, 2.4), 2.0, sway=BOB)
    limbs.append(ear)
    fl = [near(head, P(9.6, -9.0))]
    for (r, z) in ((17.0, -19.0), (25.0, -21.0), (31.0, -27.0), (35.0, -34.0), (36.4, -44.0), (35.0, -54.0), (30.0, -63.0), (22.0, -69.0), (12.0, -72.0)):
        q = (r * r + (z + 42.0) ** 2) ** 0.5
        nr, nz = r / q, (z + 42.0) / q
        fl += [P(r + 1.6 * nr, z + 1.6 * nz + 2.6 * nr), P(r + 1.6 * nr, z + 1.6 * nz - 2.6 * nr), P(r - 1.6 * nr, z - 1.6 * nz - 4.4 * nr)]
    fl += [P(0.5, -73.0)]
    side = rib(f"Side{k}", f"Pad{k}", fl, (2.0, 1.7), 2.4)
    inn = rib(f"Rim{k}", f"Pad{k}", [near(head, P(9.4, -11.0)), P(10.4, -18.0), P(10.4, -26.0), P(8.0, -33.6), P(4.0, -36.6), P(0.8, -37.0), P(0.8, -44.0), P(0.8, -52.0), P(0.8, -60.0), P(0.5, -72.0)], (1.4, 1.2), 2.4)
    limbs += [side, inn]
    membranes.append(K.web(side, inn, 2, every=1.8))
    leg = rib(f"Fore{k}", f"Side{k}", [near(side, P(20.6, -70.0)), P(19.0, -80.0), P(18.0, -90.0), P(20.0, -97.0), P(12.0, -97.6), P(12.0, -88.0), P(11.0, -78.0), near(side, P(10.6, -72.4))], (2.8, 2.4), 2.2)
    limbs.append(leg)
    prisms += K.plates(ear, (0.62,), (0.5, 1.5, 3.0)) + K.plates(side, (0.34, 0.46, 0.58), (0.6, 1.8, 3.2)) + K.plates(leg, (0.16, 0.32), (0.5, 1.5, 2.8))
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}"]

K.stout_all(["Pad#", "Fore#", "Horn#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it looks up, still chewing.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a stamp of one foot.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a great deal of wool.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "ears right out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Suffolk",
    "premise": "A white cloud with a black face looking out of it. It is chewing. It was chewing when you got here.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 11.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ovis aries (Suffolk)", "kept": ["a bare black face", "long black ears straight out", "a round white fleece", "thin black legs"],
              "changed": ["the heart on its brow", "one sheep made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 44.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 0.7, "feel": "A trot, a stop, a look."},
}
