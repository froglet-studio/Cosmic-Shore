"""The Abudefduf: two sergeant majors, back to back.

THE REAL ANIMAL (Abudefduf saxatilis): five bars on its side, and so a sergeant major. When the eggs are laid the male turns dark blue and guards them, a purple patch on a rock as big as a plate, and he will bite a diver a thousand times his weight. In a poor year he eats a few of them himself, and guards the rest just as hard.
THE HYPERSEA'S: N = 2. Two deep oval plates of fish with their tails to the heart, facing out, one watching each way, five solid bars from back to belly on a body otherwise open, a long low fin along the top that ends in a point, one like it below, a round eye and a small mouth.

PRISMS: 4 along the belly of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): this rock. My rock. Bite.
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
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(14.0, 0.0), P(26.0, 5.0), P(38.0, 16.0), P(52.0, 23.0), P(67.0, 22.0), P(81.0, 14.0), P(91.0, 4.0), P(97.0, -3.0)], (2.6, 1.8), 5.0)          # a tail stalk, a high back, a steep brow
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(14.0, -7.0), P(26.0, -14.0), P(39.0, -25.0), P(53.0, -31.0), P(68.0, -28.0), P(81.0, -19.0), P(91.0, -9.0), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # a belly as deep
    limbs += [top, low]
    prisms += K.plates(low, (0.38, 0.50, 0.62, 0.74), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.16,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.86)[0]] + [P(83.0 + 3.2 * math.cos(q * 2 * math.pi / 7), 1.0 + 3.2 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.4, 2.4), 2.6, normal=out))
    limbs.append(rib(f"Barb{k}", f"Hind{k}", [K.along(low, 0.97)[0], P(92.0, -5.0), P(88.0, -6.6)], (2.4, 1.0), 3.0, normal=out))          # a small mouth
    limbs.append(rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.64)[0], P(57.0, 30.0), P(43.0, 30.0), P(30.0, 25.0), P(17.0, 20.0), P(25.0, 11.0), K.along(top, 0.27)[0]], (2.2, 1.4), 7.0, normal=out))          # a low fin that ends in a point
    limbs.append(rib(f"Wake{k}", f"Hind{k}", [K.along(low, 0.42)[0], P(32.0, -34.0), P(16.0, -33.0), P(24.0, -20.0), K.along(low, 0.25)[0]], (2.2, 1.4), 7.0, normal=out))
    for q, (x, z, tt) in enumerate(((44.0, 28.6, 0.46), (30.0, 23.4, 0.36))):
        limbs.append(rib(f"Quill{k}_{q}", f"Fore{k}", [K.along(top, tt)[0], P(x, z)], (1.8, 0.8), 8.0, normal=out))
    for q, (t, u) in enumerate(((0.225, 0.215), (0.345, 0.335), (0.465, 0.455), (0.585, 0.575), (0.705, 0.695))):          # five bars, the only solid thing on it
        a = rib(f"Prop{k}_{q}_0", f"Fore{k}", [K.along(top, t)[0], K.along(low, u)[0]], (2.2, 2.2), 18.0, normal=out)
        b = rib(f"Prop{k}_{q}_1", f"Fore{k}", [K.along(top, t + 0.054)[0], K.along(low, u + 0.054)[0]], (2.2, 2.2), 18.0, normal=out)
        limbs += [a, b]
        membranes.append(K.web(a, b, 2))
    limbs.append(rib(f"Claw{k}_0", f"Fore{k}", [K.along(top, 0.08)[0], P(10.0, 9.0), P(3.0, 17.0), P(6.0, 4.0), K.along(top, 0.03)[0]], (2.4, 1.6), 5.0, normal=out, sway=WAG))          # the fork of the tail, folded in at the heart
    limbs.append(rib(f"Claw{k}_1", f"Hind{k}", [K.along(low, 0.08)[0], P(10.0, -15.0), P(3.6, -23.0), P(6.0, -10.0), K.along(low, 0.03)[0]], (2.4, 1.6), 5.0, normal=out, sway=WAG))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Hind{k}", [K.along(low, 0.78)[0], V(70.0, 9.0 * up, -9.0), V(58.0, 18.0 * up, -8.0)], (3.0, 1.0), 5.0, sway=WALK))          # a side fin
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Barb{k}"] + [f"Quill{{k}}_{q}" for q in range(2)] + [f"Prop{{k}}_{q}_{h}" for q in range(5) for h in range(2)] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "my rock.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "a thousand times his weight.", grow=[("blade", "Mask{k}_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a purple patch.", grow=[("prop", "Hind{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "five bars.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Abudefduf",
    "premise": "Two sergeant majors, back to back.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 31.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sergeant majors (Abudefduf saxatilis)", "kept": ["two deep oval plates of fish, tails to the heart, facing out", "five solid bars from back to belly on an open body", "a long low fin above that ends in a point, one like it below"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "This rock. My rock. Bite."},
}
