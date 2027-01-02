"""The Chromobotia: two clown loaches, tail to tail.

THE REAL ANIMAL (Chromobotia macracanthus): three black bars on gold, and four pairs of whiskers. It clicks when it is pleased. It sleeps lying on its side at the bottom like a dead fish, and frightens everyone who has not owned one before. Under each eye it keeps a folding knife, and cannot always fold it back.

THE HYPERSEA'S: N = 2. Two long high-backed fish with flat bellies, their forked tails at the heart, facing out, three broad solid bars on a body otherwise open, the front one straight through the eye, a small fin on the back, and whiskers hanging from a down-turned mouth.

PRISMS: 4 along the belly of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): click. Lie down. Get up again.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(10.0, 0.0), P(22.0, 6.0), P(38.0, 13.0), P(54.0, 19.0), P(70.0, 22.0), P(86.0, 20.0), P(100.0, 12.0), P(112.0, 1.0), P(120.0, -10.0)], (2.8, 1.8), 5.0)          # a high arched back, a long sloping face
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(10.0, -6.0), P(22.0, -11.0), P(38.0, -14.0), P(54.0, -16.0), P(70.0, -17.0), P(86.0, -17.0), P(100.0, -17.0), P(112.0, -16.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # a flat belly
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.80)[0]] + [P(98.0 + 2.4 * math.cos(q * 2 * math.pi / 6), 5.0 + 2.4 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Tendril{k}_0", f"Fore{k}", [K.along(top, 0.08)[0], P(10.0, 9.0), P(3.0, 17.0), P(6.0, 4.0), K.along(top, 0.03)[0]], (2.4, 1.6), 5.0, normal=out, sway=WAG))          # the tail, folded in at the heart
    limbs.append(rib(f"Tendril{k}_1", f"Hind{k}", [K.along(low, 0.08)[0], P(10.0, -15.0), P(3.6, -23.0), P(6.0, -10.0), K.along(low, 0.03)[0]], (2.4, 1.6), 5.0, normal=out, sway=WAG))
    for q, (t, u, w) in enumerate(((0.21, 0.20, 0.10), (0.46, 0.45, 0.12), (0.755, 0.76, 0.08))):          # three broad bars, the only solid thing on it
        a = rib(f"Case{k}_{q}", f"Fore{k}", [K.along(top, t)[0], K.along(low, u)[0]], (1.4, 1.4), 18.0, normal=out)
        b = rib(f"CaseIn{k}_{q}", f"Fore{k}", [K.along(top, t + w)[0], K.along(low, u + w)[0]], (1.4, 1.4), 18.0, normal=out)
        limbs += [a, b]
        membranes.append(K.web(a, b, 2))
    a = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.44)[0], P(50.0, 28.0), P(58.0, 31.0), P(66.0, 28.0), K.along(top, 0.60)[0]], (2.4, 1.4), 5.0, normal=out, sway=WAG)          # a small fin on the back
    limbs += [a, rib(f"CrestIn{k}", f"Fore{k}", [K.along(top, 0.52)[0], P(59.0, 27.0)], (1.4, 1.0), 6.0, normal=out, sway=WAG)]
    limbs.append(rib(f"Wisp{k}", f"Hind{k}", [K.along(low, 0.36)[0], P(38.0, -24.0), P(48.0, -25.0), K.along(low, 0.45)[0]], (2.0, 1.4), 5.0, normal=out, sway=WAG))          # one below
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Hind{k}", [K.along(low, 0.70)[0], V(80.0, 10.0 * up, -22.0), V(70.0, 16.0 * up, -25.0), V(74.0, 14.0 * up, -18.0), V(83.0, 7.0 * up, -15.0)], (2.4, 1.4), 5.0, sway=WALK))          # a breast fin
        for q, (r, z) in enumerate(((126.0, -21.0), (118.0, -27.0))):
            limbs.append(rib(f"Barb{k}_{i}_{q}", f"Fore{k}", [K.along(top, 0.985)[0], V(122.0 - 3.0 * q, 3.0 * up, -15.0), V(r, 7.0 * up, z), V(r + 1.0, 9.0 * up, z - 4.0)], (1.4, 0.6), 4.0, sway=WALK))          # whiskers
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{q}" for w in ("Case", "CaseIn") for q in range(3)] + [f"Barb{{k}}_{i}_{q}" for i in range(2) for q in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "a knife under the eye.", grow=[("stream", "Crest{k}", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "click.", grow=[("blade", "Mask{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "lie down.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "get up again.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Chromobotia",
    "premise": "Two clown loaches in three broad bars, tail to tail.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 33.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Clown loaches (Chromobotia macracanthus)", "kept": ["two long high-backed fish with flat bellies, tails to the heart, facing out", "three broad solid bars on an open body, the front one through the eye", "whiskers hanging from a down-turned mouth"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Click. Lie down. Get up again."},
}
