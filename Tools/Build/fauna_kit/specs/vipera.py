"""The Vipera: two adders, and it is a dance, and it is also a fight.

THE REAL ANIMAL (Vipera berus): in April, on a bank in the sun, two of them go up. They wind round each other from the tail to the neck and rise off the ground, and each one leans on the other and tries to press the other down. Nobody bites. Nobody has ever been bitten in one of these. It goes on until one of them has had enough and lies flat, and then they unwind, and he goes home by himself through the heather.
THE HYPERSEA'S: N = 2. Two long snakes wound round one another like a rope, crossing at the heart, each with a flat arrow of a head, a tongue out, and a thin tail.

PRISMS: 5 down each back (10) + 1 sting = 11.
MOTION (science): the rope turns and tightens. The heads lean.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 176.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -6.0], [0, 0, -130.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

LEAN = {"dir": [0, 1, 0], "amp": 7.0, "waves": 0.3, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 0.0
TURN = 2 * math.pi / 58.0
for k, a in enumerate(K.angles(N)):
    def C(z, r, dz=0.0, a=a):          # a place on a rope of two
        return K.polar(r, a - TURN * z, -z + dz)
    def fat(z):
        return 5.6 * min(1.0, (z + 8.0) / 26.0) * min(1.0, (140.0 - z) / 84.0) + 0.6
    zs = [9.0 * q for q in range(1, 15)]
    back = rib(f"Side{k}", None, [K.polar(1.8, a, -1.6)] + [C(z, 14.0 * min(1.0, z / 22.0) + 0.5 * fat(z)) for z in zs], (2.6, 1.4), 9.0)          # the ridge of a back
    limbs.append(back)
    e = K.along(back, 0.02)[0]
    for i, g in enumerate((1.0, -1.0)):
        side = rib(f"Flank{k}_{i}", f"Side{k}", [e] + [C(z, 14.0 * min(1.0, z / 22.0) - 0.4 * fat(z), g * fat(z)) for z in zs], (1.4, 1.2), 12.0)
        limbs.append(side)
        membranes.append(K.web(back, side, 2))
    prisms += K.plates(back, (0.16, 0.32, 0.48, 0.64, 0.80), (0.5, 1.9, 4.8))
    def H(z, w, a=a):          # a neck and a flat head, leaning out
        r = 5.0 + 18.0 * math.sin(min(1.0, z / 26.0) * math.pi / 2)
        return K.polar(r + w, a, 0.84 * z)
    for i, g in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", None, [K.polar(1.8, a, -1.6), H(6.0, 3.0 * g), H(14.0, 3.2 * g), H(20.0, 3.2 * g), H(25.0, 6.8 * g), H(31.0, 6.4 * g), H(38.0, 4.6 * g), H(45.0, 0.8 * g)], (2.6, 2.4), 5.0, sway=LEAN))
        limbs.append(rib(f"Lamp{k}_{i}", f"Mask{k}_{i}", [K.along(limbs[-1], 0.74)[0]] + [H(33.0 + 2.4 * math.sin(q * 2 * math.pi / 6), (5.8 - 2.2 * math.cos(q * 2 * math.pi / 6)) * g) for q in range(7)], (1.8, 1.8), 3.0))
    membranes.append(K.web(f"Mask{k}_0", f"Mask{k}_1", 2))
    tip = K.along(next(l for l in limbs if l["name"] == f"Mask{k}_0"), 0.99)[0]
    for i, g in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Barb{k}_{i}", f"Mask{k}_0", [tip, H(48.0, 0.4 * g), H(52.0, 2.6 * g)], (0.8, 0.4), 4.0, sway=LEAN))          # a tongue
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Flank{k}_0", "Flank{k}_1", "Lamp{k}_0", "Lamp{k}_1", "Barb{k}_0", "Barb{k}_1", "Mask{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "lean on him until he lies flat.", grow=[("stream", "Mask{k}_0", 0.8, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "nobody has ever been bitten.", grow=[("blade", "Mask{k}_0", 0.8, (1.0, 0.0, -0.3), 6.0)], thorns=["Side{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "round and round and up.", grow=[("prop", "Mask{k}_0", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "home by himself through the heather.", grow=[("thread", "Mask{k}_0", 0.8, (1.0, 0.0, 0.3), 14.0)]),
}


SPEC = {
    "species": "Vipera",
    "premise": "It is a dance, and it is also a fight.",
    "role": "predator",
    "symmetry": N,
    "lead": 44.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Two adders dancing (Vipera berus)", "kept": ["two long snakes wound round one another", "a flat arrow of a head with its tongue out"],
              "changed": ["they cross at the heart and never let go", "one sting between the two of them"], "vessel": "no hull is two animals"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "The rope turns and tightens. The heads lean."},
}
