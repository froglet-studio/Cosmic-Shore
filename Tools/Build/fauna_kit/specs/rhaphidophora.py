"""The Rhaphidophora: two cave crickets, brow to brow.

THE REAL ANIMAL (the Rhaphidophoridae): no wings, no song, no ears to hear one with. It lives where there is no light and feels its way with a pair of feelers four times as long as itself, so that it has read the whole wall before it takes a step. A cave with nothing growing in it runs on what they carry in: they go out at night to eat, and come home, and everything else in there lives on that. Startled, it jumps, at you, because it cannot see where you are.
THE HYPERSEA'S: N = 2. Two hunched backs facing, bent like a prawn's, small heads tucked under at the heart, feelers finer than wire swept back over everything, long stilts of legs, and a pair of jumping legs with the knees higher than the back.

PRISMS: 4 along the belly of each (8) + 1 at the tail of each (2) + 1 sting = 11.
MOTION (science): feel. Feel. Jump at you.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, 3.0), P(10.0, 7.0), P(16.0, 14.0), P(26.0, 20.0), P(37.0, 19.0), P(48.0, 12.0), P(57.0, 1.0), P(63.0, -11.0), P(66.0, -20.0)], (2.6, 1.8), 4.0)          # a tucked head, a hunched back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3.4, -10.0), P(8.0, -15.0), P(13.0, -11.0), P(20.0, -8.0), P(32.0, -8.0), P(43.0, -11.0), P(53.0, -17.0), P(61.0, -22.0), K.along(top, 0.985)[0]], (2.6, 1.8), 4.0)          # a long face, a bent belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.42, 0.53, 0.64, 0.75), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.87,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.08)[0]] + [P(8.6 - 2.0 * math.cos(q * 2 * math.pi / 6), -2.0 + 2.0 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    for q, (t, u) in enumerate(((0.36, 0.44), (0.48, 0.55), (0.60, 0.66), (0.72, 0.77), (0.83, 0.87))):          # the plates of the back
        p, e = K.along(top, t)[0], K.along(low, u)[0]
        limbs.append(rib(f"Case{k}_{q}", f"Fore{k}", [p, [(x + y) / 2 + d for x, y, d in zip(p, e, P(3.0, 0.0))], e], (1.8, 1.4), 5.0, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Fringe{k}_{i}", f"Fore{k}", [K.along(top, 0.05)[0], V(6.0, 5.0 * up, 18.0), V(20.0, 11.0 * up, 29.0), V(52.0, 20.0 * up, 32.0), V(92.0, 30.0 * up, 26.0), V(136.0, 38.0 * up, 8.0), V(168.0, 42.0 * up, -18.0)], (2.0, 0.8), 12.0, sway=WALK))          # a feeler longer than everything
        thigh = rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.62)[0], V(52.0, 11.0 * up, 6.0), V(68.0, 15.0 * up, 20.0), V(84.0, 17.0 * up, 30.0)], (4.8, 1.6), 4.0, sway=WALK)          # a thigh, and its knee above the back
        under = rib(f"Barb{k}_{i}", f"Hind{k}", [K.along(low, 0.67)[0], V(60.0, 11.0 * up, 0.0), V(75.0, 15.0 * up, 15.0), V(83.6, 17.0 * up, 28.4)], (2.4, 1.2), 5.0, sway=WALK)
        shin = rib(f"Claw{k}_{i}", f"Prop{k}_{i}", [K.along(thigh, 0.985)[0], V(92.0, 18.0 * up, 6.0), V(99.0, 19.0 * up, -22.0), V(104.0, 20.0 * up, -48.0), V(114.0, 21.0 * up, -51.0)], (2.8, 1.2), 7.0, sway=WALK)
        limbs += [thigh, under, shin]
        membranes.append(K.web(thigh, under, 2))
        for q, (t, pts) in enumerate(((0.28, ((10.0, -30.0), (4.6, -51.0))), (0.42, ((40.0, -28.0), (48.0, -51.0))))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"Hind{k}", [K.along(low, t)[0], V(pts[0][0], 14.0 * up, pts[0][1] + 13.0), V(pts[0][0], 19.0 * up, pts[0][1]), V(pts[1][0], 18.0 * up, pts[1][1])], (2.6, 1.0), 7.0, sway=WALK))          # a stilt of a leg
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}"] + [f"Case{{k}}_{q}" for q in range(5)] + [f"{w}{{k}}_{i}" for w in ("Fringe", "Barb") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "jump at you.", grow=[("stream", "Claw{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "feel.", grow=[("blade", "Stride{k}_0_1", 0.7, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "carry it home.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "read the whole wall.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Rhaphidophora",
    "premise": "Two cave crickets, brow to brow.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 33.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cave crickets (Rhaphidophoridae)", "kept": ["two hunched backs facing, small heads tucked under", "feelers finer than wire swept back over everything", "long stilts of legs, and jumping legs with the knees above the back"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Feel. Feel. Jump at you."},
}
