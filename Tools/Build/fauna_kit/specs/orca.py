"""The Orca: a smooth heavy spindle with a pale patch behind each lamp, a pale saddle behind a tall blade, and round paddles.

THE REAL ANIMAL (Orcinus orca): black and white, an oval patch above and behind each lamp, a tall upright blade on the back with a grey saddle behind it, paddles as round as oars.
THE HYPERSEA'S: N = 2, seen from above; every pale mark is a closed ring with skin in it.

PRISMS: 3 down the flank, 1 on the paddle, 1 on the fluke = 5 a side, + 1 sting = 11.
MOTION (science): slow deep strokes of the flukes, up and down.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
FORE = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.4, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10, start=0.0):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(start + 2 * math.pi * i / n), z + rz * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


FLUKE = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.35, "pow": 1.5}
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -22.0], [0, 0, -44.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=3.6)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 12.0]], girth=(0.6, 0.2), design="spar", step=2.4, sway=FLUKE)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    side = rib(f"Side{k}", None, [P(0.3, -1.8), P(0.3, 15.0), P(4.4, 12.6), P(8.4, 5.0), P(11.4, -7.0), P(12.0, -19.0), P(10.4, -32.0), P(7.0, -45.0), P(3.6, -57.0), P(2.2, -LONG - 2.0)], (1.6, 1.0), 2.5)
    lip = rib(f"Lip{k}", f"Side{k}", [K.along(side, 0.24)[0], P(4.4, 8.4), P(6.4, 2.6), P(5.4, 6.0), P(2.6, 11.0)], (0.8, 0.6), 1.5)
    patch = rib(f"Patch{k}", f"Side{k}", [K.along(side, 0.335)[0]] + [P(*q) for q in ((8.2, 2.4), (7.0, 2.8), (6.2, -0.6), (6.4, -4.4), (7.6, -7.0), (8.8, -5.4), (9.0, -1.4), (8.2, 2.4))], (1.7, 1.7), 1.2)
    paddle = rib(f"Paddle{k}", f"Side{k}", [K.along(side, 0.44)[0], P(17.6, -8.6), P(23.0, -14.0), P(25.6, -21.0), P(23.0, -25.0), P(17.6, -23.4), P(11.4, -17.0)], (1.4, 0.9), 2.2, sway=FORE)
    saddle = rib(f"Saddle{k}", "Core", [P(0.5, -30.0), P(3.0, -31.6), P(7.0, -36.0), P(8.0, -40.4), P(5.6, -40.0), P(2.8, -36.6), P(0.5, -36.0)], (1.4, 1.4), 1.8)
    fin = rib(f"Blade{k}", "Core", [P(0.5, -14.6), P(1.6, -20.0), P(1.9, -26.0), P(0.5, -30.6)], (1.7, 1.2), 1.8)
    fluke = rib(f"Fluke{k}", "Core", [P(0.5, -LONG + 0.6), P(5.0, -LONG - 1.6), P(12.0, -LONG - 5.6), P(18.6, -LONG - 12.6), P(12.6, -LONG - 11.6), P(6.0, -LONG - 11.0), P(1.6, -LONG - 9.4), P(0.3, -LONG - 7.6)], (1.4, 0.8), 2.2, sway=FLUKE)
    limbs += [side, lip, patch, paddle, saddle, fin, fluke]
    prisms += K.plates(side, (0.46, 0.60, 0.74), (0.6, 2.0, 4.2)) + K.plates(paddle, (0.62,), (0.6, 1.8, 3.6)) + K.plates(fluke, (0.36,), (0.6, 1.8, 3.6))
membranes += [K.web("Side0", "Side1", 6), K.web("Saddle0", "Saddle1", 3), K.web("Blade0", "Blade1", 2), K.web("Fluke0", "Fluke1", 4)]
prisms.append(K.sting(tail, -LONG - 12.6, 5.0))
SKIN = ["Side{k}", "Lip{k}", "Patch{k}", "Saddle{k}", "Blade{k}", "Fluke{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the porpoising run: water off both paddles.", grow=[("stream", "Paddle{k}", 0.56, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "the pack has a plan and you are in it.", grow=[("blade", "Paddle{k}", 0.40, (1.0, 0.0, 0.4), 10.0)], thorns=["Paddle{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the grandmother who knows where the fish are.", grow=[("prop", "Side{k}", 0.62, (1.0, 0.0, -0.3), 7.0)]),
    "Space": K.form(limbs, N, "one call, and an answer a long way off.", grow=[("thread", "Fluke{k}", 0.46, (0.4, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Orca",
    "premise": "A smooth heavy spindle with a pale patch behind each lamp, a pale saddle behind a tall blade, and round paddles. It is for the feeling of being discussed.",
    "role": "predator",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Orcinus orca (killer whale)", "kept": ["the pale patch behind each lamp", "a grey saddle behind a tall blade", "big round paddles", "level flukes"],
              "changed": ["both faces are its top, with a blade on each", "a sting between the flukes"], "vessel": "no hull is an orca"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 40.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.6, "feel": "Heavy, fast and exact. It goes where it means to."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
