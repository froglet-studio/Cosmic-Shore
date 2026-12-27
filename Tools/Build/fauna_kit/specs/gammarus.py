"""The Gammarus: two sandhoppers, head to head.

THE REAL ANIMAL (Gammarus locusta): under any stone in any cold sea there are a hundred of it, lying on their sides, because it is flat the wrong way to stand up. It swims on its side, feeds on whatever has died, and carries its young in a basket of its own legs. Nearly everything else in the water lives on it. Its kin have been found at the very bottom of the deepest trench, as long as a forearm, in perfect health.
THE HYPERSEA'S: N = 2. Two curled bodies facing, heads touching at the heart, a back of overlapping plates bent round like a comma with the tail tucked under, two long pairs of feelers, small claws in front, and a fringe of legs that point forward before and backward behind.

PRISMS: 4 round the back of each (8) + 1 inside the curl of each (2) + 1 sting = 11.
MOTION (science): flick. Straighten. Curl again.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(3.0, 5.0), P(9.0, 11.0), P(20.0, 17.0), P(34.0, 20.0), P(49.0, 17.0), P(63.0, 9.0), P(74.0, -5.0), P(80.0, -22.0), P(80.0, -40.0), P(74.0, -56.0), P(63.0, -67.0), P(51.0, -72.0)], (2.8, 2.0), 5.0)          # a small head, a back bent like a comma
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, -7.0), P(11.0, -10.0), P(21.0, -14.0), P(34.0, -18.0), P(46.0, -22.0), P(55.0, -29.0), P(59.0, -40.0), P(58.0, -51.0), P(54.0, -61.0), K.along(top, 0.985)[0]], (2.8, 2.0), 5.0)          # the inside of the curl
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.61, 0.70, 0.79, 0.88), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.62,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.08)[0]] + [P(9.4 - 1.7 * math.cos(q * 2 * math.pi / 6), 4.0 + 1.7 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    for q, (t, u) in enumerate(((0.13, 0.17), (0.22, 0.28), (0.31, 0.39), (0.40, 0.50), (0.49, 0.60), (0.58, 0.69), (0.68, 0.78), (0.79, 0.87))):          # the edges of the plates
        p, e = K.along(top, t)[0], K.along(low, u)[0]
        mid = [(x + y) / 2 for x, y in zip(p, e)]
        limbs.append(rib(f"Crest{k}_{q}", f"Fore{k}", [p, [m + d for m, d in zip(mid, P(4.0, 2.0) if q < 4 else P(3.0, -4.0))], e], (2.4, 1.8), 5.0, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Barb{k}_{i}", f"Fore{k}", [K.along(top, 0.05)[0], V(5.0, 6.0 * up, 14.0), V(14.0, 13.0 * up, 25.0), V(30.0, 20.0 * up, 30.0), V(48.0, 25.0 * up, 29.0)], (2.6, 0.8), 5.0, sway=WALK))          # the upper feeler
        limbs.append(rib(f"Fringe{k}_{i}", f"Hind{k}", [K.along(low, 0.04)[0], V(4.0, 7.0 * up, -16.0), V(5.0, 13.0 * up, -32.0), V(12.0, 18.0 * up, -48.0)], (2.4, 0.8), 5.0, sway=WALK))          # the lower one
        for q, (t, pts) in enumerate(((0.20, ((13.0, -20.0), (20.0, -28.0), (12.0, -31.0))), (0.31, ((23.0, -26.0), (31.0, -36.0), (22.0, -41.0))),
                                      (0.42, ((37.0, -32.0), (31.0, -45.0), (38.0, -59.0))), (0.52, ((48.0, -34.0), (42.0, -50.0), (48.0, -67.0))), (0.60, ((57.0, -22.0), (72.0, -14.0), (88.0, -22.0), (98.0, -32.0))))):          # claws, then legs, the last pair thrown back
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"Hind{k}", [K.along(low, t)[0]] + [V(r, (8.0 + 2.0 * n) * up, z) for n, (r, z) in enumerate(pts)], (3.4 if q < 2 else 2.8, 2.0 if q < 2 else 1.0), 5.0, sway=WALK))
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.97)[0], V(46.0, 4.0 * up, -78.0), V(37.0, 7.0 * up, -80.0)], (2.6, 0.8), 4.0))          # a prong of the tail
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Crest{{k}}_{q}" for q in range(8)] + [f"{w}{{k}}_{i}" for w in ("Barb", "Fringe", "Mask") for i in range(2)]

K.stout_all(["Mask#_#", "Fringe#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "flick, and gone.", grow=[("stream", "Stride{k}_0_4", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "everybody eats it.", grow=[("blade", "Stride{k}_0_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0_4"], bare=SKIN),
    "Mass": K.form(limbs, N, "a basket for the young.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "flat the wrong way.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Gammarus",
    "premise": "Two sandhoppers, head to head, curled like commas.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 30.5,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sandhoppers (Gammarus locusta)", "kept": ["two curled bodies facing, heads touching", "a back of overlapping plates bent like a comma, the tail tucked under", "two long pairs of feelers, small claws, a fringe of legs, the last pair thrown back"],
              "changed": ["the heart is between their heads", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Flick. Straighten. Curl again."},
}
