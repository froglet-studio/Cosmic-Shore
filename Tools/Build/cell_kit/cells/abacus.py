"""Six counting frames standing round the core, each holding a number in its beads.

A bead pushed up to the bar counts and a bead left down does not. One bead above the bar is worth five, and each below it is worth one.
Every frame holds twice the number of the frame before, so the whole ring is a sum that is being worked out.
"""
import math

import numpy as np

import land
import world as W

KEY = "abacus"
SEED = 727
NAME = "Carry the One"
DESCRIPTION = "Six counting frames, each holding twice the number of the last. The beads are hollow and strung on nothing but light, so fly straight through a row of them and read the sum."
ORIGIN = {
    "maker": "a colony that remembers how many it is by where its members sit on a stem",
    "today": "nothing here counts anything, though every creature does better in some numbers than in others (ECOSYSTEM 41.3)",
    "needs": "a body whose parts can slide and stay where they are put",
}
B = W.frame([0.46, 0.28, 0.84], [0.7, 0.3, -0.6])
SITES = [W.unit(B @ np.array(v, float)) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]
START = 137
RODS, GAP = 5, 78.0
LOW, BAR, HIGH = 0.0, 236.0, 372.0                               # the bottom rail, the bar beads are counted against, the top rail


def place(k):
    """(foot of the frame, across, up, through)"""
    d = SITES[k]
    a, b = W.tangent_pair(d)
    e = 0.9 * k + 0.2
    x = a * math.cos(e) + b * math.sin(e)
    return d * 520, x, d, np.cross(x, d)


def bead(w, c, x, up, z, team):
    """A bead: two cones joined at the rim, hollow, wide enough to thread."""
    n = 10
    for i in range(n):
        e = math.tau * (i + 0.5) / n
        o = x * math.cos(e) + z * math.sin(e)
        for s in (-1, 1):
            run = up * s * 18 - o * 13
            w.plate(c + o * 32 + up * s * 10.5, np.cross(run, np.cross(o, run)), run, (2 * 29 * math.tan(math.pi / n) * 0.95, 6, 21), team)


def frame(w, k):
    c, x, up, z = place(k)
    team, trim, idle = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    half = RODS * GAP / 2 + 10
    w.part = "rail"
    for h, t in ((LOW - 12, team), (BAR, trim), (HIGH + 12, team)):
        for s in (-1, 1):
            w.rod([c - x * half + up * h + z * s * 40, c + x * half + up * h + z * s * 40], 18, 20, 56, t, normal=lambda _c: z)
    for s in (-1, 1):
        w.rod([c + x * s * (half + 14) + up * (LOW - 26), c + x * s * (half + 14) + up * (HIGH + 26)], 98, 18, 50, team, normal=lambda _c: x)
    w.part = "leg"
    for s in (-1, 1):
        for g in (-1, 1):
            w.rod([c + x * s * (half + 6) + z * g * 30 + up * (LOW - 34), c + x * s * (half - 10) + z * g * 92 + up * -66], 16, 16, 40, trim)
    number = START * 2 ** k % 10 ** RODS
    for r in range(RODS):
        digit = number // 10 ** (RODS - 1 - r) % 10
        p = c + x * (r - (RODS - 1) / 2) * GAP
        five, ones = digit >= 5, digit % 5
        at = [BAR + 34 if five else HIGH - 26] + [BAR - 34 - 41 * q if q < ones else LOW + 24 + 41 * (3 - q) for q in range(4)]
        w.part = "wire"                                          # it shows only where no bead is
        for i in range(13):
            h = LOW + 14 + i * 29
            if abs(h - BAR) > 26 and all(abs(h - g) > 34 for g in at):
                w.plate(p + up * h, z, up, (7, 7, 25), W.BLUE)
        w.part = "bead"
        h5 = BAR + 34 if five else HIGH - 26
        bead(w, p + up * h5, x, up, z, trim if five else idle)
        for q in range(4):
            up_there = q < ones
            h = BAR - 34 - 41 * q if up_there else LOW + 24 + 41 * (3 - q)
            bead(w, p + up * h, x, up, z, trim if up_there else idle)
    w.sow(c + up * (HIGH + 34), up, W.BASKET)
    w.sow(c + x * (half - 40) + up * (HIGH + 34), up, W.LEDGE)
    for s in (-1, 1):
        w.sow(W.unit(c + z * s * 150) * 461, W.unit(c + z * s * 150), (W.BED, W.CLIMB)[s > 0])


def tally(w):
    """The ground: rows of marks in fives, four strokes and one across, with a few loose beads rolled away on them."""
    H = W.frame([0.2, 0.9, 0.4], [1, 0, 0])
    rows = 12
    for j in range(rows):
        b = math.pi * (j + 0.5) / rows
        ring = 453 * math.sin(b)
        m = max(3, round(math.tau * ring / 168))
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m
            c = H @ np.array([math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)])
            y = np.cross(H[:, 2], c)
            y /= np.linalg.norm(y)
            u = np.cross(c, y)
            team = W.TEAMS[j // 2 % 3]
            w.part = "tally"
            for q in range(4):
                p = W.unit(c * 453 + y * (q - 1.5) * 31)
                w.plate(p * 452, p, u, (15, 6, 82), W.BLUE)
            w.plate(c * 461, c, W.unit(y + 0.42 * u), (13, 6, 136), team)
            if (3 * i + j) % 13 == 0:
                w.sow(c * 466, c, (W.WATER, W.BED)[j % 2])
    w.part = "bead"
    for i, d in enumerate(W.fibonacci(26)):
        if max(d @ s for s in SITES) > 0.86:
            continue
        a, b = W.tangent_pair(d)
        bead(w, d * (506 + 60 * (i % 3)), a, W.unit(b + 0.6 * d), W.unit(np.cross(a, W.unit(b + 0.6 * d))), W.TEAMS[i % 3])


def build(w):
    for k in range(6):
        frame(w, k)
    tally(w)
    land.first(w, "bead", "rail")


def by(k, a, h, t, ta, th, tt, fov=84):
    c, x, up, z = place(k)
    return {"pos": (c + x * a + up * h + z * t).tolist(), "target": (c + x * ta + up * th + z * tt).tolist(), "fov": fov, "up": up.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "frame": by(0, 90, 260, 450, 0, 170, 0),
    "side": by(1, 330, 330, 260, 0, 190, 0, 88),
    "thread": by(2, 78, 470, 6, 78, 100, 0, 96),
    "ground": by(4, -300, 60, 340, 0, 130, 0, 90),
}
PARTS = {"nucleus": "Weighingscales", "membrane": "School", "cytoplasm": ("Spore", "disc"), "sky": "Trilithons"}
FLORA = [
    {"species": "Allium", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "Foxglove", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 5), ("Swallow", "Time", 5), ("Jerboa", "Time", 5), ("Firefly", "Charge", 5), ("Hummingbird", "Charge", 4), ("Ray", "Space", 3))]
HIVES = []
