"""The Longisquama: a small lizard with a row of hockey sticks on its back, and no explanation.

THE REAL ANIMAL (Longisquama insignis): one good stone, the size of a hand, from the mountains of Kyrgyzstan. Along its back stand long stiff blades that widen and bend at the tip. They have been called wings, feathers, a fan, and a fern that it happened to die beside.
THE HYPERSEA'S: N = 2. In one plane, six tall blades in a row along the spine, each narrow at the foot and bent back into a broad paddle at the top, the front ones tallest. In the other, four thin sprawled legs. A small head, and a long tail with nothing on it.

PRISMS: 1 on the paddle of four blades a side (8) + 1 on each hind leg (2) + 1 sting = 11.
MOTION (science): the blades tilt one after another, front to back, like a hand run along a railing.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 88.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -56.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

TILT = {"dir": [0, 0, 1], "amp": 8.0, "waves": 0.3, "pow": 1.4}
CREEP = {"dir": [0, 0, 1], "amp": 6.0, "waves": 0.3, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the legs
    face = rib(f"Face{k}", None, [P(1.8, 10.4), P(5.4, 12.0), P(5.2, 19.0), P(0.3, 28.0)], (2.0, 1.4), 2.4)
    side = rib(f"Side{k}", None, [P(1.8, 10.4), P(4.4, 4.0), P(5.8, -10.0), P(5.4, -26.0), P(3.2, -44.0), P(1.8, -64.0), P(0.8, -88.0)], (2.1, 1.2), 3.2)
    limbs += [face, side]
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.42)[0]] + [P(*q) for q in loop(3.8, 17.0, 1.5, 1.7, 8)], (1.4, 1.4), 1.2))
    for j in range(6):          # the blades: a thin stalk, a bend, a broad paddle
        L = (46.0, 50.0, 48.0, 42.0, 34.0, 25.0)[j]
        root = K.along(side, 0.05 + 0.075 * j)[0]
        r0, z0 = K.rz(root)[0], root[2] + S
        lean = 0.18 + 0.13 * j
        up = lambda s, off=0.0: (r0 + L * s * math.cos(lean) - off * math.sin(lean + 1.0 * s), z0 - L * s * math.sin(lean) - 10.0 * max(0.0, s - 0.55) ** 1.5 * L / 25.0 - off * math.cos(lean + 1.0 * s) * -1.0)
        front = rib(f"Blade{k}_{j}", f"Side{k}", [root, P(*up(0.30)), P(*up(0.60, 1.0)), P(*up(0.84, 3.2)), P(*up(1.0, 0.8))], (1.8, 0.8), 3.4, sway=dict(TILT, phase=0.6 * j))
        limbs.append(front)
        back = rib(f"Edge{k}_{j}", f"Blade{k}_{j}", [K.along(front, 0.42)[0], P(*up(0.64, -2.2)), P(*up(0.86, -4.0)), P(*up(1.0, 0.8))], (1.0, 0.7), 4.0, sway=dict(TILT, phase=0.6 * j))
        limbs.append(back)
        membranes.append(K.web(front, back, 2))
        if j < 4:
            prisms += K.plates(front, (0.74,), (0.5, 1.8, 4.2))
    flank = rib(f"Case{k}", None, [Q(1.8, 10.4), Q(4.4, 2.0), Q(5.6, -12.0), Q(4.6, -30.0), Q(1.8, -50.0)], (1.7, 1.2), 4.0)
    limbs.append(flank)
    for name, t, pts, foot, ph in (("Arm", 0.16, ((14.0, 4.0), (20.0, -2.0), (23.0, 6.0)), 1.0, 0.0), ("Stride", 0.66, ((15.0, -22.0), (22.0, -32.0), (27.0, -26.0)), 1.0, 3.1)):
        leg = rib(f"{name}{k}", f"Case{k}", [K.along(flank, t)[0]] + [Q(*q) for q in pts], (2.0, 0.9), 2.8, sway=dict(CREEP, phase=ph + 3.1 * k))
        limbs.append(leg)
        limbs += [rib(f"{name}Toe{k}_{i}", f"{name}{k}", [K.along(leg, 0.98)[0], Q(pts[-1][0] + 4.5 + 0.4 * d, pts[-1][1] + 4.0 + d)], (1.0, 0.4), 3.4, sway=dict(CREEP, phase=ph + 3.1 * k)) for i, d in enumerate((-4.0, 3.0))]
        if name == "Stride":
            prisms += K.plates(leg, (0.36,), (0.5, 1.7, 3.8))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = ["Lamp{k}", "Case{k}", "Arm{k}"] + [f"Edge{{k}}_{j}" for j in range(6)] + ["ArmToe{k}_0", "ArmToe{k}_1", "StrideToe{k}_0", "StrideToe{k}_1"]

K.stout_all(["Stride#", "Arm#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the blades have not caught up with the lizard.", grow=[("stream", "Blade{k}_1", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "they were for this. All that arguing.", grow=[("blade", "Blade{k}_1", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Blade{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "it is sitting on the only stone.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "somebody has run a hand along the railing.", grow=[("thread", "Blade{k}_0", 0.95, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Longisquama",
    "premise": "They have been called wings, feathers and a fern. It has not said.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 19.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Longisquama (Longisquama insignis)", "kept": ["a row of tall blades with bent paddle tips", "a small lizard with sprawled legs", "a long bare tail"],
              "changed": ["blades on both sides, because there is no up", "a sting at the end of the tail"], "vessel": "no hull stands a fence on its back"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 2.8, "speed_ease": 1.4, "feel": "Creep. Stop. Rattle the railing."},
}
