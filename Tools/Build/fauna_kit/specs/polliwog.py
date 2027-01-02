"""The Polliwog, a tadpole: a round head with a small round mouth, a spiral showing through its belly, two new hind limbs and a long leaf of a tail.

THE REAL ANIMAL (Rana temporaria): it is a fish until the week it isn't, and it eats its own tail to pay for the change.
THE HYPERSEA'S: N = 2, seen from above, the tail fin turned flat.

PRISMS: 2 round the head, 2 down the tail a side, + 1 sting = 9.
MOTION (science): the head holds still and the tail does everything.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 20.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -14.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

WAG = {"dir": [0, 1, 0], "amp": 6.0, "waves": 1.0, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 24.0], [0, 0, -LONG - 38.0]], girth=(1.4, 0.4), design="spar", step=2.0, sway=WAG)
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    dome = rib(f"Dome{k}", None, [P(0.3, -1.8), P(0.3, 8.0), P(3.6, 7.4), P(7.6, 4.6), P(10.2, 0.0), P(10.8, -5.6), P(9.4, -11.4), P(6.0, -16.6), P(2.6, -20.0), P(0.5, -21.0)], (1.4, 1.1), 1.7)
    gape = rib(f"Gape{k}", f"Dome{k}", [K.along(dome, 0.25)[0], P(1.8, 5.8), P(2.2, 5.0), P(1.6, 4.6), P(0.3, 4.2)], (1.1, 1.0), 1.0)
    lamp = rib(f"Lamp{k}", f"Dome{k}", [K.along(dome, 0.42)[0]] + [P(*q) for q in loop(6.8, 1.0, 1.7, 1.7, 10)], (1.3, 1.3), 1.0)
    dot = rib(f"Dot{k}", f"Lamp{k}", [K.along(lamp, 0.30)[0]] + [P(*q) for q in loop(6.9, 1.0, 0.7, 0.7, 6)], (1.0, 1.0), 0.8)
    coil = rib(f"Coil{k}", "Core", [P(0.4, -4.6), P(4.6, -5.4), P(6.4, -9.4), P(4.6, -13.4), P(1.6, -14.0), P(1.2, -11.0), P(3.2, -9.2), P(3.4, -10.8)], (1.0, 0.7), 1.4)
    limbs += [dome, gape, lamp, dot, coil]
    limbs += K.pawed(f"Hind{k}", dome, (0.76, 0.84), [(11.6, -17.0), (15.0, -13.6), (17.6, -18.0)], a, widths=(1.7, 0.8, 1.3), claws=4, step=1.8, reach=2.2, sway=HIND)
    fin = rib(f"Fin{k}", "Core", [P(0.5, -LONG + 0.6), P(3.0, -LONG - 3.0), P(5.6, -LONG - 9.0), P(6.2, -LONG - 16.0), P(5.0, -LONG - 24.0), P(2.8, -LONG - 32.0), P(0.3, -LONG - 39.0)], (1.1, 0.7), 1.9, sway=WAG)
    flesh = rib(f"Flesh{k}", "Core", [P(0.6, -LONG + 0.2), P(2.2, -LONG - 5.0), P(2.0, -LONG - 14.0), P(1.2, -LONG - 24.0), P(0.4, -LONG - 33.0)], (1.1, 0.7), 2.0, sway=WAG)
    limbs += [fin, flesh]
    for j in range(5):          # the muscle blocks, each a chevron
        limbs.append(rib(f"Chevron{k}_{j}", f"Flesh{k}", [K.along(flesh, 0.14 + 0.14 * j)[0], P(0.9, -LONG - 1.6 - 4.6 * j), P(0.2, -LONG - 5.0 - 4.6 * j)], (0.7, 0.6), 1.6, sway=WAG))
    prisms += K.plates(dome, (0.60, 0.76), (0.5, 1.6, 3.4)) + K.plates(flesh, (0.24, 0.56), (0.5, 1.3, 3.2))
membranes += [K.web("Dome0", "Dome1", 5), K.web("Fin0", "Flesh0", 3), K.web("Fin1", "Flesh1", 3)]
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Hind{k}",):
        K.fill(outline, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 39.4, 4.6))
SKIN = ["Dome{k}", "Gape{k}", "Lamp{k}", "Dot{k}", "Coil{k}", "Hind{k}", "Fin{k}", "Flesh{k}"] + [f"Chevron{{k}}_{j}" for j in range(5)]
FORMS = {
    "Time": K.form(limbs, N, "a flick, and the whole shallows are empty.", grow=[("stream", "Fin{k}", 0.5, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "small, soft, and out of patience.", grow=[("blade", "Dome{k}", 0.55, (1.0, 0.0, -0.3), 7.0)], thorns=["Fin{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a black cloud of them round one leaf.", grow=[("prop", "Dome{k}", 0.6, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "two limbs last night, and none the night before.", grow=[("thread", "Dome{k}", 0.45, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Polliwog",
    "premise": "A round head with a small round mouth, a coil showing through its belly, two new hind limbs and a long leaf of a tail.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 8.4,
    "sway_hz": 1.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Common frog tadpole (Rana temporaria)", "kept": ["the round head and leaf tail", "the coil in the belly", "the new hind limbs"],
              "changed": ["no up: two faces the same", "a sting at the tip of the tail"], "vessel": "no hull is half made"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 1.4, "feel": "The head holds still and the tail does everything: short darts, sudden stops."},
}
