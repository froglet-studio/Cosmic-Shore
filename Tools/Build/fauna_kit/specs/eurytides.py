"""The Eurytides: two zebra swallowtails, nose to nose.

THE REAL ANIMAL (Eurytides marcellus): white with black stripes, and a tail on each hind wing as long as the wing is, like a kite somebody has let go of. It lives where the pawpaw lives and nowhere else, because the caterpillar will eat nothing else, and the leaves are poisonous, which is the point. The caterpillars also eat one another, so the mother puts one egg on each leaf and flies on. The ones hatched in summer have longer tails than the ones hatched in spring.

THE HYPERSEA'S: N = 2. Two butterflies seen from above, wings spread, nose to nose at the heart: long pointed triangular front wings with solid stripes running down them from the front edge, small hind wings, and on each a very long straight tail.

PRISMS: 4 along one edge of each (8) + 1 near each head (2) + 1 sting = 11.
MOTION (science): let go of the string.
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
    P = K.domed(a, -20.0, 5.0, 3.0, droop=0, vane=0.45)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -20.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5, c + 4), P(12, c + 5), P(17, c + 20), P(21, c + 38), P(26, c + 53), P(35, c + 53), P(45, c + 40), P(53, c + 27), P(60, c + 31), P(72, c + 31), P(82, c + 25), P(100, c + 20), P(119, c + 17), P(119, c + 13), P(101, c + 13), P(90, c + 11), P(82, c + 7), P(74, c + 4), P(68.0, c)], (2.4, 1.6), 5.0)          # the edge of both wings: a long pointed front wing, a hind wing, and a tail like a sword
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5, c - 4), P(12, c - 5), P(17, c - 20), P(21, c - 38), P(26, c - 53), P(35, c - 53), P(45, c - 40), P(53, c - 27), P(60, c - 31), P(72, c - 31), P(82, c - 25), P(100, c - 20), P(119, c - 17), P(119, c - 13), P(101, c - 13), P(90, c - 11), P(82, c - 7), P(74, c - 4), K.along(top, 0.985)[0]], (2.4, 1.6), 5.0)          # the other side
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    trunk = rib(f"Core{k}", f"Fore{k}", [K.along(top, 0.03)[0], P(8.0, c + 1.6), P(30.0, c + 2.2), P(66.0, c + 0.6)], (1.6, 1.6), 9.0)          # the body, thin and solid
    trunk2 = rib(f"CoreIn{k}", f"Fore{k}", [K.along(top, 0.03)[0], P(8.0, c - 1.6), P(30.0, c - 2.2), P(66.0, c - 0.6)], (1.6, 1.6), 9.0)
    limbs += [trunk, trunk2]
    membranes.append(K.web(trunk, trunk2, 2))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        lead = lambda z: min((K.along(side, j / 160)[0] for j in range(8, 62)), key=lambda p: abs(abs(p[2] - c) - z))          # a place on the front edge, by how far out it is
        for q, (z0, z1, r1, z2, z3) in enumerate(((12.0, 17.0, 47.0, 10.0, 13.6), (25.0, 30.0, 45.0, 23.0, 26.6), (38.0, 43.0, 39.0, 36.0, 39.6))):          # solid stripes down the front wing
            x = rib(f"Bar{k}_{i}_{q}", f"{name}{k}", [lead(z0), P(r1, c + s * z2)], (1.3, 1.3), 9.0, normal=out)
            y = rib(f"BarIn{k}_{i}_{q}", f"{name}{k}", [lead(z1), P(r1, c + s * z3)], (1.3, 1.3), 9.0, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 2))
        limbs.append(rib(f"Vein{k}_{i}", f"{name}{k}", [min((K.along(side, j / 160)[0] for j in range(62, 90)), key=lambda p: abs(math.hypot(p[0], p[1]) - 53.0)), P(52.0, c + s * 15.0), P(48.0, c + s * 4.0)], (1.2, 1.2), 9.0, normal=out))          # the front edge of the hind wing
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.05)[0], P(7.0, c + s * 13.0), P(9.0, c + s * 22.0)], (0.9, 2.4), 5.0, normal=out, sway=WAG))          # a knobbed feeler
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes += [K.web(f"Fore{k}", f"Core{k}", 3, every=2.6), K.web(f"CoreIn{k}", f"Hind{k}", 3, every=2.6)]
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Core{k}", "CoreIn{k}", "Vein{k}_0", "Vein{k}_1"] + [f"{w}{{k}}_{i}_{q}" for w in ("Bar", "BarIn") for i in range(2) for q in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "let go of the string.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "one egg on each leaf.", grow=[("blade", "Mask{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "which is the point.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "longer in summer.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "thin": ["Fore", "Hind"],
    "species": "Eurytides",
    "premise": "Two zebra swallowtails, nose to nose.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Zebra swallowtails (Eurytides marcellus)", "kept": ["two butterflies from above with their wings spread, nose to nose at the heart", "long pointed front wings with solid stripes running down them", "small hind wings, each with a very long straight tail"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Let go of the string."},
}
