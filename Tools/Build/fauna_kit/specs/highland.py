"""The Highland: two Highland cows, tail to tail.

THE REAL ANIMAL (Bos taurus): a small cow in a very large coat. The hair is a foot long and comes in two layers, oily outside and down inside, so rain runs off and snow lies on its back without melting. The fringe over its eyes keeps the flies out in August and the sleet out for the rest of the year. The herd is called a fold, after the stone ring it was brought into at night.

THE HYPERSEA'S: N = 2. Two thickset cattle side on, tails to the heart, facing out: two great solid horns swept out and up from the brow, a solid fringe hanging right down over the eyes, long hair hanging in a skirt from the belly, short stout legs and a broad wet nose.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): stand in the rain.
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
    P = K.domed(a, -8.0, 30.0, 14.0, droop=0.3, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(10.0, 2.0), P(24.0, 8.0), P(42.0, 12.0), P(58.0, 11.0), P(70.0, 5.0), P(79.0, -2.0), P(90.0, 4.0), P(100.0, 4.0), P(107.0, -1.0), P(110.0, -6.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(10.0, -14.0), P(22.0, -25.0), P(40.0, -26.0), P(56.0, -28.0), P(70.0, -34.0), P(82.0, -39.0), P(92.0, -33.0), P(100.0, -22.0), P(108.0, -12.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Horn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(80.0, -39.0))), P(74.0, -46.0), P(72.0, -57.0), P(77.0, -68.0), P(86.0, -76.0)], (2.4, 1.0), 5.0, normal=out)          # the horns, swept out and up
    y = rib(f"HornIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(90.0, -35.0))), P(98.0, -40.0), P(106.0, -49.0), P(110.0, -61.0), P(109.0, -72.0)], (2.4, 1.0), 5.0, normal=out)
    limbs += [x, y]
    x = rib(f"Band{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(80.0, -39.0))), P(80.0, -28.0), P(83.0, -17.0), P(88.0, -8.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(93.0, -32.0))), P(95.0, -24.0), P(95.0, -15.0), P(93.0, -7.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 4))
    limbs.append(rib(f"Turn{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(106.0, -1.0))), P(103.0, -7.0), P(106.0, -13.0)], (1.6, 1.6), 4.0, normal=out))          # the broad nose
    limbs.append(rib(f"Hair{k}_0", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(18.0, 5.0))), P(16.0, 17.0)], (1.6, 0.6), 5.0, normal=out, sway=WALK))
    limbs.append(rib(f"Hair{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(43.0, 12.0))), P(41.0, 23.0)], (1.6, 0.6), 5.0, normal=out, sway=WALK))
    limbs.append(rib(f"Hair{k}_2", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(50.0, 12.0))), P(48.0, 24.0)], (1.6, 0.6), 5.0, normal=out, sway=WALK))
    limbs.append(rib(f"Hair{k}_3", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(74.0, 2.0))), P(73.0, 16.0)], (1.6, 0.6), 5.0, normal=out, sway=WALK))
    limbs.append(rib(f"Hair{k}_4", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(80.0, -1.0))), P(80.0, 13.0)], (1.6, 0.6), 5.0, normal=out, sway=WALK))
    limbs.append(rib(f"Tuft{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(30.0, -26.0))), P(25.0, -18.0)], (1.6, 0.6), 5.0, normal=out, sway=WALK))
    limbs.append(rib(f"Tuft{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(46.0, -27.0))), P(41.0, -18.0)], (1.6, 0.6), 5.0, normal=out, sway=WALK))
    limbs.append(rib(f"Tuft{k}_2", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(60.0, -30.0))), P(56.0, -19.0)], (1.6, 0.6), 5.0, normal=out, sway=WALK))
    for q, (r0, f) in enumerate(((26.0, 1.0), (35.0, 2.0), (59.0, 0.0), (67.0, 2.0))):          # four legs, each a post with a foot
        a0, a1 = (min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + d, 0.0))) for d in (-3.2, 3.2))
        limbs.append(rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(r0 - 2.2 + f, 15.0), P(r0 - 2.2 + f, 30.0), P(r0 + 4.8 + f, 30.0), P(r0 + 1.9 + f, 24.0), P(r0 + 1.9 + f, 12.6), a1], (1.8, 1.8), 7.0, normal=out, sway=WALK))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Stride{k}_0", f"Stride{k}_1", f"Stride{k}_2", f"Stride{k}_3",):
        K.fill(outline, limbs, membranes, prisms)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Turn{k}", "Horn{k}_0", "HornIn{k}_0", "Band{k}_0", "BandIn{k}_0"] + [f"Hair{{k}}_{q}" for q in range(5)] + [f"Tuft{{k}}_{q}" for q in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "walks to the gate.", grow=[("stream", "Stride{k}_0", 0.28, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "scratches on a post.", grow=[("blade", "Horn{k}_0", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "stands in the rain.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "looks out from under.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Highland",
    "premise": "Two Highland cows, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Highland cattle (Bos taurus)", "kept": ["two thickset cattle side on, tails to the heart, facing out", "two great solid horns swept out and up from the brow, a solid fringe hanging over the eyes", "long hair hanging in a skirt from the belly, short stout legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Stand in the rain."},
}
