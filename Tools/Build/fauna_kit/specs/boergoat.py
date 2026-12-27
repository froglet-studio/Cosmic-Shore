"""The Boergoat: brown at one end.

THE REAL ANIMAL (Capra hircus, the Boer goat): bred in South Africa for meat, and one of the heaviest goats. The breed is known by its colours: a white body and a
red-brown head, usually with a white blaze straight down the face. The ears hang, the horns curve back, and the profile is as round as a
Roman nose.

THE HYPERSEA'S: N = 2, one goat from in front: a dark head with a broad white blaze from the horns to a white muzzle, two stout horns curving out and
back, long wide dark ears hanging down past the jaw with a pale edge, a short white beard, a heavy white body, and two sturdy white legs
on split hooves.

PRISMS: 1 on each ear (2) + 4 on each flank (8) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it chews, and thinks about it.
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
    blaze = rib(f"Pad{k}", None, [P(0.4, 2.4), P(4.6, 1.6), P(4.0, -6.0), P(4.0, -14.0), P(6.4, -20.0), P(8.4, -25.0), P(7.0, -30.6), P(3.6, -33.0), P(2.6, -41.0), P(0.5, -44.0)], (2.0, 1.6), 1.9, sway=BOB)
    mid = rib(f"Dome{k}", None, [P(0.4, 1.6), P(0.8, -3.0), P(0.8, -9.0), P(0.8, -15.0), P(0.9, -21.0), P(4.0, -22.0), P(4.6, -25.0), P(0.9, -27.0), P(0.5, -42.0)], (1.4, 1.2), 1.9, sway=BOB)
    limbs += [blaze, mid]
    membranes.append(K.web(blaze, mid, 2, every=1.4))
    skull = rib(f"Mask{k}", None, [P(0.4, 2.6), P(7.0, 2.0), P(11.6, -2.0), P(12.0, -9.0), P(10.0, -17.0), P(9.0, -24.0)], (2.2, 1.8), 2.2, sway=BOB)
    limbs.append(skull)
    limbs.append(ring(f"Lamp{k}", skull, 7.8, -8.6, 1.4, a, (2.0, 2.0), step=0.8))
    horn = shape(f"Horn{k}", skull, [near(skull, P(3.0, 2.6)), P(7.0, 7.0), P(14.0, 9.6), P(22.0, 6.0), P(27.0, -2.0), P(21.0, 1.0), P(14.0, 3.4), near(skull, P(8.6, 1.0))], (2.0, 1.6), 2.2, sway=BOB)
    limbs.append(horn)
    ear = rib(f"Neck{k}", f"Mask{k}", [near(skull, P(11.8, -3.0)), P(18.0, -4.6), P(24.0, -11.0), P(27.0, -21.0), P(26.6, -32.0), P(23.0, -40.0), P(18.0, -38.0), P(16.0, -28.0), P(15.0, -17.0), near(skull, P(12.0, -9.0))], (2.4, 2.0), 2.0, sway=BOB)
    limbs.append(ear)
    side = rib(f"Side{k}", core["name"], [P(0.5, -47.0), P(5.0, -45.0), P(10.0, -37.0), P(13.0, -42.0), P(21.0, -46.0), P(27.0, -54.0), P(28.4, -64.0), P(24.0, -73.0), P(14.0, -76.0), P(0.5, -77.0)], (2.0, 1.7), 2.4)
    inn = rib(f"Rim{k}", core["name"], [P(0.5, -47.0), P(0.8, -50.0), P(0.8, -54.0), P(0.8, -58.0), P(0.8, -62.0), P(0.8, -66.0), P(0.8, -70.0), P(0.8, -73.0), P(0.5, -77.0)], (1.4, 1.2), 2.4)
    limbs += [side, inn]
    membranes.append(K.web(side, inn, 2, every=2.0))
    leg = shape(f"Fore{k}", side, [near(side, P(22.0, -73.6)), P(19.6, -82.0), P(18.6, -92.0), P(20.6, -98.0), P(16.8, -101.0), P(15.4, -97.6), P(13.6, -101.0), P(10.0, -98.0), P(11.4, -90.0), P(11.0, -82.0), near(side, P(12.0, -76.2))], (1.9, 1.5), 2.4)
    limbs.append(leg)
    prisms += K.plates(ear, (0.42,), (0.6, 1.6, 3.0)) + K.plates(side, (0.40, 0.49, 0.58, 0.67), (0.6, 1.8, 3.2)) + K.plates(leg, (0.22,), (0.5, 1.4, 2.8))
for k in range(N):
    for part in (f"Horn{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Neck{k}"]

K.stout_all(["Neck#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it chews, and thinks about it.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "head down.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it is where the food is.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "ears out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Boergoat",
    "premise": "A white goat that has put its head in something brown. It is chewing it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 13.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Capra hircus (Boer goat)", "kept": ["a dark head with a white blaze", "long hanging ears", "a heavy white body"],
              "changed": ["the heart on its brow", "one goat made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 48.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 0.6, "feel": "Steady, and then a butt."},
}
