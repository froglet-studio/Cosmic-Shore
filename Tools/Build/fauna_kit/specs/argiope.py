"""The Argiope: two wasp spiders, tail to tail.

THE REAL ANIMAL (Argiope bruennichi): a spider that has dressed as a wasp, in yellow and black hoops, and sits head down in the very middle of her web in the long grass, holding her legs together two by two so that she seems to have only four. Below her she has sewn a zigzag of thick white silk. Nobody knows what it is for. Some say it stops birds flying through, some say it calls the flies in, and one or two people have suggested that she likes it.

THE HYPERSEA'S: N = 2. Two spiders seen from above, tails to the heart, facing out: a long egg-shaped belly with solid hoops right across it, a small head, and eight long legs held together two by two in a great X.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): sit in the very middle.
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
    P = K.domed(a, -8.0, 20.0, 16.0, droop=0.45, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 6.0), P(12.0, c + 13.0), P(24.0, c + 18.0), P(38.0, c + 19.0), P(50.0, c + 15.0), P(56.0, c + 9.0), P(59.0, c + 5.0), P(63.0, c + 9.0), P(72.0, c + 10.0), P(80.0, c + 7.0), P(84.0, c)], (2.8, 1.8), 5.0)          # one edge: a long egg of a belly, a waist, a small head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 6.0), P(12.0, c - 13.0), P(24.0, c - 18.0), P(38.0, c - 19.0), P(50.0, c - 15.0), P(56.0, c - 9.0), P(59.0, c - 5.0), P(63.0, c - 9.0), P(72.0, c - 10.0), P(80.0, c - 7.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(12.5, -10.5, c), V(27.5, -14.0, c), V(42.5, -8.4, c), P(50.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    for q, (r0, r1) in enumerate(((10.0, 14.5), (20.0, 24.5), (30.0, 35.0), (40.5, 45.5), (51.0, 55.0))):          # solid hoops across the belly
        u = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0))), (1.2, 1.2), 9.0, normal=out)
        v = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1))), (1.2, 1.2), 9.0, normal=out)
        limbs += [u, v]
        membranes.append(K.web(u, v, 2))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        for q, (r0, pts) in enumerate(((78.0, ((92.0, 16.0), (106.0, 26.0), (124.0, 33.0))), (75.0, ((87.0, 20.0), (99.0, 31.0), (115.0, 39.0))), (68.0, ((62.0, 26.0), (48.0, 34.0), (26.0, 41.0))), (65.0, ((56.0, 23.0), (42.0, 29.0), (20.0, 35.0))))):          # four long legs a side
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [near(side, r0)] + [P(r, c + s * z) for r, z in pts], (2.6, 0.8), 7.0, normal=out, sway=WALK))
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [near(side, 81.0), P(89.0, c + s * 5.0), P(94.0, c + s * 3.0)], (2.0, 1.0), 4.0, normal=out, sway=WAG))          # a feeler at the mouth
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Keel{k}"] + [f"Mask{{k}}_{i}" for i in range(2)] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "dressed as a wasp.", grow=[("stream", "Stride{k}_0_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "two by two.", grow=[("blade", "Stride{k}_1_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "perhaps she likes it.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the very middle.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Argiope",
    "premise": "Two wasp spiders, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Wasp spiders (Argiope bruennichi)", "kept": ["two spiders from above, tails to the heart, facing out", "a long egg-shaped belly with solid hoops right across it", "eight long legs held together two by two in a great X"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Sit in the very middle."},
}
