"""The Heliconius: two zebra longwings, tail to tail.

THE REAL ANIMAL (Heliconius charithonia): it eats pollen, which no other butterflies know how to do, and because of that it lives for months instead of weeks, and has a larger brain, and uses it. It learns a round of flowers and flies it every day at the same hour. Every evening it goes home to the same twig, where about sixty others are already hanging, and the oldest ones get the best places, and shove.

THE HYPERSEA'S: N = 2. Two butterflies with very long narrow wings spread, tails to the heart, facing out, two solid stripes along each front wing and one broad one across each short back wing, a thin body and long fine feelers.

PRISMS: 4 along the edge of one wing of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): the round. The twig. Shove.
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
    P = K.domed(a, -20.0, 4.0, 3.0, droop=0, vane=0.45)          # drawn from above, then lifted: a domed back, wings held in a V
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    c = -20.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(9.0, c + 10.0), P(8.0, c + 20.0), P(14.0, c + 30.0), P(24.0, c + 33.0), P(34.0, c + 26.0), P(40.0, c + 30.0), P(52.0, c + 42.0), P(66.0, c + 52.0), P(80.0, c + 54.0), P(84.0, c + 47.0), P(77.0, c + 28.0), P(62.0, c + 5.0), P(70.0, c + 3.6), P(76.0, c + 3.6), P(80.0, c)], (2.6, 1.8), 5.0)          # the edge of two wings, and half a head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(9.0, c - 10.0), P(8.0, c - 20.0), P(14.0, c - 30.0), P(24.0, c - 33.0), P(34.0, c - 26.0), P(40.0, c - 30.0), P(52.0, c - 42.0), P(66.0, c - 52.0), P(80.0, c - 54.0), P(84.0, c - 47.0), P(76.0, c - 28.0), P(62.0, c - 5.0), P(70.0, c - 3.6), P(76.0, c - 3.6), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # and the other two
    limbs += [top, low]
    prisms += K.plates(low, (0.16, 0.22, 0.28, 0.34), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    a = rib(f"Core{k}", f"Fore{k}", [K.along(top, 0.02)[0], P(24.0, c + 2.0), P(58.0, c + 3.0)], (1.4, 1.4), 9.0, normal=out)          # a thin solid body
    b = rib(f"CoreIn{k}", f"Hind{k}", [K.along(low, 0.02)[0], P(24.0, c - 2.0), P(58.0, c - 3.0)], (1.4, 1.4), 9.0, normal=out)
    limbs += [a, b]
    membranes.append(K.web(a, b, 3, every=4.0))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        for q, (t, one, two) in enumerate(((0.855, ((58.0, 13.0), (67.0, 29.0), (76.0, 46.0)), ((54.0, 13.0), (61.0, 29.0), (70.0, 47.0))),          # two solid stripes along the front wing
                                           (0.865, ((49.0, 12.0), (54.0, 26.0), (62.0, 41.0)), ((44.0, 12.0), (47.0, 25.0), (55.0, 38.0))),
                                           (0.05, ((32.0, 11.0), (26.0, 28.0)), ((25.0, 11.0), (18.0, 27.0))))):          # and one broad one across the back wing
            x = rib(f"Bar{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0]] + [P(r, c + s * z) for r, z in one], (1.3, 1.3), 12.0, normal=out)
            y = rib(f"BarIn{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0]] + [P(r, c + s * z) for r, z in two], (1.3, 1.3), 12.0, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 3, every=4.0))
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.975)[0], P(98.0, c + s * 10.0), P(110.0, c + s * 16.0)], (1.2, 2.4), 6.0, normal=out, sway=WAG))          # a long fine feeler with a knob
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Core{k}", 3, every=4.0))
    membranes.append(K.web(f"CoreIn{k}", f"Hind{k}", 3, every=4.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Core{k}", "CoreIn{k}"] + [f"{w}{{k}}_{i}_{q}" for w in ("Bar", "BarIn") for i in range(2) for q in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "pollen.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "the round.", grow=[("blade", "Mask{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "the same twig.", grow=[("prop", "Hind{k}", 0.25, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "shove.", grow=[("thread", "Fore{k}", 0.55, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "thin": ["Fore", "Hind"],
    "species": "Heliconius",
    "premise": "Two zebra longwings, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Zebra longwing butterflies (Heliconius charithonia)", "kept": ["two butterflies with very long narrow wings spread, tails to the heart, facing out", "solid stripes along each front wing, one broad one across each back wing", "a thin body and long fine feelers"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "The round. The twig. Shove."},
}
