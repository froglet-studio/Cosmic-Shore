"""The Tanystropheus: a lizard that is mostly neck, and the neck does not bend much.

THE REAL ANIMAL (Tanystropheus hydroides): six metres long, three of them neck, held up by only thirteen bones. It lay on the bottom in the shallows and let its small head do the hunting.
THE HYPERSEA'S: N = 2, seen from above, the heart a quarter of the way down the neck. A tiny flat head of long teeth, a neck as straight as a rod, a small lizard's body with webbed hind feet, a thick tail.

PRISMS: 3 down the neck a side (6) + 4 down the body a side (8) + 1 sting = 15.
MOTION (science): the body creeps; the neck arrives at its own speed.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 148.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -49.0], [0, 0, -98.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

CREEP = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 12.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 12.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    reach = rib(f"Reach{k}", None, [P(1.6, 10.6), P(2.8, 16.0), P(3.0, 28.0)], (2.0, 2.0), 1.9)          # the front of the neck
    face = rib(f"Face{k}", f"Reach{k}", [K.along(reach, 0.98)[0], P(5.0, 31.0), P(5.6, 35.0), P(3.8, 41.0), P(1.8, 46.0), P(0.3, 47.4)], (1.9, 1.4), 1.5)          # a small flat head
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.46)[0]] + [P(*q) for q in loop(3.4, 36.0, 1.1, 1.3, 7)], (1.2, 1.2), 0.8)
    limbs += [reach, face, lamp]
    for j in range(3):          # long teeth that show with the mouth shut
        q = K.along(face, 0.60 + 0.12 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Tooth{k}_{j}", f"Face{k}", [q, P(r0 + 1.2, z0 + 0.6), P(r0 + 1.9, z0 + 1.8)], (0.9, 0.4), 1.5))
    neck = rib(f"Side{k}", None, [P(1.6, 10.6), P(2.6, 4.0), P(2.6, -20.0), P(3.0, -42.0), P(5.0, -52.0), P(9.4, -60.0), P(11.0, -70.0), P(9.6, -82.0), P(6.0, -92.0), P(4.4, -104.0), P(2.6, -124.0), P(1.2, -142.0), P(0.3, -150.0)], (2.0, 1.6), 2.0)          # one line from the heart to the tail
    limbs.append(neck)
    for j in range(4):          # very long neck bones
        z = 4.0 - 13.0 * j
        limbs.append(rib(f"Joint{k}_{j}", "Core", [[0, 0, z - S], P(2.2, z), P(4.6, z - 1.4)], (1.7, 1.1), 1.6))
    for j in range(5):
        limbs.append(K.hoop(f"Hoop{k}_{j}", neck, a, (-59.0, -68.0, -78.0, -92.0, -114.0)[j] - S, 0.80, (1.3, 1.3), 2.6))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -71.0, -LONG + 16.0, step=3.4))
    for j, (t, r1, z1, r2, z2) in enumerate(((0.375, 17.0, -58.0, 21.0, -51.0), (0.545, 20.0, -92.0, 27.0, -101.0))):
        q = K.along(neck, t)[0]
        leg = rib(f"Stride{k}_{j}", f"Side{k}", [q, P((K.rz(q)[0] + r1) / 2 + 1.0, (q[2] + S + z1) / 2 - 1.0), P(r1, z1), P(r2, z2)], ((2.4, 1.2), (3.4, 1.7))[j], 1.8, sway=CREEP)
        limbs.append(leg)
        s = 1 if j == 0 else -1
        L = (5.0, 11.0)[j]
        for i in range(4):          # small hands, and long webbed feet
            d = (0.75, -0.80)[j] + (i - 1.5) * (0.42, 0.30)[j]
            limbs.append(rib(f"Toe{k}_{j}_{i}", f"Stride{k}_{j}", [K.along(leg, 0.98)[0], P(r2 + 0.5 * L * math.cos(d), z2 + 0.5 * L * math.sin(d)), P(r2 + L * math.cos(d), z2 + L * math.sin(d))], (1.2, 0.5), 1.8, sway=CREEP))
        if j:
            membranes += [K.web(f"Toe{k}_1_{i}", f"Toe{k}_1_{i + 1}", 2) for i in range(3)]
    prisms += K.plates(neck, (0.10, 0.19, 0.28), (0.5, 1.6, 4.6)) + K.plates(neck, (0.42, 0.49, 0.56, 0.66), (0.5, 1.9, 4.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Reach0", "Reach1", 2), K.web("Face0", "Face1", 2)]
prisms.append(K.sting(tail, -LONG - 11.6, 5.2))
SKIN = ["Ridge{k}", "Lamp{k}"] + [f"Tooth{{k}}_{j}" for j in range(3)] + [f"Joint{{k}}_{j}" for j in range(4)] + [f"Hoop{{k}}_{j}" for j in range(5)] + [f"Toe{{k}}_{j}_{i}" for j in range(2) for i in range(4)]

K.stout_all(["Ridge#", "Stride#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the head left some time ago.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "the head is in range. The rest does not need to be.", grow=[("blade", "Tooth{k}_1", 0.6, (1.0, 0.0, -0.3), 4.0)], thorns=["Toe{k}_1_1"], bare=SKIN),
    "Mass": K.form(limbs, N, "the neck, mostly.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "hello. The body sends its regards.", grow=[("thread", "Stride{k}_1", 0.7, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Tanystropheus",
    "premise": "It has thirteen bones in that neck and it has not found the end of it yet.",
    "role": "predator",
    "symmetry": N,
    "lead": 36.4,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tanystropheus (Tanystropheus hydroides)", "kept": ["a neck longer than the body and tail together", "a tiny flat head of long teeth", "a small lizard's body with webbed hind feet"],
              "changed": ["no up: two faces the same", "the heart rides in the neck"], "vessel": "no hull is mostly neck"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 2.0, "speed_ease": 1.4, "feel": "Aim the head. Forget the rest."},
}
