"""The Perca: two perch, nose to nose.

THE REAL ANIMAL (Perca fluviatilis): it is the first fish most people ever catch, and the first to teach them not to pick up a fish by the back. Small ones hunt in packs and chase fry until the water boils. It wears the shadows of reeds. She lays her eggs in one long ribbon, like lace, and hangs it over a sunken branch, and nothing much will eat it, though nobody is sure why.
THE HYPERSEA'S: N = 2. Two humped fish facing, a high spiny fan standing on each back with its points showing, and a second soft one behind it, five dark bars down the side, and a small neat fork of a tail.

PRISMS: 4 along the belly of each (8) + 1 at the tail of each (2) + 1 sting = 11.
MOTION (science): wait in the reeds. All at once, all together.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(10.0, 3.0), P(20.0, 9.0), P(31.0, 15.6), P(44.0, 16.6), P(60.0, 13.0), P(77.0, 6.0), P(93.0, -1.0), P(108.0, -4.0)], (2.6, 1.8), 5.0)          # a hollow brow, a hump
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, -8.0), P(17.0, -14.0), P(31.0, -20.0), P(47.0, -23.0), P(62.0, -20.0), P(77.0, -14.6), P(92.0, -11.0), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # a deep belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.28, 0.40, 0.52, 0.64), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.86,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.12)[0]] + [P(16.0 - 2.8 * math.cos(q * 2 * math.pi / 7), -1.0 + 2.8 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.4, 2.4), 2.6, normal=out))
    sail = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.30)[0], P(35.0, 25.0), P(37.0, 23.0), P(42.0, 32.0), P(45.0, 27.4), P(50.0, 32.6), P(53.0, 27.0), P(58.0, 30.0), P(61.0, 21.0), P(66.0, 21.0), P(68.0, 12.0)], (2.2, 1.0), 3.0, normal=out)          # a spiny fan, its points showing
    foot = rib(f"CrestIn{k}", f"Fore{k}", [K.along(top, 0.32)[0], P(44.0, 17.4), P(56.0, 15.4), P(67.4, 11.4)], (1.4, 0.8), 6.0, normal=out)
    limbs += [sail, foot]
    membranes.append(K.web(sail, foot, 2))
    limbs.append(rib(f"Fringe{k}", f"Fore{k}", [K.along(top, 0.66)[0], P(77.0, 21.0), P(88.0, 17.0), P(94.0, 7.0), K.along(top, 0.83)[0]], (2.6, 1.6), 4.0, normal=out))          # the soft fin behind
    limbs.append(rib(f"Barb{k}", f"Hind{k}", [K.along(low, 0.66)[0], P(76.0, -27.0), P(87.0, -25.0), K.along(low, 0.82)[0]], (2.6, 1.6), 4.0, normal=out))          # the fin below
    limbs.append(rib(f"Quill{k}_0", f"Fore{k}", [K.along(top, 0.74)[0], P(83.0, 11.0), P(84.0, 18.0)], (1.6, 0.8), 6.0, normal=out))          # a ray in each
    limbs.append(rib(f"Quill{k}_1", f"Hind{k}", [K.along(low, 0.74)[0], P(81.0, -19.0), P(82.0, -25.0)], (1.6, 0.8), 6.0, normal=out))
    for q, (t, u) in enumerate(((0.32, 0.36), (0.43, 0.47), (0.54, 0.58), (0.65, 0.69), (0.76, 0.80))):          # the shadows of reeds, each a wedge
        p, g = K.along(top, t)[0], K.along(top, t + 0.045)[0]
        e = K.along(low, u)[0]
        tip = [x * 0.24 + y * 0.76 for x, y in zip(p, e)]
        limbs.append(rib(f"Prop{k}_{q}", f"Fore{k}", [p, tip, g], (1.6, 1.4), 6.0, normal=out))
    TZ = -5.4
    for w, z0, z1 in (("Wake", 0.0, 10.0), ("Barb", -13.0, -24.0)):          # a forked tail
        edge = rib(f"{w}{k}", f"Fore{k}", [K.along(top, 0.94)[0], P(116.0, z0), P(128.0, z1)], (2.6, 1.0), 5.0, normal=out, sway=WAG)
        notch = rib(f"{w}In{k}", f"Fore{k}", [K.along(top, 0.985)[0], P(118.0, z0 * 0.6 + TZ * 0.4), P(126.0, z1 * 0.95 + TZ * 0.05)], (1.8, 0.8), 5.0, normal=out, sway=WAG)
        limbs += [edge, notch]
        membranes.append(K.web(edge, notch, 2))
    limbs.append(rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.24)[0], P(29.0, 0.0), P(29.0, -10.0), K.along(low, 0.27)[0]], (2.0, 1.4), 5.0, normal=out))          # a gill
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Hind{k}", [K.along(low, 0.32)[0], V(42.0, 8.0 * up, -28.0), V(52.0, 13.0 * up, -34.0)], (3.0, 1.0), 5.0, sway=WALK))          # a red fin
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "CrestIn{k}", "Case{k}", "Quill{k}_0", "Quill{k}_1"] + [f"Prop{{k}}_{q}" for q in range(5)] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "not by the back.", grow=[("stream", "Fringe{k}", 0.4, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "like lace.", grow=[("blade", "Mask{k}_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "the shadows of reeds.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "all at once.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Perca",
    "premise": "Two perch, nose to nose.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "European perch (Perca fluviatilis)", "kept": ["two humped fish facing, a high spiny fan on each back with its points showing", "a second soft fin behind it", "five dark bars down the side, a small neat fork of a tail"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Wait in the reeds. All at once, all together."},
}
