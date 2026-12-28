"""There is a river up there with no banks, and it has a kink in it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "akinkinit"
SEED = 2689
NAME = "It Has Got a Kink in It, So It Is Raining on You"
DESCRIPTION = "Ten miles up a river of wind goes round the top of the world, faster than a train and thinner than a county is wide. On a good day it runs nearly straight and keeps the cold in. Today it has five great bends in it. Where it swings down the cold comes down inside it, and where it swings up the warm goes up, and on the edge of each bend a storm is winding itself round. One aeroplane is riding along in it and will be an hour early. One is coming the other way."
SUBJECT = "The jet stream, a river of fast wind high round the pole, with big meanders that bring weather."
ORIGIN = {
    "maker": "the cold and the warm, leaning on each other",
    "today": "five bends in it, and one of them is over you",
    "needs": "a top of the world, and for the world to be turning",
}
RIVER, COLD, STORM = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AXIS = W.unit([0.10, 0.62, -0.78])                                          # the top of the world, turned towards you
A, B = W.tangent_pair(AXIS)


def at(lat, lon, r):
    return ((A * math.cos(lon) + B * math.sin(lon)) * math.cos(lat) + AXIS * math.sin(lat)) * r


def bend(lon):
    """How far north the river is, going round. Five bends, and one much worse than the others."""
    worse = ((lon - 4.35 + math.pi) % math.tau - math.pi) ** 2 / 0.10
    return 0.70 + 0.215 * math.sin(5 * lon) - 0.13 * math.exp(-worse)


def river(w):
    """Seven threads of wind side by side, the quickest in the middle and highest."""
    for k in range(11):
        s = (k - 5) / 5
        pts = [at(bend(f) + 0.150 * s, f, 760 + 60 * (1 - s * s) + 22 * math.sin(3 * f + k)) for f in np.linspace(0, math.tau, 420, endpoint=False)]
        w.part = "river"
        w.rod(pts, 33 - 3 * abs(k - 5), 14, 44 + 6 * (5 - abs(k - 5)), W.BLUE if k == 5 else RIVER, normal=W.unit)
    for i in range(300):                                                     # what it has picked up
        f = math.tau * i / 300
        s = 0.21 * (((i * 0.7549) % 1) * 2 - 1)
        r = 900 + 40 * math.sin(i)
        c = at(bend(f) + s, f, r)
        w.part = "blown"
        w.plate(c, W.unit(c), at(bend(f + 0.01) + s, f + 0.01, r) - c, (9, 8, 48), RIVER)


def cold(w):
    """The cold it keeps in: it lies on the top of the world, and comes down inside every bend."""
    top = math.pi / 2 - 0.10
    for j in range(14):
        t = (j + 0.6) / 14
        n = int(10 + 82 * t)
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n + 0.25 * j
            lat = top + (bend(f) + 0.24 - top) * t
            c = at(lat, f, 640 + 46 * math.sin(3 * f + 2 * j))
            w.part = "cold"
            w.plate(c, W.unit(c), at(0, f + math.pi / 2, 1), (24, 13, math.tau * 640 * math.cos(lat) / n * 0.66), W.BLUE if (i + j) % 7 == 0 else COLD)
    w.part = "flag"                                                          # somebody left one at the top
    for i in range(6):
        w.plate(AXIS * (690 + 34 * i), A, AXIS, (13, 13, 32), W.BLUE)
    for i in range(3):
        w.plate(AXIS * (858 - 26 * i) + A * 48, B, A, (22, 11, 76), STORM)


def storms(w):
    """On the edge of each bend, one storm, winding itself round."""
    for k in range(5):
        c = at(0.30, math.tau * (k + 0.05) / 5 - 0.32, 830)
        n = W.unit(c)
        p, q = W.tangent_pair(n)
        size = 1.35 if k == 3 else 0.95
        for arm in range(5):
            for i in range(15):
                f = math.tau * arm / 5 + 0.27 * i
                r = (36 + 13.0 * i) * size
                o = p * math.cos(f) + q * math.sin(f)
                x = c + o * r - n * (0.10 * r)
                if fits(x):
                    w.part = "storm"
                    w.plate(x, n, np.cross(n, o) + 0.45 * o, ((15 + 1.1 * i) * size, 15, 0.27 * r + 24), STORM if i % 6 != 5 else W.BLUE)
        for i, g in enumerate(W.fibonacci(44)):                              # and what is coming out of the bottom of it
            x = c * 0.80 + (p * g[0] + q * g[1]) * 150 * size - n * 50 * (i % 3)
            if fits(x, 480):
                w.part = "rain"
                w.plate(x, p, n, (9, 9, 44), STORM)


def plane(w, lon, way, off):
    """One of them is going to be an hour early."""
    def road(f):
        return at(bend(f) + off, f, 1000)
    c = road(lon)
    n = W.unit(c)
    d = W.unit(road(lon + 0.02) - c) * way
    s = np.cross(n, d)
    w.part = "aeroplane"
    for i in range(-3, 4):
        w.plate(c + d * 40 * i, n, d, (30 - 3 * abs(i), 28 - 3 * abs(i), 38), W.BLUE if i == 3 else STORM)
    for e in (-1, 1):
        for i in range(4):
            w.plate(c + s * e * (34 + 34 * i) - d * (8 + 20 * i), n, d, (32, 10, 48 - 8 * i), STORM)
        w.plate(c + s * e * 34 - d * 118, n, d, (38, 9, 26), STORM)
    w.plate(c - d * 116 + n * 32, s, n, (28, 10, 42), W.BLUE)
    w.part = "line it leaves"
    for i in range(6):
        for e in (-1, 1):
            w.plate(road(lon - way * 0.05 * (i + 3.6)) + s * e * 30, n, d, (9, 8, 34), W.BLUE)


def ground(w):
    """The world itself, only its lines."""
    rows = (-1.05, -0.70, -0.35, 0.0)
    w.part = "ground"
    for lat in rows:
        n = int(math.tau * 520 * math.cos(lat) / 50)
        for i in range(n):
            f = math.tau * i / n
            w.plate(at(lat, f, 520), at(lat, f, 1), at(0, f + math.pi / 2, 1), (20, 10, 38), COLD)
    for k in range(10):
        for lat in np.arange(-1.18, 0.12, 0.117):
            if min(abs(lat - x) for x in rows) > 0.05:
                w.plate(at(lat, math.tau * k / 10, 520), at(lat, math.tau * k / 10, 1), at(lat + math.pi / 2, math.tau * k / 10, 1), (20, 10, 42), COLD)


def build(w):
    plane(w, 5.35, 1, 0.0)
    plane(w, 2.55, -1, 0.10)
    river(w)
    storms(w)
    cold(w)
    ground(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "aeroplane", "flag", "river", "storm", "line it leaves", "cold", "ground", "blown", "rain")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 420, -1080], [0, 0, 0], 114),
    "top": eye([-40, 1050, -480], [0, 0, 0], 110),
    "storm": eye([-1060, 180, -330], [0, 60, -60], 106),
    "beside": eye([1020, 330, -420], [100, 80, -100], 106),
}
PARTS = {"nucleus": "Itonlygoesuptohere", "membrane": "Isthatyours", "cytoplasm": ("Dust", "streams"), "sky": "Justbehindtheears"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "MorningGlory", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Skua", "Time", 4), ("Swan", "Mass", 3), ("Puffin", "Charge", 4), ("Albatross", "Space", 2))]
HIVES = []
