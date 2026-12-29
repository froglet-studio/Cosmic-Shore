"""The Lampris: an opah, a fish like a car tyre with wings, and the only one with a warm heart.

THE REAL ANIMAL (Lampris guttatus): round, thick, silver and spotted, red at every edge, the weight of a person. It flies through the cold deep by beating its long side fins like a bird, and that keeps its blood warm all the way to the gills. No other fish does this. It does not seem to have mentioned it to them.
THE HYPERSEA'S: N = 2. In one plane, a deep round body covered in ringed spots, a tall sickle of a fin behind the head and a low one after it, a small pursed mouth and a crescent tail. In the other, two long narrow side fins, held like a bird's wings.

PRISMS: 3 round the rim a side (6) + 1 on each sickle fin (2) + 1 on each wing fin (2) + 1 sting = 11.
MOTION (science): the wing fins beat. The body does not bend at all.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 84.0
FORE = {"dir": [0, 0, 1], "amp": 3.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.2, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -54.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0], "amp": 14.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the wing fins and the thickness of the body
    face = rib(f"Face{k}", None, [P(1.8, 12.4), P(1.4, 26.0), P(4.0, 32.0), P(8.0, 28.0), P(15.0, 19.0), P(23.0, 8.0)], (2.2, 1.8), 2.4)
    side = rib(f"Side{k}", f"Face{k}", [K.along(face, 0.99)[0], P(30.0, -5.0), P(33.0, -20.0), P(30.0, -36.0), P(21.0, -51.0), P(10.0, -61.0), P(4.0, -68.0)], (2.5, 1.9), 2.6)
    limbs += [face, side]
    limbs.append(rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.76)[0]] + [P(*q) for q in loop(10.4, 18.0, 2.8, 2.8, 10)], (1.7, 1.7), 1.4))
    fin = rib(f"Sail{k}", f"Side{k}", [K.along(side, 0.10)[0], P(44.0, -12.0), P(55.0, -26.0), P(59.0, -44.0)], (2.6, 0.7), 3.2)          # the tall sickle
    back = rib(f"Trim{k}", f"Side{k}", [K.along(side, 0.24)[0], P(42.0, -24.0), P(50.0, -32.0), P(59.0, -44.0)], (1.5, 0.7), 3.6)
    limbs += [fin, back]
    membranes.append(K.web(fin, back, 2))
    prisms += K.plates(fin, (0.50,), (0.5, 1.9, 4.6)) + K.plates(side, (0.34, 0.52, 0.70), (0.5, 2.1, 4.8))
    low = [rib(f"Ray{k}_{i}", f"Side{k}", [K.along(side, t)[0], P(r, z)], (1.5, 0.7), 3.0) for i, (t, r, z) in enumerate(((0.44, 38.0, -39.0), (0.64, 31.0, -55.0), (0.84, 17.0, -68.0)))]          # the low fin after it
    limbs += low
    membranes += [K.web(low[0], low[1], 2), K.web(low[1], low[2], 2)]
    for j, (r, z, w) in enumerate(((22.0, -6.0, 2.6), (8.0, -6.0, 2.4), (25.0, -22.0, 2.6), (9.0, -22.0, 2.6), (21.0, -38.0, 2.4), (7.0, -38.0, 2.2), (6.0, -53.0, 2.0))):          # the spots
        ring = [P(*q) for q in loop(r, z, w, w, 8)]
        if r > 15.0:          # the outer spots hang from the rim, the inner ones from the middle: a long stalk would read as a stripe
            root = min((K.along(side, m / 60.0)[0] for m in range(61)), key=lambda p: math.dist(p, P(r, z)))
            limbs.append(rib(f"Mark{k}_{j}", f"Side{k}", [root] + ring, (1.4, 1.3), 2.4))
        else:
            limbs.append(rib(f"Mark{k}_{j}", "Core", [[0, 0, z - S]] + ring, (1.4, 1.3), 2.4))
    fluke = rib(f"Fluke{k}", f"Side{k}", [K.along(side, 0.98)[0], P(14.0, -76.0), P(26.0, -82.0), P(35.0, -94.0)], (2.4, 0.8), 3.0)
    curve = rib(f"Curve{k}", f"Side{k}", [K.along(side, 0.99)[0], P(10.0, -80.0), P(21.0, -85.0), P(35.0, -94.0)], (1.4, 0.7), 3.4)
    limbs += [fluke, curve]
    membranes.append(K.web(fluke, curve, 2))
    flank = rib(f"Case{k}", None, [Q(1.8, 12.4), Q(8.0, 2.0), Q(11.0, -14.0), Q(9.0, -34.0), Q(3.0, -60.0)], (2.0, 1.6), 3.6)
    limbs.append(flank)
    lead = rib(f"Fore{k}", f"Case{k}", [K.along(flank, 0.26)[0], Q(24.0, -8.0), Q(40.0, -15.0), Q(53.0, -30.0)], (2.6, 0.8), 3.0, sway=BEAT)
    rear = rib(f"Fan{k}", f"Case{k}", [K.along(flank, 0.40)[0], Q(23.0, -20.0), Q(38.0, -24.0), Q(53.0, -30.0)], (1.4, 0.7), 3.4, sway=BEAT)
    limbs += [lead, rear]
    membranes.append(K.web(lead, rear, 2))
    prisms += K.plates(lead, (0.52,), (0.5, 1.9, 4.6))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2), K.web("Case0", "Case1", 2)]
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Lamp{k}", "Trim{k}", "Curve{k}", "Fan{k}", "Case{k}"] + [f"Mark{{k}}_{j}" for j in range(7)] + [f"Ray{{k}}_{i}" for i in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "it is warm. The rest of the sea has not caught up.", grow=[("stream", "Fore{k}", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "the sickle is for showing. The other one is for you.", grow=[("blade", "Sail{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "the tyre is full.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it has one wing in the light and one in the deep.", grow=[("thread", "Fore{k}", 0.95, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Lampris",
    "premise": "Every edge of it is red and the middle is warm. It has not told the other fish.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.4,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Opah (Lampris guttatus)", "kept": ["a deep round spotted body", "tall sickle fins and a crescent tail", "long side fins that beat like wings"],
              "changed": ["sickle fins on both sides, because there is no up", "a sting through the tail"], "vessel": "no hull has a warm middle"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 2.6, "speed_ease": 1.4, "feel": "Beat. Beat. Do not bend."},
}
