"""The Orthocone: a long straight cone of a shell, ruled across where its rooms begin and end, and out of the wide end a hood, two big eyes and a fan of reaching arms.

THE REAL ANIMAL (Cameroceras and its kin): a squid in a spear, longer than a bus, four hundred and fifty million years ago.
THE HYPERSEA'S: N = 2, seen from the side, arms first. The Nautilus is a coil and the Squid is soft; this is a spike.

PRISMS: 1 on the long arm and 3 on the shell a side, + 1 sting = 9.
MOTION (science): the shell cannot bend at all; the arms do everything, and they are never all doing the same thing.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 70.0
FORE = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -24.0], [0, 0, -48.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 12.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 9.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    hood = rib(f"Hood{k}", None, [P(2.0, 7.0), P(6.0, 5.4), P(9.0, 1.6), P(10.2, -4.0), P(9.6, -8.0)], (1.6, 1.2), 1.7)
    lamp = rib(f"Lamp{k}", f"Hood{k}", [K.along(hood, 0.42)[0]] + [P(*q) for q in loop(6.6, 0.4, 1.9, 2.0, 10)], (1.6, 1.6), 1.1)
    iris = rib(f"Iris{k}", f"Lamp{k}", [K.along(lamp, 0.30)[0]] + [P(*q) for q in loop(6.8, 0.4, 0.7, 0.8, 7)], (1.0, 1.0), 0.8)
    side = rib(f"Shell{k}", "Core", [P(0.6, -8.6), P(6.0, -8.8), P(9.8, -9.0), P(8.4, -22.0), P(6.4, -38.0), P(4.0, -54.0), P(1.6, -67.0), P(0.3, -73.0)], (1.7, 0.9), 2.4)
    rim = rib(f"Rim{k}", f"Shell{k}", [K.along(side, 0.16)[0], P(11.4, -8.4), P(11.0, -10.8), P(5.0, -11.4), P(0.4, -11.6)], (1.8, 1.8), 1.7)
    limbs += [hood, lamp, iris, side, rim]
    for j in range(8):          # a wall across the shell where each room ends
        s = 0.22 + 0.092 * j
        q = K.rz(K.along(side, s)[0])
        limbs.append(rib(f"Room{k}_{j}", f"Shell{k}", [K.along(side, s)[0], K.polar(0.6 * q[0], a, q[1] - 1.5), K.polar(0.25, a, q[1] - 2.2)], (1.2, 1.2), 1.8))
    ARMS = (((1.0, 11.0), (2.0, 16.0), (1.0, 21.0), (1.8, 26.0)), ((2.2, 11.0), (4.6, 16.0), (4.0, 21.0), (6.4, 25.6)), ((3.6, 11.0), (7.0, 15.6), (7.6, 21.0), (11.4, 24.0)), ((6.6, 8.6), (12.6, 11.6), (15.6, 16.6), (21.0, 17.4)), ((9.4, 4.6), (16.6, 5.0), (21.6, 8.6), (27.0, 6.4), (29.0, 1.6)))
    for j, pts in enumerate(ARMS):
        g = {"dir": [0, 1, 0], "amp": 3.0 + 0.8 * j, "waves": 0.9, "pow": 1.4, "phase": 1.3 * j}
        limbs.append(rib(f"Arm{k}_{j}", f"Hood{k}", [K.along(hood, 0.03 + 0.15 * j)[0]] + [P(*q) for q in pts], (1.7, 0.3), 1.9, sway=g))
    prisms += K.plates(limbs[-1], (0.93,), (0.5, 1.3, 2.8)) + K.plates(side, (0.30, 0.46, 0.62), (0.5, 1.7, 3.8))
membranes += [K.web("Shell0", "Shell1", 4), K.web("Hood0", "Hood1", 2)]
prisms.append(K.sting(tail, -LONG - 11.6, 5.0))
SKIN = ["Iris{k}"] + [f"Room{{k}}_{j}" for j in range(8)] + ["Arm{k}_0"]

K.stout_all(["Arm#_#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "a spear that is backing away.", grow=[("stream", "Arm{k}_4", 0.9, (0.5, 0.0, -1.0), 24.0)]),
    "Charge": K.form(limbs, N, "a spear that is not.", grow=[("blade", "Shell{k}", 0.4, (1.0, 0.0, -0.3), 6.0)], thorns=["Arm{k}_3"], bare=SKIN),
    "Mass": K.form(limbs, N, "a tower, lying down, with a tenant.", grow=[("prop", "Shell{k}", 0.4, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "every room it ever outgrew, still behind it.", grow=[("thread", "Arm{k}_2", 0.9, (1.0, 0.0, 0.3), 28.0)]),
}


SPEC = {
    "species": "Orthocone",
    "premise": "A squid in a spear. It moves into a bigger room every year and has never thrown one away.",
    "role": "predator",
    "symmetry": N,
    "lead": 17.6,
    "sway_hz": 0.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Giant straight-shelled cephalopod (Cameroceras)", "kept": ["the long straight shell with its rooms ruled across it", "big eyes under a hood", "a fan of arms"],
              "changed": ["two mirrored fans of arms", "a sting at the shell's point"], "vessel": "no hull is a spear with arms"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 28.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 3.2, "speed_ease": 1.4, "feel": "It goes backwards better than forwards. Reach with the fan, brace with the shell."},
}


K.solid(SPEC)          # drawn flat, then given its thickness
