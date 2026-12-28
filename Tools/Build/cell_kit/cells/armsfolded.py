"""A soft pretzel folded round the core: one rope of dough, fat in the middle and thin at the ends, that goes under the core, up both sides, twists twice in front of the top of it, and comes down over the front to be pressed on to its own belly, with lumps of salt, a split along the bottom, a checked cloth and a pot of mustard with a brush in it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "armsfolded"
SEED = 2543
NAME = "Two Arms, Folded"
DESCRIPTION = "He does it in one throw. The rope is on the table, fat in the middle and thin at the ends; he picks up the ends, and there is a sort of flick, and it goes round itself twice in the air and comes down finished. It takes him less than a second and it took him four years. The core got in the way of this one, and it did not make any difference. Fly along the rope from one end and see if you can say where the twist began. It is one piece. It was always one piece. The big split along the bottom is where the fat part burst in the oven, and that is on purpose. The lumps are salt. Children used to be given one for remembering all of their prayers, and that is meant to be two arms, folded. The mustard is hot. He said so. He says so to everybody."
ORIGIN = {
    "maker": "a baker with one trick, who does it nine hundred times a morning",
    "today": "quarter to seven, the ninth tray",
    "needs": "a rope with a fat middle, a flick, and nobody jogging his elbow",
}
DOUGH, SALT, CLOTH = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])


def smooth(P, step=43):
    P = np.array(P, float)
    n = len(P)
    out = []
    for i in range(n - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]
        for t in np.linspace(0, 1, 40, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-1])
    out = np.array(out)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))])
    at = np.linspace(0, L[-1], int(L[-1] / step) + 1)
    return np.stack([np.interp(at, L, out[:, k]) for k in range(3)], axis=1)


def arm(s):
    """Half of the rope, from the middle of the belly to its end. s is 1 on the right and -1 on the left."""
    z1, z2 = (-520, -390) if s > 0 else (-300, -640)
    return smooth([(0, -800, 20), (s * 370, -725, 10), (s * 720, -400, 0), (s * 830, 90, -20), (s * 690, 540, -80), (s * 340, 760, -220), (0, 735, z1), (s * -165, 615, -480 - 20 * s),
                   (0, 470, z2), (s * 130, 250, -590), (s * 235, -60, -570), (s * 310, -370, -490), (s * 345, -640, -310)])


def rope(w):
    lines = []
    for s in (1, -1):
        line = arm(s)
        n = len(line)
        lines.append(line)
        nrm = None
        for i in range(n):
            g = W.unit(line[min(n - 1, i + 1)] - line[max(0, i - 1)])
            nrm = W.unit(np.array([0, -1.0, 0]) - g * -g[1]) if nrm is None else W.unit(nrm - g * (nrm @ g))
            b = np.cross(g, nrm)
            t = i / (n - 1)
            r = 142 * (1 - t) ** 0.55 * 0.62 + 56
            m = max(9, int(math.tau * r / 50))
            belly = max(0, 1 - t / 0.24)                                      # the split along the outside of the fat part
            for j in range(m):
                f = math.tau * (j + 0.5 * (i % 2)) / m
                f = f if f < math.pi else f - math.tau
                d = nrm * math.cos(f) + b * math.sin(f)
                split = abs(f) < 0.62 * belly ** 0.5 if belly > 0 else False
                q = line[i] + d * (r * (0.84 if split else 1))
                w.part = "split" if split else "crust"
                w.plate(q, d, g, (math.tau * r / m * 0.92, 8, 40), W.BLUE if split else DOUGH)
                lip = belly > 0 and not split and abs(f) < 0.62 * belly ** 0.5 + 0.30
                if lip and i % 2:
                    w.part = "lip"
                    w.plate(line[i] + d * (r + 17), d, g, (24, 16, 56), DOUGH)
            if t > 0.05:                                                      # salt, on the side that was up in the oven
                face = W.unit(np.array([0.0, 0.25, -1.0]) - g * (np.array([0.0, 0.25, -1.0]) @ g))
                e = np.cross(g, face)
                for k in range(2):
                    if (i * 5 + k * 3 + (s > 0)) % 4:
                        continue
                    f = 1.9 * (((i * 0.7549 + k * 0.5) % 1) - 0.5)
                    d = face * math.cos(f) + e * math.sin(f)
                    w.part = "salt"
                    a = W.unit(d + g * 0.5 * math.sin(i * 2.7) + e * 0.4 * math.cos(i * 1.9))
                    w.plate(line[i] + d * (r + 28), a, g, (38, 38, 38), SALT if (i // 4) % 3 else W.BLUE)
        g = W.unit(line[-1] - line[-3])
        for d in W.fibonacci(16):
            if d @ g > 0.1:
                w.part = "crust"
                w.plate(line[-1] + d * 54, d, W.tangent_pair(d)[0], (38, 11, 38), DOUGH)
    return lines


def cloth(w):
    """A checked cloth under it all, with a fold in it and a fringe."""
    for i in range(-9, 10):
        for j in range(-8, 9):
            x, z = i * 80.0, j * 80.0
            y = -1040 + 0.00030 * (x * x + z * z) + 30 * math.sin(x * 0.006 + z * 0.004) + 14
            p = np.array([x, y, z])
            if not 600 < np.linalg.norm(p) < 1140 or math.hypot(x, z) > 800:
                continue
            n = W.unit([-(0.0006 * x + 0.18 * math.cos(x * 0.006 + z * 0.004)), 1, -(0.0006 * z + 0.12 * math.cos(x * 0.006 + z * 0.004))])
            w.part = "cloth"
            c = (i // 1) % 2 + (j // 1) % 2
            w.plate(p, n, [1, 0, 0], (76, 14, 76), CLOTH if c == 1 else (W.BLUE if c == 0 else SALT))


def mustard(w):
    """A round pot on the cloth, and a brush on its way to it with a drop on the end."""
    c = np.array([-600.0, -690.0, -390.0])
    for r in range(9):
        y = -92 + 27 * r
        rad = 112 + 34 * math.sin(math.pi * min(1, r / 6.5)) - (18 if r == 7 else 0) + (14 if r == 8 else 0)
        m = int(math.tau * rad / 44)
        for j in range(m):
            f = math.tau * (j + 0.5 * (r % 2)) / m
            d = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "pot"
            w.plate(c + d * rad + UP * y, d, UP, (math.tau * rad / m * 0.92, 14, 25), W.BLUE if r in (2, 8) else CLOTH)
    for q in range(5):
        for j in range(max(1, 7 * q)):
            f = math.tau * j / max(1, 7 * q)
            w.part = "mustard"
            w.plate(c + np.array([math.cos(f) * 24 * q, 84 + 9 * math.sin(3 * f + q), math.sin(f) * 24 * q]), UP, [math.cos(f), 0, math.sin(f)], (21, 14, 22), SALT)
    a = c + np.array([-60, 370, -60])
    d = W.unit([-0.24, 1.0, 0.36])
    w.part = "brush"
    w.rod([a + d * t for t in (60, 150, 240, 330, 410)], 25, 25, 60, CLOTH)
    for k in range(9):
        f = math.tau * k / 9
        x, y = W.tangent_pair(d)
        e = x * math.cos(f) + y * math.sin(f)
        w.part = "bristle"
        w.rod([a + d * 50 + e * 21, a - d * 10 + e * 30, a - d * 76 + e * 18], 12, 12, 40, W.BLUE)
    for v in W.fibonacci(12):
        w.part = "drop"
        w.plate(a - d * 130 + v * 25, v, W.tangent_pair(v)[0], (24, 9, 24), SALT)


def steam(w):
    for k in range(4):
        b = np.array([(-560, -190, 250, 620)[k], 850.0 - 90 * abs(k - 1.5), 60.0 + 40 * k])
        pts = [b + np.array([44 * math.sin(t * 7 + k), 300 * t, 40 * math.cos(t * 6 + k)]) for t in np.linspace(0, 1, 11)]
        pts = [p for p in pts if 470 < np.linalg.norm(p) < 1140]
        if len(pts) > 3:
            w.part = "steam"
            w.rod(pts, 21, 10, 44, CLOTH)


def build(w):
    rope(w)
    mustard(w)
    cloth(w)
    steam(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "crust", "split", "salt", "lip", "pot", "mustard", "brush", "bristle", "drop", "cloth", "steam")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([40, 90, -1160], [0, -20, 0], 100),
    "twist": eye([-480, 900, -420], [30, 560, -420], 96),
    "side": eye([-1010, 160, -480], [0, -60, -230], 92),
    "belly": eye([190, -700, -830], [0, -640, 20], 88),
}
PARTS = {"nucleus": "Pizzatoss", "membrane": "Restaurant", "cytoplasm": ("Bakersdozen", "knot"), "sky": "Donotlookround"}
FLORA = [
    {"species": "Banksia", "element": "Mass", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Starling", "Time", 5), ("Hedgehog", "Mass", 2), ("Raccoon", "Charge", 2), ("Moth", "Space", 4))]
HIVES = []
