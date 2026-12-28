"""An egg box from inside with the lid up: a tray of soft cones and cups, five eggs, a cracked one with something in it, and the core for the sixth.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "onehasgone"
SEED = 2063
NAME = "They Were Eggs When I Bought Them"
DESCRIPTION = "Half a dozen, large, free range. He opened the lid in the shop and gave every one a little turn, the way you are supposed to, to see that none of them was stuck. None of them was stuck. That was Tuesday. The core is the one in the middle. Fly along the bottom, in and out of the cones. It is all made of old newspapers, and it is very quiet, and it was, until just now. There is one with a crack in it. There is one with a crack all the way round and a hat on. Somebody small and damp is looking over the edge, and it has decided that you are its mother. It was on the shelf by the boiler, that is all. It is going to be a long way to the pond."
ORIGIN = {
    "maker": "a hen who said nothing about it to anybody",
    "today": "there was going to be a cake",
    "needs": "a soft floor of hills to weave through, and one wall that is waking up",
}
BOX, SHELL, CHICK = W.TEAMS
Y = W.unit([0.04, 0.84, 0.54])
X = W.unit(np.cross(Y, [0.18, 0.0, 1.0]))
if X[0] < 0:
    X = -X
Z = np.cross(X, Y)
if Z[2] < 0:
    Z = -Z
UP = np.array([0.0, 1.0, 0.0])
EGGS = [(-690.0, -250.0), (690.0, -250.0), (-690.0, 400.0), (0.0, 640.0), (690.0, 400.0)]


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def ground(x, z):
    """The tray: a cup under every egg and a hill between every four."""
    return -400 + 150 * math.cos(math.pi * x / 345) * math.cos(math.pi * z / 325) * -1 + 0.00010 * (x * x + z * z) * 0.6


def tray(w):
    for i in range(-13, 14):
        for j in range(-12, 13):
            x, z = i * 74.0, j * 74.0
            if (abs(x) / 1010) ** 6 + (abs(z) / 900) ** 6 > 1:
                continue
            p = at(x, ground(x, z), z)
            e = 6.0
            n = Y - X * (ground(x + e, z) - ground(x - e, z)) / (2 * e) - Z * (ground(x, z + e) - ground(x, z - e)) / (2 * e)
            if ok(p):
                w.part = "tray"
                w.plate(p, n, X, (71, 14, 78), W.BLUE if ground(x, z) > -300 else BOX)


def lid(w):
    """The lid, standing open at the back, with two rows of dimples in it, and the tongue at the front."""
    for i in range(-12, 13):
        for j in range(12):
            x, y = i * 76.0, -230 + j * 76.0
            z = -640 - 0.30 * (y + 230) - 60 * abs(math.sin(math.pi * x / 460)) * math.sin(math.pi * (j + 0.5) / 12)
            p = at(x, y, z)
            if ok(p):
                w.part = "lid"
                w.plate(p, Z + Y * 0.30 + X * 0.35 * math.cos(math.pi * x / 460) * (1 if math.sin(math.pi * x / 460) > 0 else -1), X, (76, 13, 71), W.BLUE if j in (0, 11) or abs(i) == 12 else BOX)
    for i in range(-3, 4):
        for j in range(3):
            p = at(i * 74, -330 - 66 * j, 860 + 26 * j)
            if ok(p):
                w.part = "tongue"
                w.plate(p, Z + Y * 0.4, X, (62, 13, 69), BOX)


def egg(w, x, z, state):
    """One egg, blunt end down: whole, cracked, or open with its top off and somebody in it."""
    R, c = 178.0, at(x, -160, z)
    rng = np.random.default_rng(int(abs(x) + z) + SEED)
    rows = 13
    for i in range(rows):
        f = math.pi * (i + 0.5) / rows
        y = R * 1.30 * -math.cos(f)
        r = R * math.sin(f) * (1 - 0.13 * (y / R))
        n = max(5, int(round(math.tau * r / 62)))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            d = X * math.cos(a) + Z * math.sin(a)
            up = 0.0
            if state == 2 and i > 6:
                if i < 8 and (j % 2):
                    pass
                else:
                    continue
            if state == 1 and abs(i - 7 - ((j % 4) in (1, 2))) < 0.6:        # a zigzag of missing pieces
                continue
            p = c + d * r + Y * (y + up)
            if ok(p):
                w.part = "egg"
                w.plate(p, d * math.sin(f) / 1.0 + Y * -math.cos(f) / 1.3, np.cross(Y, d), (R * 1.3 * math.pi / rows * 0.90, 12, math.tau * r / n * 0.92), W.BLUE if rng.random() < 0.14 else SHELL)


def chick(w, x, z):
    """Somebody small: a ball of fluff, eyes, a beak, and the top of the shell for a hat."""
    c = at(x, 0, z)
    face = W.unit(at(0, 330, 1050) - c)
    side = W.unit(np.cross(Y, face))
    top = np.cross(face, side)
    for i, d in enumerate(W.fibonacci(150)):
        r = 158.0
        p = c + d * r + top * 80
        if float(d @ top) > -0.75 and ok(p) and not (float(d @ face) > 0.86):
            w.part = "chick"
            w.plate(p, W.tangent_pair(d)[0], d, (29, 24, 70), CHICK)
    for s in (-1, 1):
        p = c + top * 128 + face * 150 + side * s * 70
        for q, (z2, col) in enumerate(((74, W.BLUE), (40, SHELL))):
            w.part = "eye"
            w.plate(p + face * 20 * q, face, top, (z2, 14, z2 * 1.15), col)
    for s in (-1, 1):
        w.part = "beak"
        w.plate(c + top * (62 + 20 * s) + face * 205, top * s + face * 0.35, face, (74, 17, 92), BOX)
    for i in range(3):                                                       # the hat
        r = 138 - 44 * i
        n = max(5, int(math.tau * r / 56))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            d = side * math.cos(a) + face * math.sin(a)
            p = c + top * (246 + 44 * i - 14 * d @ side) + d * r + side * 18
            if ok(p) and not (i == 0 and j % 2):
                w.part = "hat"
                w.plate(p, d + top * (0.4 + 0.8 * i), np.cross(top, d), (50, 12, math.tau * r / n * 0.9), SHELL)


def build(w):
    for (x, z), state in zip(EGGS, (0, 1, 2, 0, 2)):
        egg(w, x, z, state)
        if state == 2:
            chick(w, x, z)
    tray(w)
    lid(w)
    rng = np.random.default_rng(SEED)
    for k in range(60):                                                      # crumbs of shell, and fluff
        c = at(*(rng.uniform(-900, 900), rng.uniform(-150, 420), rng.uniform(100, 800)))
        if ok(c, 520):
            w.part = "bit"
            w.plate(c, rng.normal(size=3), rng.normal(size=3), (34, 10, 44), SHELL if k % 3 else CHICK)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "beak", "hat", "chick", "egg", "tray", "lid", "tongue", "bit")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(40, 430, 990), at(0, -70, 0), 112),
    "chick": eye(at(-300, 330, 1000), at(-560, 0, 300), 92),
    "floor": eye(at(345, -130, 860), at(-60, -220, 0), 104),
    "behind": eye(at(-520, 500, -520), at(330, -60, 500), 106),
}
PARTS = {"nucleus": "Cannotreach", "membrane": "Insidethefridge", "cytoplasm": ("Hatchery", "beads"), "sky": "Nursery"}
FLORA = [
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swallow", "Space", 4), ("Hedgehog", "Mass", 2), ("Beetle", "Charge", 4), ("Hare", "Time", 2))]
HIVES = []
