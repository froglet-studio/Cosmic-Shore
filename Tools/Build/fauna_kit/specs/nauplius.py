"""The Nauplius: two of them, tail to tail.

THE REAL ANIMAL (the nauplius larva of a barnacle, Semibalanus balanoides): what a barnacle is before it is a barnacle. It has a shield with a horn at each front corner, one eye, and three pairs of legs that are all rowing legs, feathered with hairs, and it swims in jerks near the top of the sea for weeks. Then it finds a rock, glues its head to it, builds a house and never moves again. Shrimps, copepods and barnacles all begin as this same child, which is how anyone found out that a barnacle is a cousin of a shrimp and not of a limpet.

THE HYPERSEA'S: N = 2. Two shields seen from above, points to the heart, facing out: a solid horn at each front corner, one solid eye in the middle, three pairs of rowing legs with long hairs, and a long tail spine.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): row, in jerks.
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
    P = K.domed(a, -8.0, 30.0, 12.0, droop=0.6, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5, c + 2), P(14, c + 5), P(28, c + 10), P(44, c + 18), P(62, c + 24), P(78, c + 25), P(90, c + 21), P(99, c + 13), P(104, c + 5), P(105.0, c)], (2.8, 1.8), 5.0)          # one edge: a shield, broad in front, pointed behind
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5, c - 2), P(14, c - 5), P(28, c - 10), P(44, c - 18), P(62, c - 24), P(78, c - 25), P(90, c - 21), P(99, c - 13), P(104, c - 5), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    a0 = K.along(top, 0.985)[0]
    e0 = rib(f"Ring{k}", f"Fore{k}", [a0, P(96.0, c + 1.0), P(88.0, c + 5.0), P(81.0, c + 3.5), P(79.0, c)], (1.4, 1.2), 5.0, normal=out)          # the one eye, solid
    e1 = rib(f"RingIn{k}", f"Fore{k}", [a0, P(96.0, c - 1.0), P(88.0, c - 5.0), P(81.0, c - 3.5), P(79.0, c)], (1.4, 1.2), 5.0, normal=out)
    limbs += [e0, e1]
    membranes.append(K.web(e0, e1, 3))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        h0 = rib(f"Horn{k}_{i}", f"{name}{k}", [K.along(side, 0.93)[0], P(108.0, c + s * 21.0), P(116.0, c + s * 33.0)], (1.8, 0.8), 5.0, normal=out)          # the horn at the corner, solid
        h1 = rib(f"HornIn{k}_{i}", f"{name}{k}", [K.along(side, 0.84)[0], P(98.0, c + s * 27.0), P(115.0, c + s * 33.5)], (1.8, 0.8), 5.0, normal=out)
        limbs += [h0, h1]
        membranes.append(K.web(h0, h1, 3))
        for q, (t, r1, z1, r2, z2) in enumerate(((0.76, 86.0, 32.0, 92.0, 38.0), (0.60, 62.0, 32.0, 62.0, 38.0), (0.44, 42.0, 29.0, 36.0, 37.5))):          # three pairs of rowing legs
            g = rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r1, c + s * z1), P(r2, c + s * z2)], (3.2, 1.6), 6.0, normal=out, sway=WALK)
            limbs.append(g)
            for j, dr in enumerate((-9.0, -3.0, 4.0)):          # their hairs
                limbs.append(rib(f"Quill{k}_{i}_{q}_{j}", f"Stride{k}_{i}_{q}", [K.along(g, 0.95 - 0.12 * (2 - j))[0], P(r2 + dr * 0.6 - 2.0, c + s * (z2 + 0.5)), P(r2 + dr - 5.0, c + s * (z2 + (0.0 if j == 0 else 1.5)))], (0.8, 0.4), 5.0, normal=out))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}", "RingIn{k}"] + [f"{w}{{k}}_{i}" for w in ("Horn", "HornIn") for i in range(2)] + [f"Quill{{k}}_{i}_{q}_{j}" for i in range(2) for q in range(3) for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "rows, in jerks.", grow=[("stream", "Stride{k}_0_1", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "looks for a rock.", grow=[("blade", "Stride{k}_1_0", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "glues down its head.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "child of many families.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Nauplius",
    "premise": "Two barnacle larvae, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Barnacle larvae (Semibalanus balanoides, the nauplius)", "kept": ["two shields from above, points to the heart, facing out", "a solid horn at each front corner, one solid eye in the middle", "three pairs of rowing legs with long hairs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Row, in jerks."},
}
