"""It is a ball with a wall round it that is only wide enough for one thing to be true.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "twentyfour"
SEED = 2714
NAME = "Four of Them Have to Agree Before You Know Where You Are"
DESCRIPTION = "There are about thirty of them up there, going round twice a day, and each of them says the same thing over and over, which is what time it is. That is all they say. You listen to four. One of them sounds a little late, so it is far away, and one is a little less late. Round each of them you can draw a great ball, and you are standing where the balls touch. Their clocks run fast up there, because they are so far from anything heavy, by enough to put you in the next town by Thursday, and somebody has allowed for that."
SUBJECT = "GPS satellites round the Earth, four signals timed to find one place."
ORIGIN = {
    "maker": "thirty clocks, thrown very high up",
    "today": "telling everybody the time",
    "needs": "four of them to agree",
}
NEAR, FAR, HERE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
YOU = W.unit([0.10, 0.22, -0.97]) * 500
# The four that you can hear: where each one is, and its colour.
HEARD = (([-760, 560, -330], NEAR), ([700, 690, -260], FAR), ([-560, -640, -520], FAR), ([770, -440, -480], NEAR))


# Where the pictures are taken from, which has to be kept clear.
EYES = ((60.0, 150.0, -1130.0), (330.0, 330.0, -860.0), (-1010.0, 200.0, -430.0), (-420.0, 460.0, 260.0))


def satellite(w, c, dom, size=1.0):
    """A box with two long wings, and a dish that looks down."""
    c = np.asarray(c, float)
    n = -W.unit(c)
    x = W.unit(np.cross(UP, n))
    y = np.cross(n, x)
    s = size
    for e in range(4):
        f = math.tau * e / 4
        o = x * math.cos(f) + y * math.sin(f)
        w.part = "satellite"
        w.plate(c + o * 30 * s, o, n, (54 * s, 11, 70 * s), dom if e % 2 else W.BLUE)
    w.plate(c + n * 40 * s, n, x, (50 * s, 10, 50 * s), dom)
    for e in (-1, 1):
        w.plate(c + x * e * 52 * s, n, x, (10, 10, 38 * s), W.BLUE)
        for i in range(4):
            for j in (-1, 0, 1):
                w.part = "wing"
                w.plate(c + x * e * (88 + 38 * i) * s + y * 31 * s * j, W.unit(n + 0.3 * y), x, (27 * s, 7, 34 * s), dom)
    for i in range(12 if size > 0.8 else 0):
        f = math.tau * i / 12
        o = x * math.cos(f) + y * math.sin(f)
        w.part = "dish"
        w.plate(c + n * 66 * s + o * 34 * s, W.unit(n * 0.8 - o * 0.6), o, (17 * s, 7, 26 * s), W.BLUE)


def balls(w):
    """Round each of the four a ball, drawn larger and larger, until it gets to where you are standing."""
    for c, dom in HEARD:
        c = np.array(c, float)
        d = YOU - c
        far = np.linalg.norm(d)
        d = d / far
        u, v = W.tangent_pair(d)
        for m in range(9):
            r = far * (0.24 + 0.095 * m)
            last = m == 8
            for q in range(3 if last else 1):
                wide = 0.10 + 0.30 * q if last else 0.44
                n = max(8, int(math.tau * r * math.sin(wide) / 34))
                for i in range(n):
                    f = math.tau * i / n
                    o = d * math.cos(wide) + (u * math.cos(f) + v * math.sin(f)) * math.sin(wide)
                    p = c + o * r
                    if fits(p, 470) and np.linalg.norm(p - YOU) > 62:
                        w.part = "ball"
                        w.plate(p, o, -u * math.sin(f) + v * math.cos(f), (13 if last else 9, 9, 30), HERE if last else dom if (i // 3) % 4 else W.BLUE)
        for i in range(int((far - 200) / 58)):                               # and what it says, which is the time
            p = c + d * (120 + 58 * i)
            if fits(p, 470) and np.linalg.norm(p - YOU) > 90:
                w.part = "tick"
                w.plate(p, u, d, (12, 12, 30 if i % 5 else 50), dom)


def you(w):
    """You, on the only hill, holding it up and turning round."""
    n = W.unit(YOU)
    x = W.unit(np.cross(UP, n))
    y = np.cross(n, x)
    foot = YOU - n * 40
    for r, k, z in ((0, 1, 6), (38, 7, 3), (72, 13, -3), (106, 19, -10)):
        for i in range(k):
            f = math.tau * i / k
            o = x * math.cos(f) + y * math.sin(f)
            p = foot + o * r + n * z
            if fits(p, 440):
                w.part = "hill"
                w.plate(p, W.unit(n + 0.2 * o * (r > 0)), o, (34, 11, 34), W.BLUE if (i + k) % 3 else NEAR)
    for s in (-1, 1):
        w.part = "you"
        w.plate(foot + n * 38 + x * 13 * s, x, n, (13, 13, 46), HERE)
    w.plate(foot + n * 92, x, n, (24, 40, 52), HERE)
    w.plate(foot + n * 134, x, n, (25, 25, 26), HERE)
    w.plate(foot + n * 112 + x * 38, y, W.unit(x + 0.9 * n), (12, 12, 52), HERE)
    w.plate(foot + n * 142 + x * 62, x, n, (24, 9, 36), W.BLUE)
    w.plate(foot + n * 86 - x * 30, y, W.unit(-x - 0.9 * n), (12, 12, 46), HERE)


def orbits(w):
    """Six roads, four or five on each."""
    for q in range(6):
        g = math.tau * q / 6
        axis = W.unit([math.sin(0.96) * math.cos(g), math.cos(0.96), math.sin(0.96) * math.sin(g)])
        u, v = W.tangent_pair(axis)
        r = 1010 + 13 * q
        for i in range(120):
            f = math.tau * i / 120
            o = u * math.cos(f) + v * math.sin(f)
            if i % 3 != 2 and min(np.linalg.norm(o * r - np.array(p)) for p in EYES) > 210:
                w.part = "orbit"
                w.plate(o * r, axis, -u * math.sin(f) + v * math.cos(f), (8, 8, 40), W.BLUE if i % 2 else NEAR if q % 2 else FAR)
        for i in range(5):
            f = math.tau * (i + 0.17 * q) / 5
            c = (u * math.cos(f) + v * math.sin(f)) * (r - 50)
            if min(np.linalg.norm(c - np.array(p)) for p in EYES) < 380:
                continue
            if c[2] > -300 or abs(c[0]) > 700 and min(np.linalg.norm(c - np.array(h, float)) for h, _ in HEARD) > 330:
                satellite(w, c, FAR if q % 2 else NEAR, 0.62)


def clocks(w):
    """The one that nobody is allowed to touch: a big round clock on the far side, and all of them are set by it."""
    c = np.array([0.0, 100.0, 830.0])
    n = W.unit(-c)
    x = W.unit(np.cross(UP, n))
    y = np.cross(n, x)
    for m in range(6):
        r = 34 + 46.0 * m
        k = max(5, int(math.tau * r / 46))
        for i in range(k):
            f = math.tau * i / k
            o = x * math.cos(f) + y * math.sin(f)
            w.part = "clock"
            w.plate(c + o * r, n, o, (math.tau * r / k - 5, 11, 40), HERE if m == 5 else FAR if m % 2 else W.BLUE)
    for i in range(12):
        f = math.tau * i / 12
        o = x * math.cos(f) + y * math.sin(f)
        w.part = "hands"
        w.plate(c + o * 212 + n * 26, n, o, (18 if i % 3 else 30, 12, 44), HERE)
    for a, k, s in ((0.6, 5, 17), (2.5, 3, 26)):
        o = x * math.cos(a) + y * math.sin(a)
        for i in range(k):
            w.part = "hands"
            w.plate(c + o * (18 + 36 * i) + n * (28 + s * 0.6), n, o, (s, 12, 33), HERE)


def build(w):
    you(w)
    for c, dom in HEARD:
        satellite(w, c, dom, 1.25)
    clocks(w)
    balls(w)
    orbits(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you", "satellite", "wing", "dish", "hands", "clock", "tick", "ball", "hill", "orbit")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 150, -1130], [0, 40, 0], 110),
    "you": eye([330, 330, -860], [40, 90, -500], 92),
    "heard": eye([-1010, 200, -430], [-200, 160, -400], 104),
    "clock": eye([-420, 460, 260], [40, 60, 840], 104),
}
PARTS = {"nucleus": "Meander", "membrane": "Constellation", "cytoplasm": ("Star", "layers"), "sky": "Lanterns"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Goose", "Time", 4), ("Albatross", "Space", 3), ("Lantern", "Charge", 4), ("Hare", "Mass", 3))]
HIVES = []
