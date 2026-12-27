"""The CombJelly: a clear egg with rows of tiny combs running from end to end, and from a pocket on each side one very long line hung with fine side threads.

THE REAL ANIMAL (Pleurobrachia, the sea gooseberry): it does not sting and it does not pulse. The combs beat, and light runs down them.
THE HYPERSEA'S: N = 2, seen from the side. The Nettle pulses and trails arms; this one is an egg on oars.

PRISMS: 3 on the outer comb row and 1 on the line a side, + 1 sting = 9.
MOTION (science): the egg holds its shape; a wave of light and lift runs down the combs; the two lines stream.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

LINE = {"dir": [1, 0.6, 0], "amp": 6.0, "waves": 1.1, "pow": 1.4}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 24.0], [0, 0, -LONG - 48.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(2.0, 4.2), P(9.6, 3.2), P(8.4, 7.4), P(5.4, 10.8), P(2.0, 12.6), P(0.3, 12.8)], (1.5, 1.2), 1.7)
    side = rib(f"Side{k}", None, [P(2.0, 4.2), P(9.6, 3.2), P(14.0, -2.6), P(16.4, -11.0), P(15.6, -20.0), P(11.0, -28.0), P(5.0, -32.6), P(0.4, -33.6)], (1.7, 1.4), 2.0)
    limbs += [cap, side]
    for j, (sc, r) in enumerate(((0.36, 0), (0.72, 0))):          # two inner comb rows a side: lines of longitude
        row = rib(f"Row{k}_{j}", "Core", [P(0.4, 1.0), P(6.4 * sc + 0.4, 6.0), P(12.0 * sc + 0.4, 0.4), P(15.6 * sc, -7.0), P(16.4 * sc, -15.0), P(13.6 * sc, -24.0), P(5.0 * sc, -31.4)], (0.8, 0.8), 2.0)
        limbs.append(row)
        for i in range(6):          # the combs: short bars set across the row
            c, d = K.rz(K.along(row, 0.18 + 0.13 * i)[0]), K.rz(K.along(row, 0.22 + 0.13 * i)[0])
            l = math.hypot(d[0] - c[0], d[1] - c[1])
            u, v = -(d[1] - c[1]) / l * 1.5, (d[0] - c[0]) / l * 1.5
            limbs.append(rib(f"Comb{k}_{j}_{i}", f"Row{k}_{j}", [K.along(row, 0.18 + 0.13 * i)[0], P(c[0] + u, c[1] + S + v), P(c[0] - u, c[1] + S - v)], (0.9, 0.8), 1.5, sway=dict(STILL, phase=0.8 * i)))
    for i in range(8):          # and the outer row, on the edge itself
        s = 0.13 + 0.104 * i
        c, d = K.rz(K.along(side, s)[0]), K.rz(K.along(side, s + 0.04)[0])
        l = math.hypot(d[0] - c[0], d[1] - c[1])
        limbs.append(rib(f"Oar{k}_{i}", f"Side{k}", [K.along(side, s)[0], P(c[0] - (d[1] - c[1]) / l * 2.4, c[1] + S + (d[0] - c[0]) / l * 2.4)], (1.0, 0.7), 1.5, sway=dict(STILL, amp=1.0, phase=0.8 * i)))
    pocket = rib(f"Pocket{k}", "Core", [P(0.6, -14.0), P(5.0, -16.0), P(8.6, -21.0), P(11.6, -27.4)], (1.6, 1.2), 1.8)
    line = rib(f"Line{k}", f"Pocket{k}", [P(11.6, -27.4), P(18.0, -35.0), P(24.0, -46.0), P(22.0, -58.0), P(17.0, -69.0), P(19.0, -80.0), P(25.0, -88.0)], (0.9, 0.5), 2.6, sway=LINE)
    limbs += [pocket, line]
    for i in range(8):          # the fine side threads, all on the outside
        s = 0.12 + 0.108 * i
        q = K.rz(K.along(line, s)[0])
        L = 7.6 - 0.35 * i
        limbs.append(rib(f"Thread{k}_{i}", f"Line{k}", [K.along(line, s)[0], P(q[0] + L * 0.6, q[1] + S - L * 0.45), P(q[0] + L * 0.9, q[1] + S - L * 1.05)], (0.5, 0.3), 2.0, sway=dict(LINE, amp=1.6)))
    prisms += K.plates(side, (0.34, 0.52, 0.70), (0.5, 1.7, 3.6)) + K.plates(line, (0.44,), (0.5, 1.5, 3.4))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 47.6, 5.0))
SKIN = [f"Comb{{k}}_{j}_{i}" for j in range(2) for i in range(6)] + [f"Oar{{k}}_{i}" for i in range(8)]
FORMS = {
    "Time": K.form(limbs, N, "the light runs down it, and starts again.", grow=[("stream", "Line{k}", 0.9, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "glue, not venom. It will not feel like a difference.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Pocket{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "an egg, with opinions about where to go.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "two lines let down into the dark.", grow=[("thread", "Line{k}", 0.6, (1.0, 0.0, 0.3), 30.0)]),
}


SPEC = {
    "species": "CombJelly",
    "premise": "It is mostly water and it is entirely covered in oars. It is never in a hurry and it is never still.",
    "role": "predator",
    "symmetry": N,
    "lead": 8.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sea gooseberry (Pleurobrachia)", "kept": ["rows of combs down a clear egg", "two long lines with side threads"],
              "changed": ["no up: two faces the same", "a sting between the lines"], "vessel": "no hull rows with light"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 1.4, "feel": "Set the lines, then turn slowly and let them sweep."},
}


K.solid(SPEC, hoops=4, line=False)          # drawn flat, then given its thickness
