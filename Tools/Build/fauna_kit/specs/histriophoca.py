"""The Histriophoca: two ribbon seals, tail to tail.

THE REAL ANIMAL (Histriophoca fasciata): a black seal somebody has gift-wrapped. One white ribbon goes round the neck, one round the hips, and one in a ring round each front flipper, and that is all of them. It lives on the drifting ice of the Bering Sea and hardly ever comes near land, so that few people have met one, and those say that it looked at them and did not go away, never having been told to. On ice it wriggles like a dropped fish, and is faster than a man running.

THE HYPERSEA'S: N = 2. Two round seals seen from above, tails to the heart, facing out: a broad solid ribbon round the neck, another round the hips, a solid ring on each shoulder with the front flipper coming out of the middle of it, two hind flippers held together and a small round head.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): look at you. Do not go away.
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
    P = K.domed(a, -8.0, 21.0, 17.0, droop=0.2, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, c + 5.0), P(10.0, c + 6.0), P(16.0, c + 7.6), P(30.0, c + 14.0), P(46.0, c + 19.0), P(62.0, c + 20.0), P(74.0, c + 17.0), P(84.0, c + 12.0), P(90.0, c + 10.6), P(99.0, c + 13.0), P(109.0, c + 11.6), P(116.0, c + 7.0), P(121.0, c + 5.0), P(124.0, c)], (2.8, 1.8), 5.0)          # one edge: hind flippers, a round body, a neck, a small round head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4.0, c - 5.0), P(10.0, c - 6.0), P(16.0, c - 7.6), P(30.0, c - 14.0), P(46.0, c - 19.0), P(62.0, c - 20.0), P(74.0, c - 17.0), P(84.0, c - 12.0), P(90.0, c - 10.6), P(99.0, c - 13.0), P(109.0, c - 11.6), P(116.0, c - 7.0), P(121.0, c - 5.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(23.0, -13.5, c), V(50.6, -18.0, c), V(78.2, -10.8, c), P(92.0, c)], (1.6, 1.0), 9.0, normal=out))          # the belly line
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 50.6)), V(50.6, -18.0, c), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 50.6))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it
    for q, (r0, r1) in enumerate(((25.0, 33.0), (82.0, 90.0))):          # a ribbon round the hips and one round the neck
        u = rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r0))), (1.2, 1.2), 9.0, normal=out)
        v = rib(f"BarIn{k}_{q}", f"Fore{k}", K.across(P, ang, c, min((K.along(top, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1)), min((K.along(low, j / 60)[0] for j in range(61)), key=lambda p: abs(math.hypot(p[0], p[1]) - r1))), (1.2, 1.2), 9.0, normal=out)
        limbs += [u, v]
        membranes.append(K.web(u, v, 2))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        x = rib(f"Case{k}_{i}", f"{name}{k}", [near(side, 50.0), P(47.0, c + s * 11.0), P(54.0, c + s * 5.0), P(66.0, c + s * 5.0), P(74.0, c + s * 10.0), near(side, 74.0)], (1.4, 1.4), 5.0, normal=out)          # a ring round the shoulder, solid
        y = rib(f"CaseIn{k}_{i}", f"{name}{k}", [near(side, 56.0), P(54.0, c + s * 14.0), P(58.0, c + s * 10.4), P(63.0, c + s * 10.4), P(67.0, c + s * 14.0), near(side, 68.0)], (1.4, 1.4), 5.0, normal=out)
        limbs += [x, y]
        membranes.append(K.web(x, y, 3))
        limbs.append(rib(f"Oar{k}_{i}", f"{name}{k}", [near(side, 64.0), P(58.0, c + s * 31.0), P(44.0, c + s * 39.0), P(41.0, c + s * 34.0), P(52.0, c + s * 26.0), near(side, 57.0)], (2.2, 1.6), 5.0, normal=out, sway=WALK))          # a front flipper
        limbs.append(rib(f"Fan{k}_{i}", f"{name}{k}", [near(side, 16.0), P(8.0, c + s * 13.0), P(3.0, c + s * 17.0), P(3.0, c + s * 9.0), near(side, 8.0)], (2.0, 1.4), 4.0, normal=out, sway=WAG))          # a hind flipper
        limbs.append(rib(f"Lamp{k}_{i}", f"{name}{k}", [near(side, 112.0), P(108.0, c + s * 8.0), P(106.0, c + s * 5.0), P(110.0, c + s * 4.0)], (2.2, 2.2), 3.0, normal=out))          # an eye
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Keel{k}", "Belt{k}"] + [f"{w}{{k}}_{i}" for w in ("Case", "CaseIn", "Lamp") for i in range(2)] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "gift-wrapped.", grow=[("stream", "Oar{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "never told to go away.", grow=[("blade", "Oar{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Oar{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "faster than a man running.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "looks at you.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Histriophoca",
    "premise": "Two ribbon seals, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Ribbon seals (Histriophoca fasciata)", "kept": ["two round seals from above, tails to the heart, facing out", "a broad solid ribbon round the neck and one round the hips", "a solid ring on each shoulder with the flipper coming out of it, a small round head"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Look at you. Do not go away."},
}
