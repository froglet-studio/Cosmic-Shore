"""The Opabinia: five lamps on stalks, one long bending trunk with a toothed claw on the end of it, and behind them a flat body of overlapping lobes and a tail like a fan of blades.

THE REAL ANIMAL (Opabinia regalis): from the Cambrian seas. When it was first shown to a room of scientists, they laughed.
THE HYPERSEA'S: N = 2, seen from above, with the trunk held straight ahead. The Anomalocaris has two arms and two lamps; this has one arm and five.

PRISMS: 4 on the lobes and 1 on the tail blades a side, + 1 sting = 11.
MOTION (science): the lobes beat in a wave from back to front and the trunk feels ahead.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 62.0
FORE = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -42.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

FLAG = {"dir": [1, 0, 0], "amp": 3.0, "waves": 0.4, "pow": 1.2}
FEEL = {"dir": [0, 1, 0], "amp": 1.6, "waves": 0.5, "pow": 1.8}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 20.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 3.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    face = rib(f"Cap{k}", None, [[0, 0, -1.8], P(0.3, 1.8), P(3.4, 1.0), P(5.6, -2.2), P(6.2, -6.6), P(5.0, -9.4), P(0.4, -10.0)], (1.5, 1.2), 1.6)
    trunk = rib(f"Trunk{k}", f"Cap{k}", [K.along(face, 0.12)[0], P(1.4, 6.0), P(1.3, 11.0), P(1.2, 15.4), P(0.3, 15.8)], (1.1, 0.9), 1.6, sway=FEEL)
    claw = rib(f"Claw{k}", f"Trunk{k}", [K.along(trunk, 0.88)[0], P(3.4, 17.0), P(3.8, 20.2), P(1.0, 23.0), P(1.9, 19.8), P(1.0, 17.2), K.along(trunk, 0.97)[0]], (1.3, 0.8), 1.2, sway=FEEL)
    limbs += [face, trunk, claw]
    for j in range(5):          # rings down the trunk
        s = 0.18 + 0.14 * j
        q = K.along(trunk, s)[0]
        limbs.append(rib(f"Hoop{k}_{j}", f"Trunk{k}", [q, [0, 0, q[2] - 0.3]], (1.0, 0.9), 1.0, sway=FEEL))
    for j, (s, r, z) in enumerate(((0.34, 5.6, 4.8), (0.52, 10.2, 0.6))):          # two stalked lamps a side; the fifth is in the middle
        stem = rib(f"Stalk{k}_{j}", f"Cap{k}", [K.along(face, s)[0], P((K.rz(K.along(face, s)[0])[0] + r) / 2 + 0.3, (K.rz(K.along(face, s)[0])[1] + S + z) / 2), P(r, z)], (1.2, 1.0), 1.4, sway=FEEL)
        limbs += [stem, rib(f"Lamp{k}_{j}", f"Stalk{k}_{j}", [P(r, z)] + [P(*q) for q in loop(r + 1.9 * (0.75 if j == 0 else 1.0), z + (1.2 if j == 0 else 0.2), 1.9, 1.9, 9)], (1.6, 1.4), 1.0, sway=FEEL)]
    mid = rib(f"Lamp{k}_2", f"Cap{k}", [K.along(face, 0.03)[0]] + [P(*q) for q in ((0.4, -0.8), (2.2, -1.5), (3.0, -3.8), (2.2, -6.1), (0.3, -6.8))], (2.2, 1.9), 1.0)
    limbs.append(mid)
    side = rib(f"Side{k}", "Core", [P(0.5, -10.4), P(4.6, -11.0), P(5.4, -20.0), P(5.0, -32.0), P(4.0, -45.0), P(2.6, -55.0), P(0.8, -LONG + S)], (1.2, 1.0), 2.2)
    limbs.append(side)
    lobes = []
    for j in range(9):          # the lobes, each lying over the next
        s = 0.10 + 0.078 * j
        q = K.rz(K.along(side, s)[0])
        w = 9.4 - 0.55 * abs(j - 2.5) - 0.25 * j
        zz = q[1] + S
        lobes.append(rib(f"Lobe{k}_{j}", f"Side{k}", [K.along(side, s)[0], P(q[0] + w * 0.62, zz + 0.6), P(q[0] + w, zz - 2.6), P(q[0] + w * 0.86, zz - 5.8), P(q[0] + w * 0.36, zz - 5.8), K.along(side, s + 0.066)[0]], (1.3, 0.9), 1.9, sway=dict(FLAG, phase=0.7 * j)))
    limbs += lobes
    for j in range(3):          # tail blades
        limbs.append(rib(f"Blade{k}_{j}", f"Side{k}", [K.along(side, 0.90 + 0.03 * j)[0], P(7.6 - 1.4 * j, -57.4 - 2.6 * j), P(14.0 - 3.6 * j, -63.4 - 4.8 * j), P(8.4 - 2.0 * j, -63.6 - 3.0 * j), K.along(side, 0.93 + 0.03 * j)[0]], (1.2, 0.8), 1.9, sway=SWING))
    prisms += [p for j in (1, 3, 5, 7) for p in K.plates(lobes[j], (0.36,), (0.5, 1.5, 3.2))] + K.plates(K.find(limbs, f"Blade{k}_0"), (0.40,), (0.5, 1.4, 3.0))
membranes += [K.web("Side0", "Side1", 4), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 19.6, 5.0))
SKIN = [f"Hoop{{k}}_{j}" for j in range(5)] + [f"Lamp{{k}}_{j}" for j in range(3)] + [f"Lobe{{k}}_{j}" for j in range(9)]

K.stout_all(["Blade#_#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "they laughed. it kept going.", grow=[("stream", "Lobe{k}_4", 0.4, (0.5, 0.0, -1.0), 20.0)]),
    "Charge": K.form(limbs, N, "one arm, and it knows exactly where it is.", grow=[("blade", "Side{k}", 0.5, (1.0, 0.0, -0.3), 5.0)], thorns=["Blade{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "half a thousand million years, unhurried.", grow=[("prop", "Side{k}", 0.45, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "five lamps, all looking at something different.", grow=[("thread", "Lobe{k}_1", 0.4, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Opabinia",
    "premise": "Five lamps on stalks, one long trunk with a claw on the end, and a body of overlapping lobes. The first time anyone described it, the whole room laughed. It has not changed.",
    "role": "predator",
    "symmetry": N,
    "lead": 20.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Opabinia regalis", "kept": ["five stalked lamps", "one trunk with a toothed claw", "overlapping lobes", "the bladed tail"],
              "changed": ["the trunk held straight ahead, not bent under", "a sting between the blades"], "vessel": "no hull has five lamps"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.4, "speed_ease": 1.4, "feel": "A rippling glide with the trunk out in front. Reach, pinch, and carry on."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
