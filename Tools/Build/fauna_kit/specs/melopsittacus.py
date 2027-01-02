"""The Melopsittacus: two budgerigars, tail to tail.

THE REAL ANIMAL (Melopsittacus undulatus): in a cage it is somebody's grandmother's and says pretty boy. In the middle of Australia it is a green river of a hundred thousand, turning all at once, following the rain. The cheeks glow under ultraviolet, and that is what she is looking at. One of them learned one thousand seven hundred words.

THE HYPERSEA'S: N = 2. Two small parrots side on, long pointed tails to the heart, facing out: a round head with a tiny hooked beak tucked into the face, a row of thin bars from the brow down the back of the neck, a solid cheek patch, a wing of scallops.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): turn, all at once.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, -6.0), P(22.0, -4.0), P(38.0, 4.0), P(54.0, 10.0), P(70.0, 9.0), P(82.0, 1.0), P(87.0, -7.0), P(88.0, -9.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(6.0, -9.0), P(22.0, -15.0), P(38.0, -25.0), P(54.0, -33.0), P(68.0, -37.0), P(82.0, -39.0), P(92.0, -35.0), P(98.0, -24.0), P(96.0, -15.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Edge{k}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(62.0, -35.0))), P(67.0, -20.0), P(60.0, -7.0), P(44.0, -5.0), P(28.0, -9.0), P(14.0, -10.0)], (1.6, 1.4), 5.0, normal=out))          # the edge of the folded wing
    x = rib(f"Band{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(95.0, -31.0))), P(102.0, -29.0), P(107.0, -20.0), P(103.0, -10.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(98.0, -22.0))), P(101.0, -19.0), P(102.5, -11.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    x = rib(f"Band{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(83.0, 0.0))), P(76.0, -6.0), P(78.0, -13.0)], (1.2, 1.2), 5.0, normal=out)          # a solid patch
    y = rib(f"BandIn{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(87.0, -7.0))), P(85.0, -13.0), P(80.0, -15.0)], (1.2, 1.2), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 2))
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(90.0, -36.0))), P(89.3, -30.4), P(91.0, -29.3), P(91.3, -27.2), P(89.8, -25.7), P(87.7, -26.0), P(86.6, -27.8), P(87.3, -29.7), P(89.3, -30.4)], (1.4, 1.4), 3.0, normal=out))
    for q, r0 in enumerate((70.0, 75.5, 81.0)):          # bars down the back of the head
        limbs.append(rib(f"Turn{k}_{q}", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, -38.0))), P(r0 + 1.5, -30.0), P(r0 + 0.5, -22.0)], (2.4, 2.0), 5.0, normal=out))
    for q, (r0, z1) in enumerate(((34.0, -8.0), (43.0, -8.0), (52.0, -9.0))):          # rows of scallops on the wing
        a0 = min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, -24.0)))
        limbs.append(rib(f"Coil{k}_{q}", f"Hind{k}", [a0] + [P(r0 + (0.0 if j % 2 == 0 else 4.0), -24.0 - (r0 - 34.0) * 0.4 + (z1 + 24.0 + (r0 - 34.0) * 0.4) * j / 6.0) for j in range(1, 7)], (1.2, 1.2), 4.0, normal=out))
    leg = rib(f"Stride{k}_0", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(48.0, 9.0))), P(48.0, 18.0), P(44.0, 27.0)], (1.8, 1.2), 5.0, normal=out, sway=WALK)
    limbs += [leg, rib(f"Paw{k}_0", f"Stride{k}_0", [K.along(leg, 0.96)[0], P(53.0, 29.0)], (1.4, 0.8), 4.0, normal=out, sway=WALK)]
    leg = rib(f"Stride{k}_1", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(57.0, 10.0))), P(58.5, 18.5), P(56.0, 27.0)], (1.8, 1.2), 5.0, normal=out, sway=WALK)
    limbs += [leg, rib(f"Paw{k}_1", f"Stride{k}_1", [K.along(leg, 0.96)[0], P(65.0, 29.0)], (1.4, 0.8), 4.0, normal=out, sway=WALK)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Edge{k}", "Paw{k}_0", "Paw{k}_1", "Ring{k}_0"] + [f"{w}{{k}}_{q}" for w in ("Turn", "Coil") for q in range(3)] + [f"{w}{{k}}_{q}" for w in ("Band", "BandIn") for q in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "all at once.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "pretty boy.", grow=[("blade", "Stride{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "following the rain.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a green river.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Melopsittacus",
    "premise": "Two budgerigars, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Budgerigars (Melopsittacus undulatus)", "kept": ["two small parrots side on, long pointed tails to the heart, facing out", "a round head with a tiny hooked beak tucked into the face, thin bars down the back of the head", "a wing of scallops"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Turn, all at once."},
}
