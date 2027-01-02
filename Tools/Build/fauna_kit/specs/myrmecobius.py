"""The Myrmecobius: a numbat, a small striped person who has an appointment with some termites.

THE REAL ANIMAL (Myrmecobius fasciatus): a pointed face with a dark line through the eye, pale bars across a rump that gets darker as it goes, and a tail like a bottle brush. It eats twenty thousand termites a day and nothing else, by daylight, on a schedule.
THE HYPERSEA'S: N = 2, seen from above. A long narrow snout, a stripe along each side of the face, small upright ears, bold bars over the hind half only, four clawed limbs, and a tail as long as the body, all bristles.

PRISMS: 3 down the flank (6) + 3 along the brush a side (6) + 1 sting = 13.
MOTION (science): it trots, stops, sits up, trots. The brush follows a moment behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -42.0], [0, 0, -84.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

TROT = {"dir": [0, 0, 1], "amp": 4.5, "waves": 0.2, "pow": 1.3}
BRUSH = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.4, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 18.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 12.4), P(7.6, 12.6), P(8.2, 17.0), P(5.4, 24.0), P(2.8, 32.0), P(1.8, 40.0), P(0.3, 43.0)], (1.9, 1.4), 1.6)          # a long narrow point
    mark = rib(f"Mark{k}", f"Face{k}", [K.along(face, 0.22)[0], P(5.6, 18.0), P(3.6, 25.0), P(1.6, 34.0)], (1.9, 1.0), 1.4)          # the line through the eye
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.36)[0]] + [P(*q) for q in loop(4.6, 21.4, 1.0, 1.4, 7)], (1.1, 1.1), 0.8)
    ear = rib(f"Ear{k}", f"Face{k}", [K.along(face, 0.20)[0], P(10.6, 17.0), P(14.0, 16.0), P(14.6, 11.6), P(11.0, 10.4), P(8.0, 12.6)], (1.3, 1.1), 1.5)
    side = rib(f"Side{k}", None, [P(1.8, 12.4), P(7.0, 10.0), P(9.0, 0.0), P(11.6, -14.0), P(13.4, -28.0), P(11.4, -41.0), P(5.0, -49.0), P(3.0, -53.0)], (2.0, 1.6), 1.8)
    limbs += [face, mark, lamp, ear, side]
    for j in range(2):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-6.0, -46.0)[j] - S, 0.85, (1.2, 1.2), 2.8))
    for j in range(5):          # bold bars, over the hind half only
        z = -16.0 - 6.0 * j
        w = (10.6, 11.8, 12.0, 11.0, 8.4)[j]
        limbs.append(rib(f"Bar{k}_{j}", "Core", [[0, 0, z - S], P(w * 0.55, z - 0.4), P(w, z - 1.4)], (0.9, 0.7), 4.2))
        limbs.append(rib(f"Edge{k}_{j}", "Core", [[0, 0, z - 3.0 - S], P(w * 0.55, z - 3.4), P(w, z - 4.2)], (0.9, 0.7), 4.2))
        membranes.append(K.web(f"Bar{k}_{j}", f"Edge{k}_{j}", 3))
    for j, (t, r1, z1, r2, z2) in enumerate(((0.25, 19.0, -3.0, 21.0, 6.0), (0.66, 23.0, -36.0, 24.0, -48.0))):
        q = K.along(side, t)[0]
        paw = rib(f"Reach{k}_{j}", f"Side{k}", [q, P(r1 - 2.0, (q[2] + S + z1) / 2), P(r1, z1), P(r2, z2)], (3.0, 1.8), 1.8, sway=TROT)
        limbs.append(paw)
        s = 1 if j == 0 else -1
        for i, d in enumerate((-2.0, 0.2, 2.4)):
            limbs.append(rib(f"Toe{k}_{j}_{i}", f"Reach{k}_{j}", [K.along(paw, 0.98)[0], P(r2 + d * 0.8, z2 + s * 3.0), P(r2 + d * 1.2, z2 + s * 6.0)], (1.3, 0.5), 3.0, sway=TROT))
    quill = rib(f"Quill{k}", f"Side{k}", [K.along(side, 0.98)[0], P(3.2, -66.0), P(3.0, -84.0), P(2.0, -100.0), P(0.6, -110.0)], (1.5, 0.9), 2.6, sway=BRUSH)          # the brush
    limbs.append(quill)
    for j in range(9):
        t = 0.03 + 0.112 * j
        q = K.along(quill, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        L = 9.0 + 7.5 * math.sin(math.pi * (j + 1.5) / 11.0)
        limbs.append(rib(f"Hair{k}_{j}", f"Quill{k}", [q, P(r0 + 0.55 * L, z0 - 0.45 * L), P(r0 + 0.80 * L, z0 - 1.15 * L)], (1.5, 0.5), 5.0, sway=BRUSH))
    prisms += K.plates(side, (0.30, 0.48, 0.82), (0.5, 1.9, 4.2)) + K.plates(quill, (0.20, 0.45, 0.70), (0.5, 1.7, 4.2))
membranes += [K.web("Face0", "Face1", 2)]
membranes.append(K.web(f"Side0", f"Side1", 2, every=9.0))
prisms.append(K.sting(tail, -LONG - 17.6, 5.0))
SKIN = ["Lamp{k}", "Mark{k}", "Ear{k}"] + [f"Hair{{k}}_{j}" for j in range(9)] + [f"Hoop{{k}}_{j}" for j in range(2)] + [f"Bar{{k}}_{j}" for j in range(5)] + [f"Edge{{k}}_{j}" for j in range(5)] + [f"Toe{{k}}_{j}_{i}" for j in range(2) for i in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "it is late for a termite.", grow=[("stream", "Quill{k}", 0.9, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "twenty thousand a day. It has counted.", grow=[("blade", "Side{k}", 0.6, (1.0, 0.0, -0.3), 8.0)], thorns=["Quill{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the same, after lunch.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "mostly tail, and all of it on end.", grow=[("thread", "Quill{k}", 0.9, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Myrmecobius",
    "premise": "It has twenty thousand appointments today and it is on time for all of them.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 29.2,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Numbat (Myrmecobius fasciatus)", "kept": ["pale bars over the hind half only", "a tail like a bottle brush", "a long pointed face with a line through the eye"],
              "changed": ["no up: two faces the same", "a sting in the brush"], "vessel": "no hull has a brush"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 4.4, "speed_ease": 1.4, "feel": "Trot. Stop. Sit up. Trot."},
}
