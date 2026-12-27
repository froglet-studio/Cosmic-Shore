"""The Weta: the giant weta, a barrel of an insect with hind legs far too strong for it and feelers longer than itself.

THE REAL ANIMAL (Deinacrida): the heaviest insect there is, too heavy to jump, so it raises its spiny hind legs instead. It lives in caves and hollow trees.
THE HYPERSEA'S: N = 2, seen from above. A banded barrel; two huge thighs folded back into thorny shins; feelers that sweep right round it.

PRISMS: 4 down the barrel a side (8) + 1 on each thigh (2) + 1 sting = 11.
MOTION (science): it walks, and the big legs only follow; the feelers never stop.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -21.0], [0, 0, -42.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 3.5, "waves": 0.3, "pow": 1.4}
FEEL = {"dir": [1, 0, 0.3], "amp": 7.0, "waves": 0.5, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 17.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(7.0, 11.0), P(8.8, 16.0), P(7.0, 22.0), P(2.6, 25.0), P(0.3, 25.0)], (2.2, 1.9), 1.6)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.52)[0]] + [P(*q) for q in loop(7.0, 18.6, 1.5, 1.9, 8)], (1.4, 1.4), 1.0)
    jaw = rib(f"Jaw{k}", f"Face{k}", [K.along(face, 0.86)[0], P(4.0, 28.0), P(0.8, 29.6)], (2.2, 1.0), 1.5)
    feel = rib(f"Feeler{k}", f"Face{k}", [K.along(face, 0.70)[0], P(14.0, 28.6), P(29.0, 26.6), P(43.0, 13.0), P(50.0, -8.0), P(50.0, -32.0), P(45.0, -52.0)], (1.1, 0.4), 2.9, sway=FEEL)          # right round the outside
    cape = rib(f"Cape{k}", None, [P(1.8, 10.4), P(9.4, 9.0), P(12.0, 3.0), P(11.4, -3.6), P(5.0, -5.0), P(0.3, -5.0)], (2.4, 2.2), 1.7)          # the saddle behind the head
    side = rib(f"Side{k}", f"Cape{k}", [K.along(cape, 0.62)[0], P(12.8, -10.0), P(14.0, -20.0), P(13.4, -32.0), P(10.0, -43.0), P(4.6, -49.4), P(0.3, -50.0)], (2.1, 1.8), 1.8)          # a barrel
    limbs += [face, lamp, jaw, feel, cape, side]
    for j in range(8):          # the bands of the barrel
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-7.0, -12.5, -18.0, -23.5, -29.0, -34.5, -40.0, -45.0)[j] - S, 0.85, (1.5, 1.5), 2.6))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -16.0, -LONG + 1.0, step=3.0))
    for j in range(2):          # the small legs, forward and out
        limbs.append(rib(f"Stride{k}_{j}", f"Cape{k}", [K.along(cape, 0.24 + 0.16 * j)[0], P(20.0 + 2.0 * j, 13.0 - 9.0 * j), P(27.0 + 1.0 * j, 17.0 - 14.0 * j), P(33.0, 12.0 - 17.0 * j)], (2.4, 0.7), 2.0, sway=WALK))
    thigh = rib(f"Reach{k}", f"Side{k}", [K.along(side, 0.12)[0], P(20.0, -8.0), P(27.0, -14.0), P(33.0, -24.0)], (6.4, 2.6), 1.8, sway=WALK)          # the great thigh
    shin = rib(f"Shin{k}", f"Reach{k}", [K.along(thigh, 0.98)[0], P(32.0, -34.0), P(29.0, -46.0), P(26.0, -57.0), P(29.0, -62.0)], (2.2, 1.0), 1.8, sway=WALK)
    limbs += [thigh, shin]
    for j in range(5):          # thorns, both sides of the shin
        q = K.along(shin, 0.16 + 0.15 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        s = 1 if j % 2 else -1
        limbs.append(rib(f"Spur{k}_{j}", f"Shin{k}", [q, P(r0 + s * 3.0, z0 - 1.6), P(r0 + s * 5.4, z0 - 4.4)], (1.2, 0.5), 1.8, sway=WALK))
    prisms += K.plates(side, (0.24, 0.42, 0.60, 0.76), (0.5, 1.9, 4.0)) + K.plates(thigh, (0.62,), (0.5, 1.8, 4.0))
membranes += [K.web("Cape0", "Cape1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 16.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}", "Jaw{k}", "Feeler{k}"] + [f"Hoop{{k}}_{j}" for j in range(8)] + [f"Spur{{k}}_{j}" for j in range(5)]

K.stout_all(["Stride#_#", "Reach#", "Shin#", "Side#"], limbs, membranes, N, (1.8, 1.2))          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "one leg at a time. There is a lot of leg.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "both back legs are up. That is the only warning it gives.", grow=[("blade", "Reach{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Jaw{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "too heavy to jump. It has stopped trying.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the feelers are home. The weta is on its way.", grow=[("thread", "Feeler{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Weta",
    "premise": "It could jump, once. It has decided against it.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 17.8,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Giant weta (Deinacrida)", "kept": ["a banded barrel of a body", "huge thighs folded into thorny shins", "feelers longer than the whole insect"],
              "changed": ["no up: two faces the same", "a sting where it lays its eggs"], "vessel": "no hull folds its legs"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Plod. Then raise both legs, and mean it."},
}
