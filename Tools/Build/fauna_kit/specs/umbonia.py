"""The Umbonia: two thorn treehoppers, brow to brow.

THE REAL ANIMAL (Umbonia crassicornis): it sits on a twig and is a thorn. Dozens sit on the same twig, all facing the same way, because that is how thorns grow. The spike is a shield that begins behind the head and has got out of hand, and it is hollow. A mother stays with her young for weeks, and when one of them is frightened they all shake the stem at once, and she comes.
THE HYPERSEA'S: N = 2. Two small bodies facing, each under one enormous thorn, sharp as a rose's, that starts at the brow and sweeps back to a second point over the tail, striped from its tip down, and under it a blunt face, a big eye and six short legs.

PRISMS: 4 along the foot of each (8) + 1 at the tail of each (2) + 1 sting = 11.
MOTION (science): be a thorn. Still a thorn. Shake.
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
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(4.0, -3.0), P(9.0, 1.0), P(15.0, 9.0), P(21.0, 20.0), P(27.0, 33.0), P(32.0, 21.0), P(41.0, 9.0), P(54.0, -1.0), P(70.0, -10.0), P(90.0, -20.0)], (2.8, 2.0), 5.0)          # the thorn, up and over, and back to a second point
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3.0, -9.0), P(8.0, -18.0), P(17.0, -22.0), P(30.0, -22.0), P(44.0, -22.0), P(58.0, -22.0), P(74.0, -21.6), K.along(top, 0.985)[0]], (2.8, 2.0), 5.0)          # a blunt face, a flat foot
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.36, 0.48, 0.60, 0.72), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.88,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Hind{k}", [K.along(low, 0.05)[0]] + [P(9.0 - 2.8 * math.cos(q * 2 * math.pi / 7), -8.0 + 2.8 * math.sin(q * 2 * math.pi / 7)) for q in range(8)], (2.4, 2.4), 2.6, normal=out))
    for q, pts in enumerate((((26.0, 18.0), (22.0, 2.0), (17.0, -8.0)), ((29.0, 17.0), (35.0, 3.0), (52.0, -8.0), (72.0, -14.6)))):          # stripes, from the tip down
        limbs.append(rib(f"Case{k}_{q}", f"Fore{k}", [K.along(top, 0.40)[0]] + [P(a, b) for a, b in pts], (2.0, 1.2), 5.0, normal=out))
    limbs.append(rib(f"Crest{k}", f"Hind{k}", [K.along(low, 0.20)[0], P(18.0, -13.0), P(34.0, -11.0), P(52.0, -13.0), P(70.0, -17.0)], (2.0, 1.2), 5.0, normal=out))          # where the shield ends and the insect begins
    for i, up in enumerate((1.0, -1.0)):
        for q, (t, pts) in enumerate(((0.24, ((9.0, -32.0), (6.0, -42.0))), (0.38, ((26.0, -34.0), (22.0, -43.0))), (0.54, ((50.0, -34.0), (56.0, -43.0))))):
            limbs.append(rib(f"Stride{k}_{i}_{q}", f"Hind{k}", [K.along(low, t)[0], V(pts[0][0], 11.0 * up, pts[0][1]), V(pts[1][0], 9.0 * up, pts[1][1])], (3.4, 1.4), 5.0, sway=WALK))          # a short leg
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Crest{k}"] + [f"Case{{k}}_{q}" for q in range(2)] + [f"{w}{{k}}_{i}_1" for w in ("Stride",) for i in range(2)]

K.stout_all(["Stride#_#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "still a thorn.", grow=[("stream", "Stride{k}_0_2", 0.7, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "she comes.", grow=[("blade", "Stride{k}_0_0", 0.7, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_1_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "hollow.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "sharp as a rose.", grow=[("thread", "Fore{k}", 0.8, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Umbonia",
    "premise": "Two thorn treehoppers, brow to brow.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 33.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Thorn treehoppers (Umbonia crassicornis)", "kept": ["two small bodies facing, each under one enormous thorn", "the thorn sweeps back to a second point over the tail, striped from its tip", "a blunt face, a big eye, six short legs"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Be a thorn. Still a thorn. Shake."},
}
