"""The Racka: two corkscrews and a sheep.

THE REAL ANIMAL (Ovis aries strepsiceros hungaricus, the Racka of the Hungarian plain): the only sheep whose horns stand straight up and
out in a V, twisted like a drill, on the ewes as well as the rams; the longest are over a metre. Its wool hangs in long parted locks
that shed the rain, and shepherds on the puszta wore the whole fleece as a cloak, wool side out when it was wet.

THE HYPERSEA'S: N = 2, one sheep from in front: two long straight horns twisted like corkscrews making a wide V, a woolly pale forelock, a
narrow dark face with a pale nose, ears held out below the horns, long locks of pale wool hanging in points all down the body, and
two thin legs.

PRISMS: 1 on each ear (2) + 4 down each side of the wool (8) + 1 on each foot (2) + 1 sting = 13.
MOTION (science): the locks swing after it has stopped.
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
    tuft = shape(f"Pad{k}", core, [P(0.4, 3.0), P(5.0, 2.8), P(10.0, -0.6), P(10.4, -6.0), P(7.0, -9.6), P(3.4, -11.6), P(0.4, -12.4)], (2.2, 1.8), 2.0, sway=BOB)
    limbs.append(tuft)
    ux, uz = m.cos(m.radians(38)), m.sin(m.radians(38))
    H = lambda s, o: P(6.0 + ux * s - uz * o, 0.6 + uz * s + ux * o)
    up, dn = [near(tuft, P(5.6, 2.4))], [near(tuft, P(8.6, -1.4))]
    for j in range(7):
        s, w = 3.6 + 4.4 * j, 3.8 - 0.4 * j
        up += [H(s, w), H(s + 2.2, w * 0.5)]
        dn += [H(s, -w * 0.5), H(s + 2.2, -w)]
    up.append(H(34.6, 0.3)); dn.append(H(34.6, -0.3))
    hu = rib(f"Horn{k}", f"Pad{k}", up, (2.0, 1.4), 2.2, sway=BOB)
    hd = rib(f"HornB{k}", f"Pad{k}", dn, (2.0, 1.4), 2.2, sway=BOB)
    limbs += [hu, hd]
    membranes.append(K.web(hu, hd, 2, every=1.6))
    cheek = rib(f"Mask{k}", f"Pad{k}", [near(tuft, P(8.4, -4.0)), P(9.6, -9.0), P(9.0, -17.0), P(6.6, -26.0), P(6.0, -31.0)], (2.0, 1.7), 2.2, sway=BOB)
    limbs.append(cheek)
    ear = shape(f"Cheek{k}", cheek, [near(cheek, P(9.4, -7.6)), P(16.0, -5.6), P(23.0, -7.4), P(25.0, -10.0), P(18.0, -12.0), near(cheek, P(9.6, -11.4))], (1.8, 1.5), 1.9, sway=BOB)
    limbs.append(ear)
    limbs.append(ring(f"Lamp{k}", cheek, 6.4, -14.6, 1.5, a, (2.0, 2.0), step=0.8))
    nose = shape(f"Dome{k}", core, [P(0.4, -26.0), P(3.6, -27.0), P(6.0, -31.0), P(4.0, -35.0), P(0.4, -36.0)], (2.0, 1.6), 1.7, sway=BOB)
    limbs.append(nose)
    out = [near(cheek, P(9.2, -15.0)), P(17.0, -16.0), P(24.0, -20.0), P(29.0, -27.0), P(27.0, -28.4), P(33.0, -37.0), P(30.0, -38.0), P(35.0, -48.0), P(31.6, -48.6), P(35.0, -59.0), P(31.0, -59.0), P(32.0, -70.0)]
    for x in (26.0, 21.0, 16.0, 11.0, 6.0):
        out += [P(x + 1.4, -66.0), P(x - 0.6, -76.0)]
    wool = rib(f"Side{k}", f"Mask{k}", out + [P(0.5, -68.0)], (2.0, 1.7), 2.6)
    inn = rib(f"Rim{k}", f"Mask{k}", [near(cheek, P(8.6, -20.0)), P(9.6, -25.0), P(9.0, -31.0), P(6.4, -36.0), P(2.6, -38.6), P(1.0, -46.0), P(1.0, -56.0), P(0.6, -64.0)], (1.6, 1.3), 2.6)
    limbs += [wool, inn]
    membranes.append(K.web(wool, inn, 2, every=1.8))
    leg = shape(f"Fore{k}", core, [P(6.0, -74.0), P(11.0, -76.0), P(10.6, -86.0), P(13.0, -93.0), P(6.0, -93.0), P(7.0, -86.0)], (1.8, 1.5), 2.0)
    limbs.append(leg)
    prisms += K.plates(ear, (0.44,), (0.5, 1.4, 2.8)) + K.plates(wool, (0.14, 0.24, 0.34, 0.44), (0.6, 1.8, 3.4)) + K.plates(leg, (0.32,), (0.5, 1.4, 2.8))
for k in range(N):
    for part in (f"Pad{k}", f"Cheek{k}", f"Dome{k}", f"Fore{k}"):
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Horn{k}", "Dome{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the locks swing after it has stopped.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "horns down.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the wool closes.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wool shaken out.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Racka",
    "premise": "A sheep with two horns like drills, in a coat of long wet-weather wool. It does not fit through anything and has never let that stop it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 23.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ovis aries (Racka sheep)", "kept": ["straight corkscrew horns in a V", "long hanging locks", "a narrow dark face"],
              "changed": ["the heart on its brow", "one sheep made of two mirrored halves"], "vessel": "Rhino"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 56.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 0.7, "feel": "A springy trot under a swinging coat."},
}
