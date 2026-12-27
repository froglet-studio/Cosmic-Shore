"""The Salamandra: two fire salamanders, tail to tail.

THE REAL ANIMAL (Salamandra salamandra): it lives in damp logs. People put the logs on the fire, and out it came, black with yellow flames all over it and in no hurry, and so for two thousand years everybody knew that salamanders were born in fire and could put it out by being cold. Pliny tested this by putting one in. It did not put it out. The yellow is there to say that the black part tastes horrible, and it lives to be fifty.

THE HYPERSEA'S: N = 2. Two fat slow newts of things seen from above, tails to the heart, facing out: two rows of big solid blotches all down the back and tail, a broad flat head with a solid patch over each eye, four short thick legs with splayed toes and a round tail.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): no hurry.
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
    P = K.domed(a, -8.0, 15.0, 11.0, droop=0.4, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 2.0), P(16.0, c + 4.4), P(30.0, c + 6.6), P(42.0, c + 9.0), P(54.0, c + 12.6), P(68.0, c + 14.0), P(82.0, c + 12.6), P(90.0, c + 9.0), P(95.0, c + 8.4), P(102.0, c + 13.6), P(110.0, c + 12.6), P(117.0, c + 7.6), P(121.0, c)], (2.8, 1.8), 5.0)          # one edge: a round tail, a fat body, a neck, a broad flat head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 2.0), P(16.0, c - 4.4), P(30.0, c - 6.6), P(42.0, c - 9.0), P(54.0, c - 12.6), P(68.0, c - 14.0), P(82.0, c - 12.6), P(90.0, c - 9.0), P(95.0, c - 8.4), P(102.0, c - 13.6), P(110.0, c - 12.6), P(117.0, c - 7.6), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(21.0, -7.5, c), V(46.2, -10.0, c), V(71.4, -6.0, c), P(84.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    for q, (r0, r1) in enumerate(((22.0, 28.0),)):          # one more blotch right across the tail
        u = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0))), (1.2, 1.2), 9.0, normal=out)
        v = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1))), (1.2, 1.2), 9.0, normal=out)
        limbs += [u, v]
        membranes.append(K.web(u, v, 2))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        for q, (r0, r1, z0, z1) in enumerate(((44.0, 56.0, 3.4, 3.4), (66.0, 80.0, 4.6, 4.6), (99.0, 111.0, 4.8, 4.0))):          # big solid blotches, two rows of them, the last over the eyes
            d = (4.0, 0.0, 0.0)[q] * s          # not quite in step
            x = rib(f"Bar{k}_{i}_{q}", f"{name}{k}", [near(side, (r0 * 3 + r1) / 4 + d), near(side, (r0 + r1 * 3) / 4 + d)], (1.3, 1.3), 4.0, normal=out)
            y = rib(f"BarIn{k}_{i}_{q}", f"{name}{k}", [near(side, r0 + d), P(r0 + 2.0 + d, c + s * z0), P(r1 - 2.0 + d, c + s * z1), near(side, r1 + d)], (1.3, 1.3), 4.0, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 2))
        for q, (r0, r1, z1, r2, z2) in enumerate(((56.0, 50.0, 24.0, 58.0, 32.0), (87.0, 82.0, 24.0, 93.0, 31.0))):          # a short thick leg, and its toes
            leg = rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [near(side, r0), P(r1, c + s * z1), P(r2, c + s * z2)], (4.4, 2.6), 6.0, normal=out, sway=WALK)
            limbs.append(leg)
            for v, (dr, dz) in enumerate(((8.0, 2.0), (0.0, 8.0))):
                limbs.append(rib(f"Toe{k}_{i}_{q}_{v}", f"Stride{k}_{i}_{q}", [K.along(leg, 0.97)[0], P(r2 + dr, c + s * (z2 + dz))], (1.4, 1.0), 5.0, normal=out, sway=WALK))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 2, every=9.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Keel{k}"] + [f"{w}{{k}}_{i}_{q}" for w in ("Bar", "BarIn") for i in range(2) for q in range(3)] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(1)] + [f"Toe{{k}}_{i}_{q}_{v}" for i in range(2) for q in range(2) for v in range(2)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "no hurry.", grow=[("stream", "Stride{k}_0_1", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "did not put it out.", grow=[("blade", "Stride{k}_1_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "tastes horrible.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "lives to be fifty.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Salamandra",
    "premise": "Two fire salamanders, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Fire salamanders (Salamandra salamandra)", "kept": ["two fat newt-like animals from above, tails to the heart, facing out", "two rows of big solid blotches down the back and tail", "a broad flat head with a solid patch over each eye, four short thick legs with splayed toes"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "No hurry."},
}
