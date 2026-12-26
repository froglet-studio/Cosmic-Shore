"""The Parasaurolophus: a duck-billed giant with a trombone built into its head.

THE REAL ANIMAL (Parasaurolophus walkeri): the long hollow crest was all nose. Air went up it, round the end and back down, and what came out was a note so low you would have felt it in your feet. A herd of them, at dusk. Nobody has ever heard it, and everybody would like to.
THE HYPERSEA'S: N = 2. In one plane, the crest, one long curved tube swept back from the head, and one opposite, a deep body and a deep flat tail. In the other, two great hind legs with three toes and two small arms.

PRISMS: 1 on each crest (2) + 4 down each side (8) + 1 sting = 11.
MOTION (science): it strides on the hind legs; the crest dips as it calls.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 136.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -46.0], [0, 0, -90.0], [0, 0, -LONG]], girth=(2.4, 0.9), design="core", step=2.8)

CALL = {"dir": [1, 0, 0], "amp": 2.4, "waves": 0.2, "pow": 1.4}
WALK = {"dir": [0, 0, 1], "amp": 7.0, "waves": 0.2, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 18.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 18.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the legs, and the width of the body
    face = rib(f"Face{k}", None, [P(1.8, 16.4), P(8.0, 8.0), P(10.6, 15.0), P(9.0, 24.0), P(5.0, 31.0), P(6.6, 38.0), P(5.0, 42.8), P(0.3, 44.0)], (2.1, 1.7), 2.0)          # a head that ends in a duck's bill
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.34)[0]] + [P(*q) for q in loop(5.8, 19.6, 1.7, 2.0, 8)], (1.4, 1.4), 1.0))
    bill = rib(f"Brow{k}", None, [Q(1.8, 16.4), Q(4.6, 18.0), Q(3.6, 28.0), Q(6.4, 38.0), Q(5.4, 43.0), Q(0.3, 44.4)], (1.9, 1.5), 2.6)          # the bill is wide this way
    limbs.append(bill)
    crest = rib(f"Horn{k}_0", f"Face{k}", [K.along(face, 0.62)[0], P(10.6, 25.6), P(16.4, 19.0), P(21.6, 6.0), P(24.6, -10.0), P(25.0, -24.0), P(22.4, -31.0)], (2.4, 1.9), 2.4, sway=CALL)          # the crest: up one side of the tube
    under = rib(f"Horn{k}_1", f"Face{k}", [K.along(face, 0.40)[0], P(12.0, 14.0), P(16.4, 3.0), P(19.4, -10.0), P(20.0, -22.0), P(22.4, -31.0)], (2.0, 1.7), 2.8, sway=CALL)          # and back down the other
    limbs += [crest, under]
    membranes.append(K.web(crest, under, 3))
    prisms += K.plates(crest, (0.78,), (0.5, 2.0, 4.8))
    side = rib(f"Side{k}", None, [P(1.8, 16.4), P(4.0, 4.0), P(4.0, -10.0), P(7.0, -26.0), P(15.6, -42.0), P(17.6, -58.0), P(13.0, -74.0), P(9.6, -88.0), P(6.4, -105.0), P(0.6, -120.0)], (2.4, 1.8), 2.6)
    flank = rib(f"Case{k}", None, [Q(1.8, 16.4), Q(4.4, 2.0), Q(6.0, -10.0), Q(10.4, -28.0), Q(12.6, -48.0), Q(10.0, -64.0), Q(4.6, -80.0), Q(2.2, -104.0), Q(0.6, -120.0)], (2.2, 1.7), 3.4)
    limbs += [side, flank]
    thigh = rib(f"Stride{k}_0", f"Case{k}", [K.along(flank, 0.60)[0], Q(20.0, -38.0), Q(25.0, -42.0), Q(27.0, -62.0), Q(32.0, -61.0)], (5.2, 2.2), 2.6, sway=dict(WALK, phase=3.1 * k))          # the great hind legs
    hand = rib(f"Stride{k}_1", f"Case{k}", [K.along(flank, 0.36)[0], Q(17.0, -14.0), Q(20.0, -4.0), Q(19.0, 4.0)], (2.6, 1.3), 2.6, sway=dict(WALK, phase=3.1 * (1 - k)))          # and the small arms
    limbs += [thigh, hand]
    for i, d in enumerate((-4.4, 0.6, 5.4)):
        limbs.append(rib(f"Toe{k}_{i}", f"Stride{k}_0", [K.along(thigh, 0.98)[0], Q(33.0 + d, -48.0 - 0.3 * abs(d))], (2.0, 0.7), 2.8, sway=dict(WALK, phase=3.1 * k)))
    prisms += K.plates(side, (0.46, 0.55, 0.64, 0.74), (0.5, 2.2, 5.0))
membranes += [K.web("Side0", "Side1", 2), K.web("Case0", "Case1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 17.6, 5.0))
SKIN = ["Lamp{k}", "Brow{k}"] + [f"Toe{{k}}_{i}" for i in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "the note has not arrived yet.", grow=[("stream", "Horn{k}_0", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "a low note has an edge if it is low enough.", grow=[("blade", "Horn{k}_0", 0.6, (1.0, 0.0, -0.3), 8.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "the whole herd is one chord.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "you will feel it in your feet first.", grow=[("thread", "Horn{k}_0", 0.95, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Parasaurolophus",
    "premise": "Nobody has ever heard it. Everybody would like to.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 27.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Parasaurolophus walkeri, Late Cretaceous", "kept": ["a long curved hollow crest swept back from the head", "a duck's bill", "great three-toed hind legs, small arms"],
              "changed": ["a crest on both sides, because there is no up", "a sting at the tail's tip"], "vessel": "no hull is a wind instrument"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Stride. Stop. Sound one note."},
}
