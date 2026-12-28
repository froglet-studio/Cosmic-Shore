"""The day a flat sheet becomes a back: the neural tube closing in a very small animal, two long ridges rising along the middle of a sheet of cells and leaning over until they meet and zip together from the neck both ways, with blocks of muscle in pairs on either side and both ends still open.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "closethebook"
SEED = 2625
NAME = "Close It Like a Book"
DESCRIPTION = "On the twenty second day you were flat. Then somebody drew a line down the middle, and the two sides of it stood up. They leaned over, and they touched, about where your neck is now, and began to close from there, up and down, like a zip with two pulls. What was on top is now inside. That is your back, and everything that you have ever thought was thought in there. It takes four days. It does it by itself, and it has to be right, and nearly always it is."
ORIGIN = {
    "maker": "somebody who weighs less than a grain of rice, and does not know yet that there is a somebody",
    "today": "day twenty four, and still open at both ends",
    "needs": "a line down the middle, and for both sides to stand up at once",
}
SHEET, FOLD, ZIP = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def shut(u):
    """How far the two sides have closed at u along the back (0 the head, 1 the tail): shut in the middle, open at the ends."""
    return min(1.0, max(0.0, 1.18 - (abs(u - 0.47) / 0.30) ** 2.2))


def back(u):
    """The line of the back: round the front of the core in a long bow, head at the top, tail tucked under."""
    a = math.radians(118) - math.radians(236) * u
    return np.array([110 * math.sin(u * math.pi * 2) - 40, 770 * math.sin(a), -770 * math.cos(a)]) * (1 + 0.05 * math.cos(u * 9))


def frame(u):
    d = W.unit(back(min(1, u + 0.004)) - back(max(0, u - 0.004)))
    o = W.unit(back(u) - d * (back(u) @ d))
    return back(u), d, o, np.cross(d, o)


def lip(u, s, e):
    """A point of the sheet: s goes from the groove (0) up to the top of the ridge (1) and out over the flank (2). e is the side."""
    c, d, o, b = frame(u)
    k = shut(u)
    big = 1.0 + 0.55 * max(0, 1 - u / 0.30) ** 1.2                           # the head end is much the widest
    if s <= 1:
        # when open, a shallow V; when shut, half of a round tube
        v = np.array([150 * s, 10 + 118 * s ** 1.7])
        t = math.pi * s
        r = np.array([74 * math.sin(t), 74 - 74 * math.cos(t)])
        q = v * (1 - k) + r * k
        return c + (b * e * q[0] + o * (q[1] - 60)) * big
    top = lip(u, 1.0, e)
    f = s - 1
    far = 330 * f
    lift = (30 * k) * math.sin(math.pi * min(1, f * 1.6)) - 230 * f ** 1.7 * (0.55 + 0.45 * k)
    return top + b * e * (far + (6 if k > 0.98 else 14)) * big ** 0.5 + o * (16 + lift)


def sheet(w):
    n = 84
    for i in range(n):
        u = (i + 0.5) / n
        for e in (-1, 1):
            for name, lo, hi, m in (("fold", 0.04, 1.0, 6), ("flank", 1.03, 2.0, 7)):
                for j in range(m):
                    s = lo + (hi - lo) * (j + 0.5) / m
                    p = lip(u, s, e)
                    ds, du = lip(u, s + 0.01, e) - lip(u, s - 0.01, e), lip(min(1, u + 0.004), s, e) - lip(max(0, u - 0.004), s, e)
                    if not 448 < np.linalg.norm(p) < 1140 or np.linalg.norm(ds) < 0.05:
                        continue
                    w.part = name
                    dom = FOLD if name == "fold" else SHEET
                    w.plate(p, np.cross(ds, du), ds, (np.linalg.norm(du) / 0.008 / n * 0.92, 9, np.linalg.norm(ds) / 0.02 * (hi - lo) / m * 0.93), W.BLUE if (i * 3 + j * 5) % 23 == 0 else dom)
            tip = lip(u, 1.0, e)                                             # the crest, along the top of each side
            nxt = lip(min(1, u + 0.008), 1.0, e)
            c, d, o, b = frame(u)
            if 0.0 < shut(u) < 1.0 or shut(u) == 0:
                w.part = "crest"
                if np.linalg.norm(tip) < 1130:
                    w.plate(tip + o * 15, o, nxt - tip, (30, 26, np.linalg.norm(back(u + 0.004) - back(u - 0.004)) / 0.008 / n * 0.93), ZIP)


def zipper(w):
    """Where it is already shut: stitches across, and at each end of the seam a bright pull, on its way."""
    us = [u for u in np.linspace(0.02, 0.98, 64) if shut(u) >= 0.999]
    for u in us:
        c, d, o, b = frame(u)
        top = (lip(u, 1.0, 1) + lip(u, 1.0, -1)) / 2 + o * 34
        w.part = "zip"
        w.rod([top - b * 40 - o * 8, top + o * 6, top + b * 40 - o * 8], 24, 24, 40, ZIP, normal=o)
    for u, way in ((us[0] - 0.035, -1), (us[-1] + 0.035, 1)):
        c, d, o, b = frame(u)
        top = (lip(u, 1.0, 1) + lip(u, 1.0, -1)) / 2 + o * 46
        for q in W.fibonacci(30):
            w.part = "pull"
            w.plate(top + (d * q[0] * 1.3 + o * q[1] + b * q[2]) * 40, d * q[0] + o * q[1] + b * q[2], d, (26, 13, 26), ZIP)
        for e in (-1, 1):
            w.part = "pull"
            w.rod([top + b * e * 26 + d * way * s + b * e * s * 0.42 + o * 0.10 * s for s in (20, 70, 120, 165)], 17, 13, 44, ZIP)


def blocks(w):
    """Pairs of blocks down both sides of the seam: they will be ribs, and the muscles that bend you."""
    for i in range(13):
        u = 0.27 + 0.047 * i
        c, d, o, b = frame(u)
        for e in (-1, 1):
            m = lip(u, 1.36, e) - o * 78 - b * e * 10
            m = m if np.linalg.norm(m) > 545 else W.unit(m) * 545
            size = 44 - 1.3 * i
            for ax, s in ((d, 1), (d, -1), (o, 1), (o, -1), (b, 1), (b, -1)):
                w.part = "blocks"
                w.plate(m + ax * s * size, ax, d if abs(ax @ d) < 0.5 else o, (size * 1.7, 14, size * 1.7), FOLD if abs(ax @ o) > 0.5 else W.BLUE)


def build(w):
    sheet(w)
    zipper(w)
    blocks(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "pull", "zip", "crest", "fold", "flank", "blocks")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([170, 590, -1010], [-40, 190, -600], 104),
    "head": eye([-330, 1060, -330], [0, 640, 120], 98),
    "side": eye([-690, 330, -840], [0, 60, -200], 104),
    "tail": eye([330, -930, -560], [0, -560, 60], 98),
}
PARTS = {"nucleus": "Hecandoverbs", "membrane": "Mindthewetink", "cytoplasm": ("Dust", "streams"), "sky": "Fortymorepages"}
FLORA = [
    {"species": "Hibiscus", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Space", 4), ("Hedgehog", "Mass", 3), ("Hare", "Time", 3), ("Firefly", "Charge", 4))]
HIVES = []
