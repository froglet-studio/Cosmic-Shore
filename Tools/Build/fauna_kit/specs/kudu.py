"""The Kudu: a tall quiet antelope with two and a half turns of horn on each side of its head.

THE REAL ANIMAL (Tragelaphus strepsiceros): the horns are the longest of any antelope and always wind the same way. It clears a two metre fence from standing and hides behind a bush.
THE HYPERSEA'S: N = 2, seen from above. Two long horns that wind out and back in wide waves, round leaf ears, a narrow face, a slim barrel with pale stripes across it.

PRISMS: 5 down the flank a side (10) + 1 sting = 11.
MOTION (science): it steps as if the ground might hear.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -31.0], [0, 0, -62.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 4.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 13.0], [0, 0, -LONG - 28.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 13.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(5.4, 10.0), P(6.0, 15.0), P(4.2, 22.0), P(3.0, 29.0), P(3.0, 33.0), P(0.3, 35.0)], (2.0, 1.6), 1.6)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.40)[0]] + [P(*q) for q in loop(6.2, 18.0, 1.3, 1.6, 7)], (1.3, 1.3), 0.9)
    ear = [rib(f"Ear{k}_{i}", f"Face{k}", [K.along(face, 0.16 + 0.03 * i)[0], P(12.0 - 1.0 * i, 9.0 - 3.6 * (1 - i)), P(17.0 - 0.4 * i, 5.4 - 1.6 * (1 - i)), P(20.0, 1.0)], (1.2, 0.8), 1.8) for i in range(2)]          # a round leaf of an ear
    membranes.append(K.web(f"Ear{k}_0", f"Ear{k}_1", 2))
    coil = []          # a real corkscrew: two and a half turns round a line that slants out and back
    for i in range(21):
        u, w = i / 20.0, 2 * math.pi * 2.5 * i / 20.0
        g = 6.4 * min(1.0, 0.35 + 2.6 * i / 20.0) * (1.0 - 0.55 * i / 20.0)
        coil.append(K.lifted(9.0 + 50.0 * u + 0.70 * g * math.sin(w), a, 15.0 - 46.0 * u + 0.72 * g * math.sin(w) - S, g * math.cos(w)))
    horn = rib(f"Horn{k}", f"Face{k}", [K.along(face, 0.30)[0]] + coil, (5.6, 1.0), 2.1, normal=[1.0, 0.0, 0.0])          # it winds as it goes
    limbs += [face, lamp, horn] + ear
    side = rib(f"Side{k}", None, [P(1.8, 10.4), P(4.2, 3.0), P(4.6, -7.0), P(8.4, -16.0), P(9.6, -30.0), P(8.8, -46.0), P(10.0, -60.0), P(7.6, -70.0), P(2.6, -76.0), P(0.3, -77.0)], (2.1, 1.8), 1.9)
    limbs.append(side)
    for j in range(7):          # pale stripes across the back
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-18.0, -26.0, -34.0, -42.0, -50.0, -58.0, -66.0)[j] - S, 0.85, (1.4, 1.4), 2.6))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -28.0, -LONG + 12.0, step=3.4))
    for j, (t, pts) in enumerate(((0.42, ((16.0, -34.0), (19.0, -27.0), (18.0, -17.0))), (0.76, ((17.0, -68.0), (19.0, -81.0), (17.6, -95.0))))):
        q = K.along(side, t)[0]
        leg = rib(f"Stride{k}_{j}", f"Side{k}", [q, *(P(*p) for p in pts)], (3.4, 1.4), 2.0, sway=WALK)
        limbs.append(leg)
        s = 1 if j == 0 else -1
        r2, z2 = pts[-1]
        for i, d in enumerate((-1.0, 1.0)):
            limbs.append(rib(f"Toe{k}_{j}_{i}", f"Stride{k}_{j}", [K.along(leg, 0.98)[0], P(r2 + d, z2 + s * 1.8), P(r2 + d * 0.5, z2 + s * 4.6)], (1.6, 0.7), 1.5, sway=WALK))
    prisms += K.plates(side, (0.36, 0.46, 0.56, 0.66, 0.76), (0.5, 1.9, 4.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 27.6, 5.0))
K.stout_all(["Horn#", "Stride#_#"], limbs, membranes, N, (2.4, 1.6), every=6.0)          # wide enough to see in the game
SKIN = ["Ridge{k}", "Lamp{k}"] + [f"Ear{{k}}_{i}" for i in range(2)] + [f"Hoop{{k}}_{j}" for j in range(7)] + [f"Toe{{k}}_{j}_{i}" for j in range(2) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "you did not see it. It is quite sure of that.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "round, and round, and through.", grow=[("blade", "Horn{k}", 0.6, (1.0, 0.0, -0.3), 8.0)], thorns=["Ear{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a small bush has antlers now. Ignore it.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the horns took the long way round.", grow=[("thread", "Horn{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Kudu",
    "premise": "It is the size of a horse and it is standing behind a twig.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 29.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Greater kudu (Tragelaphus strepsiceros)", "kept": ["two long horns that wind out and back", "round leaf ears", "pale stripes across a slim barrel"],
              "changed": ["no up: two faces the same", "a sting on a short tail"], "vessel": "no hull has a corkscrew"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Stand still. Then be somewhere else."},
}
