"""The Giraffe Weevil: a neat square box of a beetle, and in front of it a neck longer than the beetle, with a joint in the middle and a very small head on the end.

THE REAL ANIMAL (Trachelophorus giraffa): the males fence with them, and the females use a shorter one to roll a leaf round a single egg.
THE HYPERSEA'S: N = 2, seen from above. The Weevil's length is all nose; this one's is all neck, with the feelers at the far end.

PRISMS: 4 round the box a side, + 1 sting = 9.
MOTION (science): the neck nods from its joint and the box follows a beat later.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 64.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -42.0], [0, 0, -LONG]], girth=(1.5, 0.9), design="core", step=2.8)

STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 22.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.6, 1.6), P(3.0, 4.0), P(3.4, 7.6), P(2.6, 11.0), P(3.0, 14.0), P(0.3, 15.0)], (1.4, 1.2), 1.4)          # a small long head
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.36)[0]] + [P(*q) for q in loop(3.6, 6.6, 1.2, 1.3, 8)], (1.5, 1.4), 0.9)
    feel = rib(f"Feeler{k}", f"Cap{k}", [K.along(cap, 0.64)[0], P(6.6, 12.4), P(9.0, 16.6), P(10.0, 21.0)], (0.9, 0.8), 1.6, sway=FORE)
    club = rib(f"Club{k}", f"Feeler{k}", [P(10.0, 21.0), P(11.4, 22.4), P(11.0, 24.6), P(9.6, 24.0), P(10.0, 21.0)], (1.1, 1.0), 1.2, sway=FORE)
    neck = rib(f"Neck{k}", None, [P(1.6, 1.6), P(1.3, -6.0), P(1.6, -13.0), P(3.2, -16.0), P(2.0, -19.0), P(2.4, -26.0), P(4.4, -32.0), P(5.6, -36.0)], (1.6, 1.6), 1.9)          # thin, a knuckle, then widening
    box = rib(f"Box{k}", f"Neck{k}", [P(5.6, -36.0), P(10.6, -37.0), P(12.4, -39.6), P(12.6, -48.0), P(12.0, -57.0), P(9.0, -61.6), P(0.4, -62.6)], (2.0, 1.7), 1.9)
    limbs += [cap, lamp, feel, club, neck, box]
    limbs.append(rib(f"Yoke{k}", f"Box{k}", [K.along(box, 0.06)[0], P(3.4, -38.6), P(0.3, -40.6)], (1.3, 1.2), 1.8))
    for j in range(3):          # ruled lines down the red cases
        r = 3.0 + 3.0 * j
        limbs.append(rib(f"Line{k}_{j}", "Core", [[0, 0, -39.6 - S], P(r, -40.2), P(r, -49.0), P(r * 0.96, -57.4)], (0.8, 0.9), 2.2))
    for j, (root, s, pts) in enumerate(((neck, 0.88, ((14.0, -26.0), (21.0, -19.0), (25.0, -12.0))), (box, 0.24, ((20.0, -42.0), (28.0, -39.0), (35.0, -42.0))), (box, 0.44, ((20.0, -56.0), (27.0, -64.0), (34.0, -70.0))))):
        limbs += K.leg(f"Stilt{k}_{j}", root, s, [(r, z - S) for r, z in pts], a, wide=1.1, hook=1.7, lift=0.10)
    prisms += K.plates(box, (0.14, 0.36, 0.56, 0.76), (0.5, 1.8, 3.8))
membranes += [K.web("Box0", "Box1", 3), K.web("Cap0", "Cap1", 2), K.web("Neck0", "Neck1", 2)]
prisms.append(K.sting(tail, -LONG - 21.6, 5.0))
K.stout_all(["Stilt#_#"], limbs, membranes, N, (2.0, 1.4), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}", "Club{k}"] + [f"Line{{k}}_{j}" for j in range(3)] + [f"Stilt{{k}}_{j}Hook" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "the head knows. The box finds out.", grow=[("stream", "Feeler{k}", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "a crane with a grudge.", grow=[("blade", "Box{k}", 0.3, (1.0, 0.0, -0.3), 5.0)], thorns=["Neck{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a brick, and somebody holding it at arm's length.", grow=[("prop", "Box{k}", 0.3, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "further away from itself than ever.", grow=[("thread", "Stilt{k}_0", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "GiraffeWeevil",
    "premise": "All that neck, and it uses it for folding.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 20.8,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Giraffe weevil (Trachelophorus giraffa)", "kept": ["a neck longer than its body", "a joint half way down it", "a square red box"],
              "changed": ["no up: two faces the same", "a sting behind the box"], "vessel": "no hull keeps its nose this far away"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Swing the head out wide and let the box come round after it."},
}
