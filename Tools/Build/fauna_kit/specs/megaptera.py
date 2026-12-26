"""The Megaptera: a humpback whale, two scalloped wings a third as long as the rest of it, and a song it keeps rewriting.

THE REAL ANIMAL (Megaptera novaeangliae): its name is Greek for big wing. The flippers have knobs down the front edge that let it turn a forty-ton body like a bird, and engineers now put the same knobs on fans. One group sings one song, and next year it is a different song, and everybody knows it.
THE HYPERSEA'S: N = 2, seen from above. A long tapering head with rows of knobs and pleats running back from the chin, two enormous knobbed flippers swept out and back, a narrow waist and broad flukes with a ragged trailing edge.

PRISMS: 3 along the front of each flipper (6) + 3 down the flank a side (6) + 1 sting = 13.
MOTION (science): the flukes beat slowly, the flippers steer and fold; it turns on one of them.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 158.0
FORE = {"dir": [0, 0, 1], "amp": 4.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -52.0], [0, 0, -106.0], [0, 0, -LONG]], girth=(2.4, 0.9), design="core", step=2.8)

WING = {"dir": [0, 1, 0], "amp": 9.0, "waves": 0.35, "pow": 1.4}
BEAT = {"dir": [0, 1, 0], "amp": 6.0, "waves": 0.3, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 22.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    side = rib(f"Side{k}", None, [P(1.8, 20.4), P(0.8, 34.0), P(4.0, 43.0), P(10.0, 36.0), P(15.0, 20.0), P(18.4, 0.0), P(19.0, -22.0), P(16.0, -48.0), P(10.6, -76.0), P(5.6, -102.0), P(3.0, -124.0), P(2.6, -132.0)], (2.8, 2.0), 2.5)
    limbs.append(side)
    for j, pts in enumerate((((3.4, 30.0), (5.4, 12.0), (6.0, -10.0), (4.6, -32.0)), ((8.4, 26.0), (11.4, 8.0), (12.4, -12.0), (10.6, -32.0)))):          # the pleats, from the chin to the belly
        limbs.append(rib(f"Pleat{k}_{j}", "Core", [[0, 0, (4.0 - 5.0 * j) - S]] + [P(*q) for q in pts[1:]] , (1.4, 1.0), 3.0))
    for j, (r, z) in enumerate(((4.6, 34.0), (7.8, 25.0), (3.0, 21.0))):          # knobs on the head
        limbs.append(rib(f"Mark{k}_{j}", f"Side{k}", [K.along(side, 0.15 + 0.03 * j)[0], P(r + 1.4, z + 1.0)] + [P(*q) for q in loop(r, z, 1.4, 1.4, 6)], (1.3, 1.3), 1.4))
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.27)[0]] + [P(*q) for q in loop(12.6, 14.0, 1.4, 1.8, 7)], (1.3, 1.3), 1.0))
    edge = [(26.0, 4.6), (32.0, 6.6), (36.0, 3.0), (42.0, 4.0), (46.0, -0.6), (52.0, -0.8), (55.0, -6.4), (60.6, -8.6), (62.4, -15.0), (67.4, -19.0), (68.0, -26.6), (70.0, -34.0)]
    fore = rib(f"Vane{k}_0", f"Side{k}", [K.along(side, 0.36)[0]] + [P(*q) for q in edge], (2.4, 1.1), 1.9, sway=WING)          # the great flipper: knobs down the front
    hind = rib(f"Vane{k}_1", f"Side{k}", [K.along(side, 0.43)[0], P(28.0, -11.0), P(40.0, -14.0), P(51.0, -21.0), P(60.0, -30.0), P(70.0, -34.0)], (1.8, 1.0), 2.6, sway=WING)
    limbs += [fore, hind]
    membranes.append(K.web(f"Vane{k}_0", f"Vane{k}_1", 3))
    lobe = rib(f"Fluke{k}_0", f"Side{k}", [K.along(side, 0.985)[0], P(14.0, -134.0), P(26.0, -141.0), P(38.0, -153.0), P(43.0, -164.0)], (2.4, 0.9), 2.4, sway=BEAT)
    trail = rib(f"Fluke{k}_1", f"Side{k}", [K.along(side, 0.995)[0], P(3.0, -146.0), P(10.0, -152.0), P(14.0, -150.0), P(19.0, -156.0), P(24.0, -154.4), P(29.0, -160.0), P(34.0, -159.0), P(43.0, -164.0)], (1.6, 0.9), 2.0, sway=BEAT)          # the ragged edge
    limbs += [lobe, trail]
    membranes.append(K.web(f"Fluke{k}_0", f"Fluke{k}_1", 3))
    prisms += K.plates(fore, (0.34, 0.54, 0.74), (0.5, 2.2, 4.8)) + K.plates(side, (0.46, 0.57, 0.68), (0.5, 2.2, 5.2))
membranes.append(K.web("Side0", "Side1", 2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Pleat{{k}}_{j}" for j in range(2)] + [f"Mark{{k}}_{j}" for j in range(3)] + ["Vane{k}_1", "Fluke{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "it is on next year's song.", grow=[("stream", "Vane{k}_0", 0.9, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "the knobs are on purpose. Ask anybody with a fan.", grow=[("blade", "Vane{k}_0", 0.6, (1.0, 0.0, -0.3), 9.0)], thorns=["Vane{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "forty tons, and it still turns inside you.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "Big Wing is only a description.", grow=[("thread", "Vane{k}_0", 0.95, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Megaptera",
    "premise": "Everybody it knows is singing the same song. It changes every year.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 27.6,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Humpback whale (Megaptera novaeangliae)", "kept": ["two enormous knobbed flippers", "pleats from the chin to the belly", "broad flukes with a ragged edge"],
              "changed": ["no up: two faces the same", "a sting between the flukes"], "vessel": "no hull steers by a wing this long"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.2, "speed_ease": 1.4, "feel": "Glide. Bank. Sing."},
}
