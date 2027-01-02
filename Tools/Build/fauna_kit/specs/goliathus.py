"""The Goliathus: two goliath beetles, tail to tail.

THE REAL ANIMAL (Goliathus goliatus): the grub weighs a hundred grams, which is more than the beetle. It needs meat, or something like it, which is unusual, and it eats alone, because otherwise it eats the others. The beetle that comes out drinks sap and fruit juice, is as big as a hand, and flies with a noise like a small helicopter with its wing cases shut.

THE HYPERSEA'S: N = 2. Two enormous broad beetles seen from above, tails to the heart, facing out, dark solid wing cases meeting in a straight open seam, a great round shield in front striped solid from end to end, a square head with a forked horn, and six strong hooked legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): climb. Drink. Take off, loudly.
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
    P = K.domed(a, -8.0, 26.0, 14.0, droop=0.8, vane=0)          # drawn from above, then lifted: a domed back, legs bent down
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(8.0, 6.0), P(20.0, 13.0), P(36.0, 16.0), P(52.0, 16.6), P(59.0, 14.6), P(65.0, 18.4), P(76.0, 17.4), P(87.0, 8.0), P(91.0, 1.0), P(101.0, 0.6), P(102.0, -8.0)], (3.0, 1.8), 5.0)          # one edge: wing case, shield, head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(8.0, -22.0), P(20.0, -29.0), P(36.0, -32.0), P(52.0, -32.6), P(59.0, -30.6), P(65.0, -34.4), P(76.0, -33.4), P(87.0, -24.0), P(91.0, -17.0), P(101.0, -16.6), K.along(top, 0.985)[0]], (3.0, 1.8), 5.0)          # the other
    limbs += [top, low]
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(21.5, -9.7, -8.0), V(47.3, -13.0, -8.0), V(73.1, -7.8, -8.0), P(86.0, -8.0)], (1.6, 1.0), 9.0, normal=out))          # the belly: what is under the back when it is seen from the side
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.585)[0], P(57.0, 5.0), P(57.0, -8.0), P(57.0, -21.0), K.along(low, 0.60)[0]], (2.0, 2.0), 6.0, normal=out))          # where the shield begins
    lampn = len(limbs) - 1
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        a = rib(f"Crest{k}_{i}", f"{name}{k}", [K.along(side, t)[0] for t in (0.06, 0.18, 0.30, 0.42, 0.52)], (1.2, 1.2), 14.0, normal=out)          # a dark wing case, solid
        b = rib(f"CrestIn{k}_{i}", f"{name}{k}", [K.along(side, 0.05)[0]] + [P(r, -8.0 + s * 2.2) for r in (20.0, 32.0, 44.0, 54.0)], (1.2, 1.2), 14.0, normal=out)
        limbs += [a, b]
        membranes.append(K.web(a, b, 3, every=4.0))
        for q, (u, v) in enumerate(((21.6, 15.0), (10.0, 3.6))):          # solid stripes down the shield
            c = rib(f"Bar{k}_{i}_{q}", f"Lamp{k}", [K.along(limbs[lampn], 0.5 - s * u / 44.0)[0], P(74.0, -8.0 + s * u), P(86.0, -8.0 + s * u * 0.62)], (1.2, 1.2), 14.0, normal=out)
            d = rib(f"BarIn{k}_{i}_{q}", f"Lamp{k}", [K.along(limbs[lampn], 0.5 - s * v / 44.0)[0], P(74.0, -8.0 + s * v), P(87.0, -8.0 + s * v * 0.62)], (1.2, 1.2), 14.0, normal=out)
            limbs += [c, d]
            membranes.append(K.web(c, d, 2, every=4.0))
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.975)[0], P(108.0, -8.0 + s * 3.0), P(116.0, -8.0 + s * 9.0)], (2.6, 1.2), 4.0, normal=out, sway=WAG))          # half of a forked horn
        for q, (t, r0, z0, dr) in enumerate(((0.26, 26.0, 22.6, -9.0), (0.48, 50.0, 24.6, 0.0), (0.74, 76.0, 25.0, 8.0))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, t)[0], P(r0 + 0.6 * dr, -8.0 + s * (z0 + 7.0)), P(r0 + 1.8 * dr, -8.0 + s * (z0 + 12.0)), P(r0 + 3.2 * dr + (3.0 if q == 1 else 0.0), -8.0 + s * (z0 + 16.6))], (4.4, 1.4), 6.0, sway=WALK))          # a strong hooked leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=4.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{i}_{q}" for w in ("Bar", "BarIn") for i in range(2) for q in range(2)] + [f"{w}{{k}}_{i}" for w in ("Crest", "CrestIn") for i in range(2)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "climb.", grow=[("stream", "Stride{k}_0_2", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "drink.", grow=[("blade", "Mask{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "heavier, once.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "take off, loudly.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Goliathus",
    "premise": "Two goliath beetles, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Goliath beetles (Goliathus goliatus)", "kept": ["two enormous broad beetles from above, tails to the heart, facing out", "dark solid wing cases with a straight open seam", "a great round shield striped solid, a square head with a forked horn"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Climb. Drink. Take off, loudly."},
}
