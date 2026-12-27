"""The Heloderma: a Gila monster, a very slow lizard in a beaded coat with its winter stored in its tail.

THE REAL ANIMAL (Heloderma suspectum): fat, blunt and unhurried, its back all round beads of bone in bold bands. It eats a few big meals a year and keeps them in its tail. The bite is venomous, and it does not let go.
THE HYPERSEA'S: N = 2, seen from above. A blunt wedge of a head, a heavy body the same width all the way, a short thick sausage of a tail, four stout splayed limbs with long claws, broad bands over all of it, and beads.

PRISMS: 4 down the flank (8) + 2 on the tail a side (4) + 1 sting = 13.
MOTION (science): the body bends one way and then the other as it walks, and each limb waits its turn.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 134.0
FORE = {"dir": [0, 0, 1], "amp": 4.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -45.0], [0, 0, -90.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 4.5, "waves": 0.2, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 16.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    side = rib(f"Side{k}", None, [P(1.8, 14.4), P(9.0, 12.6), P(11.0, 4.0), P(15.0, -8.0), P(17.0, -24.0), P(16.4, -42.0), P(11.6, -56.0), P(11.0, -66.0), P(12.6, -80.0), P(12.0, -96.0), P(8.0, -110.0), P(0.4, -116.0)], (2.4, 2.1), 2.0)
    face = rib(f"Face{k}", None, [P(1.8, 14.4), P(10.6, 15.6), P(13.0, 23.0), P(11.4, 32.0), P(7.0, 40.0), P(0.3, 42.6)], (2.3, 2.0), 1.8)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.52)[0]] + [P(*q) for q in loop(8.4, 30.0, 1.0, 1.2, 7)], (1.2, 1.2), 0.8)
    fork = rib(f"Reach{k}", f"Face{k}", [K.along(face, 0.98)[0], P(0.9, 46.0), P(3.6, 50.4)], (1.0, 0.5), 1.4)          # a thick forked tongue
    limbs += [side, face, lamp, fork]
    for j, (z, w) in enumerate(((-2.0, 11.4), (-20.0, 15.6), (-38.0, 15.6), (-62.0, 10.2), (-77.0, 11.6), (-92.0, 11.4))):          # bold bands
        for i in range(2):
            limbs.append(rib(f"Bar{k}_{j}_{i}", "Core", [[0, 0, z - 6.6 * i - S], P(w * 0.5, z + 1.8 - 6.6 * i), P(w, z - 6.6 * i)], (1.3, 1.1), 3.6))
        membranes.append(K.web(f"Bar{k}_{j}_0", f"Bar{k}_{j}_1", 3, every=4.0))
    for j, (r, z) in enumerate(((5.0, -14.0), (11.0, -14.6), (5.0, -32.0), (11.4, -32.6), (5.0, 27.0))):          # beads
        limbs.append(rib(f"Scale{k}_{j}", "Core" if j < 4 else f"Face{k}", [[0, 0, z - S] if j < 4 else K.along(face, 0.30 + 0.25 * (j - 4))[0]] + [P(*q) for q in loop(r, z, 2.0, 2.0, 7)], (1.7, 1.7), 1.6))
    for j, (t, r1, z1, r2, z2) in enumerate(((0.17, 25.0, -7.0, 31.0, 4.0), (0.44, 27.0, -46.0, 34.0, -56.0))):
        paw = rib(f"Stride{k}_{j}", f"Side{k}", [K.along(side, t)[0], P(r1, z1), P(r2, z2)], (4.4, 3.0), 2.2, sway=WALK)
        limbs.append(paw)
        s = 1 if j == 0 else -1
        for i in range(4):
            ang = s * (1.95 - 0.55 * i)
            limbs.append(rib(f"Toe{k}_{j}_{i}", f"Stride{k}_{j}", [K.along(paw, 0.98)[0], P(r2 + 4.4 * math.cos(ang), z2 + 4.4 * math.sin(ang)), P(r2 + 8.4 * math.cos(ang), z2 + 8.4 * math.sin(ang))], (1.6, 0.5), 2.2, sway=WALK))
    prisms += K.plates(side, (0.17, 0.27, 0.37, 0.47), (0.5, 2.0, 4.6)) + K.plates(side, (0.64, 0.75), (0.5, 1.9, 4.2))
membranes += [K.web("Face0", "Face1", 2, every=4.0)]
membranes.append(K.web(f"Side0", f"Side1", 3, every=4.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Reach{k}"] + [f"Bar{{k}}_{j}_{i}" for j in range(6) for i in range(2)] + [f"Scale{{k}}_{j}" for j in range(5)] + [f"Toe{{k}}_{j}_{i}" for j in range(2) for i in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "it set off on Tuesday.", grow=[("stream", "Side{k}", 0.8, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "it does not bite often. It does not let go often either.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.3), 7.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "three dinners a year, and this is one of them.", grow=[("prop", "Side{k}", 0.7, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "the coat was made for somebody longer. Now it fits.", grow=[("thread", "Side{k}", 0.8, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Heloderma",
    "premise": "It ate in spring. It will let you know about autumn.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Gila monster (Heloderma suspectum)", "kept": ["a fat body in bold bands and round beads", "a short thick tail", "a blunt head and a forked tongue"],
              "changed": ["no up: two faces the same", "the sting is at the tail and not in the jaw"], "vessel": "no hull is beaded"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 11.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 2.2, "speed_ease": 1.4, "feel": "Bend. Step. Bend. Bite once."},
}
