"""The Arsinoitherium: two beasts with two horns side by side, back to back.

THE REAL ANIMAL (Arsinoitherium zitteli): it looks like a rhinoceros and is nearer to an elephant. The two horns on its nose are bone, as tall as a child and hollow, and they grew from the whole of its face. It is named after Queen Arsinoe, whose palace stood near the place where the first one was dug up. Nothing like it came before and nothing came after.

THE HYPERSEA'S: N = 2. Two heavy beasts standing on four pillars with their tails to the heart, facing out, a low head, and on it two enormous horns side by side, leaning forward and apart in a V, with two little knobs behind.

PRISMS: 4 along the belly of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): lower them. That is usually enough.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 9.0), P(16.0, 17.0), P(32.0, 18.0), P(50.0, 16.0), P(64.0, 17.0), P(78.0, 11.0), P(92.0, 7.0), P(108.0, 1.0), P(124.0, -7.0), P(137.0, -15.0), P(139.0, -23.0)], (3.0, 2.0), 5.0)          # a rump, a long back, a hump, a long sloping face
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -11.0), P(16.0, -18.0), P(32.0, -22.0), P(50.0, -21.0), P(64.0, -17.0), P(78.0, -13.0), P(92.0, -17.0), P(106.0, -23.0), P(122.0, -27.0), K.along(top, 0.985)[0]], (3.0, 2.0), 5.0)          # a belly, a jaw
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.30, 0.38, 0.46, 0.54), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.61)[0]] + [P(92.0 + 2.4 * math.cos(q * 2 * math.pi / 6), -2.0 + 2.4 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.0, 2.0), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        a = rib(f"Crest{k}_{i}", f"Fore{k}", [K.along(top, 0.60)[0], V(95.0, 5.0 * up, 14.0), V(104.0, 9.0 * up, 23.0), V(114.0, 14.0 * up, 30.0), V(126.0, 20.0 * up, 34.0)], (3.2, 1.6), 6.0)          # a horn as tall as a child
        b = rib(f"CrestIn{k}_{i}", f"Fore{k}", [K.along(top, 0.83)[0], V(120.0, 5.0 * up, 5.0), V(123.0, 9.0 * up, 15.0), V(125.0, 14.0 * up, 25.0), V(126.6, 20.0 * up, 33.4)], (3.2, 1.6), 6.0)
        limbs += [a, b]
        membranes.append(K.web(a, b, 2))
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.50)[0], V(75.0, 9.0 * up, 17.0), V(70.0, 13.0 * up, 23.0), V(70.0, 13.0 * up, 15.0), V(76.0, 9.0 * up, 10.0)], (2.6, 1.6), 5.0, sway=WALK))          # an ear
        for q, (t, r0) in enumerate(((0.17, 15.0), (0.58, 62.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"Hind{k}", [K.along(low, t)[0], V(r0 + 3.0 + 4.0 * up, 10.0 * up, -28.0), V(r0 + 4.0 * up, 11.0 * up, -43.0), V(r0 + 4.0 * up, 11.0 * up, -58.0), V(r0 + 7.0 + 4.0 * up, 11.0 * up, -60.0)], (8.0, 6.0), 7.0, sway=WALK))          # a pillar
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "lower them.", grow=[("stream", "Crest{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "no rhinoceros.", grow=[("blade", "Stride{k}_0_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "hollow, all through.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "usually enough.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Arsinoitherium",
    "premise": "Two beasts with two horns side by side, back to back.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 34.6,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Arsinoitherium (Arsinoitherium zitteli)", "kept": ["two heavy beasts standing on four pillars, tails to the heart, facing out", "a long low head", "two enormous horns side by side on the nose, leaning forward and apart"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Lower them. That is usually enough."},
}
