"""The Prionotus: two sea robins, tail to tail.

THE REAL ANIMAL (Prionotus carolinus): a fish that walks. The first three rays of each breast fin have come loose and turned into legs, and the legs can taste: it strolls over the sand and digs where the sand tastes of something. The rest of the fin is a wing it opens when it is startled. It grunts by drumming on its own swim bladder.

THE HYPERSEA'S: N = 2. Two fish seen from above, tails to the heart, facing out: a broad bony head with a notched snout and two eyes close together, a body that tapers away, two great fans of fins spread like a bird's wings with a solid border, and three loose fingers in front of each fan, walking.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): stroll, tasting.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4, c + 9), P(9, c + 12), P(14, c + 3.4), P(24, c + 4.4), P(38, c + 7), P(52, c + 10.5), P(64, c + 14), P(76, c + 17), P(86, c + 17), P(96, c + 12), P(104, c + 9), P(107, c + 5), P(100.0, c)], (2.8, 1.8), 5.0)          # one edge: a tail fin, a tapering body, a broad armoured head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4, c - 9), P(9, c - 12), P(14, c - 3.4), P(24, c - 4.4), P(38, c - 7), P(52, c - 10.5), P(64, c - 14), P(76, c - 17), P(86, c - 17), P(96, c - 12), P(104, c - 9), P(107, c - 5), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        rim = rib(f"Vane{k}_{i}", f"{name}{k}", [K.along(side, 0.74)[0], P(76.0, c + s * 32.0), P(72.0, c + s * 42.0), P(60.0, c + s * 42.0), P(46.0, c + s * 40.0), P(36.0, c + s * 33.0), P(33.0, c + s * 24.0), K.along(side, 0.60)[0]], (2.2, 1.2), 5.0, normal=out, sway=WAG)          # a fan spread like a wing
        inn = rib(f"VaneIn{k}_{i}", f"{name}{k}", [K.along(side, 0.72)[0], P(71.0, c + s * 30.0), P(67.0, c + s * 35.0), P(60.0, c + s * 35.0), P(50.0, c + s * 33.0), P(43.0, c + s * 28.0), P(41.0, c + s * 23.0), K.along(side, 0.60)[0]], (1.2, 1.0), 6.0, normal=out, sway=WAG)
        limbs += [rim, inn]
        membranes.append(K.web(rim, inn, 2, every=4.0))
        for q, t in enumerate((0.38, 0.57, 0.76)):          # the rays of the fan
            limbs.append(rib(f"Vein{k}_{i}_{q}", f"{name}{k}", [K.along(side, 0.69)[0], P(60.0 - 2.5 * q, c + s * (23.0 - q)), K.along(inn, t)[0]], (1.0, 0.8), 12.0, normal=out, sway=WAG))
        fan = rib(f"Rachis{k}_{i}", f"{name}{k}", [K.along(side, 0.13)[0], P(9.0, c + s * 5.0), P(4.0, c + s * 3.0)], (1.2, 1.0), 5.0, normal=out, sway=WAG)          # half a fan of a tail
        fin = rib(f"RachisIn{k}_{i}", f"{name}{k}", [K.along(side, 0.12)[0], P(9.0, c + s * 13.0), P(5.0, c + s * 13.0)], (1.2, 1.0), 5.0, normal=out, sway=WAG)
        limbs += [fan, fin]
        membranes.append(K.web(fan, fin, 2, every=4.0))
        for q in range(3):          # three loose fingers, walking
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [K.along(side, 0.80 + 0.03 * q)[0], P(84.0 + 5.0 * q, c + s * (23.0 - 1.0 * q)), P(91.0 + 6.0 * q, c + s * (27.0 - 2.0 * q)), P(98.0 + 6.0 * q, c + s * (25.0 - 3.0 * q))], (1.4, 0.8), 6.0, normal=out, sway=WALK))
        limbs.append(rib(f"Ring{k}_{i}", f"{name}{k}", [K.along(side, 0.88)[0], P(88.0, c + s * 6.0), P(83.0, c + s * 2.5), P(78.0, c + s * 6.0), P(83.0, c + s * 9.5), P(88.0, c + s * 6.0)], (1.6, 1.6), 4.0, normal=out))          # an eye
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=4.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Ring{k}_0", "Ring{k}_1"] + [f"{w}{{k}}_{i}" for w in ("Vane", "VaneIn", "Rachis", "RachisIn") for i in range(2)] + [f"Vein{{k}}_{i}_{q}" for i in range(2) for q in range(3)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "stroll, tasting.", grow=[("stream", "Stride{k}_0_0", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "open the wings.", grow=[("blade", "Stride{k}_1_1", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "grunts.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a fish that walks.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Prionotus",
    "premise": "Two sea robins, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sea robins (Prionotus carolinus)", "kept": ["two fish from above, tails to the heart, facing out", "two great fans of fins spread like wings with a solid border", "three loose fingers in front of each fan, a broad bony head, a body that tapers away"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Stroll, tasting."},
}
