"""The Didinium: two barrels, back to back.

THE REAL ANIMAL (Didinium nasutum): one cell, a barrel with a pointed snout and two belts of beating hairs, that eats almost nothing but Paramecium, which is bigger than it is. It spins along at random until the snout touches one, fires a sheaf of threads into it, and swallows it whole, stretching itself over its dinner like a sock over a melon. It can do that a dozen times a day. When there are none left it wraps itself up and waits, for years if it must.

THE HYPERSEA'S: N = 2. Two barrels, flat ends to the heart, snouts outward: two belts of long close hairs, one round the middle and one round the shoulder, a solid cone of a snout, and a solid bent nucleus like a horseshoe.

PRISMS: 4 along one edge of each (8) + 1 near each back (2) + 1 sting = 11.
MOTION (science): spin until it bumps.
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
    P = K.domed(a, -8.0, 30.0, 12.0, droop=0.6, vane=0)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -8.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(5, c + 6), P(12, c + 16), P(22, c + 23), P(36, c + 26), P(52, c + 26), P(64, c + 23), P(72, c + 16), P(76, c + 9), P(84, c + 6), P(94, c + 4), P(99.0, c)], (2.8, 1.8), 5.0)          # one edge: a barrel, then a snout
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(5, c - 6), P(12, c - 16), P(22, c - 23), P(36, c - 26), P(52, c - 26), P(64, c - 23), P(72, c - 16), P(76, c - 9), P(84, c - 6), P(94, c - 4), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    for q, t0 in enumerate((0.30, 0.60)):          # the two belts
        limbs.append(rib(f"Bar{k}_{q}", f"Fore{k}", K.across(P, ang, c, K.along(top, t0)[0], K.along(low, t0 + 0.012)[0]), (1.8, 1.8), 9.0, normal=out))
    u = rib(f"Crest{k}", f"Fore{k}", [K.along(top, 0.80)[0], P(88.0, c + 9.0), P(110.0, c + 1.0)], (1.6, 0.8), 5.0, normal=out)          # the snout, a solid cone
    v = rib(f"CrestIn{k}", f"Hind{k}", [K.along(low, 0.80)[0], P(88.0, c - 9.0), P(110.0, c - 1.0)], (1.6, 0.8), 5.0, normal=out)
    limbs += [u, v]
    membranes.append(K.web(u, v, 4))
    m = K.along(limbs[-4], 0.80)[0]          # the horseshoe nucleus, solid, hanging from the first belt
    g0 = rib(f"Lobe{k}", f"Bar{k}_0", [m, P(44.0, c - 15.0), P(52.0, c - 11.0), P(55.0, c), P(52.0, c + 11.0), P(43.0, c + 14.0)], (1.4, 1.0), 5.0, normal=out)
    g1 = rib(f"LobeIn{k}", f"Bar{k}_0", [m, P(42.0, c - 8.5), P(46.0, c - 6.0), P(47.5, c), P(46.0, c + 6.0), P(42.0, c + 8.5)], (1.4, 1.0), 5.0, normal=out)
    limbs += [g0, g1]
    membranes.append(K.web(g0, g1, 2))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        for q, (t, r2, z2) in enumerate(((0.26, 20.0, 37.0), (0.30, 27.0, 39.5), (0.34, 35.0, 39.5), (0.56, 62.0, 38.0), (0.60, 69.0, 35.0), (0.64, 77.0, 31.0))):          # the hairs of the belts, at the sides
            a0 = K.along(side, t)[0]
            limbs.append(rib(f"Quill{k}_{i}_{q}", f"{name}{k}", [a0, K.lerp(a0, P(r2, c + s * z2), 0.5), P(r2, c + s * z2)], (1.0, 0.4), 5.0, normal=out))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Crest{k}", "CrestIn{k}", "Lobe{k}", "LobeIn{k}"] + [f"Bar{{k}}_{q}" for q in range(2)] + [f"Quill{{k}}_{i}_{q}" for i in range(2) for q in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "spins until it bumps.", grow=[("stream", "Hind{k}", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "fires its threads.", grow=[("blade", "Fore{k}", 0.7, (1.0, 0.0, -0.3), 5.0)], thorns=["Hind{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "eats what is bigger.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "waits for years.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Didinium",
    "premise": "Two barrels with snouts, back to back.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Didinium (Didinium nasutum)", "kept": ["two barrels, flat ends to the heart, snouts outward", "two belts of long close hairs, a solid cone of a snout", "a solid nucleus like a horseshoe"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Spin until it bumps."},
}
