"""The Laticauda: two sea kraits, nose to nose.

THE REAL ANIMAL (Laticauda colubrina): a snake with a flat tail like an oar, in blue and black hoops, like a sock. It hunts eels in the reef and then has to come out on the beach to digest them, to drink, and to change its skin, because it has never quite made up its mind about the sea. Its venom would do for ten people. It has almost never bitten one; children in Fiji pick it up. The tail is marked like a second head, so that anything creeping up behind thinks it is being watched, and it is.

THE HYPERSEA'S: N = 2. Two long snakes swimming in waves, nose to nose at the heart: solid hoops all the way down with clear gaps between them, a small blunt head, and at the far end a tail that is a solid oar.

PRISMS: 4 along one edge of each (8) + 1 near each head (2) + 1 sting = 11.
MOTION (science): a wave goes down it, and out at the oar.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = K.domed(a, -20.0, 22.0, 9.0, droop=0.0, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -20.0          # the line it swims about
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 5.8), P(10.0, c + 10.9), P(17.0, c + 15.7), P(24.0, c + 19.7), P(31.0, c + 19.7), P(38.0, c + 17.4), P(45.0, c + 13.1), P(52.0, c + 7.5), P(59.0, c + 1.6), P(66.0, c + -3.8), P(73.0, c + -7.9), P(80.0, c + -9.9), P(87.0, c + -9.5), P(94.0, c + -8.9), P(101.0, c + 2.1), P(108.0, c + 9.3), P(115.0, c + 12.3), P(119.0, c + 5.1)], (2.6, 1.8), 5.0)          # one edge of a swimming snake: a blunt head, a long body in waves, an oar
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c + -4.2), P(10.0, c + -1.9), P(17.0, c + 7.7), P(24.0, c + 9.7), P(31.0, c + 9.7), P(38.0, c + 7.4), P(45.0, c + 3.1), P(52.0, c + -2.5), P(59.0, c + -8.4), P(66.0, c + -13.8), P(73.0, c + -17.9), P(80.0, c + -19.9), P(87.0, c + -19.5), P(94.0, c + -14.9), P(101.0, c + -16.7), P(108.0, c + -12.7), P(115.0, c + -3.7), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    for q, (r0, r1) in enumerate(((17.0, 22.0), (29.0, 34.0), (41.0, 46.0), (53.0, 58.0), (65.0, 70.0), (77.0, 82.0), (89.0, 93.0), (100.0, 113.0))):          # solid hoops, and last an oar
        u = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0))), (1.2, 1.2), 9.0, normal=out)
        v = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1))), (1.2, 1.2), 9.0, normal=out)
        limbs += [u, v]
        membranes.append(K.web(u, v, 2))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - 12.0)), P(9.0, c + 2.0 + s * 2.6), P(14.0, c + 3.0 + s * 2.4)], (1.4, 1.4), 4.0, normal=out))          # an eye
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(8)]
FORMS = {
    "Time": K.form(limbs, N, "hoops, like a sock.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "an oar for a tail.", grow=[("blade", "Mask{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "cannot decide about the sea.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a second head.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Laticauda",
    "premise": "Two sea kraits, nose to nose.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Banded sea kraits (Laticauda colubrina)", "kept": ["two long snakes swimming in waves, nose to nose at the heart", "solid hoops all the way down with clear gaps between them", "a small blunt head, and a tail flattened into a solid oar"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "A wave goes down it, and out at the oar."},
}
