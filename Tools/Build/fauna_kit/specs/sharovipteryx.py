"""The Sharovipteryx: a little long-tailed reptile that flies on its hind limbs, stretched out sideways with a sheet of skin behind them, like a paper dart with a face.

THE REAL ANIMAL (Sharovipteryx mirabilis): one fossil, from Kyrgyzstan. Nothing before or since has put its wings on its back legs.
THE HYPERSEA'S: N = 2, seen from above. Every other wing here is at the shoulder; this one is at the hip.

PRISMS: 3 along the front of the wing and 1 on the flank a side, + 1 sting = 9.
MOTION (science): it holds the delta still and steers with the small front pair.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 44.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -15.0], [0, 0, -29.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

SAIL = {"dir": [0.2, 1, 0], "amp": 4.0, "waves": 0.3, "pow": 1.4}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
WHIP = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.5, "pow": 1.7}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 28.0], [0, 0, -LONG - 60.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.8, 2.0), P(4.6, 1.4), P(4.8, 4.6), P(3.4, 9.0), P(2.0, 13.6), P(0.3, 15.6)], (1.6, 1.3), 1.5)          # a long three-cornered head
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.36)[0]] + [P(*q) for q in loop(4.2, 5.4, 1.5, 1.7, 8)], (1.6, 1.5), 1.0)
    side = rib(f"Side{k}", None, [P(1.8, 2.0), P(2.6, -2.6), P(2.8, -9.0), P(4.6, -14.0), P(5.4, -22.0), P(4.8, -31.0), P(4.4, -38.0), P(2.4, -45.0), P(1.4, -58.0), P(0.6, -76.0)], (1.7, 0.9), 2.0)
    limbs += [cap, lamp, side]
    for j in range(4):          # ribs
        z = -14.0 - 5.0 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.2, z), P((4.4, 5.2, 5.2, 4.8)[j], z - 1.6)], (1.1, 0.9), 1.8))
    fore = rib(f"Reach{k}", f"Side{k}", [K.along(side, 0.15)[0], P(8.0, -10.0), P(12.0, -7.4), P(15.0, -9.0)], (1.5, 0.7), 1.8, sway=FORE)          # the small front pair, with a small sheet
    back = rib(f"Aft{k}", f"Side{k}", [K.along(side, 0.22)[0], P(8.0, -17.0), P(12.4, -13.6), P(15.0, -9.0)], (0.8, 0.6), 1.9, sway=FORE)
    limbs += [fore, back]
    membranes.append(K.web(fore, back, 2))
    for j in range(3):
        u = (0.7, 0.1, -0.5)[j]
        limbs.append(rib(f"Digit{k}_{j}", f"Reach{k}", [P(15.0, -9.0), P(15.0 + 3.4 * math.cos(u), -9.0 + 3.4 * math.sin(u))], (0.8, 0.4), 1.4, sway=STILL))
    thigh = rib(f"Thigh{k}", f"Side{k}", [K.along(side, 0.42)[0], P(14.0, -30.0), P(24.0, -28.6), P(34.0, -34.0), P(45.0, -42.0)], (2.6, 1.2), 2.2, sway=SAIL)          # the hind limb, straight out: the front of the wing
    limbs.append(thigh)
    for j in range(4):          # long toes past the corner
        u = (-0.35, -0.75, -1.15, -1.55)[j]
        limbs.append(rib(f"Claw{k}_{j}", f"Thigh{k}", [P(45.0, -42.0), P(45.0 + 4.0 * math.cos(u), -42.0 + 4.0 * math.sin(u)), P(45.0 + 7.0 * math.cos(u - 0.15), -42.0 + 7.0 * math.sin(u - 0.15))], (0.9, 0.4), 1.7, sway=STILL))
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.70)[0], P(10.0, -61.0), P(21.0, -58.6), P(33.0, -52.0), P(45.0, -42.0)], (1.1, 0.9), 2.4, sway=SAIL)
    limbs.append(hem)
    membranes.append(K.web(thigh, hem, 6))
    for j in range(5):          # stiff fibres in the sheet, fanned from the knee
        u, v = 0.18 + 0.17 * j, 0.22 + 0.155 * j
        limbs.append(rib(f"Stay{k}_{j}", f"Thigh{k}", [K.along(thigh, u)[0], K.along(hem, v)[0]], (0.8, 0.5), 2.8, sway=SAIL))
    prisms += K.plates(thigh, (0.34, 0.56, 0.78), (0.5, 1.6, 4.0)) + K.plates(side, (0.30,), (0.5, 1.5, 3.4))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 59.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Stay{{k}}_{j}" for j in range(5)] + [f"Hoop{{k}}_{j}" for j in range(4)] + [f"Claw{{k}}_{j}" for j in range(4)] + [f"Digit{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "one leap, and the legs do the rest.", grow=[("stream", "Thigh{k}", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "sharp at every corner it has.", grow=[("blade", "Side{k}", 0.25, (1.0, 0.0, -0.3), 4.0)], thorns=["Thigh{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a dart folded out of thicker paper.", grow=[("prop", "Side{k}", 0.25, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "all sail and tail.", grow=[("thread", "Hem{k}", 0.6, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Sharovipteryx",
    "premise": "Everyone told it that is not where wings go.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sharovipteryx (Sharovipteryx mirabilis)", "kept": ["a wing on each hind limb", "a small sheet at the front", "a very long thin tail"],
              "changed": ["no up: two faces the same", "the tail ends in the sting"], "vessel": "no hull flies on its hips"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 4.8, "speed_ease": 1.4, "feel": "Legs out and hold. Dip a front hand to turn."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
