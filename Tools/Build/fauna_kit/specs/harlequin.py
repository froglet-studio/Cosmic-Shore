"""The Harlequin: a broad patterned beetle whose front legs are longer than the whole of the rest of it, bent like a crane, with feelers longer still.

THE REAL ANIMAL (Acrocinus longimanus): the long arms are for reaching between branches, and for arguments.
THE HYPERSEA'S: N = 2, seen from above. The Longhorn has the feelers; count the reach of these arms.

PRISMS: 2 on the wing case and 2 on the long arm a side, + 1 sting = 9.
MOTION (science): the long arms reach out one after the other and feel the way; the body follows level.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 42.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -14.0], [0, 0, -28.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

REACH = {"dir": [0.6, 0, 1], "amp": 6.0, "waves": 0.2, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 3.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.9, 2.0), P(3.6, 3.4), P(3.8, 6.4), P(2.4, 8.8), P(0.3, 9.6)], (1.5, 1.2), 1.4)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.42)[0]] + [P(*q) for q in loop(4.6, 5.6, 0.9, 1.0, 8)], (1.4, 1.4), 0.8)
    neck = rib(f"Shield{k}", None, [P(1.9, 2.0), P(6.4, 1.2), P(8.4, -1.6), P(10.6, -3.4), P(8.0, -5.2), P(7.4, -8.4), P(0.4, -8.8)], (1.6, 1.2), 1.6)
    side = rib(f"Case{k}", "Core", [P(0.4, -9.6), P(9.4, -9.6), P(11.4, -13.0), P(11.0, -21.0), P(8.8, -30.0), P(4.6, -36.6), P(0.4, -38.0)], (1.9, 1.3), 1.9)
    limbs += [cap, lamp, neck, side]
    limbs.append(rib(f"Seam{k}", "Core", [P(0.4, -9.6), P(0.5, -22.0), P(0.4, -36.0)], (0.9, 0.9), 2.4))
    for j, pts in enumerate((((0.24, None), (6.0, -14.0), (2.6, -18.6)), ((0.46, None), (6.4, -20.4), (4.2, -25.0), (1.6, -23.6)), ((0.66, None), (5.4, -28.0), (2.4, -32.0)))):          # the zigzag bands
        limbs.append(rib(f"Band{k}_{j}", f"Case{k}", [K.along(side, pts[0][0])[0]] + [P(*q) for q in pts[1:]], (1.4, 1.1), 1.8))
    feel = rib(f"Feeler{k}", f"Cap{k}", [K.along(cap, 0.60)[0], P(8.0, 9.4), P(18.0, 7.6), P(26.0, -2.0), P(30.0, -16.0), P(31.0, -32.0), P(29.0, -46.0)], (0.9, 0.5), 2.8, sway=FORE)
    arm = rib(f"Reach{k}", f"Shield{k}", [K.along(neck, 0.30)[0], P(13.0, 0.6), P(22.0, 5.0), P(31.0, 7.4)], (2.3, 1.5), 2.0, sway=REACH)          # the long arm
    fore = rib(f"Hook{k}", f"Reach{k}", [P(31.0, 7.4), P(36.0, 2.0), P(38.6, -7.0), P(38.0, -16.0), P(35.0, -22.0), P(32.0, -24.0)], (1.7, 0.9), 2.0, sway=FORE)
    limbs += [feel, arm, fore]
    for j, (r, z) in enumerate(((31.6, -27.0), (29.6, -24.6))):
        limbs.append(rib(f"Claw{k}_{j}", f"Hook{k}", [P(32.0, -24.0), P(r, z)], (0.8, 0.4), 1.6, sway=FORE))
    for j, pts in enumerate((((17.6, -9.0), (21.6, -17.0), (20.4, -26.0)), ((15.6, -28.0), (20.0, -38.0), (17.6, -47.0)))):          # the ordinary ones
        limbs.append(rib(f"Stilt{k}_{j}", f"Case{k}", [K.along(side, (0.24, 0.52)[j])[0]] + [P(*q) for q in pts], (1.3, 0.6), 2.0, sway=HIND))
    prisms += K.plates(side, (0.42, 0.60), (0.5, 1.7, 3.6)) + K.plates(fore, (0.40, 0.66), (0.5, 1.5, 3.4))
membranes += [K.web("Case0", "Case1", 2), K.web("Shield0", "Shield1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Seam{k}", "Claw{k}_0", "Claw{k}_1"] + [f"Band{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "one arm, then the other, then the beetle.", grow=[("stream", "Feeler{k}", 0.7, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "within reach. Everything is within reach.", grow=[("blade", "Case{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Reach{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a painted box with a crane on each side.", grow=[("prop", "Case{k}", 0.5, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "feeling for a branch that isn't there.", grow=[("thread", "Feeler{k}", 0.85, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Harlequin",
    "premise": "A painted beetle with arms for a much larger one. It can shake your hand from over there.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 9.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Harlequin beetle (Acrocinus longimanus)", "kept": ["front legs longer than its body", "a zigzag pattern", "very long feelers"],
              "changed": ["no up: two faces the same", "a sting at the end"], "vessel": "no hull has this reach"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "It reaches, holds and pulls itself up to where it was pointing."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
