"""The Coryphaena: two mahi-mahi, brow to brow.

THE REAL ANIMAL (Coryphaena hippurus): the bull has a forehead like the front of a van, and it grows out of a perfectly ordinary fish inside a few months, because everything about this animal is done in a hurry. It is a metre long at a year old and dead at four. It is gold and green and blue at once, and when it is landed the colours run through it in waves and go out.
THE HYPERSEA'S: N = 2. Two long fish facing, great flat foreheads side by side at the heart, one crest of a fin running the whole way from the brow to the tail, a body that does nothing but taper, and a deep forked sickle of a tail.

PRISMS: 4 along the belly of each (8) + 1 at the tail of each (2) + 1 sting = 11.
MOTION (science): race. Turn gold. Race.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(1.9, 7.0), P(3.6, 14.0), P(10.0, 18.0), P(22.0, 17.4), P(42.0, 14.0), P(64.0, 9.6), P(88.0, 5.0), P(112.0, 0.0), P(134.0, -4.0)], (2.6, 1.6), 5.0)          # a forehead like the front of a van, and a long taper
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(2.6, -9.0), P(5.0, -13.0), P(13.0, -16.0), P(28.0, -18.6), P(48.0, -19.0), P(70.0, -17.0), P(94.0, -12.6), P(116.0, -8.6), K.along(top, 0.985)[0]], (2.6, 1.6), 5.0)          # a mouth set low, a chin, a belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.26, 0.40, 0.54, 0.68), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.90,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.05)[0]] + [P(14.0 - 2.4 * math.cos(q * 2 * math.pi / 7), 1.0 + 2.4 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.4, 2.4), 2.6, normal=out))
    fin = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.17)[0], P(15.0, 28.0), P(28.0, 32.0), P(50.0, 27.0), P(74.0, 20.0), P(98.0, 12.0), P(120.0, 2.6)], (2.6, 1.0), 6.0, normal=out)          # one fin from the brow to the tail
    base = rib(f"Fringe{k}", f"Fore{k}", [K.along(top, 0.21)[0], P(24.0, 18.6), P(44.0, 15.0), P(66.0, 10.8), P(88.0, 6.4), P(106.0, 2.6), P(119.6, 1.8)], (1.4, 0.8), 6.0, normal=out)
    limbs += [fin, base]
    membranes.append(K.web(fin, base, 2))
    limbs.append(rib(f"Case{k}", f"Hind{k}", [K.along(low, 0.52)[0], P(74.0, -25.0), P(96.0, -19.0), P(118.0, -9.6)], (2.0, 0.8), 6.0, normal=out))          # the fin below
    TZ = -4.0
    for w, z0, z1 in (("Wake", 7.0, 30.0), ("Barb", -15.0, -38.0)):          # a forked tail
        edge = rib(f"{w}{k}", f"Fore{k}", [K.along(top, 0.94)[0], P(143.0, z0), P(162.0, z1)], (2.6, 1.0), 5.0, normal=out, sway=WAG)
        notch = rib(f"{w}In{k}", f"Fore{k}", [K.along(top, 0.985)[0], P(145.0, z0 * 0.6 + TZ * 0.4), P(160.0, z1 * 0.95 + TZ * 0.05)], (1.8, 0.8), 5.0, normal=out, sway=WAG)
        limbs += [edge, notch]
        membranes.append(K.web(edge, notch, 2))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Hind{k}", [K.along(low, 0.30)[0], V(30.0, 8.0 * up, -11.0), V(42.0, 17.0 * up, -16.0), V(54.0, 22.0 * up, -24.0)], (3.0, 0.8), 5.0, sway=WALK))          # a side fin
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Fringe{k}", "Case{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "a sickle for a tail.", grow=[("stream", "Wake{k}", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "a metre in a year.", grow=[("blade", "Mask{k}_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "gold, green and blue.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the front of a van.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Coryphaena",
    "premise": "Two mahi-mahi, brow to brow.",
    "role": "predator",
    "symmetry": N,
    "lead": 33.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Mahi-mahi (Coryphaena hippurus)", "kept": ["two long fish facing, great flat foreheads side by side", "one crest of a fin running from the brow to the tail", "a body that only tapers, and a deep forked sickle of a tail"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Race. Turn gold. Race."},
}
