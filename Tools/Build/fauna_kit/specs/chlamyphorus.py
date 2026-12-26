"""The Chlamyphorus: the pink fairy armadillo, a small cloak of narrow bands, with digging hands far too big for it.

THE REAL ANIMAL (Chlamyphorus truncatus): it swims in sand. Its cloak is fastened to it only down the middle of the back, and its behind is cut off flat, to pack the tunnel.
THE HYPERSEA'S: N = 2, seen from above. The Armadillo is a jointed ball with a long tail; this is a cape and a pair of shovels.

PRISMS: 4 down the cape a side (8) + 1 sting = 9.
MOTION (science): the hands row by turns; the cape rides on top like something borrowed.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 57.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -18.0], [0, 0, -35.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

DIG = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 8.0], [0, 0, -LONG - 17.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 13.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.8, 11.4), P(6.6, 7.4), P(7.6, 10.8), P(4.6, 15.4), P(2.2, 19.0), P(0.3, 19.8)], (1.9, 1.6), 1.6)          # a small pointed face
    brow = rib(f"Brow{k}", f"Cap{k}", [K.along(cap, 0.40)[0], P(4.0, 9.0), P(0.3, 11.0)], (1.7, 1.5), 1.6)          # the head plate
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.62)[0]] + [P(*q) for q in loop(3.4, 14.0, 0.9, 0.9, 6)], (1.2, 1.2), 0.9)
    side = rib(f"Side{k}", None, [P(1.8, 11.4), P(8.6, 5.4), P(13.0, -4.0), P(14.8, -16.0), P(15.2, -27.0), P(14.8, -37.0), P(13.4, -43.0)], (2.0, 1.8), 1.9)          # the hem of the cloak
    rump = rib(f"Rump{k}", f"Side{k}", [P(13.4, -43.0), P(9.0, -44.4), P(4.0, -44.8), P(0.3, -44.8)], (2.6, 2.6), 1.7)          # cut off flat
    limbs += [cap, brow, lamp, side, rump]
    for j in range(9):          # the narrow bands of the cloak
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, -1.6 - S - 4.9 * j, 0.62, (1.3, 1.3), 2.6))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -9.0, -LONG + 1.0, step=2.8))
    for j in range(9):          # every band ends in a square flap that stands clear of the side
        z = -1.6 - 4.9 * j
        e = min((K.along(side, i / 80)[0] for i in range(81)), key=lambda p: abs(p[2] + S - z))
        r0 = K.rz(e)[0]
        limbs.append(rib(f"Lappet{k}_{j}", f"Side{k}", [e, P(r0 + 3.4, z + 0.4), P(r0 + 4.2, z - 1.6), P(r0 + 3.6, z - 3.8), P(r0 + 0.4, z - 3.6)], (1.5, 1.4), 1.9))
    for j in range(8):          # the seams between its square plates
        z = -3.0 - 4.9 * j
        limbs.append(rib(f"Tile{k}_{j}", "Core", [[0, 0, z - S], P(3.6, z), P(3.6, z - 2.4), P(7.4, z - 2.4), P(7.4, z), P(10.8, z)], (1.2, 1.2), 2.2, shell=True))
    arm = rib(f"Reach{k}", f"Side{k}", [K.along(side, 0.10)[0], P(12.0, 9.4), P(15.0, 13.0)], (3.0, 3.0), 1.7, sway=DIG)          # a short strong arm
    limbs.append(arm)
    for j, (r, z) in enumerate(((21.6, 21.0), (17.6, 26.0), (12.6, 26.6), (8.6, 23.4))):          # four great claws, side by side
        limbs.append(rib(f"Claw{k}_{j}", f"Reach{k}", [K.along(arm, 0.98)[0], P((15.0 + r) / 2 + (1.6, 0.8, -0.8, -1.8)[j], (13.0 + z) / 2 + 0.6), P(r, z)], (2.4, 0.7), 1.9, sway=DIG))
    paw = rib(f"Paw{k}", f"Side{k}", [K.along(side, 0.86)[0], P(20.4, -41.0), P(23.4, -46.4), P(20.0, -48.4)], (1.6, 1.2), 1.9, sway=DIG)
    spoon = rib(f"Spoon{k}", "Core", [[0, 0, -LONG + 1.0]] + [P(*q) for q in ((2.6, -49.0), (3.6, -54.0), (2.2, -58.0), (0.4, -59.4))], (1.3, 1.1), 1.7)          # a tail like a spoon
    limbs += [paw, spoon]
    prisms += K.plates(side, (0.40, 0.56, 0.72, 0.88), (0.5, 1.7, 3.8))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 16.6, 5.0))
SKIN = ["Ridge{k}"] + ["Lamp{k}", "Brow{k}", "Paw{k}"] + [f"Hoop{{k}}_{j}" for j in range(9)] + [f"Lappet{{k}}_{j}" for j in range(9)] + [f"Tile{{k}}_{j}" for j in range(8)]
FORMS = {
    "Time": K.form(limbs, N, "gone in four seconds. It timed itself.", grow=[("stream", "Side{k}", 0.8, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "small, pink, and made of shovels.", grow=[("blade", "Side{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Paw{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a bigger cape. It has been asking.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a claw comes up a long way from where it went down.", grow=[("thread", "Claw{k}_1", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Chlamyphorus",
    "premise": "It is wearing a cape, and it knows.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 17.0,
    "sway_hz": 1.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pink fairy armadillo (Chlamyphorus truncatus)", "kept": ["a cloak of narrow bands", "bands that end in square flaps", "four huge claws on each hand", "a flat behind and a spoon of a tail"],
              "changed": ["no up: two faces the same", "a sting it does not have in life"], "vessel": "no hull digs"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Shovels first. The cape will keep up."},
}
