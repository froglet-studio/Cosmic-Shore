"""The Bipalium: a hammerhead worm, a ribbon as long as you like with dark stripes down it and a half-moon for a head.

THE REAL ANIMAL (Bipalium kewense): it follows an earthworm's trail with the edge of that head, and it glides on its own slime.
THE HYPERSEA'S: N = 2, seen from above. The BoneSnake has ribs and the Eel has fins; this one has nothing at all but a head and a length.

PRISMS: 4 down the edge a side, + 1 sting = 9.
MOTION (science): one slow wave from the neck to the end; the half-moon sweeps left and right in front of it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -32.0], [0, 0, -63.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

SWIM = {"dir": [1, 0, 0], "amp": 12.0, "waves": 1.2, "pow": 1.3}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    moon = rib(f"Moon{k}", None, [P(2.4, 4.8), P(5.0, 4.4), P(9.0, 1.4), P(13.0, -3.2), P(15.4, -4.4), P(16.4, -1.4), P(15.4, 4.0), P(12.0, 9.6), P(6.6, 13.4), P(0.3, 14.8)], (1.9, 1.7), 1.7)          # a half-moon, its horns behind it
    limbs.append(moon)
    lobe = rib(f"Lobe{k}", None, [P(2.4, 4.8), P(4.4, 7.0), P(8.6, 6.4), P(12.0, 1.6), P(13.6, -1.6)], (1.0, 0.8), 2.0)          # the dark band inside it
    limbs.append(lobe)
    for j in range(9):          # eye specks all round the rim
        p = K.along(moon, 0.54 + 0.052 * j)[0]
        c = P(3.0, 2.0)
        n = math.dist(p, c)
        q = [p[i] + (c[i] - p[i]) * 1.9 / n for i in range(3)]
        limbs.append(rib(f"Speck{k}_{j}", f"Moon{k}", [p, q], (1.4, 1.1), 1.2))
    edge = rib(f"Edge{k}", None, [P(2.4, 4.8), P(3.2, -3.0), P(4.6, -10.0), P(5.2, -28.0), P(5.2, -50.0), P(4.8, -72.0), P(3.6, -88.0), P(0.4, -96.0)], (1.7, 1.2), 2.6, sway=SWIM)
    band = rib(f"Band{k}", None, [P(1.6, 4.4), P(1.7, -4.0), P(2.2, -14.0), P(2.5, -30.0), P(2.5, -50.0), P(2.3, -72.0), P(1.7, -86.0), P(0.6, -94.0)], (1.5, 1.2), 2.8, sway=SWIM)          # the stripes
    limbs += [edge, band]
    membranes.append(K.web(edge, band, 2))
    prisms += K.plates(edge, (0.22, 0.40, 0.58, 0.76), (0.5, 1.6, 4.2))
membranes += [K.web("Band0", "Band1", 2), K.web("Lobe0", "Lobe1", 3)]
prisms.append(K.sting(tail, -LONG - 33.6, 5.0))
SKIN = ["Band{k}", "Lobe{k}"] + [f"Speck{{k}}_{j}" for j in range(9)]
FORMS = {
    "Time": K.form(limbs, N, "the head arrives. The rest is on its way.", grow=[("stream", "Edge{k}", 0.7, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "the edge of the moon is the sharp part.", grow=[("blade", "Moon{k}", 0.55, (1.0, 0.0, -0.3), 5.0)], thorns=["Edge{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "half a moon on a very long piece of ribbon.", grow=[("prop", "Edge{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "no end in sight.", grow=[("thread", "Edge{k}", 0.7, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Bipalium",
    "premise": "It is a ribbon that has read about sharks.",
    "role": "predator",
    "symmetry": N,
    "lead": 9.6,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hammerhead worm (Bipalium kewense)", "kept": ["a half-moon for a head", "stripes the whole way down", "a ribbon with no limbs"],
              "changed": ["no up: two faces the same", "the tail ends in the sting"], "vessel": "no hull is only a head and a length"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Sweep the moon ahead of you. Everything behind follows exactly."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
