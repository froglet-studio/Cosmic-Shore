"""The Uintatherium: two of them, rump to rump.

THE REAL ANIMAL (Uintatherium anceps): the size of a rhinoceros, with six blunt knobs on its head in three pairs, small on the nose, middling over the cheeks and big at the back, and two sabre teeth as long as a hand, though it ate leaves. Its skull was dished in like a saucer and there was hardly room in it for a brain. Two rich men who hated each other raced to dig them up, and between them gave this one animal more than twenty names.

THE HYPERSEA'S: N = 2. Two heavy animals side on, rumps to the heart, facing out: six thick blunt knobs standing on the head in three pairs, growing toward the back, a long solid sabre tooth hanging from the jaw, four pillars of legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): twenty names.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, 0.0), P(20.0, 8.0), P(38.0, 15.0), P(56.0, 14.0), P(68.0, 5.0), P(77.0, -5.0), P(88.0, -9.0), P(100.0, -7.0), P(112.0, -6.0), P(120.0, -13.0)], (2.8, 1.8), 5.0)          # the under side
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, -13.0), P(18.0, -23.0), P(34.0, -28.0), P(52.0, -31.0), P(64.0, -33.0), P(74.0, -39.0), P(86.0, -36.0), P(98.0, -32.0), P(110.0, -28.0), P(118.0, -22.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the back
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    for q, (r0, r1, z0, a1, b1, b2, a2, d2) in enumerate(((68.0, 80.0, -37.0, 62.0, -60.0, -64.0, 74.0, 0.0), (89.0, 98.0, -34.0, 90.0, -52.0, -55.0, 99.0, 0.0), (108.0, 115.0, -28.0, 113.0, -40.0, -41.0, 120.0, 0.0))):          # three knobs, big at the back, small on the nose
        a0 = min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0, z0)))
        b0 = min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r1, z0)))
        x = rib(f"Horn{k}_{q}", f"Hind{k}", [a0, P((r0 + a1) / 2 + 1.0, (z0 + b1) / 2), P(a1, b1)], (1.6, 1.4), 5.0, normal=out)
        y = rib(f"HornIn{k}_{q}", f"Hind{k}", [b0, P((r1 + a2) / 2 - 1.0, (z0 + b2) / 2), P(a2, b2)], (1.6, 1.4), 5.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 2))
    x = rib(f"Mask{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(98.0, -7.0))), P(99.0, 6.0), P(96.0, 18.0)], (1.6, 0.8), 5.0, normal=out)          # the sabre tooth
    y = rib(f"MaskIn{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(107.0, -7.0))), P(106.0, 5.0), P(97.0, 18.0)], (1.6, 0.8), 5.0, normal=out)
    limbs += [x, y]
    membranes.append(K.web(x, y, 3))
    limbs.append(rib(f"Turn{k}", f"Fore{k}", [min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(112.0, -6.0))), P(104.0, -13.0), P(94.0, -14.0)], (1.0, 1.0), 4.0, normal=out))          # the mouth
    limbs.append(rib(f"Ring{k}_0", f"Hind{k}", [min((K.along(low, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(84.0, -37.0))), P(85.7, -26.8), P(87.2, -26.3), P(87.8, -24.9), P(87.0, -23.5), P(85.5, -23.3), P(84.3, -24.3), P(84.4, -25.9), P(85.7, -26.8)], (1.4, 1.4), 3.0, normal=out))
    for q, (r0, f) in enumerate(((18.0, 2.0), (28.0, 3.0), (54.0, 1.0), (64.0, 2.0))):          # four legs, each a post with a foot
        a0, a1 = (min((K.along(top, v / 120)[0] for v in range(121)), key=lambda p: math.dist(p, P(r0 + d, 0.0))) for d in (-3.6, 3.6))
        limbs.append(rib(f"Stride{k}_{q}", f"Fore{k}", [a0, P(r0 - 2.5 + f, 15.0), P(r0 - 2.5 + f, 30.0), P(r0 + 5.4 + f, 30.0), P(r0 + 2.2 + f, 24.0), P(r0 + 2.2 + f, 12.6), a1], (1.8, 1.8), 7.0, normal=out, sway=WALK))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Stride{k}_0", f"Stride{k}_1", f"Stride{k}_2", f"Stride{k}_3",):
        K.fill(outline, limbs, membranes, prisms)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Turn{k}", "Mask{k}", "MaskIn{k}"] + [f"{w}{{k}}_{q}" for w in ("Horn", "HornIn") for q in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "heavy on its feet.", grow=[("stream", "Stride{k}_0", 0.28, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "shows the sabres.", grow=[("blade", "Stride{k}_2", 0.28, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "no room for a brain.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "twenty names.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Uintatherium",
    "premise": "Two Uintatherium, rump to rump.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Uintatherium (Uintatherium anceps)", "kept": ["two heavy animals side on, rumps to the heart, facing out", "six thick blunt knobs standing on the head in three pairs, growing toward the back", "a long solid sabre tooth hanging from the jaw, four pillars of legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Twenty names."},
}
