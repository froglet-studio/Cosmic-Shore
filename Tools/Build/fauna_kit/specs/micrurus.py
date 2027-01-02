"""The Micrurus: two coral snakes, tail to tail.

THE REAL ANIMAL (Micrurus fulvius): it is shy, and lives under leaves, and there is enough in it for five people. There is a rhyme for telling it from the snake that copies it, and the rhyme is only right in North America. When it is caught it hides its head under a coil and holds up the end of its tail instead, curled, as if that were the head, and pops.

THE HYPERSEA'S: N = 2. Two slender snakes lying in long bends with the tips of their tails at the heart, facing out, small blunt heads with a solid nose, and solid rings all the way along with open ones between.

PRISMS: 4 along the belly of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): slide. Hide the head. Hold up the tail.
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
    mid = lambda r: -9.0 - 6.0 * min(1.0, r / 22.0) + 12.0 * math.sin((r - 2.0) / 21.0)          # the bends it lies in
    wide = lambda r: 0.8 + 5.2 * min(1.0, r / 46.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6)] + [P(r, mid(r) + wide(r)) for r in (12.0, 24.0, 36.0, 48.0, 60.0, 72.0, 84.0, 96.0, 108.0, 120.0)] + [P(128.0, mid(126.0) + 7.4), P(137.0, mid(128.0) + 5.0), P(142.0, mid(128.0))], (1.8, 1.4), 7.0)          # a back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6)] + [P(r, mid(r) - wide(r)) for r in (12.0, 24.0, 36.0, 48.0, 60.0, 72.0, 84.0, 96.0, 108.0, 120.0)] + [P(128.0, mid(126.0) - 7.0), P(136.0, mid(128.0) - 5.0), K.along(top, 0.985)[0]], (1.8, 1.4), 7.0)          # a belly
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.93)[0]] + [P(130.0 + 1.5 * math.cos(q * 2 * math.pi / 6), mid(127.0) + 2.4 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (1.6, 1.6), 2.4, normal=out))
    for q in range(7):          # rings, solid, with open ones between
        t = 0.14 + 0.112 * q
        a = rib(f"Bar{k}_{q}", f"Fore{k}", [K.along(top, t)[0], K.along(low, t)[0]], (1.2, 1.2), 18.0, normal=out)
        b = rib(f"BarIn{k}_{q}", f"Fore{k}", [K.along(top, t + 0.058)[0], K.along(low, t + 0.058)[0]], (1.2, 1.2), 18.0, normal=out)
        limbs += [a, b]
        membranes.append(K.web(a, b, 2))
    c = rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.945)[0], K.along(top, 0.985)[0]], (1.2, 1.2), 9.0, normal=out)          # a black nose
    d = rib(f"CaseIn{k}", f"Hind{k}", [K.along(low, 0.935)[0], K.along(low, 0.985)[0]], (1.2, 1.2), 9.0, normal=out)
    limbs += [c, d]
    membranes.append(K.web(c, d, 2))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.985)[0], V(148.0, 1.0 * up, mid(128.0) - 1.0), V(154.0, 4.0 * up, mid(128.0) - 1.0)], (1.4, 0.6), 4.0, sway=WALK))          # a forked tongue
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "CaseIn{k}"] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(7)] + [f"Mask{{k}}_{i}" for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "hide the head.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 4.0)]),
    "Charge": K.form(limbs, N, "hold up the tail.", grow=[("blade", "Mask{k}_0", 0.6, (1.0, 0.0, -0.3), 4.0)], thorns=["Mask{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "enough for five.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "slide.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Micrurus",
    "premise": "Two coral snakes in rings, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Eastern coral snakes (Micrurus fulvius)", "kept": ["two slender snakes lying in long bends, tail tips at the heart, facing out", "solid rings all the way along with open ones between", "small blunt heads with a solid nose"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Slide. Hide the head. Hold up the tail."},
}
