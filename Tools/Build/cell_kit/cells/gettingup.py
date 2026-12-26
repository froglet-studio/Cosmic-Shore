"""A tap that drips, cut open: the screw and the worn washer above, the core for the drop that is hanging on, and the last one landing below.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "gettingup"
SEED = 1933
NAME = "One More and I Am Getting Up"
DESCRIPTION = "There. That was another one. It is ten past three in the morning, and you have turned it as hard as you can, and it stopped for exactly as long as it took you to get back into bed. The core is the next drop. It is not ready yet. It is getting fatter, and longer, and it has a waist. Up above there is a rubber washer the size of a coin that somebody has been meaning to change since they moved in. Down below, the one before has just hit the bottom, and stood up in a crown with a point on every tip. Go up into the tap and have a look, since you are awake. There it goes. One more, and I am getting up."
ORIGIN = {
    "maker": "a rubber ring that costs four pence",
    "today": "it is ten past three",
    "needs": "a road straight down that is always just about to be let go",
}
METAL, WATER, RUBBER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
X = np.array([1.0, 0.0, 0.0])
Z = np.array([0.0, 0.0, 1.0])


def at(a, r, y=0.0):
    return np.array([math.sin(a) * r, y, math.cos(a) * r])


def ok(p, lo=450, hi=1130):
    return lo < np.linalg.norm(p) < hi


def cut(a, wide=0.95):
    return abs((a + math.pi) % math.tau - math.pi) < wide


def turned(w, part, colour, rows, step=64, thick=10, gate=0.95, every=5, lo=450):
    """A turned shape about the upright line: `rows` are (radius, height) down the side of it."""
    for i in range(len(rows) - 1):
        (r0, y0), (r1, y1) = rows[i], rows[i + 1]
        r, y = (r0 + r1) / 2, (y0 + y1) / 2
        long = math.hypot(r1 - r0, y1 - y0)
        m = max(5, int(math.tau * r / step))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            if gate and cut(a, gate):
                continue
            g = W.unit(at(a, r1, y1) - at(a, r0, y0))
            n = np.cross(at(a + math.pi / 2, 1.0), g)
            p = at(a, r, y)
            if ok(p, lo):
                w.part = part
                w.plate(p, n, g, (math.tau * r / m * 0.93, thick, long * 0.93), W.BLUE if i % every == every - 1 else colour)


def tap(w):
    """The body of the tap cut open in front, its nose, the seat, the washer, and the screw with its thread."""
    turned(w, "tap", METAL, [(300, 440 + 0), (330, 500), (350, 565), (430, 610), (520, 655), (560, 720), (560, 790), (540, 860), (470, 910)], lo=450)
    turned(w, "tap", METAL, [(255, 455), (268, 520), (262, 580), (210, 622), (150, 640)], every=9)
    turned(w, "washer", RUBBER, [(60, 668), (130, 664), (200, 668), (228, 700), (200, 734), (130, 738), (60, 734)], step=52, thick=16, gate=0.0, every=20)
    turned(w, "screw", METAL, [(92, 750 + 56 * i) for i in range(7)], step=50, gate=0.0, every=3)
    for i in range(128):
        a = math.tau * 5.2 * i / 128
        p = at(a, 142, 772 + 290 * i / 128)
        if ok(p, 450, 1150):
            w.part = "thread"
            w.plate(p, W.unit(UP + at(a, 0.3)), at(a, 1.0), (36, 13, 62), RUBBER if i % 16 else W.BLUE)
    for k in range(5):                                                       # water creeping past the washer
        a = 1.6 + k * 0.78
        for i in range(9):
            p = at(a + 0.05 * math.sin(i), 236 - 3 * i, 640 - 25 * i)
            if ok(p):
                w.part = "creep"
                w.plate(p, at(a, 1.0), UP, (34, 9, 24), WATER)


def drop(w):
    """The drop round the core: a waist at the top, a belly, bands of light round it, open in front; and small beads above and below."""
    rows = []
    for t in np.linspace(0, 1, 19):
        y = 545 - 1150 * t
        r = 200 - 118 * math.exp(-((t - 0.075) / 0.07) ** 2) + 415 * math.sin(math.pi * min(1.0, max(0.0, (t - 0.06) / 0.94)) ** 1.0) ** 0.80 - 200 * t
        rows.append((max(12, r), y))
    turned(w, "drop", WATER, rows, step=70, thick=9, gate=0.82, every=3)


def splash(w):
    """The drop before this one, landed: a crown with a bead on every point, and rings going out over the water."""
    base = -930
    for j in range(66):
        a = math.tau * j / 66
        tall = 110 + 74 * (0.5 + 0.5 * math.cos(11 * a)) ** 2
        for i in range(4):
            t = (i + 0.5) / 4
            r = 330 + 95 * t * t
            p = at(a, r, base + 20 + tall * t)
            if ok(p):
                w.part = "crown"
                w.plate(p, W.unit(at(a, 1.0) - UP * 1.1 * t), UP + at(a, 1.1 * t), (math.tau * r / 66 * 0.9, 8, tall / 4 * 0.95), WATER if (j // 3) % 2 else W.BLUE)
    for k in range(11):
        a = math.tau * k / 11
        c = at(a, 452, base + 262)
        for d in W.fibonacci(12):
            if ok(c + d * 30):
                w.part = "bead"
                w.plate(c + d * 30, d, W.tangent_pair(d)[0], (28, 9, 28), WATER)
    for i in range(12):
        r = 40 + 70 * i
        m = max(6, int(math.tau * r / 72))
        e = 30 * math.cos(r / 46) * math.exp(-r / 700)
        sl = -30 / 46 * math.sin(r / 46) * math.exp(-r / 700)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            p = at(a, r, base - 60 + e)
            if ok(p, 600):
                w.part = "pool"
                w.plate(p, W.unit(UP - at(a, sl)), W.unit(at(a, 1.0) + UP * sl), (math.tau * r / m * 0.93, 10, 66), W.BLUE if i % 3 == 2 else (METAL if i % 3 else WATER))


def dishes(w):
    """The washing up that somebody said they would do, stacked against the far side, rattling a little each time."""
    for k, (x, z, y0, n, R) in enumerate(((-640, -330, -700, 6, 190), (560, -470, -720, 4, 210), (680, 130, -640, 3, 160))):
        for i in range(n):
            c = np.array([x + 14 * math.sin(i * 2 + k), y0 + 62 * i, z + 12 * math.cos(i * 3)])
            for q in range(3):
                r = R * (q + 0.55) / 3
                m = max(6, int(math.tau * r / 66))
                for j in range(m):
                    a = math.tau * (j + 0.5 * (q % 2)) / m
                    p = c + at(a, r, 26 * (q / 2) ** 2)
                    if ok(p):
                        w.part = "dish"
                        w.plate(p, W.unit(UP - at(a, 0.35 * q / 2)), at(a, 1.0), (math.tau * r / m * 0.92, 9, R / 3 * 0.92), RUBBER if q == 2 else W.BLUE)


def build(w):
    tap(w)
    drop(w)
    splash(w)
    dishes(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "washer", "thread", "screw", "drop", "crown", "bead", "tap", "creep", "dish", "pool")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 30, 1140], [0, 0, 0], 118),
    "tap": eye([260, 700, 860], [0, 640, 0], 100),
    "crown": eye([-300, -560, 920], [0, -840, 0], 100),
    "up": eye([420, -900, 480], [0, 200, 0], 108),
}
PARTS = {"nucleus": "Auger", "membrane": "Ripples", "cytoplasm": ("Bubbles", "streams"), "sky": "Drifters"}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Silverfish", "Time", 5), ("WaterStrider", "Space", 4), ("Kitten", "Mass", 1), ("Polliwog", "Charge", 4))]
HIVES = []
