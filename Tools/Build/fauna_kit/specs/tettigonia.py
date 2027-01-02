"""The Tettigonia: two leaf katydids, brow to brow.

THE REAL ANIMAL (the Tettigoniidae): it is a leaf, with a midrib and veins and, in some, a brown patch where something has been nibbling it. All night it draws one wing across the other, a file over a scraper, and says its own name. It listens with its knees. Each front leg has an ear just under the joint, and it lifts one and then the other to tell where a voice is coming from.
THE HYPERSEA'S: N = 2. Two leaves standing on edge, facing, each with a midrib and veins that branch from it, a small blunt head under the stalk, feelers like hairs swept back over the top, thin legs, and two long jumping legs with the knees up beside the leaf.

PRISMS: 4 along the belly of each (8) + 1 at the tip of each (2) + 1 sting = 11.
MOTION (science): be a leaf. Say your name. Be a leaf.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, 4.0), P(11.0, 7.0), P(17.0, 8.0), P(26.0, 18.0), P(40.0, 27.0), P(56.0, 29.0), P(73.0, 24.0), P(90.0, 12.0), P(106.0, -5.0)], (2.6, 1.8), 5.0)          # a blunt head, and the edge of a leaf
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3.0, -9.0), P(9.0, -13.0), P(17.0, -11.0), P(30.0, -14.0), P(46.0, -17.0), P(63.0, -18.0), P(80.0, -16.0), P(94.0, -11.0), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # a long face, the lower edge
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.34, 0.46, 0.58, 0.70), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.88,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.08)[0]] + [P(8.6 - 2.0 * math.cos(q * 2 * math.pi / 6), 0.0 + 2.0 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    stalk = rib(f"Case{k}", f"Fore{k}", [K.along(top, 0.14)[0], P(30.0, 4.0), P(52.0, 4.6), P(78.0, 1.0), K.along(top, 0.97)[0]], (3.4, 1.4), 7.0, normal=out)          # the midrib
    limbs.append(stalk)
    for q, (t, x, z) in enumerate(((0.18, 38.0, 22.0), (0.36, 57.0, 25.0), (0.54, 74.0, 19.0), (0.28, 45.0, -13.0), (0.46, 64.0, -14.0), (0.64, 81.0, -12.0))):          # the veins that branch from it
        limbs.append(rib(f"Quill{k}_{q}", f"Case{k}", [K.along(stalk, t)[0], P(x, z)], (2.0, 0.8), 8.0, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Fringe{k}_{i}", f"Fore{k}", [K.along(top, 0.05)[0], V(5.0, 5.0 * up, 18.0), V(18.0, 11.0 * up, 30.0), V(50.0, 20.0 * up, 33.6), V(92.0, 30.0 * up, 30.0), V(136.0, 38.0 * up, 16.0)], (2.0, 0.8), 12.0, sway=WALK))          # a feeler like a hair
        thigh = rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.42)[0], V(56.0, 11.0 * up, -6.0), V(74.0, 16.0 * up, 11.0), V(92.0, 19.0 * up, 27.0)], (4.2, 1.2), 7.0, sway=WALK)          # a thin thigh, and its knee
        shin = rib(f"Claw{k}_{i}", f"Prop{k}_{i}", [K.along(thigh, 0.985)[0], V(100.0, 20.0 * up, 2.0), V(108.0, 21.0 * up, -26.0), V(116.0, 22.0 * up, -49.0)], (2.6, 1.0), 8.0, sway=WALK)
        limbs += [thigh, shin]
        for q, (t, pts) in enumerate(((0.20, ((11.0, -28.0), (5.0, -48.0))), (0.32, ((36.0, -28.0), (42.0, -48.0))))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"Hind{k}", [K.along(low, t)[0], V(pts[0][0], 14.0 * up, pts[0][1] + 11.0), V(pts[0][0], 18.0 * up, pts[0][1]), V(pts[1][0], 17.0 * up, pts[1][1])], (2.6, 1.0), 7.0, sway=WALK))          # a thin leg with an ear in it
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Quill{{k}}_{q}" for q in range(6)] + [f"{w}{{k}}_{i}" for w in ("Fringe",) for i in range(2)]

K.stout_all(["Prop#_#", "Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "say your name.", grow=[("stream", "Claw{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "listen with your knees.", grow=[("blade", "Stride{k}_0_1", 0.7, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "nibbled at the edge.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "be a leaf.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Tettigonia",
    "premise": "Two leaf katydids, brow to brow.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 34.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Leaf katydids (Tettigoniidae)", "kept": ["two leaves standing on edge, facing, each with a midrib and veins", "a small blunt head under the stalk, feelers like hairs swept back over the top", "thin legs, and two long jumping legs with the knees up beside the leaf"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Be a leaf. Say your name. Be a leaf."},
}
