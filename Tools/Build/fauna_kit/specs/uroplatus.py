"""The Uroplatus: a leaf-tailed gecko, a flat lizard with a ragged skirt all round it and somebody else's leaf where its tail should be.

THE REAL ANIMAL (Uroplatus fimbriatus): pressed to a trunk by day it casts no shadow at all, because its edges are frayed.
THE HYPERSEA'S: N = 2, seen from above. The Gecko is smooth with a thin tail; this is all edges.

PRISMS: 2 on the side of the body and 2 on the edge of the leaf a side (8) + 1 sting = 9.
MOTION (science): it moves like something being blown, a little and then not.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -56.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

STILL = {"dir": [1, 0, 0], "amp": 1.0, "waves": 0.3, "pow": 1.4}
STEP = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
FRAY = {"dir": [0, 1, 0], "amp": 1.0, "waves": 0.3, "pow": 1.3}
LEAF = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.2, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 20.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 9.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 7.4), P(5.6, 6.4), P(9.4, 1.6), P(9.8, -3.6), P(7.0, -8.6), P(5.0, -12.0)], (2.0, 1.7), 1.7)          # a broad flat arrowhead
    snout = rib(f"Snout{k}", f"Face{k}", [K.along(face, 0.12)[0], P(5.4, 11.0), P(3.4, 15.0), P(0.3, 16.8)], (1.9, 1.7), 1.7)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.34)[0]] + [P(*q) for q in loop(6.0, 4.6, 2.5, 2.7, 10)], (1.7, 2.2), 1.2)          # huge eyes
    side = rib(f"Side{k}", f"Face{k}", [P(5.0, -12.0), P(8.6, -17.0), P(11.4, -25.0), P(11.4, -34.0), P(7.6, -42.0), P(3.0, -47.0)], (2.0, 1.7), 2.0, sway=STILL)
    limbs += [face, snout, lamp, side]
    for j in range(4):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, -18.0 - S - 7.0 * j, 0.5, sway=STILL))
    limbs.append(K.hoop(f"Band{k}", face, a, -3.0 - S, 0.5))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith((f"Band{k}", f"Hoop{k}_"))], -3.0, -54.0, sway=STILL))
    for j in range(7):          # the frayed skirt: jaw and flank
        host, u = (face, 0.52 + 0.24 * j) if j < 2 else (side, 0.18 + 0.13 * (j - 2))
        p, q = K.along(host, u)[0], K.along(host, min(1.0, u + 0.10))[0]
        g = [q[i] - p[i] for i in range(3)]
        n = math.sqrt(sum(x * x for x in g))
        out = [math.cos(a), math.sin(a), 0.0]
        limbs.append(rib(f"Fray{k}_{j}", host["name"], [p, [p[i] + out[i] * 2.4 + g[i] / n * 1.0 for i in range(3)], [p[i] + out[i] * 4.6 + g[i] / n * 3.6 for i in range(3)]], (1.7, 0.6), 1.7, sway=FRAY))
    leaf = rib(f"Leaf{k}", f"Side{k}", [P(3.0, -47.0), P(4.0, -50.0), P(12.0, -53.0), P(16.0, -59.0), P(14.0, -64.0), P(15.6, -69.0), P(12.0, -75.0), P(9.0, -76.6), P(7.4, -82.0), P(2.6, -87.0), P(0.3, -92.0)], (2.0, 1.4), 1.9, sway=LEAF)          # with bites out of it
    limbs.append(leaf)
    for j in range(4):          # veins of the leaf
        z = -52.0 - 7.0 * j
        limbs.append(rib(f"Vein{k}_{j}", "Core", [P(0.0, z), P(5.4 - 0.6 * j, z - 2.6), P(10.0 - 1.4 * j, z - 6.4)], (1.0, 0.6), 1.8, sway=LEAF))
    for j, (elbow, wrist, spread) in enumerate((((21.0, -9.0), (27.0, 4.0), 1.0), ((21.0, -47.0), (31.0, -39.0), 0.2))):          # legs, and round pads on splayed toes
        host, u = (side, 0.10) if j == 0 else (side, 0.84)
        leg = rib(f"Stilt{k}_{j}", f"Side{k}", [K.along(host, u)[0], P((elbow[0] + 7.0) / 2, (elbow[1] + (-13.0, -42.0)[j]) / 2), P(*elbow), P((elbow[0] + wrist[0]) / 2 + 1.0, (elbow[1] + wrist[1]) / 2), P(*wrist)], (2.2, 1.6), 1.9, sway=dict(STEP, phase=3.1 * j))
        limbs.append(leg)
        for i in range(4):
            u = spread + (i - 1.5) * 0.62
            c, s = math.cos(u), math.sin(u)
            limbs.append(rib(f"Toe{k}_{j}{i}", f"Stilt{k}_{j}", [P(*wrist), P(wrist[0] + 4.0 * c, wrist[1] + 4.0 * s)] + [P(wrist[0] + 6.6 * c + 1.6 * math.cos(u + math.pi + q * 1.257), wrist[1] + 6.6 * s + 1.6 * math.sin(u + math.pi + q * 1.257)) for q in range(6)], (0.9, 1.4), 1.6, sway=dict(STEP, phase=3.1 * j)))
    prisms += K.plates(side, (0.34, 0.62), (0.6, 1.9, 4.0)) + K.plates(leaf, (0.34, 0.62), (0.6, 1.9, 3.8))
membranes += [K.web("Snout0", "Snout1", 2), K.web("Leaf0", "Leaf1", 3), K.web("Side0", "Side1", 3), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 19.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}", "Band{k}"] + [f"Hoop{{k}}_{j}" for j in range(4)] + [f"Vein{{k}}_{j}" for j in range(4)] + [f"Fray{{k}}_{j}" for j in range(7)] + [f"Toe{{k}}_{j}{i}" for j in range(2) for i in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "a leaf. Then the leaf walks.", grow=[("stream", "Leaf{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "dead leaves do not have edges like that.", grow=[("blade", "Leaf{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Side{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "flat, broad and stuck fast.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "frayed at every edge.", grow=[("thread", "Leaf{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Uroplatus",
    "premise": "You have been looking at it for some time.",
    "role": "predator",
    "symmetry": N,
    "lead": 19.6,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Leaf-tailed gecko (Uroplatus fimbriatus)", "kept": ["a tail like a bitten leaf", "a frayed skirt round jaw and flank", "round pads on splayed toes", "huge eyes"],
              "changed": ["no up: two faces the same", "a sting past the end of the leaf"], "vessel": "no hull wears a leaf"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 3.8, "speed_ease": 1.4, "feel": "Hold still against something. Then be somewhere else."},
}
