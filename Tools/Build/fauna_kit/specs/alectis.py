"""The Alectis: a pennant fish, a mirror the shape of a kite, trailing streamers four times its own length.

THE REAL ANIMAL (Alectis ciliaris): a young African pompano. Its body is a thin silver diamond that vanishes when it turns to face you. From its fins, above and below, the first rays run out into long threads, many times the length of the fish. They may look like the arms of a jellyfish, which most things leave alone. It loses them as it grows, and becomes sensible.
THE HYPERSEA'S: N = 2. In one plane, a steep-faced diamond of a body with one great eye, a sickle fin behind each corner, four long streamers a side that ripple far behind, and a forked tail on a thin wrist. In the other, two long curved side fins.

PRISMS: 2 down each edge of the body (4) + 2 on the first streamer of each side and 1 on the second (6) + 1 sting = 11.
MOTION (science): it turns edge on, and is not there. The streamers still are.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 196.0
FORE = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -130.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

DRIFT = {"dir": [1, 0, 0], "amp": 11.0, "waves": 1.1, "pow": 1.5}
SCULL = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.3, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 18.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the side fins
    side = rib(f"Side{k}", None, [P(1.8, 16.4), P(1.6, 32.0), P(5.0, 37.0), P(14.0, 32.0), P(27.0, 18.0), P(37.0, 0.0), P(30.0, -18.0), P(17.0, -38.0), P(5.0, -58.0), P(3.0, -68.0)], (2.6, 1.6), 3.4)          # the diamond
    limbs.append(side)
    prisms += K.plates(side, (0.62, 0.78), (0.5, 2.0, 4.8))
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.34)[0]] + [P(*q) for q in loop(8.0, 25.0, 2.4, 2.4, 10)], (1.7, 1.7), 1.4))
    fin = rib(f"Vane{k}", f"Side{k}", [K.along(side, 0.60)[0], P(48.0, -13.0), P(42.0, -28.0), P(26.0, -44.0), K.along(side, 0.90)[0]], (1.6, 0.8), 4.0, sway=SCULL)
    limbs.append(fin)
    base = rib(f"Hem{k}", f"Side{k}", [K.along(side, x)[0] for x in (0.605, 0.70, 0.80, 0.895)], (0.8, 0.8), 6.0, sway=SCULL)
    limbs.append(base)
    membranes.append(K.web(fin, base, 2))
    for j in range(4):          # the streamers
        q = K.along(fin, 0.18 + 0.13 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        L = (168.0, 146.0, 118.0, 86.0)[j]
        line = rib(f"Train{k}_{j}", f"Vane{k}", [q, P(r0 + 9.0 - 1.4 * j, z0 - 0.26 * L), P(r0 + 4.0 - 1.4 * j, z0 - 0.62 * L), P(r0 + 8.0 - 2.2 * j, z0 - L)], (1.2, 0.3), 7.0, sway=dict(DRIFT, phase=0.5 * j))
        limbs.append(line)
        if j < 2:
            prisms += K.plates(line, (0.14, 0.32) if j == 0 else (0.22,), (0.5, 1.6, 4.0))
    fork = rib(f"Fork{k}", f"Side{k}", [K.along(side, 0.985)[0], P(12.0, -74.0), P(24.0, -90.0), P(29.0, -102.0)], (2.2, 0.6), 3.4, sway=SCULL)
    root = rib(f"Notch{k}", f"Side{k}", [K.along(side, 0.985)[0], P(4.0, -75.0), P(12.0, -84.0), P(29.0, -102.0)], (1.2, 0.6), 3.8, sway=SCULL)
    limbs += [fork, root]
    membranes.append(K.web(fork, root, 2))
    flank = rib(f"Case{k}", None, [Q(1.8, 16.4), Q(4.6, 8.0), Q(5.4, -8.0), Q(3.0, -34.0), Q(1.4, -62.0)], (1.7, 1.3), 5.0)
    limbs.append(flank)
    oar = [rib(f"Oar{k}_{i}", f"Case{k}", [K.along(flank, 0.14 + 0.05 * i)[0], Q(14.0 - 2.0 * i, 0.0 - 7.0 * i), Q(20.0, -16.0 - 1.0 * i), Q(21.0, -30.0)], (1.6, 0.7), 3.6, sway=SCULL) for i in range(2)]
    limbs += oar
    membranes.append(K.web(oar[0], oar[1], 2))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Notch{k}", "Oar{k}_1"] + [f"Train{{k}}_{j}" for j in (2, 3)] + ["Hem{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it turned. There is only string.", grow=[("stream", "Train{k}_0", 0.95, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "they look like something that stings. That will do.", grow=[("blade", "Train{k}_1", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Train{k}_3"], bare=SKIN),
    "Mass": K.form(limbs, N, "it will grow out of it, and be sensible.", grow=[("prop", "Side{k}", 0.55, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the string is four fish long.", grow=[("thread", "Train{k}_0", 0.95, (1.0, 0.0, 0.3), 30.0)]),
}


SPEC = {
    "species": "Alectis",
    "premise": "A mirror the shape of a kite. It turns edge on, and is not there. The streamers still are.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.4,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "African pompano, young: the pennant fish (Alectis ciliaris)", "kept": ["a steep silver diamond of a body", "long threads streaming from the fins above and below", "a sickle fork on a thin wrist"],
              "changed": ["streamers from both edges alike, as in life", "a sting beyond the last thread"], "vessel": "no hull flies its own string"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 28.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Turn. Vanish. Trail."},
}
