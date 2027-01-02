"""The Macrotis: two bilbies, rump to rump.

THE REAL ANIMAL (Macrotis lagotis): a small digger of the Australian desert with a rabbit's ears and a nose like a pencil. It digs a corkscrew burrow two metres deep, a new one every few nights, and the holes it leaves behind catch the leaves and seeds and rain, so that a garden comes up wherever it has been. In Australia the chocolate animal at Easter is a bilby.

THE HYPERSEA'S: N = 2. Two round-backed animals side on, rumps to the heart, facing out: ears as long as the body is deep, laid back, a very long thin pointed snout, a tail black for its first half with a white crest of hairs after, a long hopping foot and two clawed digging arms.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): dig, and a garden comes up.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(9.0, 3.0), P(20.0, 8.0), P(36.0, 10.0), P(52.0, 9.0), P(66.0, 4.0), P(76.0, -6.0), P(88.0, -10.0), P(102.0, -9.0), P(118.0, -6.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, -10.0), P(16.0, -24.0), P(30.0, -34.0), P(46.0, -34.0), P(60.0, -32.0), P(70.0, -36.0), P(80.0, -34.0), P(89.0, -23.0), P(102.0, -13.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    up = rib(f"Mask{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(8.0, -12.0))), P(4.0, -24.0), P(5.0, -40.0), P(13.0, -54.0), P(24.0, -64.0)], (1.6, 1.4), 5.0, normal=out, sway=WAG)          # the tail
    dn = rib(f"MaskIn{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(13.0, -20.0))), P(9.5, -28.0), P(10.5, -39.0), P(16.5, -51.0), P(24.0, -63.0)], (1.6, 1.4), 5.0, normal=out, sway=WAG)
    limbs += [up, dn]
    x = rib(f"Turn{k}_0", f"Mask{k}", [K.along(up, 0.10)[0], K.along(up, 0.34)[0], K.along(up, 0.58)[0]], (1.0, 1.0), 4.0, normal=out, sway=WAG)          # black for the first half
    y = rib(f"TurnIn{k}_0", f"MaskIn{k}", [K.along(dn, 0.06)[0], K.along(dn, 0.32)[0], K.along(dn, 0.58)[0]], (1.0, 1.0), 4.0, normal=out, sway=WAG)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(86.0, -30.0))), P(86.0, -23.8), P(87.4, -23.1), P(87.8, -21.6), P(86.8, -20.4), P(85.2, -20.4), P(84.2, -21.6), P(84.6, -23.1), P(86.0, -23.8)], (1.4, 1.4), 3.0, normal=out))
    for q, (a, b, c, d, e2, f2, g, h) in enumerate(((64.0, -33.0, 48.0, -50.0, 44.0, -78.0, 60.0, -56.0), (75.0, -36.0, 66.0, -56.0, 68.0, -84.0, 79.0, -58.0))):          # two broad leaves of ears
        a0 = min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(a, b)))
        b0 = min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(a + 8.0, b)))
        x = rib(f"Peak{k}_{q}", f"Hind{k}", [a0, P(c, d), P((c + e2) / 2 - 1.0, (d + f2) / 2 - 3.0), P(e2, f2)], (1.4, 1.2), 5.0, normal=out)
        y = rib(f"PeakIn{k}_{q}", f"Hind{k}", [b0, P(g, h), P((g + e2) / 2 + 1.0, (h + f2) / 2 - 1.0), P(e2 + 1.0, f2)], (1.4, 1.2), 5.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 2))
    a0 = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(22.0, 8.0)))
    b0 = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(38.0, 10.0)))
    x = rib(f"Stride{k}_0", f"Fore{k}", [a0, P(24.0, 20.0), P(18.0, 29.0), P(42.0, 32.0)], (2.2, 1.6), 5.0, normal=out)          # the long hind foot it hops on
    y = rib(f"StrideIn{k}_0", f"Fore{k}", [b0, P(34.0, 20.0), P(24.0, 27.0), P(42.0, 31.0)], (2.2, 1.6), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    for q, (r0, z0, r1, z1, r2, z2) in enumerate(((62.0, 6.0, 64.0, 16.0, 72.0, 22.0), (67.0, 3.0, 71.0, 12.0, 80.0, 17.0))):          # two short digging arms, claws on
        a0 = min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0)))
        arm = rib(f"Paw{k}_{q}", f"Fore{k}", [a0, P(r1, z1), P(r2, z2)], (2.0, 1.2), 5.0, normal=out)
        limbs.append(arm)
        for i in range(3):
            limbs.append(rib(f"Talon{k}_{q}_{i}", f"Paw{k}_{q}", [K.along(arm, 1.0)[0], P(r2 + 5.0 - i, z2 - 1.0 + 3.0 * i)], (0.8, 0.5), 4.0, normal=out))
    for q in range(6):          # the white brush, a crest of hairs along the end of the tail
        a0 = K.along(up, 0.66 + 0.06 * q)[0]
        limbs.append(rib(f"Bar{k}_{q}", f"Mask{k}", [a0, P(8.0 + 3.0 * q, -62.0 - 3.6 * q)], (0.8, 0.4), 4.0, normal=out, sway=WAG))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Turn{k}_0", "TurnIn{k}_0", "Peak{k}_0", "PeakIn{k}_0", "Peak{k}_1", "PeakIn{k}_1"] + [f"Talon{{k}}_{q}_{i}" for q in range(2) for i in range(3)] + [f"Bar{{k}}_{q}" for q in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "digs another.", grow=[("stream", "Stride{k}_0", 0.28, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "listens.", grow=[("blade", "Mask{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a garden comes up.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "down the corkscrew.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Macrotis",
    "premise": "Two bilbies, rump to rump.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bilbies (Macrotis lagotis)", "kept": ["two round-backed animals side on, rumps to the heart, facing out", "ears as long as the body is deep, a very long thin pointed snout", "a tail black for its first half and a white crest of hairs after, a long hopping foot"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Dig, and a garden comes up."},
}
