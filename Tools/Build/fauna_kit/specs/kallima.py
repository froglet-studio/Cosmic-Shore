"""The Kallima: two dead-leaf butterflies, tail to tail.

THE REAL ANIMAL (Kallima inachus): open, it is orange and blue and as loud as a flag. Shut, it is a dead leaf: a brown leaf with a stalk, a dark rib down the middle, side veins, a few patches of mould and sometimes a hole with the light coming through. Birds chase the flag, and the flag lands and is gone.

THE HYPERSEA'S: N = 2. Two butterflies side on with their wings shut, tails to the heart, facing out: together the wings are one pointed leaf on a short stalk, with a solid rib from stalk to tip and side veins off it, and in front of the leaf a thin body, a small head and two clubbed feelers.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): be a leaf.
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
    P = K.domed(a, -8.0, 28.0, 9.0, droop=0.3, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(12.0, 3.0), P(26.0, 7.0), P(40.0, 9.0), P(54.0, 8.0), P(64.0, 5.0), P(72.0, 1.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(13.0, -9.0), P(16.0, -26.0), P(26.0, -43.0), P(42.0, -55.0), P(60.0, -63.0), P(74.0, -66.0), P(90.0, -78.0), P(82.0, -56.0), P(76.0, -32.0), P(64.0, -8.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    edge = lambda r0, z0: min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0)))
    x = rib(f"Band{k}", f"Hind{k}", [edge(12.0, -7.0), P(36.0, -20.0), P(60.0, -36.0), P(83.0, -66.0)], (1.4, 1.4), 5.0, normal=out)          # the dark rib of the leaf, stalk to tip
    y = rib(f"BandIn{k}", f"Hind{k}", [edge(12.6, -9.0), P(33.0, -24.0), P(57.0, -40.0), P(82.0, -68.0)], (1.4, 1.4), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 4))
    for q, (tt, r0, z0) in enumerate(((0.14, 34.0, -3.0), (0.34, 50.0, -9.0), (0.54, 66.0, -22.0))):          # side veins, before the rib
        limbs.append(rib(f"Vein{k}_{q}", f"Band{k}", [K.along(x, tt)[0], P(r0 - 4.0, z0 - 6.0), P(r0, z0)], (1.2, 1.2), 7.0, normal=out))
    for q, (tt, r0, z0) in enumerate(((0.12, 20.0, -31.0), (0.34, 34.0, -45.0), (0.56, 54.0, -57.0))):          # and behind it
        limbs.append(rib(f"VeinIn{k}_{q}", f"BandIn{k}", [K.along(y, tt)[0], P(r0 - 1.0, z0 + 6.0), P(r0, z0)], (1.2, 1.2), 7.0, normal=out))
    for i, s in enumerate((-1.0, 1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.96)[0], P(82.0, 1.0 + s * 4.0), P(94.0, 0.0 + s * 9.0)], (0.9, 2.8), 4.0, normal=out, sway=WAG))          # a clubbed feeler
    for q, r0 in enumerate((50.0, 58.0)):
        limbs.append(rib(f"Stride{k}_{q}", f"Fore{k}", [min((K.along(top, v / 80)[0] for v in range(81)), key=lambda p: math.dist(p, P(r0, 8.0))), P(r0 + 3.0, 17.0), P(r0 + 1.0, 26.0)], (1.6, 0.9), 6.0, normal=out))          # a leg to stand on
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Band{k}", "BandIn{k}"] + [f"{w}{{k}}_{q}" for w in ("Vein", "VeinIn") for q in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "loud as a flag.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "a few patches of mould.", grow=[("blade", "Mask{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "be a leaf.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "lands and is gone.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "thin": ["Fore", "Hind"],
    "species": "Kallima",
    "premise": "Two dead-leaf butterflies, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Dead-leaf butterflies (Kallima inachus)", "kept": ["two butterflies side on with their wings shut, tails to the heart, facing out", "the shut wings are one pointed leaf on a stalk, with a solid rib and side veins", "a thin body, a small head and two clubbed feelers in front"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Be a leaf."},
}
