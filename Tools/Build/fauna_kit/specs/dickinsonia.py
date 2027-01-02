"""The Dickinsonia: a quilted oval, one of the first animals there were, with no face and no wish for one.

THE REAL ANIMAL (Dickinsonia costata): flat as a bath mat and up to a metre and a half long. Ribs run out from a line down its middle, wide at the front and crowded at the back. It lay on the microbe mat, ate the patch under it, and moved to the next one, leaving a print of itself.
THE HYPERSEA'S: N = 2, seen from above. One long oval with a line down the middle and eighteen puffed ribs out to each side, sweeping round from forward at the front to straight back at the rear.

PRISMS: 5 round the edge a side (10) + 1 sting = 11.
MOTION (science): it does not swim. A slow ripple goes round the rim, and it is somewhere else.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
FORE = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -35.0], [0, 0, -70.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

RIM = {"dir": [0, 1, 0], "amp": 3.2, "waves": 1.6, "pow": 1.0}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 20.0
R, B, MID_Z = 40.0, 56.0, -26.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    edge = lambda phi: (R * math.cos(phi) * (1.0 + 0.06 * math.sin(phi)), MID_Z + B * math.sin(phi))
    front = rib(f"Side{k}", None, [P(1.8, 18.4), P(0.5, 24.0), P(0.5, 28.6), P(2.6, 30.0), P(9.0, 29.0)] + [P(*edge(p)) for p in (1.20, 0.92, 0.62, 0.30, -0.02, -0.34, -0.66, -0.98, -1.28)] + [P(0.4, MID_Z - B)], (2.2, 1.8), 2.4, sway=RIM)          # the rim
    limbs.append(front)
    for j in range(18):          # the ribs: from the middle line out, wide at the front and crowded at the back
        u = j / 17.0
        z0 = 12.0 - 88.0 * u ** 0.92
        phi = 1.22 - 2.56 * u ** 0.92
        er, ez = edge(phi)
        limbs.append(rib(f"Bar{k}_{j}", "Core", [[0, 0, z0 - S], P(er * 0.34, z0 + (ez - z0) * 0.22), P(er * 0.70, z0 + (ez - z0) * 0.58), P(er * 0.97, z0 + (ez - z0) * 0.97)], (1.9 - 0.7 * u, 1.5 - 0.6 * u), 4.4, sway=RIM))
    for j in range(0, 18, 2):          # every other one filled
        membranes.append(K.web(f"Bar{k}_{j}", f"Bar{k}_{j + 1}", 2))
    prisms += K.plates(front, (0.32, 0.45, 0.58, 0.71, 0.84), (0.5, 2.1, 4.8))
prisms.append(K.sting(tail, -LONG - 21.6, 5.0))
SKIN = [f"Bar{{k}}_{j}" for j in range(18)]
FORMS = {
    "Time": K.form(limbs, N, "a print of where it was. It is very like it.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "nobody told it about defending itself. It is trying this.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 8.0)], thorns=["Bar{k}_5"], bare=SKIN),
    "Mass": K.form(limbs, N, "puffed right up. This is the exciting part.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a bath mat, going on for ever.", grow=[("thread", "Side{k}", 0.9, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "thin": True,
    "species": "Dickinsonia",
    "premise": "It has no face, no front door and no regrets.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 10.4,
    "sway_hz": 0.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Dickinsonia costata, Ediacara", "kept": ["a flat ribbed oval with a line down the middle", "ribs crowding toward the back", "no face at all"],
              "changed": ["no up: two faces the same", "a sting, which it never had"], "vessel": "no hull is a mat"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 7.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 1.4, "speed_ease": 1.4, "feel": "Lie there. Ripple. Be elsewhere."},
}
