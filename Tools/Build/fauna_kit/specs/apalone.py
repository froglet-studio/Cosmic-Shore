"""The Apalone: a softshell turtle, a pancake with a snorkel, and faster than you think a turtle is.

THE REAL ANIMAL (Apalone spinifera): there are no plates on it. Its shell is leather over bone, flat and round as a pancake, with a soft rim that ripples when it swims. It buries itself in the sand of the river bed and leaves one thing out: a long neck, and at the end a nose like a piece of pipe, which reaches the surface. It can also breathe a little through its skin. On land it runs, and it bites.
THE HYPERSEA'S: N = 2. In one plane, a wide smooth round disc with a second ring inside it where the bone stops and the leather starts, a long bare neck, a narrow pointed face ending in a tube, and four broad webbed paddles. In the other, how flat it is.

PRISMS: 3 on the rim of each side (6) + 1 on each paddle (4) + 1 sting = 11.
MOTION (science): four paddles, corner and corner, and the rim ripples along behind the idea.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 140.0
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

S = 48.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: how flat it is
    face = rib(f"Face{k}", None, [P(1.8, 46.4), P(8.0, 48.0), P(9.6, 55.0), P(8.0, 63.0), P(4.4, 71.0), P(2.4, 76.0), P(2.2, 84.0), P(0.4, 85.0)], (2.4, 1.6), 2.8)          # a narrow face, and a piece of pipe
    limbs.append(face)
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.54)[0]] + [P(*q) for q in loop(5.0, 65.0, 1.5, 1.8, 8)], (1.5, 1.5), 1.3))
    neck = rib(f"Neck{k}", None, [P(1.8, 46.4), P(6.0, 44.0), P(5.4, 34.0), P(5.8, 22.0), P(9.0, 11.0)], (2.4, 1.8), 3.4)
    limbs.append(neck)
    disc = [(24.0, 8.0), (38.0, -1.0), (47.0, -16.0), (49.0, -34.0), (44.0, -53.0), (32.0, -69.0), (17.0, -78.0), (1.6, -81.0)]          # as round as a pancake
    rim = rib(f"Side{k}", f"Neck{k}", [K.along(neck, 0.985)[0]] + [P(*q) for q in disc], (2.6, 2.0), 3.4, sway=HEM)
    limbs.append(rim)
    prisms += K.plates(rim, (0.26, 0.44, 0.62), (0.5, 2.1, 5.0))
    bone = rib(f"Bone{k}", f"Neck{k}", [K.along(neck, 0.985)[0]] + [P(*q) for q in ((20.0, 1.0), (30.0, -10.0), (34.0, -26.0), (30.0, -44.0), (18.0, -57.0), (1.6, -62.0))], (1.9, 1.5), 4.4)          # where the bone stops and the leather starts
    limbs.append(bone)
    membranes.append(K.web(rim, bone, 2))
    for name, t, pts, cl, ph in (("Fore", 0.24, ((50.0, 10.0), (58.0, 14.0)), ((74.0, 22.0), (76.0, 11.0), (70.0, 1.0)), 0.0), ("Hind", 0.70, ((46.0, -74.0), (53.0, -82.0)), ((70.0, -86.0), (66.0, -98.0), (54.0, -103.0)), 3.1)):
        limb = rib(f"{name}{k}", f"Side{k}", [K.along(rim, t)[0]] + [P(*q) for q in pts], (5.4, 5.0), 3.6, sway=dict(RUN, phase=ph + (math.pi if k else 0.0)))
        limbs.append(limb)
        prisms += K.plates(limb, (0.50,), (0.5, 1.9, 4.0))
        w = K.along(limb, 0.97)[0]
        toes = [rib(f"{name}Toe{k}_{i}", f"{name}{k}", [w, P(*q)], (1.8, 0.7), 3.8, sway=dict(RUN, phase=ph + (math.pi if k else 0.0))) for i, q in enumerate(cl)]
        limbs += toes
        membranes += [K.web(toes[0], toes[1], 2), K.web(toes[1], toes[2], 2)]
    dome = rib(f"Case{k}", None, [Q(1.8, 46.4), Q(4.6, 38.0), Q(4.0, 16.0), Q(8.0, 2.0), Q(9.6, -20.0), Q(7.0, -50.0), Q(1.6, -80.0)], (1.8, 1.4), 5.4)
    limbs.append(dome)
membranes += [K.web("Face0", "Face1", 2), K.web("Bone0", "Bone1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Bone{k}"] + [f"{n}Toe{{k}}_{i}" for n in ("Fore", "Hind") for i in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "it is a turtle, and it has already gone.", grow=[("stream", "Fore{k}", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "there is sand. There is a piece of pipe. Do not.", grow=[("blade", "Hind{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "no plates. Leather, all the way to the rim.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the neck is most of the plan.", grow=[("thread", "Bone{k}", 0.5, (1.0, 0.0, 0.3), 16.0)]),
}


SPEC = {
    "species": "Apalone",
    "premise": "A pancake with a snorkel, and faster than you think a turtle is.",
    "role": "predator",
    "symmetry": N,
    "lead": 38.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Spiny softshell turtle (Apalone spinifera)", "kept": ["a flat round smooth disc with a soft rim", "a long bare neck and a nose like a pipe", "broad webbed paddles"],
              "changed": ["no top and no underside, because there is no up", "a sting beyond the rim"], "vessel": "no hull is a pancake"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Corner and corner. Let the rim ripple."},
}
K.solid(SPEC)          # drawn flat, then given its thickness
