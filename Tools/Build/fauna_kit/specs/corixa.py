"""The Corixa: two water boatmen, tail to tail.

THE REAL ANIMAL (Corixa punctata): it rows. Two long legs, flat and fringed like oars, and the rest of it a smooth striped boat with an enormous eye at each side of the bow. It carries its own air down with it, wrapped round it like foil. The males sing, under water, by rubbing something you would not expect them to sing with, and for its size it is the loudest animal there is. A person walking by a pond on a summer night can hear it, and thinks it is something else.

THE HYPERSEA'S: N = 2. Two smooth boat-shaped bodies seen from above, tails to the heart, facing out: fine solid bars across the shield, a solid patch on each wing case, two great solid eyes at the corners of a wide head, and one pair of very long fringed oars held straight out to the sides.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): row. Row. Sing.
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
    P = K.domed(a, -8.0, 19.0, 11.0, droop=0.3, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5.0, c + 6.0), P(14.0, c + 12.0), P(30.0, c + 16.6), P(48.0, c + 18.0), P(60.0, c + 17.4), P(70.0, c + 15.6), P(74.0, c + 18.6), P(84.0, c + 17.0), P(91.0, c + 9.0), P(93.0, c)], (2.8, 1.8), 5.0)          # one edge: a smooth boat of a body, a wide head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5.0, c - 6.0), P(14.0, c - 12.0), P(30.0, c - 16.6), P(48.0, c - 18.0), P(60.0, c - 17.4), P(70.0, c - 15.6), P(74.0, c - 18.6), P(84.0, c - 17.0), P(91.0, c - 9.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(20.5, -7.5, c), V(45.1, -10.0, c), V(69.7, -6.0, c), P(82.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 45.1)), V(45.1, -10.0, c), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 45.1))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it
    for q, (r0, r1) in enumerate(((52.0, 56.0), (60.0, 64.0), (68.0, 72.0))):          # fine solid bars over the shield
        u = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0))), (1.2, 1.2), 9.0, normal=out)
        v = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1))), (1.2, 1.2), 9.0, normal=out)
        limbs += [u, v]
        membranes.append(K.web(u, v, 2))
    point = rib(f"Lamp{k}", f"Fore{k}", [min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - 48.0)), P(40.0, c), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - 48.0))], (1.6, 1.6), 9.0, normal=out)          # the shield comes to a point
    limbs.append(point)
    limbs.append(rib(f"Crest{k}", f"Lamp{k}", [K.along(point, 0.5)[0], P(26.0, c + 5.0), P(12.0, c - 5.0)], (1.6, 1.6), 9.0, normal=out))          # where one wing case folds over the other
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        e = rib(f"Case{k}_{i}", f"{name}{k}", [K.along(side, t)[0] for t in (0.80, 0.84, 0.885, 0.92)], (1.2, 1.2), 6.0, normal=out)          # a great solid eye at the corner of the bow
        f = rib(f"CaseIn{k}_{i}", f"{name}{k}", [K.along(side, 0.795)[0], P(77.0, c + s * 9.0), P(83.0, c + s * 6.0), P(88.0, c + s * 6.0)], (1.2, 1.2), 6.0, normal=out)
        limbs += [e, f]
        membranes.append(K.web(e, f, 3))
        oar = rib(f"Oar{k}_{i}", f"{name}{k}", [K.along(side, 0.50)[0], P(50.0, c + s * 27.0), P(40.0, c + s * 36.0), P(20.0, c + s * 42.0), P(4.0, c + s * 42.6)], (3.4, 2.0), 6.0, normal=out, sway=WALK)          # an oar
        limbs.append(oar)
        for q, t in enumerate((0.60, 0.72, 0.84, 0.96)):
            at = K.along(oar, t)[0]
            r0, z0 = at[0] * math.cos(ang) + at[1] * math.sin(ang), at[2]
            limbs.append(rib(f"Wisp{k}_{i}_{q}", f"Oar{k}_{i}", [at, P(r0 - 6.0, z0 - s * 9.0)], (0.8, 0.5), 9.0, normal=out, sway=WALK))          # and its fringe
        limbs.append(rib(f"Stride{k}_{i}", f"{name}{k}", [K.along(side, 0.62)[0], P(68.0, c + s * 27.0), P(80.0, c + s * 34.0), P(88.0, c + s * 33.0)], (2.0, 1.0), 6.0, sway=WALK))          # a thin middle leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Crest{k}", "Keel{k}", "Belt{k}"] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(3)] + [f"{w}{{k}}_{i}" for w in ("Case", "CaseIn") for i in range(2)] + [f"Wisp{{k}}_{i}_{q}" for i in range(2) for q in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "row.", grow=[("stream", "Oar{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "row.", grow=[("blade", "Oar{k}_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "wrapped in air.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "sing.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Corixa",
    "premise": "Two water boatmen, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Lesser water boatmen (Corixa punctata)", "kept": ["two smooth boat-shaped bodies from above, tails to the heart, facing out", "fine solid bars over the shield, two great solid eyes at the corners of a wide head", "one pair of very long fringed oars"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Row. Row. Sing."},
}
