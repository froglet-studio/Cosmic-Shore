"""The Paddlefish: a long smooth fish with a third of it paddle: a broad flat blade out in front of small eyes, gill covers drawn back to points, and a forked tail.

THE REAL ANIMAL (Polyodon spathula): the paddle feels the faint current of its food, and it swims with its mouth wide open.
THE HYPERSEA'S: N = 2, seen from above. The Sawfish's blade has teeth and the Marlin's is a needle; this one is a spoon.

PRISMS: 1 on the paddle, 2 on the flank and 1 on the tail a side, + 1 sting = 9.
MOTION (science): a slow even sweep from the shoulders back; the paddle barely moves.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 76.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -19.0], [0, 0, -38.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)

SCULL = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.5, "pow": 1.9}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 18.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - 12.0)
    side = rib(f"Side{k}", None, [P(2.9, 11.0), P(4.0, 5.0), P(5.0, -2.6), P(5.8, -9.0), P(6.0, -18.0), P(5.4, -28.0), P(4.0, -39.0), P(2.6, -50.0), P(1.2, -57.0)], (1.6, 1.1), 2.1)
    blade = rib(f"Paddle{k}", None, [P(2.9, 11.4), P(3.0, 16.0), P(3.9, 21.0), P(4.6, 26.0), P(4.3, 30.4), P(2.6, 33.6), P(0.2, 34.6)], (1.6, 1.0), 1.7, sway=FORE)
    lamp = rib(f"Lamp{k}", f"Side{k}", [K.along(side, 0.03)[0]] + [P(*q) for q in loop(5.0, 7.4, 1.0, 1.1, 8)], (1.3, 1.3), 0.8)
    cover = rib(f"Cover{k}", f"Side{k}", [K.along(side, 0.05)[0], P(8.4, -5.0), P(10.4, -12.0), P(10.8, -20.0), P(8.6, -14.6), P(5.6, -12.6), P(3.4, -9.4), P(3.8, -4.6), K.along(side, 0.05)[0]], (1.4, 0.9), 1.9, sway=FORE)
    limbs += [side, blade, lamp, cover]
    for j, (s, z) in enumerate(((0.10, 16.0), (0.60, 28.0))):          # the veins of the paddle
        limbs.append(rib(f"Vein{k}_{j}", f"Paddle{k}", [K.along(blade, s)[0], P(0.9, z), P(0.9, z + (9.0 if j == 0 else -8.0))], (0.7, 0.6), 1.6, sway=FORE))
    fin = rib(f"Fin{k}", f"Side{k}", [K.along(side, 0.30)[0], P(10.4, -19.0), P(14.4, -25.0), P(10.4, -25.4), K.along(side, 0.42)[0]], (1.2, 0.8), 2.0, sway=HIND)
    limbs.append(fin)
    lobe = rib(f"Lobe{k}", f"Side{k}", [K.along(side, 0.92)[0], P(5.4, -58.0), P(11.6, -63.6), P(17.0, -72.0), P(10.4, -68.8), P(4.4, -65.6), P(0.6, -64.4)], (1.4, 0.8), 2.1, sway=SCULL)
    limbs.append(lobe)
    for j, (s, r, z) in enumerate(((0.30, 5.2, -65.8), (0.42, 9.4, -68.0))):
        limbs.append(rib(f"Ray{k}_{j}", f"Lobe{k}", [K.along(lobe, s)[0], MID(K.along(lobe, s)[0], P(r, z)), P(r, z)], (0.8, 0.6), 1.8, sway=SCULL))
    for j, s in enumerate((0.40, 0.53, 0.66)):          # a pale line of marks down the back
        q = K.rz(K.along(side, s)[0])
        limbs.append(rib(f"Mark{k}_{j}", f"Side{k}", [K.along(side, s)[0], P(0.55 * q[0], q[1] - 3.0), P(0.5, q[1] - 4.6)], (0.8, 0.8), 2.0))
    prisms += K.plates(cover, (0.27,), (0.5, 1.4, 3.0)) + K.plates(side, (0.36, 0.52), (0.5, 1.7, 3.6)) + K.plates(lobe, (0.34,), (0.5, 1.4, 3.2))
membranes += [K.web("Side0", "Side1", 3), K.web("Paddle0", "Paddle1", 2)]
prisms.append(K.sting(tail, -LONG - 17.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Mark{{k}}_{j}" for j in range(3)] + [f"Ray{{k}}_{j}" for j in range(2)]

K.stout_all(["Cover#", "Lobe#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "the current does most of it.", grow=[("stream", "Lobe{k}", 0.4, (0.5, 0.0, -1.0), 22.0)]),
    "Charge": K.form(limbs, N, "it can feel you from here.", grow=[("blade", "Side{k}", 0.45, (1.0, 0.0, -0.3), 5.0)], thorns=["Fin{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a big spoon and a big fish to carry it.", grow=[("prop", "Side{k}", 0.45, (1.0, 0.0, -0.2), 5.0)]),
    "Space": K.form(limbs, N, "open wide, and swim until full.", grow=[("thread", "Fin{k}", 0.5, (1.0, 0.0, 0.3), 26.0)]),
}


SPEC = {
    "species": "Paddlefish",
    "premise": "A third of it is paddle. It rows with the other end, and it will not be taking questions.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 23.0,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "American paddlefish (Polyodon spathula)", "kept": ["the long flat paddle in front", "pointed gill covers", "a forked tail"],
              "changed": ["no up: two faces the same", "a sting between the tail lobes"], "vessel": "no hull leads with a spoon"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Slow, long and level. Point the paddle and let the tail do the arguing."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
