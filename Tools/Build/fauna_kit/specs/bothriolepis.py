"""The Bothriolepis: a fish in a box, a head and chest of fitted bone plates with two eyes close together on top, two jointed bony arms, and a soft little fish sticking out of the back.

THE REAL ANIMAL (Bothriolepis canadensis): there were more of these than of almost anything else in the rivers of its day, and nobody is certain what the arms were for.
THE HYPERSEA'S: N = 2, seen from above. The Cephalaspis has a horseshoe for a head; this one has a box and elbows.

PRISMS: 3 round the box and 1 on the arm a side, + 1 sting = 9.
MOTION (science): the box stays stiff, the small tail works hard behind it, and the arms push off the bottom.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 60.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -19.0], [0, 0, -39.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

ROW = {"dir": [0.3, 0, 1], "amp": 6.0, "waves": 0.1, "pow": 1.2}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.5, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 32.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    dome = rib(f"Dome{k}", None, [P(2.2, 4.0), P(9.6, 3.0), P(8.8, 7.6), P(5.6, 11.6), P(0.4, 13.4)], (1.9, 1.6), 1.8)          # the round front of the head
    box = rib(f"Box{k}", None, [P(2.2, 4.0), P(9.6, 3.0), P(11.4, -2.0), P(12.0, -6.0), P(13.4, -10.0), P(13.8, -20.0), P(12.0, -29.0), P(8.0, -33.6), P(0.4, -35.0)], (2.2, 1.8), 2.0)
    limbs += [dome, box]
    lamp = rib(f"Lamp{k}", "Core", [[0, 0, -2.4 - S], P(1.2, -2.4)] + [P(3.4 - 2.2 * math.cos(u * 2 * math.pi / 9), -2.4 + 1.9 * math.sin(u * 2 * math.pi / 9)) for u in range(1, 10)], (1.6, 1.8), 1.2)          # eyes side by side on the top
    limbs.append(lamp)
    for n, root, pts in (("SeamA", "Box", (P(0.2, -7.0), P(6.0, -6.4), P(12.0, -6.0))),          # the lines where the plates meet
                         ("SeamB", "Box", (P(0.2, -14.0), P(3.6, -12.6), P(7.0, -9.0), P(9.0, -6.2))),
                         ("SeamC", "Box", (P(0.2, -24.0), P(5.0, -23.0), P(9.0, -19.0), P(13.8, -18.0))),
                         ("SeamD", "Box", (P(5.0, -23.0), P(6.0, -28.0), P(6.6, -34.0)))):
        limbs.append(rib(f"{n}{k}", "Core", [[0, 0, pts[0][2]], *pts], (1.3, 1.1), 2.2))
    for j in range(5):          # pits in the bone
        r, z = ((8.6, -13.0), (10.4, -23.4), (3.0, -18.0), (3.0, -29.0), (9.0, -28.6))[j]
        limbs.append(rib(f"Pit{k}_{j}", "Core", [[0, 0, z - S], P(r - 1.0, z)] + [P(r - math.cos(u * 1.05), z + math.sin(u * 1.05)) for u in range(1, 7)], (0.5, 1.1), 2.0))
    hip = K.along(box, 0.31)[0]
    arm = rib(f"Reach{k}", f"Box{k}", [hip, P(17.6, -5.6), P(23.0, -9.0), P(27.0, -14.6), P(24.6, -16.0), P(20.6, -12.6), P(16.6, -10.6), K.along(box, 0.37)[0]], (1.9, 1.7), 1.9, sway=ROW)          # the upper arm, a closed bony case
    fold = rib(f"Fold{k}", f"Reach{k}", [min((K.along(arm, i / 80)[0] for i in range(81)), key=lambda p: math.dist(p, P(27.0, -14.6))), P(29.0, -20.0), P(29.0, -29.0), P(26.6, -39.0), P(25.6, -30.0), P(25.0, -21.0), min((K.along(arm, i / 80)[0] for i in range(81)), key=lambda p: math.dist(p, P(24.6, -16.0)))], (1.7, 1.4), 1.9, sway=ROW)
    limbs += [arm, fold]
    body = rib(f"Side{k}", f"Box{k}", [K.along(box, 0.90)[0], P(6.6, -40.0), P(5.0, -47.0), P(3.4, -55.0), P(1.6, -63.0), P(0.5, -70.0)], (1.6, 1.0), 2.0, sway=STILL)
    fin = rib(f"Fin{k}", f"Side{k}", [K.along(body, 0.52)[0], P(8.0, -57.0), P(10.0, -65.0), P(8.6, -72.0), P(5.0, -68.0), K.along(body, 0.84)[0]], (1.3, 0.9), 2.0, sway=WAG)
    limbs += [body, fin]
    limbs.append(rib(f"Ray{k}", f"Side{k}", [K.along(body, 0.62)[0], P(6.0, -62.0), P(8.0, -69.0)], (0.8, 0.6), 2.0, sway=WAG))
    for j in range(3):          # scales of the soft part
        z = -40.0 - 6.0 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.2, z), P((6.0, 4.8, 3.4)[j], z - 1.6)], (1.0, 0.8), 1.8))
    prisms += K.plates(box, (0.42, 0.56, 0.72), (0.5, 1.9, 3.8)) + K.plates(fold, (0.24,), (0.5, 1.6, 3.6))
membranes += [K.web("Box0", "Box1", 3), K.web("Dome0", "Dome1", 2), K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 31.6, 5.0))
SKIN = ["SeamB{k}", "SeamD{k}", "Ray{k}"] + [f"Pit{{k}}_{j}" for j in range(5)] + [f"Hoop{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "the tail is doing all the work and the box takes the credit.", grow=[("stream", "Fold{k}", 0.4, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "knock. It is bone all the way round.", grow=[("blade", "Box{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Reach{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a strongbox with a fish locked half in.", grow=[("prop", "Box{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "elbows out, in case of narrow doors.", grow=[("thread", "Fold{k}", 0.45, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Bothriolepis",
    "premise": "It is a fish wearing a box, and it has thought about the arms more than you have.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 7.8,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Bothriolepis (Bothriolepis canadensis)", "kept": ["a box of fitted bone plates", "two jointed bony arms", "eyes close together on top"],
              "changed": ["no up: two faces the same", "a sting past the tail"], "vessel": "no hull is half furniture"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Wag hard, steer slow. The arms are for the corners."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
