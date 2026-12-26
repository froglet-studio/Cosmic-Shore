"""The Jacana: a small bird on the longest toes of any, so that it can walk on lily pads.

THE REAL ANIMAL (Jacana jacana): the toes and claws spread its weight over the leaf. The father does all the sitting on eggs.
THE HYPERSEA'S: N = 2, seen from above. A small body and a short sharp bill, short round wings half open, and two legs thrown out behind to four toes each, every toe as long as the bird.

PRISMS: 3 along each wing (6) + 3 down the flank a side (6) + 1 sting = 13.
MOTION (science): the wings flutter, the feet are put down one long toe at a time.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 58.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -19.0], [0, 0, -38.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0.3], "amp": 6.0, "waves": 0.2, "pow": 1.4}
STEP = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 9.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.6, 7.4), P(4.4, 9.0), P(4.8, 12.6), P(2.8, 16.4), P(1.6, 22.0), P(0.3, 26.0)], (1.9, 1.1), 1.5)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.34)[0]] + [P(*q) for q in loop(5.6, 12.6, 1.3, 1.5, 7)], (1.2, 1.2), 0.9)
    side = rib(f"Side{k}", None, [P(1.6, 7.4), P(3.6, 3.0), P(4.4, -2.0), P(9.6, -9.0), P(10.8, -20.0), P(8.0, -33.0), P(3.6, -43.0), P(0.3, -48.0)], (2.1, 1.7), 1.8)
    limbs += [face, lamp, side]
    for j in range(4):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-6.0, -15.0, -25.0, -35.0)[j] - S, 0.85, (1.2, 1.2), 2.6))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -14.0, -LONG + 14.0, step=3.0))
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.14 * r)
    wing = rib(f"Span{k}", f"Side{k}", [K.along(side, 0.30)[0], U(18.0, -2.0), U(28.0, 1.0), U(36.0, -5.0)], (2.8, 1.4), 2.1, sway=BEAT)
    limbs.append(wing)
    for j in range(6):          # a short round wing
        t = 0.08 + 0.178 * j
        q = K.along(wing, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        o = j / 5.0
        limbs.append(rib(f"Vane{k}_{j}", f"Span{k}", [q, U(r0 + 0.6 + 2.0 * o, z0 - 8.0 + 0.8 * o), U(r0 + 0.4 + 4.4 * o, z0 - 15.0 + 2.0 * o)], (1.8, 1.0), 2.8, sway=BEAT))
    membranes += [K.web(f"Vane{k}_{j}", f"Vane{k}_{j + 1}", 2) for j in range(5)]
    leg = rib(f"Reach{k}", f"Side{k}", [K.along(side, 0.72)[0], P(14.0, -38.0), P(19.0, -47.0), P(20.0, -57.0)], (2.8, 1.7), 1.9, sway=STEP)
    limbs.append(leg)
    for i, (d, L) in enumerate(((0.15, 30.0), (-0.62, 38.0), (-1.30, 38.0), (-2.05, 26.0))):          # four toes, each as long as the bird
        c, s = math.cos(d), math.sin(d)
        toe = rib(f"Toe{k}_{i}", f"Reach{k}", [K.along(leg, 0.98)[0], P(20.0 + 0.33 * L * c, -57.0 + 0.33 * L * s + 1.6), P(20.0 + 0.68 * L * c, -57.0 + 0.68 * L * s + 1.4), P(20.0 + L * c, -57.0 + L * s)], (2.0, 0.5), 2.4, sway=STEP)
        limbs.append(toe)
    prisms += K.plates(wing, (0.28, 0.54, 0.80), (0.5, 1.9, 4.0)) + K.plates(side, (0.44, 0.56, 0.68), (0.5, 1.8, 4.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 21.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}"] + [f"Hoop{{k}}_{j}" for j in range(4)] + [f"Vane{{k}}_{j}" for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "nothing it stood on ever sank.", grow=[("stream", "Span{k}", 0.7, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "mind the toes. Yours, and then its.", grow=[("blade", "Toe{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Lamp{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it weighs almost nothing and spreads even that.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the feet are still coming.", grow=[("thread", "Toe{k}_2", 0.7, (1.0, 0.0, 0.3), 16.0)]),
}


SPEC = {
    "species": "Jacana",
    "premise": "It has never needed solid ground, only a leaf and some confidence.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 19.6,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Wattled jacana (Jacana jacana)", "kept": ["four toes on each foot, each as long as the bird", "short round wings", "a small sharp bill"],
              "changed": ["no up: two faces the same", "a sting on the end of the tail"], "vessel": "no hull has feet like this"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 28.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Step on anything. Never stay on it."},
}
