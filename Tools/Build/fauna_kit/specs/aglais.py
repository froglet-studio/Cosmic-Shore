"""The Aglais: two peacock butterflies, tail to tail.

THE REAL ANIMAL (Aglais io): shut, it is a dead leaf. If a mouse finds it in the dark it does not fly, because it is too cold to; it snaps its wings open, and there is a face, with four eyes, and it hisses. It does this by rubbing two veins together. The mouse goes and finds something else. It spends the whole winter like that, in a shed, being a leaf, and then a face, and then a leaf.

THE HYPERSEA'S: N = 2. Two butterflies with their wings spread flat, tails to the heart, facing out, a great solid round eye in a ring on every wing, a solid patch on each leading edge, a scalloped outline, a solid furred body and two knobbed feelers.

PRISMS: 4 along the edge of one wing of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): leaf. Face. Leaf.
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
    P = K.domed(a, -20.0, 5.0, 3.0, droop=0, vane=0.45)          # drawn from above, then lifted: a domed back, wings held in a V
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    c = -20.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, c + 14.0), P(7.0, c + 27.0), P(14.0, c + 37.0), P(18.0, c + 36.0), P(26.0, c + 43.0), P(37.0, c + 42.0), P(43.0, c + 35.0), P(47.0, c + 46.0), P(56.0, c + 47.0), P(63.0, c + 54.0), P(75.0, c + 54.0), P(76.0, c + 40.0), P(72.0, c + 24.0), P(64.0, c + 7.0), P(70.0, c + 5.0), P(77.0, c + 4.6), P(81.0, c)], (2.6, 1.8), 5.0)          # the edge of two wings, and half a head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, c - 14.0), P(7.0, c - 27.0), P(14.0, c - 37.0), P(18.0, c - 36.0), P(26.0, c - 43.0), P(37.0, c - 42.0), P(43.0, c - 35.0), P(47.0, c - 46.0), P(56.0, c - 47.0), P(63.0, c - 54.0), P(75.0, c - 54.0), P(76.0, c - 40.0), P(72.0, c - 24.0), P(64.0, c - 7.0), P(70.0, c - 5.0), P(77.0, c - 4.6), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # and the other two
    limbs += [top, low]
    prisms += K.plates(low, (0.20, 0.27, 0.34, 0.41), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.93)[0], K.along(low, 0.935)[0]], (1.8, 1.8), 6.0, normal=out))          # the neck
    a = rib(f"Core{k}", f"Fore{k}", [K.along(top, 0.02)[0]] + [P(r, c + w) for r, w in ((14.0, 2.4), (28.0, 3.6), (42.0, 3.0), (50.0, 4.4), (60.0, 4.4))], (1.4, 1.4), 9.0, normal=out)          # a solid furred body
    b = rib(f"CoreIn{k}", f"Hind{k}", [K.along(low, 0.02)[0]] + [P(r, c - w) for r, w in ((14.0, 2.4), (28.0, 3.6), (42.0, 3.0), (50.0, 4.4), (60.0, 4.4))], (1.4, 1.4), 9.0, normal=out)
    limbs += [a, b]
    membranes.append(K.web(a, b, 3, every=4.0))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        for q, (r0, z0, w, t) in enumerate(((23.0, 29.0, 7.6, 0.17), (64.0, 42.0, 6.8, 0.535))):          # an eye on each wing, solid, and its ring
            u = K.along(side, t)[0]
            run = [math.pi * j / 4 for j in range(5)]
            x = rib(f"Spot{k}_{i}_{q}", f"{name}{k}", [u] + [P(r0 + w * math.sin(v), c + s * (z0 + w * math.cos(v))) for v in run], (1.2, 1.2), 5.0, normal=out)
            y = rib(f"SpotIn{k}_{i}_{q}", f"{name}{k}", [u] + [P(r0 - w * math.sin(v), c + s * (z0 + w * math.cos(v))) for v in run], (1.2, 1.2), 5.0, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 3, every=4.0))
        limbs.append(rib(f"Ring{k}_{i}", f"{name}{k}", [K.along(side, 0.08)[0], P(13.0, c + s * 21.0), P(22.0, c + s * 16.6), P(33.0, c + s * 19.0), P(37.0, c + s * 28.0), P(36.0, c + s * 36.0)], (1.4, 1.4), 7.0, normal=out))          # the pale ring round the lower eye
        for q, (t0, t1, d) in enumerate(((0.735, 0.79, 10.0),)):          # a solid patch on the leading edge
            x = rib(f"Bar{k}_{i}_{q}", f"{name}{k}", [K.along(side, t0)[0], [K.along(side, t0)[0][j] + (P(-d, 0.0)[j] - P(0.0, 0.0)[j]) for j in range(3)]], (1.2, 1.2), 7.0, normal=out)
            y = rib(f"BarIn{k}_{i}_{q}", f"{name}{k}", [K.along(side, t1)[0], [K.along(side, t1)[0][j] + (P(-d, 0.0)[j] - P(0.0, 0.0)[j]) for j in range(3)]], (1.2, 1.2), 7.0, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 2, every=4.0))
        limbs.append(rib(f"Vein{k}_{i}", f"{name}{k}", [K.along(side, 0.42)[0], P(47.0, c + s * 20.0), P(50.0, c + s * 5.0)], (1.6, 1.6), 9.0, normal=out))          # where the front wing lies over the back one
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.975)[0], P(90.0, c + s * 9.0), P(101.0, c + s * 17.0), P(105.0, c + s * 20.0)], (1.2, 2.6), 6.0, normal=out, sway=WAG))          # a feeler with a knob on the end
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Core{k}", 3, every=4.0))
    membranes.append(K.web(f"CoreIn{k}", f"Hind{k}", 3, every=4.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Core{k}", "CoreIn{k}"] + [f"{w}{{k}}_{i}_{q}" for w in ("Spot", "SpotIn") for i in range(2) for q in range(2)] + [f"{w}{{k}}_{i}_0" for w in ("Bar", "BarIn") for i in range(2)] + [f"{w}{{k}}_{i}" for w in ("Ring", "Vein") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "a face.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "a leaf.", grow=[("blade", "Mask{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "hiss.", grow=[("prop", "Hind{k}", 0.25, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "four eyes.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "thin": ["Fore", "Hind"],
    "species": "Aglais",
    "premise": "Two peacock butterflies, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Peacock butterflies (Aglais io)", "kept": ["two butterflies with wings spread, tails to the heart, facing out", "a great solid round eye on every wing", "a solid patch on each leading edge, a solid furred body, knobbed feelers"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Leaf. Face. Leaf."},
}
