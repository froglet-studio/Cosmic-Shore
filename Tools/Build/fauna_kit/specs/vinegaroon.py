"""The Vinegaroon: a whip scorpion, two great pincers held like a boxer's gloves in front, and a bare whip behind where the sting should be.

THE REAL ANIMAL (Mastigoproctus giganteus): it has no venom at all. It turns round and sprays you with vinegar.
THE HYPERSEA'S: N = 2, seen from above. The Deathstalker curls a jointed tail with a bulb; this one holds a hair straight out.

PRISMS: 1 on the front plate and 3 on the side of the drum a side (8) + 1 sting = 9.
MOTION (science): the first pair of legs is far too long and thin, and taps about in front like a pair of canes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 50.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -17.0], [0, 0, -33.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

GRAB = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.1, "pow": 1.3}
TAP = {"dir": [0.4, 0, 1], "amp": 6.0, "waves": 0.5, "pow": 1.8}
STEP = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.3, "pow": 1.5}
WHIP = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.8, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 32.0], [0, 0, -LONG - 52.0]], girth=(1.0, 0.4), design="spar", step=2.2, sway=WHIP)          # the whip
limbs, membranes, prisms = [], [], []
S = 11.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    shield = rib(f"Shield{k}", "Core", [[0, 0, -2.0], P(3.4, 9.6), P(6.4, 6.0), P(8.2, 0.0), P(8.4, -7.0), P(5.6, -10.6)], (2.0, 1.7), 1.7)          # a long smooth front plate
    drum = rib(f"Drum{k}", f"Shield{k}", [P(5.6, -10.6), P(8.6, -14.0), P(10.2, -22.0), P(9.6, -31.0), P(6.0, -38.0), P(2.0, -41.0), P(0.3, -41.6)], (2.0, 1.7), 1.9)
    limbs += [shield, drum]
    for j in range(6):          # bands
        limbs.append(K.hoop(f"Hoop{k}_{j}", drum, a, -15.0 - S - 4.4 * j, 0.55))
    for j in range(2):
        limbs.append(K.hoop(f"Band{k}_{j}", shield, a, 3.0 - S - 6.5 * j, 0.5, (1.2, 1.2)))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith((f"Band{k}", f"Hoop{k}_"))], -3.0, -LONG + 1.0))
    lamp = rib(f"Lamp{k}", f"Shield{k}", [K.along(shield, 0.12)[0]] + [P(*q) for q in loop(2.4, 5.6, 1.2, 1.2, 7)], (1.2, 1.2), 1.0)
    limbs.append(lamp)
    arm = rib(f"Glove{k}", f"Shield{k}", [K.along(shield, 0.16)[0], P(9.0, 13.0), P(15.4, 15.6), P(17.0, 20.0)], (3.4, 4.0), 1.6, sway=GRAB)          # short thick arms
    palm = rib(f"Palm{k}", f"Glove{k}", [P(17.0, 20.0), P(18.6, 23.4), P(16.0, 28.6), P(10.0, 31.4), P(3.4, 30.0)], (3.6, 1.0), 1.6, sway=GRAB)          # closing in front of the face
    thumb = rib(f"Thumb{k}", f"Glove{k}", [P(17.0, 20.0), P(12.4, 21.6), P(8.4, 25.0), P(4.0, 26.0)], (2.6, 0.8), 1.6, sway=GRAB)
    limbs += [arm, palm, thumb]
    membranes.append(K.web(palm, thumb, 3))
    for j in range(3):          # teeth inside the arm
        p = K.along(arm, 0.40 + 0.2 * j)[0]
        r = math.hypot(p[0], p[1])
        limbs.append(rib(f"Tooth{k}_{j}", f"Glove{k}", [p, P(r - 4.4, p[2] + S + 2.6)], (1.2, 0.3), 1.8, sway=GRAB))
    cane = rib(f"Cane{k}", f"Shield{k}", [K.along(shield, 0.34)[0], P(18.0, 7.0), P(30.0, 14.0), P(38.0, 23.0), P(41.0, 32.0), P(37.0, 36.0)], (0.9, 0.3), 2.2, sway=TAP)          # the first legs: feelers, really
    limbs.append(cane)
    for j, (knee, foot) in enumerate((((25.0, 4.0), (37.0, -2.0)), ((27.0, -10.0), (39.0, -22.0)), ((24.0, -24.0), (34.0, -43.0)))):
        root = K.along(shield, (0.52, 0.68, 0.84)[j])[0]
        limbs.append(rib(f"Stilt{k}_{j}", f"Shield{k}", [root, P(knee[0] * 0.6, knee[1] * 0.4 - 1.0), P(*knee), P((knee[0] + foot[0]) / 2 + 1.0, (knee[1] + foot[1]) / 2 + 1.0), P(*foot)], (2.2, 0.7), 2.0, sway=dict(STEP, phase=2.1 * j)))
    prisms += K.plates(shield, (0.62,), (0.6, 1.9, 3.8)) + K.plates(drum, (0.26, 0.50, 0.74), (0.6, 1.9, 4.0))
membranes += [K.web("Shield0", "Shield1", 3), K.web("Drum0", "Drum1", 3)]
prisms.append(K.sting(tail, -LONG - 51.6, 5.0))
K.stout_all(["Stilt#_#", "Cane#"], limbs, membranes, N, (1.8, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Ridge{k}", "Lamp{k}"] + ["Band{k}_0", "Band{k}_1"] + [f"Hoop{{k}}_{j}" for j in range(6)] + [f"Tooth{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "tap, tap, tap, and then not tapping.", grow=[("stream", "Cane{k}", 0.9, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "you smell it before you see it.", grow=[("blade", "Drum{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Glove{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a boxer with six other limbs.", grow=[("prop", "Drum{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the canes go out a long way ahead.", grow=[("thread", "Cane{k}", 0.8, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Vinegaroon",
    "premise": "It has no sting, and has never corrected anyone about it. This one has corrected it.",
    "role": "predator",
    "symmetry": N,
    "lead": 25.4,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Vinegaroon, a whip scorpion (Mastigoproctus giganteus)", "kept": ["heavy pincers closing in front of the face", "a bare whip of a tail", "first legs thin and long as canes"],
              "changed": ["no up: two faces the same", "a sting at the end of the whip"], "vessel": "no hull boxes"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 1.4, "feel": "Feel ahead with the canes, then close the gloves."},
}
