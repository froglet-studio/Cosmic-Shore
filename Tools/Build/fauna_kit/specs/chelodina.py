"""The Chelodina: a snake-necked turtle, half neck and half turtle, and the neck gets there first.

THE REAL ANIMAL (Chelodina longicollis): the neck is nearly as long as the shell, so it cannot be pulled straight in. It is folded away sideways under the rim instead. To eat, it throws the neck out like a snake and opens its throat at the same moment, and the water goes in with the fish in it. When it is upset it lets out a smell. It walks for miles between ponds in a dry summer.
THE HYPERSEA'S: N = 2. In one plane, a neat oval shell laid out in plates, a very long bare neck, a small flat face with an eye on each side, and four clawed feet. In the other, how deep the shell is.

PRISMS: 3 on the rim of each side (6) + 1 on each foot (4) + 1 sting = 11.
MOTION (science): corner and corner, and the neck arrives before the rest has started.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 150.0
FORE = {"dir": [0, 0, 1], "amp": 3.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -104.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

RUN = {"dir": [0, 0, 1], "amp": 10.0, "waves": 0.2, "pow": 1.2}
HEM = {"dir": [1, 0, 0], "amp": 2.4, "waves": 1.2, "pow": 1.0}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 78.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: how flat it is
    face = rib(f"Face{k}", None, [P(1.8, 76.4), P(6.4, 77.0), P(9.4, 83.0), P(9.0, 91.0), P(5.6, 98.0), P(0.6, 102.0)], (2.4, 1.6), 2.8)          # a small flat face
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.62)[0]] + [P(*q) for q in loop(5.0, 91.0, 1.9, 2.2, 8)], (1.5, 1.5), 1.6))
    neck = rib(f"Neck{k}", None, [P(1.8, 76.4), P(5.0, 73.0), P(4.6, 60.0), P(4.8, 40.0), P(5.6, 20.0), P(8.0, 5.0)], (2.4, 1.8), 4.4)          # most of the plan
    limbs.append(neck)
    disc = [(18.0, 2.0), (29.0, -7.0), (35.0, -22.0), (38.0, -42.0), (36.0, -60.0), (26.0, -74.0), (12.0, -80.0), (1.6, -81.0)]          # a neat oval
    rim = rib(f"Side{k}", f"Neck{k}", [K.along(neck, 0.985)[0]] + [P(*q) for q in disc], (2.8, 2.4), 3.6)
    limbs.append(rim)
    prisms += K.plates(rim, (0.24, 0.44, 0.66), (0.5, 2.1, 5.0))
    bone = rib(f"Bone{k}", f"Neck{k}", [K.along(neck, 0.985)[0]] + [P(*q) for q in ((12.0, -6.0), (15.0, -18.0), (16.0, -36.0), (15.0, -54.0), (11.0, -68.0), (1.6, -77.0))], (2.0, 2.0), 4.0)          # the plates down the middle
    limbs.append(bone)
    for i, (tb, tr) in enumerate(((0.44, 0.36), (0.63, 0.55), (0.82, 0.76))):          # and out to the rim
        limbs.append(rib(f"Seam{k}_{i}", f"Bone{k}", [K.along(bone, tb)[0], K.along(rim, tr)[0]], (1.9, 1.9), 4.0))
    membranes.append(K.web(rim, bone, 2))
    for name, t, pts, cl, ph in (("Fore", 0.24, ((39.0, 4.0), (47.0, 9.0)), ((59.0, 19.0), (62.0, 11.0), (60.0, 2.0)), 0.0), ("Hind", 0.70, ((39.0, -76.0), (45.0, -84.0)), ((60.0, -85.0), (58.0, -94.0), (49.0, -99.0)), 3.1)):
        limb = rib(f"{name}{k}", f"Side{k}", [K.along(rim, t)[0]] + [P(*q) for q in pts], (5.4, 5.0), 3.6, sway=dict(RUN, phase=ph + (math.pi if k else 0.0)))
        limbs.append(limb)
        prisms += K.plates(limb, (0.50,), (0.5, 1.9, 4.0))
        w = K.along(limb, 0.97)[0]
        toes = [rib(f"{name}Toe{k}_{i}", f"{name}{k}", [w, P(*q)], (1.8, 0.7), 3.8, sway=dict(RUN, phase=ph + (math.pi if k else 0.0))) for i, q in enumerate(cl)]
        limbs += toes
        membranes += [K.web(toes[0], toes[1], 2), K.web(toes[1], toes[2], 2)]
    dome = rib(f"Case{k}", None, [Q(1.8, 76.4), Q(4.0, 66.0), Q(4.0, 20.0), Q(8.0, 2.0), Q(13.0, -24.0), Q(11.0, -54.0), Q(1.6, -80.0)], (1.8, 1.4), 5.4)
    limbs.append(dome)
membranes += [K.web("Face0", "Face1", 2), K.web("Bone0", "Bone1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Bone{k}", "Seam{k}_0", "Seam{k}_1", "Seam{k}_2"] + [f"{n}Toe{{k}}_{i}" for n in ("Fore", "Hind") for i in range(3)]

K.stout_all(["Neck#", "Fore#", "Hind#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the neck is already there.", grow=[("stream", "Fore{k}", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "it throws the neck, and opens its throat as it goes.", grow=[("blade", "Hind{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it will not pull in. It folds away sideways.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "half neck, half turtle.", grow=[("thread", "Neck{k}", 0.5, (1.0, 0.0, 0.3), 16.0)]),
}


SPEC = {
    "species": "Chelodina",
    "premise": "Half neck and half turtle, and the neck gets there first.",
    "role": "predator",
    "symmetry": N,
    "lead": 37.5,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Eastern snake-necked turtle (Chelodina longicollis)", "kept": ["a bare neck as long as the shell", "a neat oval shell laid out in plates", "a small flat face and four clawed feet"],
              "changed": ["no top and no underside, because there is no up", "a sting beyond the rim"], "vessel": "no hull is half neck"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Corner and corner. The neck arrives first."},
}
