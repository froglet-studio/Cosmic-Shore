"""The Acrocinus: the harlequin beetle, whose front legs are longer than the rest of it put together.

THE REAL ANIMAL (Acrocinus longimanus): the male's front legs reach twenty centimetres, far too long to be useful, and tiny scorpions ride under its wing cases.
THE HYPERSEA'S: N = 2, seen from above. A patterned shield of a body, two enormous front legs bowed out and forward again, feelers that sweep back past the tail.

PRISMS: 6 down the wing case a side (12) + 1 sting = 13.
MOTION (science): the long legs feel the way and the short ones do the walking.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 70.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -47.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 3.5, "waves": 0.3, "pow": 1.4}
FEEL = {"dir": [1, 0, 0.3], "amp": 6.0, "waves": 0.5, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 12.4), P(5.6, 13.0), P(6.6, 17.0), P(4.6, 21.0), P(0.3, 22.0)], (2.0, 1.8), 1.6)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.48)[0]] + [P(*q) for q in loop(7.4, 18.0, 1.4, 1.6, 7)], (1.3, 1.3), 0.9)
    cape = rib(f"Cape{k}", None, [P(1.8, 12.4), P(9.0, 10.6), P(15.0, 6.6), P(10.4, 3.0), P(10.6, -1.0), P(0.3, -2.0)], (2.2, 1.9), 1.6)          # a thorn at each shoulder
    case = rib(f"Side{k}", f"Cape{k}", [K.along(cape, 0.80)[0], P(14.6, -4.0), P(16.0, -14.0), P(15.0, -28.0), P(11.6, -42.0), P(6.0, -52.0), P(0.3, -55.0)], (2.2, 1.9), 1.9)
    limbs += [face, lamp, cape, case]
    for j in range(5):
        limbs.append(K.hoop(f"Hoop{k}_{j}", case, a, (-8.0, -18.0, -28.0, -38.0, -48.0)[j] - S, 0.55, (1.2, 1.2), 2.8))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -22.5, -LONG + 7.0, step=3.0))
    for j in range(3):          # the pattern: three slanting patches, filled
        z = -8.0 - 13.0 * j
        w = (12.6, 12.6, 9.6)[j]
        limbs.append(rib(f"Patch{k}_{j}", "Core", [[0, 0, z - S], P(w * 0.5, z - 1.0), P(w, z - 5.4)], (0.8, 0.7), 2.6))
        limbs.append(rib(f"Edge{k}_{j}", "Core", [[0, 0, z - 5.0 - S], P(w * 0.5, z - 7.4), P(w, z - 5.8)], (0.8, 0.7), 2.6))
        membranes.append(K.web(f"Patch{k}_{j}", f"Edge{k}_{j}", 3))
    arm = rib(f"Reach{k}", f"Cape{k}", [K.along(cape, 0.26)[0], P(24.0, 14.0), P(41.0, 10.0), P(56.0, 0.0)], (4.4, 2.8), 2.1, sway=WALK)          # the great front leg: out
    shin = rib(f"Shin{k}", f"Reach{k}", [K.along(arm, 0.98)[0], P(63.0, 9.0), P(64.0, 21.0), P(58.0, 32.0), P(47.0, 37.0)], (3.2, 1.5), 2.1, sway=WALK)          # and bowed forward again
    limbs += [arm, shin]
    for i, (r, z) in enumerate(((41.0, 37.0), (43.6, 33.6))):
        limbs.append(rib(f"Claw{k}_{i}", f"Shin{k}", [K.along(shin, 0.98)[0], P((47.0 + r) / 2, (37.0 + z) / 2 + 0.6), P(r, z)], (1.5, 0.6), 1.6, sway=WALK))
    for j in range(2):          # the short legs that do the work
        z = -9.0 - 13.0 * j
        limbs.append(rib(f"Stride{k}_{j}", f"Side{k}", [K.along(case, 0.10 + 0.22 * j)[0], P(21.0, z + 1.0), P(25.0, z - 4.0), P(28.0, z - 11.0)], (2.0, 0.6), 2.0, sway=WALK))
    limbs.append(rib(f"Feeler{k}", f"Face{k}", [K.along(face, 0.62)[0], P(11.0, 25.0), P(19.0, 23.0), P(27.0, 8.0), P(35.0, -14.0), P(40.0, -40.0), P(41.0, -66.0)], (1.1, 0.4), 2.9, sway=FEEL))
    prisms += K.plates(case, (0.22, 0.34, 0.46, 0.58, 0.70, 0.82), (0.5, 1.9, 4.0))
membranes += [K.web("Cape0", "Cape1", 2)]
prisms.append(K.sting(tail, -LONG - 33.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}", "Feeler{k}"] + [f"Hoop{{k}}_{j}" for j in range(5)] + [f"Patch{{k}}_{j}" for j in range(3)] + [f"Edge{{k}}_{j}" for j in range(3)] + [f"Claw{{k}}_{j}" for j in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "the short legs are doing their best.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "a hug, from much too far away.", grow=[("blade", "Shin{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Lamp{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "there are small passengers under the wing cases.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the arms are here. Allow time for the beetle.", grow=[("thread", "Reach{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Acrocinus",
    "premise": "It can reach you. It would rather you did not ask why.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 24.6,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Harlequin beetle (Acrocinus longimanus)", "kept": ["front legs longer than the body, bowed out and forward", "slanting patches on the wing cases", "feelers that sweep back past the tail"],
              "changed": ["no up: two faces the same", "a sting on a long tail"], "vessel": "no hull has arms"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Reach far, step short."},
}
