"""The Myrmecocystus: the honeypot ant, which is mostly pot.

THE REAL ANIMAL (Myrmecocystus mexicanus): some workers hang from the ceiling and are filled with nectar until they cannot walk. The others come and ask for a drink.
THE HYPERSEA'S: N = 2, seen from above. A small plain ant with elbowed feelers, and behind it a perfect glass globe wider than all its legs, with the few dark plates it stretched from marooned on the skin.

PRISMS: 6 round the globe a side (12) + 1 sting = 13.
MOTION (science): the ant hurries. The globe follows when it is ready.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 98.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -32.0], [0, 0, -65.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

RUN = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.3, "pow": 1.4}
FEEL = {"dir": [1, 0, 0.3], "amp": 4.0, "waves": 0.5, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 4.0], [0, 0, -LONG - 9.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 10.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Face{k}", None, [P(1.6, 8.4), P(6.4, 9.0), P(8.0, 14.0), P(6.4, 20.0), P(3.0, 23.0), P(0.3, 23.4)], (2.1, 1.8), 1.6)
    lamp = rib(f"Lamp{k}", f"Face{k}", [K.along(face, 0.52)[0]] + [P(*q) for q in loop(8.8, 16.0, 1.3, 1.6, 7)], (1.3, 1.3), 0.9)
    nip = rib(f"Nip{k}", f"Face{k}", [K.along(face, 0.80)[0], P(5.4, 26.0), P(4.0, 29.6), P(1.0, 30.4)], (2.4, 0.7), 1.5)
    feel = rib(f"Feeler{k}", f"Face{k}", [K.along(face, 0.66)[0], P(12.0, 24.0), P(19.0, 27.0), P(26.0, 24.0), P(33.0, 16.0)], (1.2, 0.7), 2.2, sway=FEEL)
    chest = rib(f"Chest{k}", None, [P(1.6, 8.4), P(3.0, 5.0), P(6.4, 0.0), P(5.4, -7.0), P(5.0, -14.0), P(2.0, -20.0), P(0.3, -21.0)], (2.0, 1.6), 1.7)
    node = rib(f"Node{k}", "Core", [[0, 0, -21.6 - S], P(3.4, -23.4), P(3.0, -26.4), P(0.3, -28.0)], (1.6, 1.2), 1.5)
    R, zc = 30.0, -57.0
    pot = rib(f"Side{k}", "Core", [[0, 0, -28.0 - S]] + [P(R * math.sin(math.pi * u / 10), zc + R * math.cos(math.pi * u / 10)) for u in range(1, 10)] + [P(0.3, zc - R)], (2.4, 2.2), 2.2)          # the globe
    limbs += [face, lamp, nip, feel, chest, node, pot]
    for j in range(5):
        limbs.append(K.hoop(f"Hoop{k}_{j}", pot, a, zc + (21.0, 11.0, 0.0, -11.0, -21.0)[j] - S, 0.96, (1.3, 1.3), 3.2))
    for j in range(4):          # the plates it stretched from, islands on the skin
        z = zc + 21.0 - 13.0 * j
        w = (6.0, 8.0, 8.0, 6.0)[j]
        limbs.append(rib(f"Patch{k}_{j}", "Core", [[0, 0, z - S], P(w * 0.6, z + 0.4), P(w, z - 1.0), P(w * 0.6, z - 3.0), P(0.4, z - 3.2)], (1.6, 1.4), 1.8))
    for j, (t, pts) in enumerate(((0.26, ((15.0, 5.0), (24.0, 10.0), (35.0, 8.0))), (0.46, ((16.0, -5.0), (27.0, -8.0), (39.0, -9.0))), (0.62, ((14.0, -12.0), (24.0, -20.0), (37.0, -25.0))))):
        limbs.append(rib(f"Stride{k}_{j}", f"Chest{k}", [K.along(chest, t)[0], *(P(*p) for p in pts)], (2.0, 0.7), 2.1, sway=RUN))
    prisms += K.plates(pot, (0.22, 0.34, 0.45, 0.56, 0.67, 0.79), (0.5, 2.0, 4.8))
membranes += [K.web("Side0", "Side1", 2), K.web("Face0", "Face1", 2), K.web("Chest0", "Chest1", 2)]
prisms.append(K.sting(tail, -LONG - 8.6, 5.0))
SKIN = ["Lamp{k}", "Node{k}", "Feeler{k}"] + [f"Hoop{{k}}_{j}" for j in range(5)] + [f"Patch{{k}}_{j}" for j in range(4)]

K.stout_all(["Stride#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "somebody has been overfed on purpose.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "not for sharing. Well. It is, in fact, for sharing.", grow=[("blade", "Nip{k}", 0.6, (1.0, 0.0, -0.3), 4.0)], thorns=["Lamp{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a full pot. Mind the pot.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "the ant is leaving. The pot has other plans.", grow=[("thread", "Side{k}", 0.7, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Myrmecocystus",
    "premise": "It is a larder that can feel embarrassed.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 20.4,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Honeypot ant (Myrmecocystus mexicanus)", "kept": ["a globe of a belly wider than its legs", "dark plates marooned on the skin of the globe", "elbowed feelers"],
              "changed": ["no up: two faces the same", "a short sting behind the globe"], "vessel": "no hull tows a tank"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Small steps. The pot swings wide."},
}
