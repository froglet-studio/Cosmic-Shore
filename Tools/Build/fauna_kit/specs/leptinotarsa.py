"""The Leptinotarsa: two Colorado beetles, tail to tail.

THE REAL ANIMAL (Leptinotarsa decemlineata): ten lines, says its name, and it has ten. It lived quietly on a weed in the Rocky Mountains until somebody planted potatoes beside it. It then crossed America at about a hundred kilometres a year, and afterwards the sea. People have been picking it off by hand ever since, and in two wars each side was sure the other had dropped it from aeroplanes.

THE HYPERSEA'S: N = 2. Two round domed beetles seen from above, tails to the heart, facing out, with solid stripes running the length of the wing cases and open ones between, a short collar, a small round head, two short feelers and six short legs.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): eat. Walk to the next one. Eat.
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
    P = K.domed(a, -8.0, 32.0, 19.0, droop=0.8, vane=0)          # drawn from above, then lifted: a domed back, legs bent down
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    wide = lambda r: 32.0 * max(0.0, 1.0 - ((r - 42.0) / 42.0) ** 2) ** 0.5          # half the width of the wing cases
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(7.0, 11.0), P(18.0, -8.0 + wide(18.0)), P(32.0, -8.0 + wide(32.0)), P(48.0, -8.0 + wide(48.0)), P(62.0, -8.0 + wide(62.0)), P(72.0, 14.0), P(76.0, 14.4), P(85.0, 9.0), P(89.0, -1.0), P(96.0, -3.0), P(99.0, -8.0)], (2.8, 1.8), 5.0)          # one edge: wing case, collar, head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, -27.0), P(18.0, -8.0 - wide(18.0)), P(32.0, -8.0 - wide(32.0)), P(48.0, -8.0 - wide(48.0)), P(62.0, -8.0 - wide(62.0)), P(72.0, -30.0), P(76.0, -30.4), P(85.0, -25.0), P(89.0, -15.0), P(96.0, -13.0), K.along(top, 0.985)[0]], (2.8, 1.8), 5.0)          # the other
    limbs += [top, low]
    limbs.append(rib(f"Keel{k}", f"Fore{k}", [K.along(top, 0.03)[0], V(21.0, -10.5, -8.0), V(46.2, -14.0, -8.0), V(71.4, -8.4, -8.0), P(84.0, -8.0)], (1.6, 1.0), 9.0, normal=out))          # the belly: what is under the back when it is seen from the side
    limbs.append(rib(f"Belt{k}", f"Fore{k}", [min((K.along(top, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 46.2)), V(46.2, -14.0, -8.0), min((K.along(low, i / 40)[0] for i in range(41)), key=lambda q: abs(math.hypot(q[0], q[1]) - 46.2))], (1.4, 1.4), 9.0, normal=out))          # and a hoop under it, so the belly hangs from both sides
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.60)[0], P(71.0, -8.0), K.along(low, 0.63)[0]], (1.8, 1.8), 6.0, normal=out))          # where the wing cases end
    for q, (u, v) in enumerate(((0.80, 0.60), (0.42, 0.20), (-0.20, -0.42), (-0.60, -0.80))):          # solid stripes, the length of the back
        side, name = (top, "Fore") if u > 0 else (low, "Hind")
        a = rib(f"Bar{k}_{q}", f"{name}{k}", [K.along(side, 0.03)[0]] + [P(r, -8.0 + u * wide(r)) for r in (18.0, 40.0, 58.0, 68.0)], (1.2, 1.2), 14.0, normal=out)
        b = rib(f"BarIn{k}_{q}", f"{name}{k}", [K.along(side, 0.03)[0]] + [P(r, -8.0 + v * wide(r)) for r in (18.0, 40.0, 58.0, 68.0)], (1.2, 1.2), 14.0, normal=out)
        limbs += [a, b]
        membranes.append(K.web(a, b, 3, every=4.0))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        limbs.append(rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.90)[0], P(103.0, -8.0 + s * 9.0), P(111.0, -8.0 + s * 15.0)], (1.4, 2.4), 4.0, normal=out, sway=WAG))          # a feeler, thick at the end
        for q, (t, dr) in enumerate(((0.25, -11.0), (0.44, 2.0), (0.66, 10.0))):
            root = K.along(side, t)[0]
            r0 = (28.0, 47.0, 73.0)[q]
            z0 = (-8.0 + s * wide(r0)) if q < 2 else -8.0 + s * 15.4
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"{name}{k}", [root, P(r0 + 0.4 * dr, z0 + s * 4.0), P(r0 + dr, z0 + s * 7.0), P(r0 + 1.5 * dr, z0 + s * 10.5)], (3.0, 1.0), 6.0, sway=WALK))          # a short leg
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Hind{k}", 3, every=4.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"{w}{{k}}_{q}" for w in ("Bar", "BarIn") for q in range(4)] + [f"Mask{{k}}_{i}" for i in range(2)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "eat.", grow=[("stream", "Mask{k}_0", 0.5, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "walk to the next one.", grow=[("blade", "Stride{k}_0_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "ten lines.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "eat.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Leptinotarsa",
    "premise": "Two striped potato beetles, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Colorado potato beetles (Leptinotarsa decemlineata)", "kept": ["two round domed beetles from above, tails to the heart, facing out", "solid stripes the length of the wing cases with open ones between", "a short collar, a small round head, short feelers, six short legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Eat. Walk to the next one. Eat."},
}
