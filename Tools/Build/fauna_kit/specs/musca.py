"""The Musca: a housefly, all eyes and bristle, and it has already seen that.

THE REAL ANIMAL (Musca domestica): it sees four times faster than you do. Your hand comes down in slow motion, with plenty of time to plan. It has two wings, and where the second pair should be there are two small drumsticks that tell it which way up it is. It tastes with its feet. It can land on a ceiling: it reaches up over its head and cartwheels on to it.
THE HYPERSEA'S: N = 2. Two huge eyes with a narrow face between, a square barrel of a chest with stripes along it, two clear broad wings held back and out, a round banded end, and six bent bristled legs with a pad on each.

PRISMS: 2 on each wing (4) + 2 on each side of the body (4) + 1 on each hind leg (2) + 1 sting = 11.
MOTION (science): a blur, a stop, a blur. It is never where the hand is.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 86.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -70.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

BLUR = {"dir": [0, 1, 0], "amp": 17.0, "waves": 0.12, "pow": 1.1}
RUN = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 20.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.10 * r)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 18.4), P(3.4, 24.0), P(3.6, 33.0), P(0.8, 39.0)], (2.0, 1.4), 3.0)          # a narrow face
    limbs.append(face)
    limbs.append(rib(f"Horn{k}", f"Face{k}", [K.along(face, 0.72)[0], P(5.0, 40.0), P(9.0, 46.0)], (1.8, 0.7), 2.8))
    eye = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.12)[0], P(10.0, 18.6), P(17.0, 22.0), P(18.4, 29.0), P(14.0, 36.0), P(6.0, 38.4), P(3.0, 35.0)], (3.2, 2.6), 3.0)          # and the rest is eye
    limbs.append(eye)
    membranes.append(K.web(eye, face, 2))
    chest = rib(f"Side{k}", None, [P(1.8, 18.4), P(11.0, 14.0), P(18.0, 4.0), P(18.6, -10.0), P(13.0, -20.0), P(17.0, -30.0), P(18.0, -42.0), P(12.0, -56.0), P(0.8, -65.0)], (3.0, 2.4), 3.8)          # a square chest and a round banded end
    limbs.append(chest)
    prisms += K.plates(chest, (0.40, 0.74), (0.5, 2.0, 4.6))
    for i, r0 in enumerate((4.6, 10.6)):          # stripes along the chest
        limbs.append(rib(f"Line{k}_{i}", f"Side{k}", [K.along(chest, 0.16 if i else 0.07)[0], P(r0, 6.0), P(r0, -14.0)], (2.2, 1.6), 5.0))
    for i, x in enumerate((0.64, 0.80)):          # and bands across the rest
        e = K.along(chest, x)[0]
        r0, z0 = K.rz(e)
        limbs.append(rib(f"Band{k}_{i}", f"Side{k}", [e, K.polar(r0 * 0.8, a + 0.7, z0 - 2.0), K.polar(r0 * 0.7, a + math.pi / 2, z0 - 2.4), K.polar(r0 * 0.8, a + math.pi - 0.7, z0 - 2.0), K.polar(r0, a + math.pi, z0)], (3.0, 3.0), 4.4))
    e = K.along(chest, 0.26)[0]
    wing = rib(f"Sail{k}", f"Side{k}", [e] + [U(*q) for q in ((32.0, 4.0), (52.0, -10.0), (68.0, -32.0), (74.0, -54.0), (68.0, -68.0))], (3.0, 1.8), 4.8, sway=BLUR)          # clear, broad, held back
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(chest, 0.36)[0]] + [U(*q) for q in ((26.0, -14.0), (31.0, -32.0), (39.0, -52.0), (51.0, -66.0), (67.0, -69.0))], (1.8, 1.4), 4.8, sway=BLUR)
    limbs += [wing, hem]
    membranes.append(K.web(wing, hem, 2))
    prisms += K.plates(wing, (0.42, 0.70), (0.5, 2.0, 5.0))
    for i, (x, pts) in enumerate(((0.14, ((22.0, 20.0), (31.0, 33.0), (38.0, 43.0))), (0.31, ((38.0, 10.0), (55.0, 14.0), (68.0, 9.0))), (0.46, ((26.0, -36.0), (38.0, -66.0), (39.0, -84.0))))):
        sw = dict(RUN, phase=math.pi * ((i + k) % 2))
        leg = rib(f"Stride{k}_{i}", f"Side{k}", [K.along(chest, x)[0]] + [K.lifted(r, a, z - S, -0.16 * r) for r, z in pts], (3.4, 1.6), 4.0, sway=sw)
        limbs.append(leg)
        for j, y in enumerate((0.50, 0.68, 0.86)):          # bristles
            e = K.along(leg, y)[0]
            limbs.append(rib(f"Hair{k}_{i}{j}", f"Stride{k}_{i}", [e, [e[0] * 1.03, e[1] * 1.03, e[2] - 6.0]], (1.5, 0.4), 5.0, sway=sw))
        if i == 2:
            prisms += K.plates(leg, (0.45,), (0.5, 1.7, 3.6))
membranes.append(K.web("Side0", "Side1", 2))
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Hem{k}", "Horn{k}", "Line{k}_0", "Line{k}_1", "Band{k}_0", "Band{k}_1"] + [f"Hair{{k}}_{i}{j}" for i in range(3) for j in range(3)]

K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "a blur, a stop, a blur.", grow=[("stream", "Sail{k}", 0.95, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "it tasted you, with its foot.", grow=[("blade", "Stride{k}_1", 0.95, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "two small drumsticks tell it which way is up. Neither of them knows.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it saw your hand last week.", grow=[("thread", "Sail{k}", 0.9, (1.0, 0.0, 0.3), 14.0)]),
}


SPEC = {
    "species": "Musca",
    "premise": "All eyes and bristle, and it has already seen that.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 26.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Housefly (Musca domestica)", "kept": ["two huge eyes with a narrow face between", "one pair of broad clear wings held back", "six bent bristled legs and a banded round end"],
              "changed": ["no top and no underside, because there is no up", "a sting beyond the wings"], "vessel": "no hull lands on a ceiling"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 1.8, "speed_ease": 1.4, "feel": "A blur, a stop, a blur."},
}
