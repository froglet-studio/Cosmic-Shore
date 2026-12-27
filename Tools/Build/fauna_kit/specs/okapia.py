"""The Okapia: two okapis, tail to tail.

THE REAL ANIMAL (Okapia johnstoni): the giraffe's only living relative, and the last large animal of Africa that Europe learned of, in 1901. People of the Ituri forest had been digging pits for it all along. Its tongue is long enough to wash its own ears. The stripes are for the calf to follow through the dark.

THE HYPERSEA'S: N = 2. Two tall forest beasts standing with their tails to the heart, facing out, a back that slopes up to the shoulder, a long thick neck, a long face, two short horns, very large ears, and four long legs ringed with stripes from the haunch to the knee.

PRISMS: 4 along the belly of each (8) + 1 at the root of each haunch (2) + 1 sting = 11.
MOTION (science): listen. Wash the ears. Go.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 4.0), P(16.0, 6.0), P(32.0, 6.0), P(48.0, 9.0), P(60.0, 11.0), P(72.0, 17.0), P(84.0, 25.0), P(93.0, 28.0), P(102.0, 24.0), P(113.0, 15.0), P(124.0, 7.0), P(126.0, 1.0)], (2.8, 1.8), 5.0)          # a back sloping up, a long thick neck, a long face
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -12.0), P(16.0, -18.0), P(32.0, -20.0), P(48.0, -20.0), P(61.0, -16.0), P(73.0, -4.0), P(84.0, 7.0), P(94.0, 11.0), P(106.0, 6.0), P(118.0, 0.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # a belly, a throat, a jaw
    limbs += [top, low]
    a = rib(f"Crest{k}", f"Fore{k}", [K.along(top, t)[0] for t in (0.30, 0.47, 0.64, 0.81, 0.975)], (1.0, 1.0), 16.0, normal=out)          # the plain part, solid
    b = rib(f"CrestIn{k}", f"Hind{k}", [K.along(low, t)[0] for t in (0.34, 0.50, 0.66, 0.82, 0.975)], (1.0, 1.0), 16.0, normal=out)
    limbs += [a, b]
    membranes.append(K.web(a, b, 2))
    for q, (t, u) in enumerate(((0.09, 0.125), (0.205, 0.245))):          # bars down the haunch
        a = rib(f"Case{k}_{q}", f"Fore{k}", [K.along(top, t)[0], K.along(low, u)[0]], (1.0, 1.0), 18.0, normal=out)
        b = rib(f"CaseIn{k}_{q}", f"Fore{k}", [K.along(top, t + 0.045)[0], K.along(low, u + 0.045)[0]], (1.0, 1.0), 18.0, normal=out)
        limbs += [a, b]
        membranes.append(K.web(a, b, 2))
    prisms += K.plates(low, (0.30, 0.38, 0.46, 0.54), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.74)[0]] + [P(99.0 + 2.2 * math.cos(q * 2 * math.pi / 6), 18.0 + 2.2 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.0, 2.0), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.64)[0], V(82.0, 10.0 * up, 28.0), V(75.0, 16.0 * up, 31.0), V(73.0, 17.0 * up, 24.0), V(80.0, 11.0 * up, 18.0), K.along(top, 0.61)[0]], (2.8, 1.6), 4.0, sway=WALK))          # a very large ear
        limbs.append(rib(f"Tab{k}_{i}", f"Fore{k}", [K.along(top, 0.69)[0], V(95.0, 3.0 * up, 31.0), V(92.0, 4.0 * up, 34.4)], (2.2, 1.2), 3.0))          # a short horn
        limbs.append(rib(f"Stride{k}_{i}_1", f"Hind{k}", [K.along(low, 0.47)[0], V(62.0 + 5.0 * up, 9.0 * up, -30.0), V(60.0 + 5.0 * up, 10.0 * up, -48.0), V(60.0 + 5.0 * up, 10.0 * up, -72.0)], (8.0, 2.6), 9.0, sway=WALK))          # a long front leg
        a = rib(f"Stride{k}_{i}_0", f"Hind{k}", [K.along(low, 0.24)[0], V(27.0 + 5.0 * up, 9.0 * up, -28.0), V(18.0 + 5.0 * up, 10.0 * up, -46.0), V(18.0 + 5.0 * up, 10.0 * up, -72.0)], (2.4, 1.6), 13.0, sway=WALK)
        b = rib(f"Prop{k}_{i}_0", f"Hind{k}", [K.along(low, 0.09)[0], V(11.0 + 5.0 * up, 9.0 * up, -28.0), V(11.0 + 5.0 * up, 10.0 * up, -46.0), V(13.0 + 5.0 * up, 10.0 * up, -70.0)], (2.4, 1.6), 13.0, sway=WALK)          # a hind leg, front and back
        limbs += [a, b]
        for q, (t0, t1, u0, u1) in enumerate(((0.17, 0.25, 0.20, 0.30), (0.36, 0.45, 0.41, 0.50))):          # bars across it
            c = rib(f"Bar{k}_{i}_{q}", a["name"], [K.along(a, t0)[0], K.along(b, u0)[0]], (1.0, 1.0), 18.0, sway=WALK)
            d = rib(f"BarIn{k}_{i}_{q}", a["name"], [K.along(a, t1)[0], K.along(b, u1)[0]], (1.0, 1.0), 18.0, sway=WALK)
            limbs += [c, d]
            membranes.append(K.web(c, d, 2))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)] + [f"{w}{{k}}_{i}_{q}" for w in ("Bar", "BarIn") for i in range(2) for q in range(2)] + [f"{w}{{k}}_{q}" for w in ("Case", "CaseIn") for q in range(2)] + ["Crest{k}", "CrestIn{k}"]
FORMS = {
    "Time": K.form(limbs, N, "wash the ears.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "follow the stripes.", grow=[("blade", "Stride{k}_0_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "listen.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "go.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Okapia",
    "premise": "Two okapis, tail to tail.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 34.8,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Okapis (Okapia johnstoni)", "kept": ["two tall forest beasts standing, tails to the heart, facing out", "a back sloping up to a long thick neck, a long face, short horns, very large ears", "four long legs ringed with stripes from the haunch down"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Listen. Wash the ears. Go."},
}
