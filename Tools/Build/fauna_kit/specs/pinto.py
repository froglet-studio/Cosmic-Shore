"""The Pinto: two painted ponies, rump to rump.

THE REAL ANIMAL (Equus caballus, the pinto): a horse somebody started to paint and was called away from. The patches are in the skin as well as the coat, so a wet pinto shows its map through. It sleeps standing up with its knees locked, sees nearly all the way round, and can hear your heart from four feet away.

THE HYPERSEA'S: N = 2. Two horses side on, rumps to the heart, facing out: a high arched neck with a solid standing mane, a long straight face, a pricked ear, big solid patches on shoulder, belly and rump, and four long legs with hooves.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): toss the head.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, -3.0), P(20.0, -9.0), P(36.0, -10.0), P(50.0, -5.0), P(59.0, -13.0), P(65.0, -30.0), P(71.0, -45.0), P(80.0, -37.0), P(88.0, -31.0), P(95.0, -34.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, -13.0), P(9.0, -29.0), P(16.0, -35.0), P(32.0, -32.0), P(45.0, -35.0), P(55.0, -47.0), P(63.0, -61.0), P(70.0, -68.0), P(77.0, -62.0), P(86.0, -49.0), P(94.0, -39.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    x = rib(f"Band{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(10.0, -31.0))), P(9.0, -22.0), P(13.0, -13.0), P(17.0, -9.5)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(20.0, -35.0))), P(24.0, -27.0), P(23.0, -18.0), P(18.0, -10.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    x = rib(f"Band{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(30.0, -32.0))), P(28.0, -26.0), P(32.0, -20.0), P(35.0, -17.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_1", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(41.0, -34.0))), P(42.0, -28.0), P(40.0, -21.0), P(36.0, -17.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Band{k}_2", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(50.0, -41.0))), P(50.0, -32.0), P(52.0, -21.0), P(55.0, -13.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_2", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(60.0, -56.0))), P(62.0, -45.0), P(61.0, -30.0), P(57.0, -15.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    x = rib(f"Band{k}_3", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(47.0, -37.0))), P(47.0, -46.0), P(54.0, -60.0), P(64.0, -73.0)], (1.2, 1.2), 5.0, normal=out, sway=WAG)          # the mane, standing
    y = rib(f"BandIn{k}_3", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(48.0, -38.0))), P(55.0, -48.0), P(62.0, -61.0), P(67.0, -71.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(80.0, -58.0))), P(77.9, -54.5), P(78.8, -53.2), P(78.3, -51.8), P(76.8, -51.2), P(75.5, -52.0), P(75.3, -53.6), P(76.4, -54.7), P(77.9, -54.5)], (1.4, 1.4), 3.0, normal=out))
    for q, (r0, f) in enumerate(((11.0, -4.0), (18.0, 0.0), (47.0, -2.0), (54.0, 2.0))):          # four legs, each a post with a foot
        a0, a1 = (min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + d, 0.0))) for d in (-2.6, 2.6))
        limbs.append(rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(r0 - 1.8 + f, 16.0), P(r0 - 1.8 + f, 32.0), P(r0 + 3.9 + f, 32.0), P(r0 + 1.6 + f, 25.6), P(r0 + 1.6 + f, 13.4), a1], (1.8, 1.8), 7.0, normal=out, sway=WALK))
    x = rib(f"Peak{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(68.0, -66.0))), P(70.6, -79.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)          # a solid ear
    y = rib(f"PeakIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(74.0, -65.0))), P(71.4, -79.0)], (1.4, 1.2), 4.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    limbs.append(rib(f"Mask{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(9.0, -29.0))), P(5.0, -40.0), P(9.0, -52.0), P(5.0, -64.0)], (2.8, 1.0), 6.0, normal=out, sway=WAG))          # a tail carried high
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Peak{k}_0", "PeakIn{k}_0"] + [f"{w}{{k}}_{q}" for w in ("Band", "BandIn") for q in range(4)]

K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "toss the head.", grow=[("stream", "Mask{k}", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "hears your heart.", grow=[("blade", "Stride{k}_2", 0.28, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "somebody was called away.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "asleep standing up.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Pinto",
    "premise": "Two painted ponies, rump to rump.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pintos (Equus caballus)", "kept": ["two horses side on, rumps to the heart, facing out", "a high arched neck with a solid standing mane, a long straight face, a pricked ear", "big solid patches on shoulder, belly and rump, four long legs with hooves"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Toss the head."},
}
