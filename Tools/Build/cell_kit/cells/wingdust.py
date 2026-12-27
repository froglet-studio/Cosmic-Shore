"""The dust on a butterfly's wing, which is not dust. Every grain is a scale: a ribbed paddle on a short stalk, set in rows like shingles, all
pointing the one way. From across the cell the scales make the wing's four eyes. Close to, there is a street under every row. Taller plumes
stand between them, and one brush of something passing has knocked a few loose.
"""
import math

import numpy as np

import bodies as B
import detail as D
import world as W

KEY = "wingdust"
SEED = 1665
NAME = "Wing Dust"
DESCRIPTION = "The dust on a butterfly's wing, close enough to fly under. Every grain is a ribbed scale, laid in rows like shingles. Run the street beneath one row, come up between two scales, and follow the loose ones the last touch knocked away."
PARTS = {"nucleus": "Chrysalis", "membrane": "Museum", "cytoplasm": ("Meadow", "streams"), "sky": "Starfield"}
ORIGIN = {
    "maker": "a butterfly, one cell of its wing to each scale, grown flat and left behind empty",
    "today": "the world lays the scales; a scale that is broken stays broken",
    "needs": "a wall that sheds: scales that come away whole when they are struck, and drift",
}
POLE = W.unit([0.38, 0.80, -0.46])                          # where the wing is rooted: every scale points away from it
_X, _Y = W.tangent_pair(POLE)
EYES = [W.unit(np.array(v, float)) for v in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]
FLOOR = 446.0


def beds():
    """Where the scales are rooted: rows round the pole, each row set half a step on from the last."""
    out = []
    for k in range(9):
        th = 0.30 + 0.315 * k
        n = max(4, round(math.tau * FLOOR * math.sin(th + 0.12) / 172))
        for j in range(n):
            a = (j + 0.5 * (k % 2)) * math.tau / n
            d = POLE * math.cos(th) + (_X * math.cos(a) + _Y * math.sin(a)) * math.sin(th)
            out.append((d, k, j))
    return out


BEDS = beds()
_FAR = [math.acos(max(float(d @ e) for e in EYES)) for d, *_ in BEDS]
_CUT = np.quantile(_FAR, (0.31, 0.65))


def colour(d):
    """The wing's pattern: a gold eye, a violet ring round it, and blue between the eyes."""
    far = math.acos(np.clip(max(float(d @ e) for e in EYES), -1, 1))
    return W.TEAMS[2] if far < _CUT[0] else W.TEAMS[1] if far < _CUT[1] else W.TEAMS[0]


def scale(w, root, go, up, long, broad, dom, teeth=4, ribs=6, curl=0.16):
    """One scale from its stalk: ribs that run its length, cross pieces between them with windows left open, and a toothed end."""
    side = W.unit(np.cross(go, up))
    up = np.cross(side, go)

    def at(u, t):
        """u from -1 to 1 across, t from 0 at the stalk to 1 at the tip."""
        half = broad / 2 * (0.20 + 0.80 * math.sin(math.pi / 2 * min(1, t / 0.55)) ** 0.8)
        return root + go * long * t + side * u * half + up * (long * curl * math.sin(math.pi * t * 0.9) - 0.16 * broad * u * u)
    w.part = "stalk"
    w.rod([root - go * 26 + up * -8, root + go * 4], 15, 15, 24, W.BLUE, normal=up)
    for i in range(ribs):
        u = -1 + 2 * i / (ribs - 1)
        end = 0.90 + 0.10 * abs(math.cos(math.pi * teeth / 2 * (u + 1)))
        edge = i in (0, ribs - 1)
        w.part = "edge" if edge else "rib"
        w.rod([at(u, t) for t in np.linspace(0.03, end, 14)], 11 if edge else 9, 10, 43, W.BLUE if edge else dom, normal=up, fill=0.90)
    w.part = "pane"
    for i in range(ribs - 1):
        u = -1 + 2 * (i + 0.5) / (ribs - 1)
        for q in range(6):
            t = 0.20 + 0.135 * q + 0.05 * (i % 2)
            if t > 0.93:
                continue
            a, b = at(u - 0.5 * 2 / (ribs - 1), t), at(u + 0.5 * 2 / (ribs - 1), t)
            wide = np.linalg.norm(b - a) - 12
            if wide > 6:
                w.plate((a + b) / 2 - up * 3, up, b - a, (24, 4, wide), dom)
    return at


def shingles(w):
    """The rows, leaning up off the wing far enough that a pilot can run beneath them."""
    for d, k, j in BEDS:
        away = W.unit(d * float(d @ POLE) - POLE)             # down the wing, along its skin
        stir = 0.07 * math.sin(3.1 * j + 1.7 * k)
        lift = 0.62 + 0.10 * math.sin(2.3 * j + k)
        go = W.unit(away * math.cos(lift) + d * math.sin(lift) + np.cross(d, away) * stir)
        at = scale(w, d * (FLOOR + 16), go, W.unit(d * math.cos(lift) - away * math.sin(lift)), 330, 158, colour(d))
        if j % 3 == 0:
            tip = at(0, 0.72)
            w.sow(tip + W.unit(tip) * 10, W.unit(tip), (W.BED, W.LEDGE)[k % 2])
        if j % 4 == 1:
            low = at(0, 0.55)
            w.sow(low - W.unit(np.cross(np.cross(go, d), go)) * 12, -W.unit(low), W.WATER)


def plumes(w):
    """Between the shingles, narrow scales that stand up tall and end in a fringe: the ones that carry the scent."""
    spots = [(d, k, j) for d, k, j in BEDS if (j + 2 * k) % 5 == 2]
    for d, k, j in spots:
        away = W.unit(d * float(d @ POLE) - POLE)
        x = np.cross(d, away)
        foot = W.unit(d * FLOOR + x * 86)
        line = [foot * (FLOOR + 12 + 500 * t) + away * 210 * t * t + x * 26 * math.sin(3 * t + j) for t in np.linspace(0, 1, 24)]
        dom = colour(d)
        w.part = "plume"
        w.rod(line, 17, 8, 36, lambda i, n: W.BLUE if i % 4 == 3 else dom, normal=away, taper=lambda t: 0.55 + 0.75 * math.sin(math.pi * min(1, 0.15 + 0.8 * t)))
        tip, go = line[-1], W.unit(line[-1] - line[-2])
        w.part = "fringe"
        for q in range(7):
            o = W.unit(go + (x * math.cos(math.tau * q / 7) + np.cross(go, x) * math.sin(math.tau * q / 7)) * 0.75)
            w.rod([tip + o * (8 + 62 * t) - go * 18 * t * t for t in np.linspace(0, 1, 4)], 6, 6, 21, W.BLUE if q % 2 else dom, normal=x)
        w.sow(line[12] + away * 10, away, W.CLIMB)


def skin(w):
    """The wing itself, a thin floor of pale lines with a socket for every stalk."""
    w.part = "socket"
    for d, k, j in BEDS:
        w.ring(d * (FLOOR + 3), d, 27, 14, 9, 7, colour(d), face="axis")
    w.part = "skin"
    for k in range(9):
        th = 0.30 + 0.315 * k + 0.16
        n = round(math.tau * FLOOR * math.sin(th) / 48)
        for i in range(n):
            a = i * math.tau / n
            d = POLE * math.cos(th) + (_X * math.cos(a) + _Y * math.sin(a)) * math.sin(th)
            w.plate(d * FLOOR, d, W.unit(np.cross(POLE, d)), (17, 5, 40), W.BLUE)


def loose(w):
    """What a passing touch knocked off: scales turning over and over along the way it went."""
    a, b = W.unit(_X + 0.30 * POLE), W.unit(-_X * 0.35 + _Y - 0.25 * POLE)
    turn = math.acos(float(a @ b))
    for i in range(11):
        t = i / 10
        d = W.unit(a * math.sin((1 - 1.9 * t) * turn) + b * math.sin(1.9 * t * turn))
        go0, x = W.tangent_pair(d)
        spin = 1.3 * i
        go = W.unit(go0 * math.cos(spin) + x * math.sin(spin) + d * 0.7 * math.sin(2.1 * i))
        up = W.unit(np.cross(go, W.unit(d + 0.6 * x * math.cos(1.7 * i))))
        c = d * (925 + 70 * math.sin(1.9 * i))
        scale(w, c - go * 105, go, up, 215, 128, W.TEAMS[i % 3], curl=0.22)
        if i % 2:
            w.sow(c + up * 16, up, W.BASKET)


def build(w):
    shingles(w)
    plumes(w)
    loose(w)
    skin(w)


SHOTS = {
    "whole": {"azimuth": 40, "elevation": 24, "radius": 1000, "distance": 1.02, "centreOrigin": True, "fov": 60},
    "street": {"pos": [-500, -14, -10], "target": [-403, 102, 264], "fov": 100},          # under the sixth row, along it
    "eye": {"pos": [-658, 658, -658], "target": [-173, 173, -173], "fov": 84},
    "loose": {"pos": [-707, 265, -840], "target": [-758, 383, 39], "fov": 88},
}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Radiolarian", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Frogspawn", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.7},
    {"species": "Anemone", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Space"), ("Wisp", "Space"), ("Phage", "Time"), ("Mayfly", "Time"), ("Beetle", "Time"))]
HIVES = []
