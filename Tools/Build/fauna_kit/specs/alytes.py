"""The Alytes: two midwife toads, back to back.

THE REAL ANIMAL (Alytes obstetricans): the father takes the eggs. She lays them in a string, he winds the string round and round his hind legs, and for a month he goes about his business wearing them, forty or fifty pale beads. On a dry night he walks to the pond and dips them. When they are ready he sits in the water and they hatch off him. He calls in the dark with one clear note, like a small bell.

THE HYPERSEA'S: N = 2. Two plump toads seen from above, rumps to the heart, facing out: a string of big round eggs wound in a heap about folded hind legs, short front legs turned in, two bulging eyes.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): he carries them.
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
    P = K.domed(a, -8.0, 30.0, 14.0, droop=0.6, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(10, c + 2.5), P(26, c + 4), P(38, c + 11), P(50, c + 18), P(62, c + 20), P(76, c + 18), P(86, c + 17), P(96, c + 15), P(104, c + 9), P(109.0, c)], (2.8, 1.8), 5.0)          # one edge: a round body and a blunt head in one piece
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(10, c - 2.5), P(26, c - 4), P(38, c - 11), P(50, c - 18), P(62, c - 20), P(76, c - 18), P(86, c - 17), P(96, c - 15), P(104, c - 9), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    for q, (r0, x0) in enumerate(((13.0, 11.0), (13.0, -11.0), (28.0, 16.0), (28.0, -16.0), (18.0, 25.0), (18.0, -25.0))):          # the string of eggs, wound about his legs
        side, name = (top, "Fore") if x0 > 0 else (low, "Hind")
        a0 = min((K.along(side, i / 80)[0] for i in range(1, 40)), key=lambda p: math.dist(p, P(r0, c + x0)))
        limbs.append(rib(f"Seed{k}_{q}", f"{name}{k}", [a0] + [P(r0 + 6.4 * math.cos(x), c + x0 + 6.4 * math.sin(x)) for x in [math.copysign(1.0, -x0) * math.pi / 2 + math.pi * 2 * j / 8 for j in range(9)]], (1.5, 1.5), 7.0, normal=out))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        limbs.append(rib(f"Ring{k}_{i}", f"{name}{k}", [K.along(side, 0.90)[0], P(99.0, c + s * 13.0), P(94.0, c + s * 8.0), P(89.0, c + s * 13.0), P(94.0, c + s * 17.0), P(99.0, c + s * 13.0)], (2.4, 2.4), 4.0, normal=out))          # a bulging eye
        x = rib(f"Stride{k}_{i}_0", f"{name}{k}", [K.along(side, 0.36)[0], P(60.0, c + s * 33.0), P(46.0, c + s * 38.0), P(28.0, c + s * 32.0)], (3.0, 2.2), 6.0, normal=out, sway=WALK)          # a folded hind leg
        y = rib(f"StrideIn{k}_{i}_0", f"{name}{k}", [K.along(side, 0.30)[0], P(52.0, c + s * 28.0), P(44.0, c + s * 31.0), P(28.0, c + s * 30.0)], (2.4, 1.8), 6.0, normal=out, sway=WALK)
        z = rib(f"Stride{k}_{i}_1", f"{name}{k}", [K.along(side, 0.72)[0], P(86.0, c + s * 30.0), P(98.0, c + s * 27.0)], (3.0, 2.0), 6.0, normal=out, sway=WALK)          # a short front leg, turned in
        limbs += [x, y, z]
        membranes.append(K.web(x, y, 2))
        for q, (leg, r2, z2, d) in enumerate(((x, 28.0, 32.0, -1.0), (z, 98.0, 27.0, 1.0))):
            for j in range(2):
                limbs.append(rib(f"Talon{k}_{i}_{q}_{j}", f"Stride{k}_{i}_{q}", [K.along(leg, 1.0)[0], P(r2 + d * (5.0 + j), c + s * (z2 + 5.0 - 7.0 * j))], (1.0, 0.8), 5.0, normal=out))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in [f"Seed{k}_{q}" for q in range(6)]:
        K.fill(outline, limbs, membranes, prisms, across=2, every=9.0)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=4.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Ring{k}_1"] + [f"Seed{{k}}_{q}" for q in range(6)] + [f"Talon{{k}}_{i}_{q}_{j}" for i in range(2) for q in range(2) for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "walks to the pond.", grow=[("stream", "Stride{k}_0_1", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "dips them.", grow=[("blade", "Stride{k}_1_1", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "he carries them.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "one clear note.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Alytes",
    "premise": "Two midwife toads, back to back.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Midwife toads (Alytes obstetricans)", "kept": ["two plump toads from above, rumps to the heart, facing out", "a string of big round eggs wound in a heap about folded hind legs", "two bulging eyes, short front legs turned in"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "He carries them."},
}
