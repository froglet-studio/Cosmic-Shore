"""The Gaurus: a wall with socks on.

THE REAL ANIMAL (Bos gaurus, the gaur): the biggest of all wild cattle, up to a tonne and a half, from the forests of India and south-east
Asia. A tiger will usually leave a grown one alone. It clears a fence of nearly two metres from standing. For all that it is shy,
and when something frightens it, it whistles.

THE HYPERSEA'S: N = 2, one bull from in front: a pale bulging brow between two thick horns that curve out and up, a black face, a pale muzzle,
ears held straight out, huge black shoulders humped high on either side, and four white stockings.

PRISMS: 1 on each horn (2) + 1 on each ear (2) + 3 on each shoulder (6) + 1 on each leg (2) + 1 sting = 13.
MOTION (science): it lowers its head and thinks about it.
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
    brow = shape(f"Pad{k}", core, [P(0.4, 4.0), P(6.0, 3.6), P(11.0, 0.6), P(11.0, -5.0), P(7.0, -10.0), P(0.4, -12.0)], (2.2, 1.8), 2.2, sway=BOB)
    limbs.append(brow)
    horn = shape(f"Horn{k}", brow, [near(brow, P(10.6, 1.4)), P(19.0, 3.6), P(26.0, 7.0), P(29.0, 13.0), P(26.0, 20.0), P(32.0, 14.6), P(33.0, 6.0), P(28.0, -1.0), P(19.0, -4.0), near(brow, P(11.0, -4.6))], (2.2, 1.8), 2.2, sway=BOB)
    limbs.append(horn)
    cheek = rib(f"Mask{k}", f"Pad{k}", [near(brow, P(10.4, -5.8)), P(13.0, -10.0), P(12.6, -18.0), P(9.6, -27.0), P(8.6, -33.0)], (2.0, 1.7), 2.2, sway=BOB)
    limbs.append(cheek)
    ear = shape(f"Cheek{k}", cheek, [near(cheek, P(12.6, -9.4)), P(19.0, -7.6), P(27.0, -8.0), P(31.0, -11.0), P(25.0, -14.6), P(18.0, -15.0), near(cheek, P(13.0, -13.0))], (1.8, 1.5), 2.0, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", cheek, 8.4, -15.6, 1.6, a, (2.2, 2.2), step=0.8))
    muzzle = shape(f"Dome{k}", core, [P(0.4, -31.6), P(5.0, -31.0), P(9.4, -33.6), P(10.0, -38.0), P(6.4, -42.0), P(0.4, -43.0)], (2.2, 1.8), 1.9, sway=BOB)
    limbs.append(muzzle)
    out = rib(f"Side{k}", f"Mask{k}", [near(cheek, P(12.6, -18.0)), P(18.0, -19.0), P(27.0, -20.0), P(35.0, -27.0), P(39.0, -39.0), P(37.0, -52.0), P(31.0, -62.0), P(27.0, -72.0)], (2.4, 2.0), 2.8)
    inn = rib(f"Rim{k}", f"Mask{k}", [near(cheek, P(12.2, -20.0)), P(18.0, -22.4), P(26.0, -23.6), P(32.0, -29.4), P(35.0, -39.4), P(33.0, -51.0), P(27.6, -60.6), P(23.6, -71.0)], (1.8, 1.5), 2.8)
    limbs += [out, inn]
    membranes.append(K.web(out, inn, 2, every=2.6))
    dew = shape(f"Neck{k}", core, [P(0.5, -46.0), P(3.6, -47.0), P(5.0, -54.0), P(3.4, -62.0), P(0.5, -66.0)], (1.8, 1.5), 2.2)
    limbs.append(dew)
    belly = rib(f"Mid{k}", f"Side{k}", [near(out, P(27.0, -72.0)), P(13.0, -73.0), P(10.0, -69.0), P(0.5, -67.6)], (1.8, 1.5), 2.6)
    limbs.append(belly)
    leg = shape(f"Fore{k}", out, [near(out, P(27.2, -71.0)), P(26.6, -82.0), P(27.0, -92.0), P(29.0, -98.0), P(14.6, -98.0), P(16.6, -92.0), P(16.0, -82.0), P(14.0, -74.0), near(out, P(26.6, -72.0))], (2.0, 1.6), 2.4)
    limbs.append(leg)
    prisms += K.plates(horn, (0.86,), (0.6, 1.6, 3.2)) + K.plates(ear, (0.44,), (0.5, 1.4, 2.6)) + K.plates(out, (0.36, 0.52, 0.68), (0.6, 1.8, 3.8)) + K.plates(leg, (0.24,), (0.6, 1.6, 3.2))
for k in range(N):
    for part in (f"Pad{k}", f"Horn{k}", f"Cheek{k}", f"Dome{k}", f"Neck{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Dome{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it lowers its head and thinks about it.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "the whistle.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "nothing moves it.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "shoulders higher.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Gaurus",
    "premise": "The largest wild ox there is, in four white stockings. It is shy. It would prefer that you did not make it prove the other thing.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 22.0,
    "sway_hz": 1.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bos gaurus (gaur)", "kept": ["a pale bulging brow between the horns", "huge black shoulders", "white stockings"],
              "changed": ["the heart on its brow", "one bull made of two mirrored halves"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 56.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.1, "feel": "A lot of weight that is lighter on its feet than you would like."},
}
