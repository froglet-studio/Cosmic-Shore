"""Frost on the inside of a bedroom window: ferns of ice grown in from the frame, and the round hole somebody has breathed in the middle to see out.

Every fern started at a scratch or a speck. They grew till they met, and where they met they stopped, so each has the shape the others left it.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "breathedhere"
SEED = 1571
NAME = "Is It Still There"
DESCRIPTION = "It is six in the morning and there is no school if it is still there. The window has gone white, all over ferns that nobody planted, and it is too cold to get out of bed and much too cold to stay in it. So somebody has got up on the sill in their socks and breathed on the glass, hard, for a long time, until there was a hole. Then they drew a face, because they had a finger. Come up through the ferns from the frame to the hole, and look out. It is still there."
ORIGIN = {
    "maker": "a cold night outside and somebody asleep inside",
    "today": "the hole is open, and the ferns are already growing back into it",
    "needs": "a plant made of the air in the room, which a warm vessel can melt a way through",
}
FERN, FROST, WARM = W.TEAMS
Z = W.unit([0.22, 0.10, 1.0])                                                # into the room
UP = W.unit(np.array([0.0, 1.0, 0.0]) - Z * float(Z[1]))
X = np.cross(UP, Z)
HOLE = 505


def at(x, y, z):
    return X * x + UP * y + Z * z


def off(x, y):
    """The old glass is not flat: it sags, and the frost stands away from it further in."""
    return 40 * math.sin(x / 330) * math.cos(y / 290)


def frond(w, x, y, a, long, bend_, dom, side, depth, taken):
    """One fern: a rib that bends as it grows, with leaflets that have leaflets, stopping at anything already there."""
    P, k = [], 0
    s = 46.0
    n = int(long / s)
    for i in range(n):
        r = math.hypot(x, y)
        if r < HOLE + 16 or r > 1075 or (i > 2 and any((x - u) ** 2 + (y - v) ** 2 < 52 ** 2 for u, v, o in taken if o != id(P))):
            break
        P.append((x, y, a))
        x, y, a = x + s * math.cos(a), y + s * math.sin(a), a + bend_
    if len(P) < 4:
        return
    m = len(P)
    lift = lambda i: side * (26 + 100 * math.sin(math.pi * min(1.0, i / m)) * (1 if depth == 0 else 0.4))
    for i, (x, y, a) in enumerate(P):
        d = X * math.cos(a) + UP * math.sin(a)
        c = at(x, y, off(x, y) + lift(i))
        w.part = "rib"
        w.plate(c, Z, d, (15 if depth else 22, 18, 43), W.BLUE)
        taken.append((x, y, id(P)))
        f = i / m
        size = (150 if depth == 0 else 66) * math.sin(math.pi * min(1.0, 0.12 + 0.86 * f)) ** 0.8
        for q in (-1, 1):
            b = a + q * 1.02
            t = X * math.cos(b) + UP * math.sin(b)
            seg = max(1, int(size / 44))
            for j in range(seg):
                p = c + t * (24 + 42 * (j + 0.5)) + Z * side * 10 * (j + 1)
                rr = math.hypot(float(p @ X), float(p @ UP))
                if rr < HOLE or np.linalg.norm(p) > 1120:
                    break
                w.part = "leaflet"
                w.plate(p, W.unit(Z + t * 0.25 * side), t, (30 - 5 * j, 11, 39), dom)


def ferns(w):
    rng = np.random.default_rng(SEED)
    for side in (1, -1):
        taken = []
        n = 15 if side > 0 else 12
        for k in range(n):                                                   # from the frame, inwards, leaning round the way the draught goes
            f = math.tau * (k + 0.3 * math.sin(k * 2.1)) / n
            x, y = 1060 * math.cos(f), 1060 * math.sin(f)
            a = f + math.pi + rng.uniform(0.25, 0.75) * (1 if side > 0 else -1)
            frond(w, x, y, a, rng.uniform(560, 1150), rng.uniform(0.015, 0.055) * (-1 if side > 0 else 1), FERN if side > 0 else FROST, side, 0, taken)
        for _ in range(170):                                                 # small ones in whatever is left
            f, r = rng.uniform(0, math.tau), rng.uniform(600, 1030)
            x, y = r * math.cos(f), r * math.sin(f)
            if any((x - u) ** 2 + (y - v) ** 2 < 120 ** 2 for u, v, _ in taken):
                continue
            frond(w, x, y, rng.uniform(0, math.tau), rng.uniform(180, 380), rng.uniform(-0.1, 0.1), FROST if side > 0 else FERN, side, 1, taken)


def window(w):
    """The frame, its cross stopped short at the hole, the sill, and what is on it."""
    for q in range(4):
        a = math.pi / 2 * q
        o, t = X * math.cos(a) + UP * math.sin(a), -X * math.sin(a) + UP * math.cos(a)
        P = [o * r for r in np.arange(560, 1120, 50)]
        w.part = "bar"
        w.rod(P, 62, 70, 90, W.BLUE, normal=Z)
    for ring_, z in ((1105, 0),):
        n = 76
        for j in range(n):
            f = math.tau * j / n
            o = X * math.cos(f) + UP * math.sin(f)
            w.part = "bar"
            w.plate(o * ring_, o, np.cross(Z, o), (110, 46, 84), W.BLUE)
    n = 48                                                                   # the edge of the hole, where it has melted and run
    for j in range(n):
        f = math.tau * j / n
        o = X * math.cos(f) + UP * math.sin(f)
        for z in (-1, 0, 1):
            w.part = "melt"
            w.plate(o * (HOLE - 6 + 12 * abs(z)) + Z * 34 * z, o, np.cross(Z, o), (28, 18, 60), WARM)
        run = 6 if (j * 7) % 11 == 3 and o @ UP < 0.2 else 0
        for q in range(run):                                                 # drips
            p = o * HOLE - UP * (44 + 40 * q) + Z * 56
            w.part = "melt"
            w.plate(p, Z, UP, (20 - 2 * q, 18, 35), WARM)


def face(w):
    """What the finger drew, over to one side, standing off the glass on the warm side."""
    c = at(-60, 760, 210)
    for j in range(26):
        f = math.tau * j / 26
        w.part = "face"
        w.plate(c + (X * math.cos(f) + UP * math.sin(f)) * 176, Z, -X * math.sin(f) + UP * math.cos(f), (34, 24, 40), WARM)
    for q in (-1, 1):
        w.plate(c + X * 62 * q + UP * 50, Z, UP, (40, 24, 58), WARM)
    for j in range(9):
        f = math.pi + math.pi * (j + 1) / 10
        w.plate(c + (X * math.cos(f) + UP * math.sin(f)) * 100, Z, -X * math.sin(f) + UP * math.cos(f), (32, 24, 30), WARM)


def curtains(w):
    """On the warm side, drawn back and tied, in folds deep enough to hide in."""
    for s in (-1, 1):
        for i in range(27):
            y = 860 - 66 * i
            tie = math.exp(-((y + 260) / 210) ** 2)                          # gathered in where the cord goes round
            for j in range(15):
                f = j / 14
                reach = 520 - 330 * tie
                x = s * (930 - 160 * abs(y / 860) ** 2 * (1 - tie) - reach * f * 0.55)
                z = 330 + 420 * f * (1 - 0.7 * tie) + 46 * (1 - 0.6 * tie) * math.sin(math.tau * 3 * f + 0.4 * math.sin(y / 300))
                p = at(x, y, z)
                if not 560 < np.linalg.norm(p) < 1120:
                    continue
                n = W.unit(X * -s + Z * 0.7 * math.cos(math.tau * 3 * f))
                w.part = "curtain"
                w.plate(p, n, UP, (37 - 22 * tie, 11, 59), W.BLUE if j == 14 or i % 9 == 8 else WARM)


def outside(w):
    """It is still there: snow, lying on a hill and on a row of roofs, and some still coming down."""
    for i in range(-14, 15):
        for j in range(16):
            x, z = i * 74, -190 - j * 62
            y = -470 - 0.00030 * x * x - 60 * math.sin(x / 260 + 1) - 0.00016 * (z + 500) ** 2
            p = at(x, y, z)
            if 480 < np.linalg.norm(p) < 1110:
                w.part = "snow"
                w.plate(p, UP, Z, (68, 10, 57), W.BLUE)
    rng = np.random.default_rng(SEED + 1)
    e = setting.Empty(w, Z, 280)
    for k, p in enumerate(e.places(70, 40, 90, low=500)):
        if p @ Z > -120:
            continue
        n = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(n)
        w.part = "flake"
        for q in range(3):
            a = math.pi * q / 3
            w.plate(p + n * 5 * q, n, u * math.cos(a) + v * math.sin(a), (10, 7, 58), W.BLUE if k % 3 else FROST)


def build(w):
    window(w)
    face(w)
    curtains(w)
    ferns(w)
    outside(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "face", "melt", "rib", "leaflet", "curtain", "bar", "snow", "flake")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1130 - X * 60, UP * 0, 112),
    "ferns": eye(at(-360, -260, 640), at(-840, 220, 0), 100),
    "out": eye(at(420, 330, 660), at(-260, -200, -700), 104),
    "back": eye(at(-240, 260, -1060), at(60, 0, 0), 108),
}
PARTS = {"nucleus": "Kickfromthehip", "membrane": "Hehasnotsaid", "cytoplasm": ("Snowday", "even"), "sky": "Madamorderedthefish"}
FLORA = [
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 5, "sites": W.BED, "scale": 0.4},
    {"species": "FrostFlower", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Penguin", "Mass", 3), ("Kitten", "Charge", 1), ("Hare", "Time", 3), ("Skua", "Space", 3))]
HIVES = []
