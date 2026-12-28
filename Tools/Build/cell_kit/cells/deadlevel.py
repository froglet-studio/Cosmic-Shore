"""A spirit level lying on a shelf: the core is the bubble, in a bent glass tube of green spirit, between two black lines, and it is nearly in the middle.

The tube is a very slight arch, and the bubble goes to the top of the arch. Tip the shelf by a hair and the top of the arch is somewhere else.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "deadlevel"
SEED = 1753
NAME = "It Is the House"
DESCRIPTION = "Up a bit your end. No, that is down. Up a bit. Stop. No. It was level a minute ago. The core is the bubble. It has two black lines to sit between, and it knows exactly where it is supposed to be, and it is not going to pretend for anybody. You have measured it three times and drilled it twice. The shelf is fine. The level is fine. It is the house. It has been the house since 1890. Go down the tube with the spirit, round the bubble and out through the end, and leave the shelf as it is. Things will only roll off one way."
ORIGIN = {
    "maker": "two people putting up a shelf, who are still married",
    "today": "it is out by about a millimetre",
    "needs": "a room that shows which way is up by keeping one thing in it that always goes there",
}
GLASS, SPIRIT, LINE = W.TEAMS
TIP = 0.10                                                                   # how far out the shelf is
X = np.array([math.cos(TIP), math.sin(TIP), 0.0])
UP = np.array([-math.sin(TIP), math.cos(TIP), 0.0])
Z = np.array([0.0, 0.0, 1.0])
R = 640.0


def mid(x):
    """The middle of the tube at x along it: an arch, much more bent than a real one so that you can see it."""
    return X * x + UP * (70 - 330 * (x / 900) ** 2)


def ways(x):
    g = W.unit(mid(x + 2) - mid(x - 2))
    n = W.unit(np.cross(Z, g))
    return g, n


def ok(p, lo=452, hi=1128):
    return lo < np.linalg.norm(p) < hi


def tube(w):
    """The glass: long courses, the near side left open, a thick ring at each black line and a plug at each end."""
    for i in range(-12, 13):
        x = i * 76.0
        g, n = ways(x)
        m = 44
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            o = n * math.cos(a) + Z * math.sin(a)
            if o[2] > 0.42 + 0.06 * math.sin(i * 1.3):
                continue
            p = mid(x) + o * R
            if ok(p):
                w.part = "glass"
                w.plate(p, o, g, (math.tau * R / m * 0.92, 9, 69), W.BLUE if j % 11 == 0 else GLASS)
    for s in (-1, 1):                                                        # the two lines
        for q in range(3):
            x = s * (505 + 34 * q)
            g, n = ways(x)
            m = 58
            for j in range(m):
                a = math.tau * j / m
                o = n * math.cos(a) + Z * math.sin(a)
                p = mid(x) + o * (R - 44)
                if ok(p):
                    w.part = "line"
                    w.plate(p, o, np.cross(g, o), (28, 40, math.tau * (R - 44) / m * 0.93), LINE if q != 1 else W.BLUE)


def spirit(w):
    """The spirit: it hugs the bubble below and hangs in a curved edge round it, with slow rolls going away to both ends."""
    for i in range(-13, 14):
        for j in range(-7, 8):
            x, z = i * 70.0 + 35 * (j % 2), j * 74.0
            g, n = ways(x)
            r = math.hypot(x, z)
            h = -140 - 330 * math.exp(-(r / 430) ** 4) + 26 * math.sin(r / 60)
            p = mid(x) + n * h + Z * z
            q = p - mid(x)
            if not ok(p, 468) or math.hypot(float(q @ n), z) > R - 40:
                continue
            dr = 330 * math.exp(-(r / 430) ** 4) * 4 * (r / 430) ** 3 / 430 + 26 / 60 * math.cos(r / 60)
            out = W.unit(g * x + Z * z + g * 1e-6)
            nn = W.unit(n - out * dr)
            w.part = "spirit"
            w.plate(p, nn, W.unit(np.cross(nn, Z)), (67, 13, 63), W.BLUE if abs(r - 520) < 38 else SPIRIT)
    for k in range(15):                                                      # rolls in the deep part
        x = -910 + 130 * k
        g, n = ways(x)
        c = mid(x) - n * 420
        if not ok(c, 500):
            continue
        P = []
        for t in np.linspace(0, 1, 34):
            a = 5.4 * t + k
            r = 112 * (1 - 0.68 * t)
            P.append(c + g * r * math.cos(a) + n * r * math.sin(a) + Z * (-330 + 660 * ((k * 5) % 7) / 6))
        w.part = "roll"
        w.rod([p for p in P if ok(p)], 60, 14, 50, SPIRIT if k % 3 else W.BLUE, normal=None)


def shelf(w):
    """What it is lying on, and the things that are on their way off the low end."""
    for i in range(-10, 11):
        for j in range(-3, 4):
            p = X * i * 104 - UP * (690 + 8 * math.sin(i)) + Z * j * 112
            if ok(p):
                w.part = "shelf"
                w.plate(p, UP, X, (106, 26, 98), W.BLUE if (i + 2 * j) % 5 == 0 else LINE)
    for k, (x, r) in enumerate(((-560, 74), (-330, 50), (380, 62))):         # an orange, a marble and a ball of string
        c = X * x - UP * (662 - r) + Z * (300 - 60 * k)
        for ax in (X, UP, Z):
            if ok(c, 452 + r, 1125 - r):
                w.part = "loose"
                w.ring(c, ax, r, 17, 22, max(9, int(r / 5)), SPIRIT if ax is Z else W.BLUE)


def build(w):
    tube(w)
    spirit(w)
    shelf(w)
    rng = np.random.default_rng(SEED)
    e = setting.Empty(w, UP, 260)
    for k, p in enumerate(e.places(30, 24, 90, low=560)):                    # plaster dust, from the holes
        n = W.unit(rng.normal(size=3))
        w.part = "dust"
        w.plate(p, n, W.tangent_pair(n)[0], (22, 16, 26), W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 940), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "line", "glass", "spirit", "roll", "loose", "shelf", "dust")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 1, 0)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 120, 1160], [0, -30, 0], 114),
    "along": eye(X * 1060 - UP * 150 + Z * 260, UP * -40, 108),
    "under": eye([-560, -420, 860], [0, -160, 0], 106),
    "above": eye([-320, 900, 620], [0, -40, 0], 108),
}
PARTS = {"nucleus": "Mindthestep", "membrane": "Topfloorfront", "cytoplasm": ("Spore", "streams"), "sky": "Window"}
FLORA = [
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bamboo", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Angelfish", "Space", 3), ("Weevil", "Charge", 4), ("Stingray", "Mass", 2), ("Seahorse", "Time", 3))]
HIVES = []
