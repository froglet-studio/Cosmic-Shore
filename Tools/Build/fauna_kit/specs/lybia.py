"""The Lybia: the pom-pom crab, which goes everywhere holding a sea anemone in each hand.

THE REAL ANIMAL (Lybia tessellata): its claws are too weak to fight with, so it holds stinging anemones and shakes them at anything that comes near. If it loses one it tears the other in two.
THE HYPERSEA'S: N = 2, seen from above. A small tiled shield, thin legs, and two great shaggy pom-poms held out in front.

PRISMS: 5 round the shield a side (10) + 1 sting = 11.
MOTION (science): a boxer's guard: left, right, left, and the tassels follow late.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 58.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -39.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

WALK = {"dir": [0, 0, 1], "amp": 3.5, "waves": 0.3, "pow": 1.4}
SHAKE = {"dir": [0.4, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.3}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 26.0], [0, 0, -LONG - 54.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 22.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    side = rib(f"Side{k}", None, [P(1.8, 20.4), P(8.0, 20.0), P(16.0, 17.0), P(21.0, 9.0), P(19.0, -2.0), P(13.0, -10.0), P(6.0, -13.0), P(0.3, -13.4)], (2.2, 2.0), 1.7)
    limbs.append(side)
    for j in range(5):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, (15.0, 9.0, 3.0, -3.0, -9.0)[j] - S, 0.45, (1.2, 1.2), 2.8))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith(f"Hoop{k}_")], -7.4, -LONG + 28.0, step=3.0))
    for j, (r, z) in enumerate(((6.0, 11.0), (13.0, 9.6), (4.4, 2.0), (11.6, 0.6), (6.0, -6.6))):          # tiles
        limbs.append(rib(f"Tile{k}_{j}", "Core", [[0, 0, z - S]] + [P(r + 2.9 * math.cos(u), z + 2.9 * math.sin(u)) for u in [math.pi - i * 2 * math.pi / 5 for i in range(6)]], (0.9, 0.9), 2.2))
    stalk = rib(f"Stalk{k}", f"Side{k}", [K.along(side, 0.07)[0], P(5.6, 23.0), P(6.6, 25.4)], (1.2, 1.2), 1.4)
    limbs += [stalk, rib(f"Lamp{k}", f"Stalk{k}", [K.along(stalk, 0.98)[0]] + [P(*q) for q in loop(7.0, 27.4, 1.6, 1.6, 8)], (1.3, 1.3), 0.9)]
    arm = rib(f"Arm{k}", f"Side{k}", [K.along(side, 0.24)[0], P(24.0, 20.0), P(29.4, 25.6), P(28.0, 31.6)], (3.0, 1.8), 1.9, sway=SHAKE)
    limbs.append(arm)
    c = (27.0, 36.6)          # the pom-pom: a disc with a mop of tassels
    limbs.append(rib(f"Disc{k}", f"Arm{k}", [K.along(arm, 0.98)[0]] + [P(c[0] + 3.6 * math.cos(u), c[1] + 3.6 * math.sin(u)) for u in [-math.pi / 2 + i * 2 * math.pi / 9 for i in range(10)]], (1.6, 1.6), 1.3, sway=SHAKE))
    for j in range(13):
        u = -math.pi / 2 + (j + 0.5) * 2 * math.pi / 13
        l = 8.0 + 2.0 * (j % 2)
        limbs.append(rib(f"Tassel{k}_{j}", f"Arm{k}", [[*K.along(arm, 0.98)[0]], P(c[0] + 3.6 * math.cos(u), c[1] + 3.6 * math.sin(u)), P(c[0] + (3.6 + l * 0.55) * math.cos(u + 0.10), c[1] + (3.6 + l * 0.55) * math.sin(u + 0.10)), P(c[0] + (3.6 + l) * math.cos(u - 0.12), c[1] + (3.6 + l) * math.sin(u - 0.12))], (0.6, 1.5), 2.4, sway=SHAKE))
    for j in range(4):
        q = K.along(side, 0.40 + 0.10 * j)[0]
        d = 0.36 - 0.42 * j
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Stride{k}_{j}", f"Side{k}", [q, P(r0 + 11.0 * math.cos(d), z0 + 11.0 * math.sin(d) + 3.0), P(r0 + 19.0 * math.cos(d), z0 + 19.0 * math.sin(d)), P(r0 + 25.0 * math.cos(d), z0 + 25.0 * math.sin(d) - 6.0)], (2.2, 0.6), 2.0, sway=WALK))
    prisms += K.plates(side, (0.42, 0.53, 0.64, 0.75, 0.86), (0.5, 1.8, 3.8))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 53.6, 5.0))
K.stout_all(["Stride#_#"], limbs, membranes, N, (1.8, 1.2), every=6.0)          # wide enough to see in the game
SKIN = ["Ridge{k}", "Lamp{k}", "Stalk{k}"] + [f"Hoop{{k}}_{j}" for j in range(5)] + [f"Tile{{k}}_{j}" for j in range(5)] + [f"Tassel{{k}}_{j}" for j in range(13)]

K.stout_all(["Arm#", "Stalk#"], limbs, membranes, N, (1.8, 1.2), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it is cheering for the clock.", grow=[("stream", "Side{k}", 0.6, (0.5, 0.0, -1.0), 10.0)]),
    "Charge": K.form(limbs, N, "the pom-poms are not for cheering.", grow=[("blade", "Arm{k}", 0.7, (1.0, 0.0, -0.3), 5.0)], thorns=["Lamp{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it dropped one, and tore the other in half. Two again.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "both hands full. It has kicked the door.", grow=[("thread", "Stride{k}_3", 0.7, (1.0, 0.0, 0.3), 14.0)]),
}


SPEC = {
    "species": "Lybia",
    "premise": "Give it one anemone and it will make two. Give it two and stand back.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 28.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pom-pom crab (Lybia tessellata)", "kept": ["a shaggy anemone held in each hand", "a small tiled shield", "thin legs"],
              "changed": ["no up: two faces the same", "a sting on a long tail"], "vessel": "no hull holds anything"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 14.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Left, right, left. Keep your guard up."},
}
