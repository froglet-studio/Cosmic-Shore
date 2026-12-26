"""The Cambroraster: a hunter under a horseshoe the size of the rest of it, with a rake for each hand.

THE REAL ANIMAL (Cambroraster falcatus): named for a famous spaceship it does look like. Half its length was one curved shield with a pointed lobe at each back corner and an eye looking up out of each notch. Under it, two hands of fine combs sifted the mud.
THE HYPERSEA'S: N = 2, seen from above. A great horseshoe of a shield with its points swept back, an eye in each notch, two small rakes showing at the front, and behind it a short body with narrow flaps and a four-bladed tail.

PRISMS: 3 round each side of the shield (6) + 1 on the first three flaps a side (6) + 1 sting = 13.
MOTION (science): the shield ploughs level; the flaps behind it row in a wave from front to back.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 108.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -36.0], [0, 0, -72.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

ROW = {"dir": [0.2, 1, 0], "amp": 4.0, "waves": 0.3, "pow": 1.3}
RAKE = {"dir": [1, 0, 0], "amp": 2.4, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 18.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 22.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    rim = rib(f"Side{k}", None, [P(1.8, 20.4), P(1.4, 32.0), P(5.0, 42.0), P(18.0, 39.4), P(31.0, 30.0), P(41.0, 14.0), P(45.6, -6.0), P(45.6, -26.0), P(41.0, -48.0)], (2.4, 1.9), 2.2)          # the outer edge of the shield, to its point
    notch = rib(f"Face{k}", "Core", [[0, 0, -10.0 - S], P(9.0, -10.4), P(18.0, -12.6), P(27.0, -18.0), P(33.4, -28.0), P(41.0, -48.0)], (1.9, 1.7), 2.4)          # and the inner edge, round the notch
    limbs += [rim, notch]
    membranes.append(K.web(f"Side{k}", f"Face{k}", 3))
    for j, (z0, pts) in enumerate(((8.0, ((13.0, 17.0), (25.0, 28.0))), (-1.0, ((18.0, 3.0), (39.0, 7.0))))):          # ridges on the shield
        limbs.append(rib(f"Bar{k}_{j}", "Core", [[0, 0, z0 - S]] + [P(*q) for q in pts], (1.4, 1.0), 3.0))
    stalk = rib(f"Lamp{k}", f"Face{k}", [K.along(notch, 0.40)[0]] + [P(*q) for q in loop(23.0, -25.0, 4.4, 5.4, 10)], (1.8, 1.8), 1.4)          # an eye in the notch
    limbs.append(stalk)
    for j in range(2):          # the rake: short combs showing past the front
        r0 = 6.0 + 6.0 * j
        limbs.append(rib(f"Comb{k}_{j}", f"Side{k}", [K.along(rim, 0.21 + 0.05 * j)[0], P(r0 + 1.0, 45.0 - 0.9 * j), P(r0 - 1.4, 49.6 - 1.4 * j)], (1.4, 0.4), 1.8, sway=RAKE))
    for j in range(5):          # narrow flaps behind it
        z = -22.0 - 9.0 * j
        L = (18.0, 19.0, 18.0, 15.6, 12.0)[j]
        wave = dict(ROW, phase=0.8 * j)
        for i, s in enumerate((1, -1)):
            limbs.append(rib(f"Fin{k}_{j}_{i}", "Core", [[0, 0, z - S], P(L * 0.40, z - 1.0 + 2.6 * s), P(L * 0.78, z - 5.0 + 2.0 * s), P(L, z - 9.6)], (1.5, 0.8), 2.8, sway=wave))
        membranes.append(K.web(f"Fin{k}_{j}_0", f"Fin{k}_{j}_1", 2))
        if 0 < j < 4:
            prisms += K.plates(limbs[-1], (0.55,), (0.5, 1.7, 4.0))
    for j, (r, z) in enumerate(((17.0, -84.0), (10.0, -93.0))):          # the four-bladed tail
        for i, s in enumerate((1, -1)):
            limbs.append(rib(f"Fluke{k}_{j}_{i}", "Core", [[0, 0, -68.0 - S], P(r * 0.5 + 1.7 * s, (z - 68.0) / 2 + 1.4 * s), P(r * 0.85 + 1.7 * s, z + 4.0 + 1.0 * s), P(r, z)], (1.5, 0.8), 2.8, sway=ROW))
        membranes.append(K.web(f"Fluke{k}_{j}_0", f"Fluke{k}_{j}_1", 2))
    prisms += K.plates(rim, (0.62, 0.72, 0.82), (0.5, 2.1, 4.8))
prisms.append(K.sting(tail, -LONG - 17.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Bar{{k}}_{j}" for j in range(2)] + [f"Comb{{k}}_{j}" for j in range(2)] + [f"Fin{{k}}_{j}_0" for j in range(5)] + [f"Fluke{{k}}_{j}_{i}" for j in range(2) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "the mud is still falling back where it was.", grow=[("stream", "Side{k}", 0.85, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "both hands are rakes. It is a tidy hunter.", grow=[("blade", "Side{k}", 0.55, (1.0, 0.0, -0.3), 8.0)], thorns=["Fin{k}_2_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "it has been at the buffet, which is the floor.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it made the crossing in less than twelve.", grow=[("thread", "Side{k}", 0.85, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Cambroraster",
    "premise": "It is mostly hat.",
    "role": "predator",
    "symmetry": N,
    "lead": 27.9,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Cambroraster falcatus, Burgess Shale", "kept": ["a horseshoe shield as long as the rest of it", "an eye in each back notch", "two rakes at the front"],
              "changed": ["no up: two faces the same", "a sting behind"], "vessel": "no hull wears a shield"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Plough. Sift. Turn the mud."},
}
