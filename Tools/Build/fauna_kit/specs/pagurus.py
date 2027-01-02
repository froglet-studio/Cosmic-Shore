"""The Pagurus: the hermit crab, all claws and eyes in front and somebody else's shell behind.

THE REAL ANIMAL (Pagurus bernhardus): its back half is soft and curled, so it lives in a borrowed whelk and moves when it grows. One claw is much the larger and shuts the door.
THE HYPERSEA'S: N = 2, seen from above. The shell is a turret of whorls, fattest at its lip; the crab spills out of the front of it.

PRISMS: 5 down the shell a side (10) + 1 sting = 11.
MOTION (science): the legs haul by turns and the shell is dragged behind, a beat late.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 76.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -25.0], [0, 0, -50.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

HAUL = {"dir": [0, 0, 1], "amp": 4.5, "waves": 0.3, "pow": 1.4}
FEEL = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.6, "pow": 1.5}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 19.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 18.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    brow = rib(f"Brow{k}", None, [P(1.8, 16.4), P(6.4, 17.0), P(7.6, 21.0), P(5.4, 25.0), P(0.3, 26.0)], (2.0, 1.8), 1.7)          # the front of the crab
    stalk = rib(f"Stalk{k}", f"Brow{k}", [K.along(brow, 0.80)[0], P(5.0, 29.0), P(6.6, 32.4)], (1.4, 1.4), 1.7)
    lamp = rib(f"Lamp{k}", f"Stalk{k}", [K.along(stalk, 0.98)[0]] + [P(*q) for q in loop(7.0, 34.4, 2.2, 2.2, 9)], (1.6, 1.6), 1.2)          # eyes on stalks
    feel = rib(f"Feeler{k}", f"Brow{k}", [K.along(brow, 0.55)[0], P(10.4, 28.0), P(12.0, 34.0), P(11.0, 40.4)], (1.0, 0.5), 2.4, sway=FEEL)
    side = rib(f"Side{k}", None, [P(1.8, 16.4), P(9.0, 14.0), P(17.6, 7.0), P(18.6, -3.0), P(15.0, -18.0), P(10.4, -35.0), P(5.4, -50.0), P(1.6, -58.6)], (2.4, 2.0), 1.9)          # the shell, a turret
    limbs += [brow, stalk, lamp, feel, side]
    for j in range(7):          # its whorls
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (8.0, 0.0, -9.0, -18.0, -27.0, -36.0, -46.0)[j] - S, 0.92, (1.5, 1.5), 2.5))
    for j in range(5):          # the seam that winds down it, a slant across every whorl, and a knob where it comes out
        z = 3.0 - 10.4 * j
        w = 16.0 - 2.7 * j
        limbs.append(rib(f"Whorl{k}_{j}", "Core", [[0, 0, z - S], P(w * 0.5, z - 1.0), P(w * 0.92, z - 3.4), P(w + 3.6 - 0.3 * j, z - 4.4)], (1.9, 1.7), 2.1))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -12.0, -LONG + 1.0, step=3.0))
    arm = rib(f"Reach{k}", f"Brow{k}", [K.along(brow, 0.25)[0], P(15.0, 17.0), P(20.0, 23.0)], (3.2, 3.2), 1.7, sway=HAUL)          # the arm, and a great claw on it
    hand = rib(f"Claw{k}", f"Reach{k}", [K.along(arm, 0.98)[0], P(28.0, 23.0), P(33.0, 29.0), P(31.6, 36.4), P(25.4, 40.4)], (5.4, 1.4), 1.8, sway=HAUL)
    thumb = rib(f"Thumb{k}", f"Reach{k}", [K.along(arm, 0.98)[0], P(20.0, 28.6), P(20.0, 33.0), P(22.6, 37.4)], (3.4, 1.0), 1.8, sway=HAUL)
    limbs += [arm, hand, thumb]
    for j in range(2):          # two walking legs a side
        limbs.append(rib(f"Stride{k}_{j}", f"Side{k}", [K.along(side, 0.12 + 0.05 * j)[0], P(24.0 + 2.0 * j, 17.0 - 9.0 * j), P(35.0 + 1.0 * j, 18.0 - 14.0 * j), P(43.0 - 1.0 * j, 10.0 - 17.0 * j)], (2.6, 0.7), 2.0, sway=HAUL))
    prisms += K.plates(side, (0.34, 0.46, 0.58, 0.70, 0.82), (0.6, 2.0, 4.2))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 18.6, 5.0))
SKIN = ["Ridge{k}", "Lamp{k}", "Stalk{k}", "Feeler{k}"] + [f"Hoop{{k}}_{j}" for j in range(7)] + [f"Whorl{{k}}_{j}" for j in range(5)]

K.stout_all(["Stride#_#", "Reach#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it has moved house twice since you looked.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "the door is shut, and the door is a claw.", grow=[("blade", "Claw{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Feeler{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a bigger place. Same crab.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the crab is out here. The address is back there.", grow=[("thread", "Feeler{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Pagurus",
    "premise": "The shell is not its own. Please do not bring it up.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 22.6,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Hermit crab (Pagurus bernhardus)", "kept": ["a borrowed turret shell", "eyes on stalks", "great claws and long feelers", "two walking legs a side"],
              "changed": ["no up: two faces the same", "a sting at the tip of the shell"], "vessel": "no hull is borrowed"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Haul, and wait for the house."},
}
