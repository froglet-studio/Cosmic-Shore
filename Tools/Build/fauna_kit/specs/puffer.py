"""The Puffer: a fish that has swallowed the sea until it is a ball, with every spine standing straight out.

THE REAL ANIMAL (Diodon holocanthus): blown up it cannot swim, cannot turn and cannot be eaten, which is the point.
THE HYPERSEA'S: N = 2, seen from above. The Mola is a wheel with two sails; this is a globe with a face, and spines all over it.

PRISMS: 4 round the globe a side (8) + 1 sting = 9.
MOTION (science): the globe stays still and only the small fins row, much too fast and to very little effect.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 38.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -13.0], [0, 0, -25.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

ROW = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.6, "pow": 1.2}
FAN = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 19.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
ROUND = 21.0          # the globe, a true circle from the side, its middle 17 behind the eyes
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    side = rib(f"Side{k}", None, [P(1.7, 4.4), P(9.0, 3.0), P(16.0, -2.6), P(20.4, -10.0), P(20.6, -18.0), P(16.6, -26.0), P(9.4, -30.6), P(3.4, -32.0)], (2.0, 1.6), 1.9)
    beak = rib(f"Beak{k}", f"Side{k}", [K.along(side, 0.05)[0], P(3.6, 7.8), P(2.4, 10.6), P(0.3, 11.2)], (2.0, 2.0), 1.4)          # two hard lips
    lamp = rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.20)[0]] + [P(*q) for q in loop(9.4, -1.6, 3.4, 3.4, 12)], (2.2, 2.2), 1.4)          # a round startled eye
    pupil = rib(f"Pupil{k}", f"Lamp{k}", [K.along(lamp, 0.02)[0]] + [P(*q) for q in loop(9.4, -1.6, 1.3, 1.3, 7)], (1.6, 1.6), 1.0)
    limbs += [side, beak, lamp, pupil]
    for j, z in enumerate((-4.0, -10.0, -16.0, -22.0, -27.6)):          # the globe is as deep as it is wide
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, z - S, 0.92, (1.1, 1.1), 2.6))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -2.6, -LONG + 1.0, step=2.8))
    for j in range(9):          # spines down the side
        c, d = K.along(side, 0.20 + 0.085 * j)
        r, z = K.rz(c)
        n = math.hypot(d[2], math.hypot(d[0], d[1]))
        out, back = r / ROUND, (z + S + 14.0) / ROUND
        limbs.append(rib(f"Spike{k}_{j}", f"Side{k}", [c, P(r + 9.0 * out, z + S + 9.0 * back)], (1.5, 0.3), 2.6))
    for j in range(1, 4):          # and over its back and front
        hoop = [h for h in limbs if h["name"] == f"Hoop{k}_{j}"][0]
        for i, u in enumerate((0.26, 0.50, 0.74)):
            c = K.along(hoop, u)[0]
            f = 1.0 + 8.0 / math.hypot(c[0], c[1])
            limbs.append(rib(f"Thorn{k}_{j}_{i}", f"Hoop{k}_{j}", [c, [c[0] * f, c[1] * f, c[2] + (c[2] + S + 14.0) * 0.4]], (1.4, 0.3), 3.0, shell=True))
    fin = rib(f"Fin{k}", f"Side{k}", [K.along(side, 0.36)[0], P(25.0, -5.0), P(29.6, -9.6), P(28.6, -15.0), P(23.0, -16.4), K.along(side, 0.52)[0]], (1.4, 1.0), 1.8, sway=ROW)          # little fins that row
    ray = rib(f"Ray{k}", f"Side{k}", [K.along(side, 0.44)[0], P(28.4, -12.4)], (0.9, 0.7), 2.0, sway=ROW)
    fan = rib(f"Fan{k}", "Core", [[0, 0, -33.0 - S + 1.4], P(3.2, -38.0), P(6.8, -45.0), P(4.4, -47.4), P(0.3, -47.8)], (1.4, 1.0), 1.8, sway=FAN)
    limbs += [fin, ray, fan]
    membranes.append(K.web(fin, ray, 2))
    prisms += K.plates(side, (0.30, 0.46, 0.62, 0.78), (0.5, 1.7, 3.8))
membranes += [K.web("Side0", "Side1", 3), K.web("Fan0", "Fan1", 3)]
prisms.append(K.sting(tail, -LONG - 18.6, 5.0))
SKIN = ["Ridge{k}"] + ["Lamp{k}", "Pupil{k}", "Beak{k}"] + [f"Spike{{k}}_{j}" for j in range(9)] + [f"Hoop{{k}}_{j}" for j in range(5)] + [f"Thorn{{k}}_{j}_{i}" for j in range(1, 4) for i in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "it has been holding its breath since you got here.", grow=[("stream", "Fan{k}", 0.7, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "go on, then. Bite it.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Fin{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "even rounder. Nobody thought it could.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a ball with a very long string.", grow=[("thread", "Fin{k}", 0.5, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Puffer",
    "premise": "It is entirely full of water and entirely out of ideas.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Long-spined porcupinefish, blown up (Diodon holocanthus)", "kept": ["a round globe of a body", "spines standing out all over", "big round eyes", "tiny rowing fins"],
              "changed": ["no up: two faces the same", "a sting it does not have in life"], "vessel": "no hull is a ball"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Tiny fins, large ball. You are not going anywhere fast, and nobody is coming near you."},
}
