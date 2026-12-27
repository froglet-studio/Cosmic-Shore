"""The StalkEyedFly: a small slim fly whose eyes sit at the ends of two long thin stalks, wider apart than the whole of the rest of it.

THE REAL ANIMAL (Teleopsis dalmanni): two males stand face to face and compare. The wider pair wins, and nobody is hurt.
THE HYPERSEA'S: N = 2, seen from above. The Tully has a short bar at its shoulders; this is all bar, right at the front.

PRISMS: 1 on the eye stalk, 2 on the wing and 1 on the body a side, + 1 sting = 9.
MOTION (science): the wings blur; the stalks stay level, as if balanced on a finger.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 36.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -12.0], [0, 0, -24.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WING = {"dir": [0.3, 1, 0], "amp": 7.0, "waves": 0.2, "pow": 1.2}
LEVEL = {"dir": [0, 1, 0], "amp": 1.4, "waves": 0.3, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 12.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 3.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.9, 2.0), P(3.0, 4.6), P(2.6, 7.4), P(0.3, 8.6)], (1.5, 1.2), 1.3)
    stalk = rib(f"Stalk{k}", f"Cap{k}", [K.along(cap, 0.50)[0], P(8.0, 7.6), P(16.0, 8.6), P(25.0, 8.8)], (1.7, 1.4), 1.9, sway=LEVEL)
    lamp = rib(f"Lamp{k}", f"Stalk{k}", [P(25.0, 8.8)] + [P(*q) for q in loop(28.2, 8.8, 3.2, 3.0, 14)], (1.3, 1.5), 1.6, sway=LEVEL)
    pupil = rib(f"Pupil{k}", f"Lamp{k}", [P(25.0, 8.8), P(27.0, 8.8), P(28.6, 8.8), P(30.2, 8.8)], (1.0, 2.2), 1.7, sway=LEVEL)
    feel = rib(f"Feeler{k}", f"Stalk{k}", [K.along(stalk, 0.80)[0], P(20.6, 11.0), P(21.0, 13.2)], (0.8, 0.5), 1.2, sway=LEVEL)
    side = rib(f"Side{k}", None, [P(1.9, 2.0), P(2.4, 0.0), P(5.0, -3.4), P(5.4, -8.4), P(2.4, -12.4), P(1.7, -14.6), P(3.4, -19.0), P(4.6, -25.0), P(4.0, -30.6), P(0.6, -34.6)], (1.5, 1.1), 1.6)
    limbs += [cap, stalk, lamp, pupil, feel, side]
    lead = rib(f"Sail{k}", f"Side{k}", [K.along(side, 0.17)[0], P(10.0, -8.6), P(15.6, -16.0), P(19.4, -25.0), P(20.0, -32.0)], (1.4, 0.8), 2.0, sway=WING)
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.28)[0], P(7.4, -14.0), P(9.8, -23.0), P(14.0, -31.0), P(18.6, -35.0), P(20.0, -32.4)], (0.9, 0.7), 2.0, sway=WING)
    limbs += [lead, hem]
    membranes.append(K.web(lead, hem, 3))
    limbs.append(rib(f"Vein{k}", f"Sail{k}", [K.along(lead, 0.22)[0], P(11.4, -17.4), P(15.0, -26.0), P(17.6, -32.6)], (0.7, 0.6), 2.0, sway=WING))
    for j, (s, pts) in enumerate(((0.10, ((7.6, 0.6), (12.6, 3.2), (15.0, 0.2))), (0.18, ((10.6, -3.2), (17.0, -3.0), (20.6, -8.0))), (0.30, ((6.6, -14.6), (9.4, -28.0), (12.4, -39.0))))):          # thin bent stilts
        limbs.append(rib(f"Stilt{k}_{j}", f"Side{k}", [K.along(side, s)[0]] + [P(*q) for q in pts], (0.9, 0.5), 1.9, sway=FORE if j < 2 else HIND))
    for j in range(3):          # bands round the back
        z = -20.0 - 4.4 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.2, z), P((3.4, 4.3, 4.0)[j], z - 0.5)], (1.1, 1.0), 1.5))
    prisms += K.plates(lead, (0.42, 0.70), (0.5, 1.4, 3.2)) + K.plates(hem, (0.52,), (0.5, 1.3, 3.0)) + K.plates(side, (0.68,), (0.5, 1.5, 3.2))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 11.6, 5.0))
SKIN = ["Pupil{k}", "Feeler{k}"] + [f"Hoop{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "measure twice. Then measure him.", grow=[("stream", "Sail{k}", 0.95, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "the wider one is always right.", grow=[("blade", "Side{k}", 0.7, (1.0, 0.0, -0.3), 5.0)], thorns=["Sail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a set of scales with wings.", grow=[("prop", "Side{k}", 0.7, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "it can see round both sides of you at once.", grow=[("thread", "Stalk{k}", 0.95, (1.0, 0.0, 0.3), 14.0)]),
}


SPEC = {
    "species": "StalkEyedFly",
    "premise": "Its eyes are further apart than you would think wise. It settles arguments by standing still and being measured.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 10.8,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Stalk-eyed fly (Teleopsis dalmanni)", "kept": ["eyes at the ends of long stalks", "one pair of clear wings", "thin bent stilts"],
              "changed": ["no up: two faces the same", "a sting at the end"], "vessel": "no hull sees from its wingtips"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 30.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 5.4, "speed_ease": 1.4, "feel": "Light, level and quick. Keep the bar level and everything else follows."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
