"""The Synthetoceras: a slingshot with a deer behind it.

THE REAL ANIMAL (Synthetoceras tricornatus): neither a deer nor an antelope but a cousin of the camels, on the plains of Texas nine million years ago. The males had two ordinary horns over the eyes, curving in, and one on the end of the nose as long as the head, which forked like a catapult. Nobody knows what it was for. Everybody knows what it looks like.
THE HYPERSEA'S: N = 2. In one plane, one stem out of the nose that parts into a wide fork, two horns that curve in over a narrow head, and a slim back. In the other, a slim barrel, two ears and four fine legs.

PRISMS: 3 down each side of the back (6) + 1 on each leg (4) + 1 sting = 11.
MOTION (science): take aim. Think better of it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 168.0
FORE = {"dir": [0, 0, 1], "amp": 3.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -26.0], [0, 0, -106.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

AIM = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
STEP = {"dir": [0, 0, 1], "amp": 11.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 16.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the barrel, the ears and the legs
    face = rib(f"Face{k}", None, [P(1.8, 14.4), P(6.4, 17.0), P(7.6, 23.0), P(5.4, 31.0), P(4.0, 38.0), P(3.4, 42.0), P(0.3, 43.0)], (2.4, 1.6), 2.2)
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.34)[0]] + [P(*q) for q in loop(4.2, 23.6, 1.6, 2.0, 8)], (1.6, 1.6), 1.2))
    fork = rib(f"Fork{k}", f"Face{k}", [K.along(face, 0.84)[0], P(1.6, 46.0), P(1.8, 50.0), P(8.0, 53.0), P(18.0, 57.0), P(29.0, 60.6)], (4.4, 0.7), 2.4, sway=AIM)          # one stem, and then two
    limbs.append(fork)
    horn = rib(f"Horn{k}", f"Face{k}", [K.along(face, 0.20)[0], P(16.0, 21.0), P(25.0, 25.0), P(29.0, 33.0), P(25.0, 41.0), P(18.0, 44.0)], (3.8, 0.5), 2.8, sway=AIM)          # over the eyes, curving in
    limbs.append(horn)
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.12)[0], P(5.0, 4.0), P(7.0, -10.0), P(14.0, -24.0), P(15.0, -44.0), P(13.6, -64.0), P(13.0, -80.0), P(7.0, -93.0), P(1.6, -98.0)], (2.4, 1.5), 3.6)
    limbs.append(side)
    prisms += K.plates(side, (0.36, 0.55, 0.74), (0.5, 2.0, 4.8))
    flank = rib(f"Case{k}", None, [Q(1.8, 14.4), Q(3.2, 0.0), Q(6.0, -18.0), Q(10.0, -36.0), Q(9.0, -60.0), Q(8.4, -80.0), Q(1.8, -96.0)], (2.0, 1.5), 4.4)
    limbs.append(flank)
    ear = [rib(f"Ear{k}_{i}", f"Face{k}", [K.along(face, 0.12)[0], Q(9.0, 17.0 - 5.0 * i), Q(18.0, 9.0)], (1.6, 0.7), 2.8) for i in range(2)]
    limbs += ear
    membranes.append(K.web(ear[0], ear[1], 2))
    for name, t, pts, ph in (("Fore", 0.38, ((22.0, -28.0), (38.0, -26.0), (57.0, -30.0), (63.0, -26.0)), 0.0), ("Hind", 0.76, ((23.0, -74.0), (36.0, -85.0), (57.0, -79.0), (63.0, -75.0)), 3.1)):
        leg = rib(f"{name}{k}", f"Case{k}", [K.along(flank, t)[0]] + [Q(*q) for q in pts], (3.0, 1.3), 3.2, sway=dict(STEP, phase=ph + 3.1 * k))
        back = rib(f"{name}Pillar{k}", f"Case{k}", [K.along(flank, t + 0.12)[0], Q(pts[0][0], pts[0][1] - 8.0), Q(pts[1][0], pts[1][1] - 3.0)], (1.8, 1.2), 3.6, sway=dict(STEP, phase=ph + 3.1 * k))
        limbs += [leg, back]
        prisms += K.plates(leg, (0.30,), (0.5, 1.8, 4.4))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "ForePillar{k}", "HindPillar{k}", "Ear{k}_0", "Ear{k}_1"]

K.stout_all(["Fore#", "Hind#", "Horn#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "pulled back. Let go.", grow=[("stream", "Fork{k}", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "two horns curve in, in case you get past the first.", grow=[("blade", "Horn{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Fork{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "neither a deer nor an antelope. A camel's cousin.", grow=[("prop", "Side{k}", 0.45, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "longer than the head it is on.", grow=[("thread", "Fork{k}", 0.95, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Synthetoceras",
    "premise": "A slingshot with a deer behind it.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 45.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Synthetoceras tricornatus", "kept": ["a forked horn on the end of the nose", "two horns that curve in over the head", "four fine legs"],
              "changed": ["the fork lies across the legs, because there is no up", "a sting behind the back"], "vessel": "no hull is a catapult"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Take aim. Think better of it."},
}
