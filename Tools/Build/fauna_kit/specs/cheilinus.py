"""The Cheilinus: two humphead wrasse, back to back.

THE REAL ANIMAL (Cheilinus undulatus): it is as long as a person and heavier, and has a face people come back to visit. All of them begin as females; some of them, for reasons nobody has pinned down, stop, and grow a hump on the forehead that goes on growing. It eats the crown-of-thorns that eats the reef, spines and all. The maze of lines round each eye is never the same twice.
THE HYPERSEA'S: N = 2. Two great heavy fish with their tails to the heart, facing out: a hump bulging over the brow, thick lips pushed forward, two lines running back from a round eye, one low fin all along the back and another below.

PRISMS: 4 along the belly of each (8) + 1 at the root of each tail (2) + 1 sting = 11.
MOTION (science): come and look at you. Go away again.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, 4.0), P(26.0, 12.0), P(44.0, 20.0), P(63.0, 23.0), P(80.0, 24.0), P(92.0, 31.0), P(104.0, 32.0), P(111.0, 25.0), P(110.0, 14.0), P(113.0, 6.0), P(121.0, 3.0), P(126.0, -2.0)], (2.8, 2.0), 5.0)          # a long back, a hump over the brow, a lip
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(12.0, -10.0), P(26.0, -18.0), P(44.0, -26.0), P(63.0, -30.0), P(82.0, -29.0), P(98.0, -23.0), P(110.0, -14.0), P(120.0, -10.0), P(125.0, -7.0), K.along(top, 0.985)[0]], (2.8, 2.0), 5.0)          # a heavy belly, a chin, the other lip
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.32, 0.44, 0.56, 0.68), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.10,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.86)[0]] + [P(101.0 + 3.2 * math.cos(q * 2 * math.pi / 7), 9.0 + 3.2 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.4, 2.4), 2.6, normal=out))
    limbs.append(rib(f"Barb{k}", f"Hind{k}", [K.along(low, 0.975)[0], P(119.0, -3.6), P(111.0, -4.6), P(106.0, -7.6)], (2.8, 1.2), 4.0, normal=out))          # the line of the lips
    for q, z in enumerate((13.0, 5.0)):
        limbs.append(rib(f"Fringe{k}_{q}", f"Lamp{k}", [P(98.6, 10.4 - 2.6 * q), P(88.0, z), P(77.0, z + 1.0)], (1.8, 0.8), 6.0, normal=out))          # two lines back from the eye
    limbs.append(rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.60)[0], P(80.0, 6.0), P(80.0, -12.0), K.along(low, 0.68)[0]], (1.8, 1.4), 6.0, normal=out))          # a gill
    limbs.append(rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.55)[0], P(66.0, 31.0), P(48.0, 29.0), P(30.0, 24.0), P(15.0, 21.0), P(18.0, 11.0), K.along(top, 0.13)[0]], (2.2, 1.4), 7.0, normal=out))          # one low fin, all along
    limbs.append(rib(f"Wake{k}", f"Hind{k}", [K.along(low, 0.42)[0], P(42.0, -34.0), P(26.0, -31.0), P(14.0, -29.0), P(17.0, -18.0), K.along(low, 0.13)[0]], (2.2, 1.4), 7.0, normal=out))
    for q, (t, x, z) in enumerate(((0.46, 54.0, 29.6), (0.36, 40.0, 26.6), (0.25, 26.0, 23.0))):
        limbs.append(rib(f"Quill{k}_{q}", f"Fore{k}", [K.along(top, t)[0], P(x, z)], (1.6, 0.8), 8.0, normal=out))
    limbs.append(rib(f"Tendril{k}_0", f"Fore{k}", [K.along(top, 0.08)[0], P(10.0, 9.0), P(3.0, 17.0), P(6.0, 4.0), K.along(top, 0.03)[0]], (2.4, 1.6), 5.0, normal=out, sway=WAG))          # the tail, folded in at the heart
    limbs.append(rib(f"Tendril{k}_1", f"Hind{k}", [K.along(low, 0.08)[0], P(10.0, -15.0), P(3.6, -23.0), P(6.0, -10.0), K.along(low, 0.03)[0]], (2.4, 1.6), 5.0, normal=out, sway=WAG))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Hind{k}", [K.along(low, 0.68)[0], V(70.0, 9.0 * up, -12.0), V(57.0, 18.0 * up, -9.0)], (3.0, 1.0), 5.0, sway=WALK))          # a side fin
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}"] + [f"Fringe{{k}}_{q}" for q in range(2)] + [f"Quill{{k}}_{q}" for q in range(3)] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "go away again.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "spines and all.", grow=[("blade", "Mask{k}_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "heavier than you are.", grow=[("prop", "Hind{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a face to visit.", grow=[("thread", "Fore{k}", 0.4, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Cheilinus",
    "premise": "Two humphead wrasse, back to back.",
    "role": "predator",
    "symmetry": N,
    "lead": 33.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Humphead wrasse (Cheilinus undulatus)", "kept": ["two great heavy fish, tails to the heart, facing out", "a hump bulging over the brow, thick lips pushed forward", "two lines back from a round eye, one low fin all along the back"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Come and look at you. Go away again."},
}
