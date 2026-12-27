"""The Mote: a bright slip of a fish, all scales and one deep fork of a tail, made to be one of ten thousand.

THE REAL ANIMAL (a herring, Clupea harengus): quick flicks, every turn taken at the same instant as its neighbours.
THE HYPERSEA'S: N = 2, one fin above and one below, the same. It was the Shoal Mote, a cage of hoops; the same five prisms.

PRISMS: 1 on the flank, 1 on the fork = 2 a side, + 1 sting = 5.
MOTION (science): a stiff front and a fast short beat of the fork.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
FORE = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 1.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


BEAT = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.5, "pow": 2.0}

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -11.0], [0, 0, -21.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 10.0]], girth=(0.6, 0.2), design="spar", step=2.0, sway=BEAT)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    side = rib(f"Side{k}", None, [P(0.3, -1.8), P(0.3, 7.6), P(2.0, 5.6), P(3.8, 1.6), P(5.2, -5.0), P(5.6, -12.0), P(4.8, -20.0), P(3.0, -26.4), P(2.0, -LONG)], (1.2, 0.9), 2.0)
    limbs.append(side)
    limbs.append(rib(f"Gill{k}", f"Side{k}", [K.along(side, 0.46)[0], P(3.6, -4.4), P(2.0, -4.0), P(0.4, -2.4)], (1.4, 1.2), 1.4))
    for j in range(6):          # scales: open rows of arcs
        z = -8.6 - 3.0 * j
        r = 5.0 * (1 - ((j - 0.4) / 8.2) ** 2)
        limbs.append(rib(f"Scale{k}_{j}", "Core", [P(0.4, z - 0.4), P(0.24 * r, z - 1.7), P(0.48 * r, z), P(0.72 * r, z - 1.7), P(0.92 * r, z + 0.2)], (0.9, 0.8), 1.2))
    fin = rib(f"Fin{k}", f"Side{k}", [K.along(side, 0.56)[0], P(8.6, -13.0), P(9.6, -16.4), P(7.6, -16.6), P(5.2, -17.6)], (0.9, 0.7), 1.6, sway=FORE)
    low = rib(f"Low{k}", f"Side{k}", [K.along(side, 0.78)[0], P(5.6, -24.0), P(5.6, -27.0), P(3.6, -27.0)], (0.8, 0.6), 1.4, sway=HIND)
    fork = rib(f"Fork{k}", "Core", [P(0.5, -LONG + 1.0), P(3.4, -LONG - 2.0), P(7.0, -LONG - 7.6), P(9.6, -LONG - 14.6), P(6.6, -LONG - 12.4), P(3.4, -LONG - 8.0), P(0.4, -LONG - 4.6)], (1.1, 0.7), 1.8, sway=BEAT)
    ray = rib(f"Ray{k}", f"Fork{k}", [K.along(fork, 0.16)[0], P(5.0, -LONG - 6.8), P(7.6, -LONG - 11.4)], (0.7, 0.4), 1.8, sway=BEAT)
    limbs += [fin, low, fork, ray]
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.02)[0], P(0.5, 3.0), P(2.2, 2.0), P(2.9, 0.0), P(2.2, -2.0), P(0.5, -3.0)], (1.4, 1.4), 1.0))          # the crystal is its eye
    membranes.append(K.web(fork, ray, 3))
    prisms += K.plates(side, (0.62,), (0.5, 1.8, 4.2)) + K.plates(fork, (0.36,), (0.5, 1.6, 3.6))
membranes += [K.web("Side0", "Side1", 5)]
prisms.append(K.sting(tail, -LONG - 10.4, 4.0))
SKIN = ["Side{k}", "Gill{k}", "Low{k}", "Ray{k}", "Lamp{k}"] + [f"Scale{{k}}_{j}" for j in range(6)]
FORMS = {
    "Time": K.form(limbs, N, "ten thousand of them turned, and it was one flash.", grow=[("stream", "Fork{k}", 0.50, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "the ball tightens. Something is under it.", grow=[("blade", "Side{k}", 0.70, (1.0, 0.0, -0.8), 7.0)], thorns=["Fork{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "packed so close the water has no room.", grow=[("prop", "Side{k}", 0.62, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "one scale, sinking, still bright.", grow=[("thread", "Fin{k}", 0.50, (1.0, 0.0, -0.4), 18.0)]),
}


SPEC = {
    "species": "Mote",
    "premise": "A bright slip of a fish, all scales and one deep fork of a tail, made to be one of ten thousand.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 7.8,
    "sway_hz": 2.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Atlantic herring (Clupea harengus)", "kept": ["the slim bright body", "rows of scales", "the deep fork", "turning as one"],
              "changed": ["no up: the same fin above and below", "a sting between the forks"], "vessel": "no hull is a fish of a shoal"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 7.5, "speed_ease": 1.4, "feel": "Small and twitchy: it snaps to speed and turns on a coin. Dart, flick, and vanish into the ball."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
