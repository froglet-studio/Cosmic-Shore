"""The Saturnia: two emperor moths, tail to tail.

THE REAL ANIMAL (Saturnia pavonia): four eyes, and none of them is for seeing with. She sits in the heather in April doing nothing, and he, who has feathers for a nose, comes to her across the moor from a mile or two upwind, in the sunshine, in a straight line. Neither of them has ever eaten anything or ever will. A French schoolmaster once left one in a cage in his study and that night had forty great moths flying round the lamp, and spent the rest of his life finding out how.

THE HYPERSEA'S: N = 2. Two broad moths seen from above, wings spread, tails to the heart, facing out: one solid round eye on every wing, four to a moth, a pale border inside the edge, a fat furry body and feathered feelers.

PRISMS: 4 along one edge of each (8) + 1 near each tail (2) + 1 sting = 11.
MOTION (science): sit in the heather. Be found.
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
    P = K.domed(a, -20.0, 5.0, 3.0, droop=0, vane=0.45)          # drawn from above, then lifted
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    ang = a
    c = -20.0          # the line down the middle of it
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4, c + 4), P(8, c + 14), P(12, c + 30), P(20, c + 41), P(32, c + 45), P(43, c + 40), P(48, c + 27), P(51, c + 38), P(56, c + 49), P(66, c + 53), P(78, c + 54), P(88, c + 51), P(88, c + 36), P(82, c + 18), P(82, c + 5), P(90, c + 6.4), P(97, c + 5), P(101.0, c)], (2.6, 1.8), 5.0)          # the edge of both wings, then the head
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(4, c - 4), P(8, c - 14), P(12, c - 30), P(20, c - 41), P(32, c - 45), P(43, c - 40), P(48, c - 27), P(51, c - 38), P(56, c - 49), P(66, c - 53), P(78, c - 54), P(88, c - 51), P(88, c - 36), P(82, c - 18), P(82, c - 5), P(90, c - 6.4), P(97, c - 5), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # the other side
    limbs += [top, low]
    prisms += K.plates(low, (0.24, 0.32, 0.40, 0.48), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.12,), (0.5, 1.9, 4.6))
    a = rib(f"Core{k}", f"Fore{k}", [K.along(top, 0.02)[0]] + [P(r, c + w) for r, w in ((14.0, 2.4), (28.0, 3.6), (42.0, 3.0), (50.0, 4.4), (60.0, 4.4))], (1.4, 1.4), 9.0, normal=out)          # a solid furred body
    b = rib(f"CoreIn{k}", f"Hind{k}", [K.along(low, 0.02)[0]] + [P(r, c - w) for r, w in ((14.0, 2.4), (28.0, 3.6), (42.0, 3.0), (50.0, 4.4), (60.0, 4.4))], (1.4, 1.4), 9.0, normal=out)
    limbs += [a, b]
    membranes.append(K.web(a, b, 3, every=4.0))
    for i, (side, name, s) in enumerate(((top, "Fore", 1.0), (low, "Hind", -1.0))):
        near = lambda side, r: min((K.along(side, j / 80)[0] for j in range(8, 81)), key=lambda p: abs(math.hypot(p[0], p[1]) - r))
        for q, (tt, r0, z0, w) in enumerate(((0.17, 27.0, 27.0, 6.6), (0.60, 68.0, 32.0, 6.6))):          # an eye on every wing: solid, with a ring outside it
            m = w if q == 0 else -w
            x = rib(f"Bar{k}_{i}_{q}", f"{name}{k}", [K.along(side, tt)[0], P(r0 - m, c + s * (z0 + 1.0)), P(r0 - m * 0.2, c + s * (z0 + w)), P(r0 + m, c + s * z0)], (1.3, 1.3), 4.0, normal=out)
            y = rib(f"BarIn{k}_{i}_{q}", f"Bar{k}_{i}_{q}", [K.along(x, min((j / 40 for j in range(41)), key=lambda j: math.dist(K.along(x, j)[0], P(r0 - m, c + s * (z0 + 1.0)))))[0], P(r0 - m * 0.2, c + s * (z0 - w)), P(r0 + m, c + s * (z0 - 0.6))], (1.3, 1.3), 4.0, normal=out)
            limbs += [x, y]
            membranes.append(K.web(x, y, 3, every=4.0))
        limbs.append(rib(f"Vein{k}_{i}", f"{name}{k}", [K.along(side, 0.465)[0], P(43.0, c + s * 16.0), P(50.0, c + s * 6.0)], (1.2, 1.2), 9.0, normal=out))          # the front edge of the hind wing
        limbs.append(rib(f"Edge{k}_{i}", f"{name}{k}", [K.along(side, 0.60)[0], P(58.0, c + s * 38.0), P(56.0, c + s * 18.0), P(54.0, c + s * 5.0)], (1.2, 1.2), 9.0, normal=out))          # the pale border inside the edge of the front wing
        horn = rib(f"Mask{k}_{i}", f"{name}{k}", [K.along(side, 0.955)[0], P(106.0, c + s * 10.0), P(114.0, c + s * 19.0)], (1.4, 0.8), 5.0, normal=out, sway=WAG)          # a feathered feeler
        limbs.append(horn)
        for v, (tt, dr, dz) in enumerate(((0.45, 6.0, -1.0), (0.70, 6.0, -1.0), (0.45, -3.0, 6.0), (0.70, -3.0, 6.0))):
            p = K.along(horn, tt)[0]
            r = math.hypot(p[0], p[1]); 
            limbs.append(rib(f"Toe{k}_{i}_{v}", f"Mask{k}_{i}", [p, P(r + dr, c + s * ({0.45: 9.0, 0.70: 13.6}[tt] + dz))], (0.8, 0.5), 6.0, normal=out, sway=WAG))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    membranes.append(K.web(f"Fore{k}", f"Core{k}", 3, every=4.0))
    membranes.append(K.web(f"CoreIn{k}", f"Hind{k}", 3, every=4.0))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Core{k}", "CoreIn{k}"] + [f"{w}{{k}}_{i}" for w in ("Vein", "Edge") for i in range(2)] + [f"{w}{{k}}_{i}_{q}" for w in ("Bar", "BarIn") for i in range(2) for q in range(2)] + [f"Toe{{k}}_{i}_{v}" for i in range(2) for v in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "be found.", grow=[("stream", "Mask{k}_0", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "feathers for a nose.", grow=[("blade", "Mask{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "never eaten anything.", grow=[("prop", "Hind{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "four eyes.", grow=[("thread", "Fore{k}", 0.5, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "thin": ["Fore", "Hind"],
    "species": "Saturnia",
    "premise": "Two emperor moths, tail to tail.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.9,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Emperor moths (Saturnia pavonia)", "kept": ["two broad moths from above with their wings spread, tails to the heart, facing out", "one solid round eye on every wing, four to a moth", "a fat furry body, feathered feelers"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Sit in the heather. Be found."},
}
