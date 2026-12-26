"""The Mammuthus: a woolly mammoth, a hill in a coat with two enormous question marks on the front.

THE REAL ANIMAL (Mammuthus primigenius): a high domed head, a hump, tiny ears so as not to freeze them, hair to the ground, and tusks four metres long that sweep out and curl back in until the tips nearly cross. It used them to clear snow.
THE HYPERSEA'S: N = 2, seen from above. A round head with a trunk reaching ahead, two great tusks bowing out and curling in, small ears, a deep body in a shaggy fringe that hides its feet.

PRISMS: 6 down the flank (12) + 1 sting = 13. None on the tusks: nothing solid may go ahead of the heart.
MOTION (science): it walks; the coat swings after it, and the trunk feels about on its own business.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 126.0
FORE = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -42.0], [0, 0, -84.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

FEEL = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.5, "pow": 1.5}
COAT = {"dir": [1, 0, 0], "amp": 1.8, "waves": 0.3, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 12.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 54.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.8, 52.4), P(10.0, 50.6), P(16.4, 44.0), P(19.0, 34.0), P(19.0, 24.0), P(21.0, 15.0)], (2.4, 2.0), 1.9)          # the high round head
    nose = rib(f"Reach{k}", None, [P(1.8, 52.4), P(8.0, 54.4), P(7.0, 62.0), P(5.6, 72.0), P(4.6, 82.0), P(4.2, 88.0), P(0.4, 90.6)], (2.2, 1.7), 1.8, sway=FEEL)
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.97)[0], P(24.0, 7.0), P(27.0, -6.0), P(27.4, -24.0), P(27.0, -44.0), P(23.0, -60.0), P(12.0, -70.0), P(0.4, -72.0)], (2.6, 2.2), 2.1)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.38)[0]] + [P(*q) for q in loop(12.6, 44.0, 1.2, 1.4, 7)], (1.2, 1.2), 0.9)
    ear = rib(f"Ear{k}_0", f"Face{k}", [K.along(face, 0.46)[0], P(26.0, 39.0), P(33.0, 34.0), P(34.0, 27.0), P(30.0, 21.0)], (1.7, 1.2), 2.2)          # a small flap, filled
    lobe = rib(f"Ear{k}_1", f"Face{k}", [K.along(face, 0.78)[0], P(23.0, 23.0), P(27.0, 21.0), P(30.0, 21.0)], (1.4, 1.2), 2.2)
    membranes.append(K.web(f"Ear{k}_0", f"Ear{k}_1", 2))
    limbs += [face, nose, side, lamp, ear, lobe]
    for j in range(3):          # rings of the trunk
        z = 61.0 + 9.0 * j
        w = (6.9, 5.6, 4.6)[j]
        limbs.append(rib(f"Gill{k}_{j}", f"Reach{k}", [P(w, z), P(w * 0.5, z + 0.9), P(0.2, z + 1.2)], (0.8, 0.8), 1.8, sway=FEEL))
    root = K.along(face, 0.14)[0]
    tusk = rib(f"Horn{k}_0", f"Face{k}", [root, P(15.0, 57.0), P(26.0, 60.0), P(36.0, 65.6), P(41.0, 74.0), P(36.0, 83.0), P(24.0, 86.6), P(10.6, 83.0)], (2.2, 0.8), 2.2)          # out, forward, and curling back in until the tips nearly meet
    inner = rib(f"Horn{k}_1", f"Face{k}", [root, P(12.4, 61.0), P(21.0, 65.0), P(30.6, 69.4), P(35.0, 74.6), P(31.6, 79.6), P(22.6, 82.2), P(10.6, 83.0)], (1.6, 0.8), 2.2)
    limbs += [tusk, inner]
    membranes.append(K.web(f"Horn{k}_0", f"Horn{k}_1", 2))
    for j in range(1):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (-26.0,)[j] - S, 0.85, (1.5, 1.5), 3.4))
    for j in range(11):          # the coat, hanging out all round
        t = 0.05 + 0.089 * j
        q = K.along(side, t)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        h = j / 10.0
        L = 12.0 + 3.0 * math.sin(2.4 * j)
        ang = -0.55 - 0.95 * h
        limbs.append(rib(f"Hair{k}_{j}", f"Side{k}", [q, P(r0 + 0.60 * L * math.cos(ang + 0.25), z0 + 0.60 * L * math.sin(ang + 0.25)), P(r0 + L * math.cos(ang), z0 + L * math.sin(ang))], (2.4, 0.5), 5.0, sway=COAT))
    prisms += K.plates(side, (0.18, 0.30, 0.42, 0.54, 0.66, 0.78), (0.5, 2.1, 4.8))
membranes += [K.web("Face0", "Face1", 2), K.web("Side0", "Side1", 2), K.web("Reach0", "Reach1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Lamp{k}", "Ear{k}_0", "Ear{k}_1", "Horn{k}_1"] + [f"Gill{{k}}_{j}" for j in range(3)] + [f"Hoop{{k}}_{j}" for j in range(1)] + [f"Hair{{k}}_{j}" for j in range(11)]
FORMS = {
    "Time": K.form(limbs, N, "the snow where it was standing is still warm.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "two questions, and both of them are pointing at you.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 8.0)], thorns=["Horn{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "the same hill in a thicker coat.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "you can see it from the next valley. It is in no hurry to arrive.", grow=[("thread", "Side{k}", 0.5, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Mammuthus",
    "premise": "It is a hill, it is wearing a coat, and it is asking you two questions.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 37.0,
    "sway_hz": 0.35,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Woolly mammoth (Mammuthus primigenius)", "kept": ["tusks that bow out and curl back in", "a high round head with very small ears", "a coat hanging out all round"],
              "changed": ["no up: two faces the same", "no danger on the tusks: the sting is behind"], "vessel": "no hull has tusks"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 12.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 1.6, "speed_ease": 1.4, "feel": "Lean. Tread. Sweep."},
}
