"""The Therizinosaurus: a plant eater with a fat belly, a long neck and the longest claws there have ever been.

THE REAL ANIMAL (Therizinosaurus cheloniformis): each claw was half a metre of bone and longer in life. It probably used them to pull branches down.
THE HYPERSEA'S: N = 2, seen from above. A small beaked head on a long neck, a barrel of a body, and at the end of each arm three straight scythes laid out side by side, pointing where it goes.

PRISMS: 6 down the flank a side (12) + 1 sting = 13.
MOTION (science): it walks slowly with its hands held out in front, as if they were wet.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -32.0], [0, 0, -64.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
RAKE = {"dir": [1, 0, 0.3], "amp": 4.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 34.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 10.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 8.4), P(3.0, 12.0), P(5.0, 15.0), P(5.4, 19.0), P(3.8, 24.0), P(1.8, 28.0), P(0.3, 29.0)], (1.9, 1.4), 1.6)          # a small head with a beak
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.52)[0]] + [P(*q) for q in loop(3.2, 19.0, 1.0, 1.2, 7)], (1.2, 1.2), 0.8)
    side = rib(f"Side{k}", None, [P(1.8, 8.4), P(3.2, 2.0), P(3.4, -10.0), P(5.0, -20.0), P(11.0, -28.0), P(16.4, -42.0), P(16.4, -56.0), P(11.0, -68.0), P(5.0, -78.0), P(1.6, -88.0), P(0.3, -90.0)], (2.2, 1.7), 2.0)
    limbs += [face, lamp, side]
    for j in range(3):          # long neck bones
        z = 0.0 - 8.0 * j
        limbs.append(rib(f"Joint{k}_{j}", "Core", [[0, 0, z - S], P(2.6, z), P(5.4, z - 1.6)], (1.7, 1.0), 1.7))
    for j in range(6):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-28.0, -36.0, -45.0, -54.0, -63.0, -73.0)[j] - S, 0.85, (1.3, 1.3), 2.9))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -45.0, -LONG + 12.0, step=3.4))
    arm = rib(f"Reach{k}", f"Side{k}", [K.along(side, 0.36)[0], P(20.0, -31.0), P(27.0, -24.0), P(28.0, -13.0)], (4.0, 3.2), 2.0, sway=RAKE)          # an arm held out
    limbs.append(arm)
    for i in range(3):          # three scythes, side by side
        d = (-1.0, 0.0, 1.0)[i]
        L = (30.0, 36.0, 28.0)[i]
        limbs.append(rib(f"Claw{k}_{i}", f"Reach{k}", [K.along(arm, 0.97)[0], P(28.0 + 5.0 * d, -9.0), P(29.4 + 7.6 * d, -9.0 + 0.5 * L), P(26.0 + 8.0 * d, -9.0 + L)], (3.6, 0.5), 2.0, sway=RAKE, normal=[1.0, 0.0, 0.0]))
    leg = rib(f"Stride{k}", f"Side{k}", [K.along(side, 0.66)[0], P(24.0, -60.0), P(30.0, -71.0), P(27.0, -84.0)], (7.4, 3.0), 2.3, sway=WALK)
    limbs.append(leg)
    for i in range(3):
        d = -1.57 + (i - 1) * 0.55
        limbs.append(rib(f"Toe{k}_{i}", f"Stride{k}", [K.along(leg, 0.98)[0], P(27.0 + 6.0 * math.cos(d), -84.0 + 6.0 * math.sin(d)), P(27.0 + 12.0 * math.cos(d), -84.0 + 12.0 * math.sin(d))], (2.8, 0.8), 2.0, sway=WALK))
    prisms += K.plates(side, (0.42, 0.49, 0.56, 0.63, 0.70, 0.78), (0.5, 1.9, 4.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 33.6, 5.2))
K.stout_all(["Claw#_#"], limbs, membranes, N, (2.0, 1.0), every=6.0)          # wide enough to see in the game
SKIN = ["Ridge{k}", "Lamp{k}"] + [f"Joint{{k}}_{j}" for j in range(3)] + [f"Hoop{{k}}_{j}" for j in range(6)] + [f"Toe{{k}}_{i}" for i in range(3)]

K.stout_all(["Stride#", "Toe#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "six scythes and no harvest.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "it was only reaching for a leaf.", grow=[("blade", "Claw{k}_1", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Toe{k}_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "lunch was large. Lunch was all leaves.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the claws arrive well before the apology.", grow=[("thread", "Claw{k}_1", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Therizinosaurus",
    "premise": "It has the worst hands in the world for picking anything up.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 31.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Therizinosaurus (Therizinosaurus cheloniformis)", "kept": ["three straight scythes on each hand, as long as its neck", "a small beaked head on a long neck", "a barrel of a belly"],
              "changed": ["no up: two faces the same", "a sting on the end of the tail"], "vessel": "no hull holds knives out in front"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Walk slowly. Keep the hands up."},
}
