"""The Hallucigenia: a soft thin tube, seven pairs of long spines standing out along it like oars, seven pairs of thin limbs between them, and a small face with two dots at the end of a long neck.

THE REAL ANIMAL (Hallucigenia sparsa): for years it was drawn upside down and back to front, and nobody could say which end was which.
THE HYPERSEA'S: N = 2, seen from above. No other body here is a row of oars on a thread.

PRISMS: 5 on the spines a side, + 1 sting = 11.
MOTION (science): limbs step in a slow wave from the tail; the spines stay stiff.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 50.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -17.0], [0, 0, -34.0], [0, 0, -LONG]], girth=(1.7, 0.9), design="core", step=2.8)

STEP = {"dir": [0, 0, 1], "amp": 3.2, "waves": 0.4, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 7.0], [0, 0, -LONG - 14.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Cap{k}", None, [P(0.3, -1.8), P(0.3, 7.6), P(2.2, 7.0), P(3.4, 4.0), P(3.0, 0.4), P(1.8, -2.4)], (1.5, 1.2), 1.4)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(face, 0.10)[0]] + [P(*q) for q in loop(1.5, 4.4, 0.8, 0.8, 7)], (1.5, 1.4), 0.8)
    side = rib(f"Side{k}", f"Cap{k}", [K.along(face, 1.0)[0], P(1.5, -6.0), P(2.2, -11.0), P(2.5, -20.0), P(2.5, -32.0), P(2.2, -42.0), P(1.4, -48.0), P(0.6, -LONG)], (1.3, 1.1), 2.0)
    limbs += [face, lamp, side]
    for j in range(8):          # rings round the soft tube
        s = 0.12 + 0.10 * j
        q = K.along(side, s)[0]
        limbs.append(rib(f"Hoop{k}_{j}", f"Side{k}", [q, [0, 0, q[2]]], (0.9, 0.8), 1.4))
    spines = []
    for j in range(7):          # the spines: a broad root, then one long stiff point, swept a little back
        z = -10.0 - 5.6 * j
        s = min((i / 200 for i in range(201)), key=lambda s: abs(K.along(side, s)[0][2] - z))
        root, r = K.along(side, s)[0], K.rz(K.along(side, s)[0])[0]
        L = 25.0 - 1.1 * abs(j - 2.6)
        U = lambda r, z, a=a: K.lifted(r, a, z, 0.16 * r)
        spines.append(rib(f"Spine{k}_{j}", f"Side{k}", [root, U(r + 2.0, z + 1.5), U(r + 4.0, z + 0.1), U(r + L * 0.55, z - 2.2), U(r + L, z - 5.6), U(r + L * 0.55, z - 3.2), U(r + 4.0, z - 1.6), U(r + 2.0, z - 2.0), K.along(side, min(1.0, s + 0.04))[0]], (1.5, 0.8), 2.4))
    limbs += spines
    for j in range(7):          # thin soft limbs, half as long, with two hooks each, set between the spines and bent the other way
        z = -12.8 - 5.6 * j
        s = min((i / 200 for i in range(201)), key=lambda s: abs(K.along(side, s)[0][2] - z))
        r = K.rz(K.along(side, s)[0])[0]
        D = lambda r, z, a=a: K.lifted(r, a, z, -0.22 * r)
        foot = rib(f"Limb{k}_{j}", f"Side{k}", [K.along(side, s)[0], D(r + 4.0, z + 1.6), D(r + 8.0, z + 1.2), D(r + 11.6, z - 1.6)], (1.1, 0.6), 1.9, sway=dict(STEP, phase=0.8 * j))
        limbs += [foot, rib(f"Hook{k}_{j}", f"Limb{k}_{j}", [D(r + 11.6, z - 1.6), D(r + 13.4, z - 1.4), D(r + 13.6, z - 3.0)], (0.8, 0.4), 1.2, sway=dict(STEP, phase=0.8 * j))]
    for j in range(2):          # two feelers behind the face
        limbs.append(rib(f"Feel{k}_{j}", f"Side{k}", [K.along(side, 0.03 + 0.05 * j)[0], P(5.4, -3.4 - 3.2 * j), P(8.4, -1.6 - 3.2 * j)], (0.9, 0.4), 1.8, sway=FORE))
    prisms += [p for j in (0, 1, 3, 5, 6) for p in K.plates(spines[j], (0.24,), (0.5, 1.4, 3.2))]
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 13.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Hoop{{k}}_{j}" for j in range(8)] + [f"Hook{{k}}_{j}" for j in range(7)] + [f"Limb{{k}}_{j}" for j in range(7)] + [f"Feel{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "which way was it going?", grow=[("stream", "Spine{k}_3", 0.45, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "spines out. both ends.", grow=[("blade", "Spine{k}_2", 0.3, (1.0, 0.0, -0.3), 4.0)], thorns=["Side{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "they had it the wrong way up for years.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "nobody could say which end was which.", grow=[("thread", "Spine{k}_0", 0.45, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Hallucigenia",
    "premise": "A soft thin tube on seven pairs of stilts, with seven pairs of long spines and a very small face. It was drawn upside down for years. It never minded.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 7.6,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hallucigenia sparsa", "kept": ["seven pairs of long spines", "seven pairs of thin limbs", "the thin soft tube", "the tiny face"],
              "changed": ["spines and limbs spread to both sides", "a sting at the tail's end"], "vessel": "no hull walks on stilts"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 10.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "It tiptoes. Nothing about it is in a hurry, and nothing can get near it."},
}
