"""The Ceratogaulus: a gopher with two horns on its nose, the smallest horned animal there has ever been, and no idea why.

THE REAL ANIMAL (Ceratogaulus hatcheri): a burrowing rodent the size of a marmot, from the plains of Nebraska some millions of years back. Two short thick horns stood side by side on its snout. They point the wrong way to dig with and sit in the wrong place to spar with. The best guess is that they made an owl think twice.
THE HYPERSEA'S: N = 2. In one plane, a blunt wedge of a head with two stout horns side by side on it, and two great spades of forepaws, five claws each. In the other, a low round back, small hind feet and two pairs of front teeth.

PRISMS: 1 on each spade's arm (2) + 2 down each side (4) + 2 along each edge of the back (4) + 1 sting = 11.
MOTION (science): dig, look up, dig.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 114.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -48.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

DIG = {"dir": [0, 0, 1], "amp": 11.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 20.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the round back and the teeth
    face = rib(f"Face{k}", None, [P(1.8, 18.4), P(15.0, 17.0), P(14.6, 25.0), P(11.0, 32.0), P(9.6, 37.0), P(5.6, 40.6), P(0.3, 41.4)], (2.4, 1.6), 2.6)
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.52)[0]] + [P(*q) for q in loop(10.0, 29.4, 1.5, 1.8, 8)], (1.5, 1.5), 1.2))
    horn = [rib(f"Horn{k}_{i}", f"Face{k}", [K.along(face, t)[0], P(r0, z0), P(14.6, 54.0)], (2.6, 0.4), 2.8) for i, (t, r0, z0) in enumerate(((0.74, 13.0, 45.0), (0.85, 9.8, 46.4)))]          # a stout cone: two edges to one point
    limbs += horn
    membranes.append(K.web(horn[0], horn[1], 2))
    limbs.append(rib(f"Ear{k}", f"Face{k}", [K.along(face, 0.34)[0]] + [P(*q) for q in ((18.6, 22.0), (20.0, 18.4), (17.0, 16.6))], (1.6, 0.9), 2.4))
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.20)[0], P(18.0, 8.0), P(20.4, -10.0), P(21.4, -30.0), P(17.6, -46.0), P(8.0, -57.0), P(1.6, -60.0)], (2.4, 1.6), 3.6)
    limbs.append(side)
    prisms += K.plates(side, (0.44, 0.66), (0.5, 2.0, 4.8))
    arm = rib(f"Fore{k}", f"Side{k}", [K.along(side, 0.10)[0], P(27.0, 3.0), P(34.0, 7.0)], (4.2, 3.2), 2.8, sway=DIG)          # an arm like a post
    limbs.append(arm)
    prisms += K.plates(arm, (0.36,), (0.5, 1.8, 3.6))
    w = K.along(arm, 0.97)[0]
    claws = [rib(f"Claw{k}_{i}", f"Fore{k}", [w, P(0.5 * (34.0 + r) + 1.0, 0.5 * (7.0 + z)), P(r, z)], (2.6, 0.4), 3.4, sway=DIG) for i, (r, z) in enumerate(((40.0, 21.0), (46.0, 20.0), (50.0, 16.0), (51.0, 10.0), (47.0, 4.0)))]          # the spade
    limbs += claws
    foot = rib(f"Hind{k}", f"Side{k}", [K.along(side, 0.70)[0], P(27.0, -46.0), P(33.0, -42.0)], (2.8, 1.8), 2.8, sway=dict(DIG, phase=3.1))
    limbs.append(foot)
    e = K.along(foot, 0.97)[0]
    limbs += [rib(f"Toe{k}_{i}", f"Hind{k}", [e, P(r, z)], (1.6, 0.4), 3.4, sway=dict(DIG, phase=3.1)) for i, (r, z) in enumerate(((38.0, -34.0), (42.0, -39.0), (41.0, -46.0)))]
    flank = rib(f"Case{k}", None, [Q(1.8, 18.4), Q(9.0, 24.0), Q(12.0, 14.0), Q(16.0, -4.0), Q(18.0, -24.0), Q(14.0, -44.0), Q(2.0, -59.0)], (2.1, 1.6), 4.2)
    limbs.append(flank)
    prisms += K.plates(flank, (0.48, 0.70), (0.5, 1.8, 4.4))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Lamp{k}", "Ear{k}", "Hind{k}", "Horn{k}_1"] + [f"Toe{{k}}_{i}" for i in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "it has dug past you.", grow=[("stream", "Claw{k}_0", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "the wrong place to spar with. It did not know.", grow=[("blade", "Horn{k}_0", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Claw{k}_2"], bare=SKIN),
    "Mass": K.form(limbs, N, "round, low, and not coming up.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "an owl thought twice.", grow=[("thread", "Claw{k}_3", 0.95, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Ceratogaulus",
    "premise": "Two horns on its nose, and no idea why.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 34.4,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Horned gopher (Ceratogaulus hatcheri)", "kept": ["two stout horns side by side on the snout", "great spades of forepaws with five claws", "a low round body"],
              "changed": ["the horns lie in the plane of the spades, because there is no up", "a sting behind the back"], "vessel": "no hull was given horns by mistake"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Dig. Look up. Dig."},
}
