"""The Chalcosoma: the Atlas beetle, three horns and an opinion.

THE REAL ANIMAL (Chalcosoma atlas): the males fight for the tree, and win by getting a horn under the other one and tipping it off. It can lift hundreds of times its weight.
THE HYPERSEA'S: N = 2, seen from above. Two long curved horns sweep forward from its shoulders round a third one on its nose; a smooth round shell split down the middle; six hooked legs.

PRISMS: 5 down the wing case a side (10) + 1 sting = 11.
MOTION (science): it walks slowly and arrives everywhere horn first.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 86.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -57.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 3.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 26.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cape = rib(f"Cape{k}", None, [P(1.6, 24.4), P(6.0, 21.0), P(14.0, 14.0), P(20.0, 4.0), P(20.6, -5.0), P(16.0, -11.0), P(0.3, -12.0)], (2.4, 2.1), 1.9)          # the great shoulder shield
    horn = rib(f"Horn{k}", f"Cape{k}", [K.along(cape, 0.34)[0], P(19.0, 21.0), P(25.0, 31.0), P(24.6, 42.0), P(16.0, 52.0)], (10.0, 0.9), 2.1, normal=[1.0, 0.0, 0.0])          # one from each shoulder, sweeping round to the front
    face = rib(f"Face{k}", None, [P(1.6, 24.4), P(6.4, 26.0), P(6.0, 31.0), P(3.0, 34.0), P(2.4, 41.0), P(1.6, 47.0), P(0.3, 51.0)], (2.1, 1.0), 1.7)          # and one on its nose
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.14)[0]] + [P(*q) for q in loop(8.0, 28.4, 1.4, 1.6, 7)], (1.3, 1.3), 0.9)
    case = rib(f"Side{k}", f"Cape{k}", [K.along(cape, 0.76)[0], P(21.0, -16.0), P(23.0, -28.0), P(21.0, -43.0), P(14.0, -54.0), P(5.0, -59.0), P(0.3, -60.0)], (2.4, 2.0), 2.0)
    limbs += [cape, horn, face, lamp, case]
    for j in range(3):          # hoops only where the shell is deepest
        limbs.append(K.hoop(f"Hoop{k}_{j}", case, a, (-20.0, -34.0, -48.0)[j] - S, 0.60, (1.3, 1.3), 3.0))
    limbs.append(K.hoop(f"Hoop{k}_3", cape, a, 2.0 - S, 0.55, (1.3, 1.3), 3.0))
    for j in range(2):          # fine lines down each wing case, curving with it
        w = 0.36 + 0.32 * j
        limbs.append(rib(f"Line{k}_{j}", f"Cape{k}", [K.along(cape, 0.93 - 0.05 * j)[0], P(21.0 * w, -18.0), P(23.0 * w, -30.0), P(20.0 * w, -45.0), P(8.0 * w, -57.0)], (0.9, 0.7), 3.0))
    limbs.append(rib(f"Seam{k}", "Core", [[0, 0, -13.0 - S], P(1.2, -20.0), P(1.2, -40.0), P(0.3, -59.0)], (0.9, 0.9), 3.0))          # the split down the middle
    for j, (host, t, pts) in enumerate(((cape, 0.46, ((31.0, 1.0), (40.0, 5.0), (51.0, 8.0))), (case, 0.14, ((33.0, -20.0), (42.0, -22.0), (54.0, -19.0))), (case, 0.42, ((31.0, -42.0), (38.0, -54.0), (45.0, -68.0))))):
        q = K.along(host, t)[0]
        leg = rib(f"Stride{k}_{j}", host["name"], [q, *(P(*p) for p in pts)], (2.8, 1.4), 2.2, sway=WALK)
        limbs.append(leg)
        r2, z2 = pts[-1]
        s = (1, 0.2, -1)[j]
        for i in range(2):
            limbs.append(rib(f"Claw{k}_{j}_{i}", f"Stride{k}_{j}", [K.along(leg, 0.98)[0], P(r2 + 2.0 + 1.6 * i, z2 + s * 1.6 + 1.4 * (0.5 - i)), P(r2 + 4.4 - 1.0 * i, z2 + s * 4.0 + 3.0 * (0.5 - i))], (1.2, 0.5), 1.6, sway=WALK))
    prisms += K.plates(case, (0.18, 0.32, 0.46, 0.60, 0.74), (0.5, 2.0, 4.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Cape0", "Cape1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 33.6, 5.0))
SKIN = ["Lamp{k}", "Seam{k}"] + [f"Hoop{{k}}_{j}" for j in range(4)] + [f"Line{{k}}_{j}" for j in range(2)] + [f"Claw{{k}}_{j}_{i}" for j in range(3) for i in range(2)]

K.stout_all(["Stride#_#", "Horn#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it is under you already. Now it lifts.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "three horns. You may pick.", grow=[("blade", "Horn{k}", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Lamp{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it carries the tree it lives in, to be sure of it.", grow=[("prop", "Horn{k}", 0.6, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "the horns got here. The argument is on its way.", grow=[("thread", "Horn{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Chalcosoma",
    "premise": "It has never lost an argument it could get a horn under.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 26.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Atlas beetle (Chalcosoma atlas)", "kept": ["two long horns from its shoulders and one on its nose", "a smooth round shell split down the middle", "hooked feet"],
              "changed": ["no up: two faces the same", "a sting on the end of the tail"], "vessel": "no hull is a pitchfork"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Get under it, then up."},
}
