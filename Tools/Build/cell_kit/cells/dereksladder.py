"""A fusion reactor with a third of it left off so that you can see in: a ring of glowing plasma round the core, held off the walls by nothing but magnets, each line of it winding the long way and the short way round at once; the great D-shaped coils that do the holding, the stack of rings through the middle, one flare that is trying to get out, and a ladder with a pot of paint on it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "dereksladder"
SEED = 2591
NAME = "Hotter Than the Sun, Mind the Paint"
DESCRIPTION = "The ring in the middle of this is ten times as hot as the middle of the sun, and it weighs less than a stamp. There is no pot that would hold it. So nothing holds it. It hangs in the air inside a cage of magnets, and every line in it goes round the long way and round the short way at once, so that no part of it is ever at the top for long. Fly along a line and you will see. You will come back to where you began, but not quite. The coils outside are colder than anywhere in space. Between the hottest thing for a very long way and the coldest there are two metres, and a man called Derek with a tin of white gloss. Now and then it gets a finger out. When it does it all stops, at once, and has to be started again. It was on for nearly a minute on Tuesday. Mind the paint."
ORIGIN = {
    "maker": "several thousand people from thirty five countries, who have not finished yet",
    "today": "Tuesday, the forty first second",
    "needs": "magnets, a very good vacuum, and no one leaning on anything",
}
COIL, PLASMA, GLOW = (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1])
UP = np.array([0.0, 1.0, 0.0])
R0 = 768


def shape(f, r):
    """The cross section: a letter D, r wide, standing with its flat side to the core."""
    return R0 + r * math.cos(f + 0.36 * math.sin(f)), 1.36 * r * math.sin(f)


def at(a, f, r):
    x, y = shape(f, r)
    return np.array([x * math.cos(a), y, x * math.sin(a)])


OPEN = -math.pi / 2 + 0.22                                                   # where the piece is left off


def gone(a, half=0.62):
    return abs((a - OPEN + math.pi) % math.tau - math.pi) < half


def plasma(w):
    """Field lines on three nested skins, each winding at its own pace."""
    for r, lines, q, col, wide, step in ((44, 3, 1.35, W.BLUE, 30, 46), (98, 7, 1.9, PLASMA, 25, 44), (150, 10, 2.75, GLOW, 21, 46)):
        m = int(math.tau * R0 / step)
        for k in range(lines):
            a0 = math.tau * k / lines
            for i in range(m):
                a = math.tau * (i + 0.5) / m
                if r == 150 and (i + k * 3) % 9 == 8:
                    continue
                f = a0 + a / q * 2
                p, b = at(a - 0.02, f - 0.04 / q, r), at(a + 0.02, f + 0.04 / q, r)
                c = at(a, f, r)
                n = c - at(a, f, r * 0.7)
                w.part = "plasma"
                w.plate(c, n, b - p, (wide, 13, step * 0.95), col)


def flare(w):
    """A finger of it that has got out between two coils."""
    a = OPEN + 0.10
    for k in range(3):
        pts = []
        for t in np.linspace(0, 1, 15):
            f = 0.15 + 0.35 * k - 0.2 + 1.15 * math.sin(t * math.pi) * (0.5 - 0.3 * k)
            r = 160 + (215 - 45 * k) * math.sin(t * math.pi)
            pts.append(at(a + (t - 0.5) * 0.44 + 0.05 * k, f, r))
        pts = [p for p in pts if 470 < np.linalg.norm(p) < 1130]
        w.part = "flare"
        w.rod(pts, 27 - 5 * k, 27 - 5 * k, 38, (PLASMA, W.BLUE, PLASMA)[k])


def coils(w):
    """The D-shaped coils, each a fat frame with a pale band down its back, and the tiles they hold."""
    n = 14
    for k in range(n):
        a = math.tau * (k + 0.5) / n + 0.22
        if gone(a, 0.50):
            continue
        s = np.array([-math.sin(a), 0, math.cos(a)])
        m = 34
        for i in range(m):
            f = math.tau * (i + 0.5) / m
            c, g = at(a, f, 312), at(a, f + 0.03, 312) - at(a, f - 0.03, 312)
            n_ = c - at(a, f, 250)
            far = np.linalg.norm(g) / 0.06 * math.tau / m
            if not 446 < np.linalg.norm(c) < 1120:
                continue
            w.part = "coil"
            for e in (-1, 1):
                w.plate(c + s * 34 * e, s, g, (46, 14, far * 0.93), COIL)
            w.plate(c + W.unit(n_) * 30, n_, g, (58, 14, far * 0.93), W.BLUE if i % 3 else COIL)
    for i in range(64):                                                      # the wall between, only on the far side
        a = math.tau * (i + 0.5) / 64
        if gone(a, 1.02):
            continue
        for j in range(16):
            f = math.tau * (j + 0.5) / 16
            if (i * 5 + j * 3) % 16 in (0, 7) or j in (0, 15) and i % 5 < 2:
                continue
            c, g = at(a, f, 232), at(a, f + 0.03, 232) - at(a, f - 0.03, 232)
            if np.linalg.norm(c) > 462:
                x = shape(f, 232)[0]
                w.part = "tile"
                w.plate(c, c - at(a, f, 180), g, (math.tau * x / 64 * 0.88, 9, np.linalg.norm(g) / 0.06 * math.tau / 16 * 0.88), W.BLUE if (i + j) % 4 else COIL)


def middle(w):
    """The stack of rings that starts it off, above and below the core, and the wide flat rings that shape it."""
    for e in (-1, 1):
        for k in range(6):
            r, y = 262, e * (438 + 62 * k)
            m = 26
            for j in range(m):
                f = math.tau * (j + 0.5 * (k % 2)) / m
                d = np.array([math.cos(f), 0, math.sin(f)])
                p = d * r + UP * y
                if 450 < np.linalg.norm(p) < 1120:
                    w.part = "stack"
                    w.plate(p, d, UP, (math.tau * r / m * 0.92, 26, 52), GLOW if k % 2 else W.BLUE)
    for e in (-1, 1):
        for r, y in ((940, 505), (640, 610)):
            m = int(math.tau * r / 58)
            for j in range(m):
                f = math.tau * j / m
                if gone(f, 0.95) and e > 0:
                    continue
                d = np.array([math.cos(f), 0, math.sin(f)])
                w.part = "ring"
                w.plate(d * r + UP * y * e, UP, d, (math.tau * r / m * 0.94, 34, 40), GLOW if j % 6 else W.BLUE)


def derek(w):
    """The ladder up against the end coil, the man on it with a brush, and his tin."""
    foot, head = np.array([560.0, -800.0, -520.0]), np.array([700.0, 60.0, -720.0])
    g = W.unit(head - foot)
    x = W.unit(np.cross(g, [0.6, 0, 1.0]))
    for e in (-1, 1):
        w.part = "ladder"
        w.rod([foot + x * 46 * e + (head - foot) * t for t in np.linspace(0, 1, 16)], 14, 18, 58, W.BLUE)
    for k in range(13):
        w.part = "ladder"
        w.plate(foot + (head - foot) * (k + 0.7) / 13.5, g, x, (13, 13, 74), W.BLUE)
    n = W.unit(np.cross(x, g))
    n = n if n @ np.array([0, 0, -1.0]) > 0 else -n
    c = foot + (head - foot) * 0.62 + n * 62
    for t, r in ((-60, 36), (-24, 40), (12, 42), (48, 40), (80, 28)):
        for j in range(8):
            f = math.tau * j / 8
            d = x * math.cos(f) + n * math.sin(f)
            w.part = "derek"
            w.plate(c + g * t + d * r, d, g, (math.tau * r / 8 * 0.92, 12, 33), GLOW)
    for d in W.fibonacci(20):
        w.part = "derek"
        w.plate(c + g * 138 + d * 36, d, W.tangent_pair(d)[0], (27, 11, 27), W.BLUE if d[1] < 0.25 else PLASMA)
    for e in (-1, 1):
        w.part = "derek"
        w.rod([c - g * 76 + x * 20 * e, c - g * 130 + x * 24 * e + n * 8, c - g * (190 + 16 * e) + x * 22 * e - n * 14], 26, 26, 36, GLOW)
    h = c + g * 66
    w.part = "brush"
    w.rod([h - x * 40, h - x * 86 + g * 40, h - x * 120 + g * 96], 19, 19, 34, GLOW)
    w.rod([h - x * 122 + g * 104, h - x * 134 + g * 150], 11, 11, 24, PLASMA)
    w.plate(h - x * 140 + g * 176, n, g, (44, 16, 36), W.BLUE)
    q = c + x * 104 - g * 60
    for j in range(10):
        f = math.tau * j / 10
        d = x * math.cos(f) + n * math.sin(f)
        for y in (0, 30):
            w.part = "tin"
            w.plate(q + d * 32 + g * y, d, g, (18, 9, 28), PLASMA if y else W.BLUE)


def build(w):
    plasma(w)
    flare(w)
    derek(w)
    coils(w)
    middle(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "plasma", "flare", "derek", "brush", "tin", "ladder", "coil", "stack", "ring", "tile")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([290, 420, -1040], [0, -20, 0], 104),
    "inside": eye([-60, 70, -770], [820, 0, 160], 104),
    "derek": eye([420, 60, -1040], [650, -240, -640], 84),
    "above": eye([-320, 1010, -400], [40, 0, 60], 104),
}
PARTS = {"nucleus": "Turbine", "membrane": "Circuit", "cytoplasm": ("Spark", "layers"), "sky": "Smoke"}
FLORA = [
    {"species": "PricklyPear", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 5), ("Gecko", "Space", 3), ("Moth", "Time", 4), ("Raccoon", "Mass", 2))]
HIVES = []
