"""You can put it down any way you like. It gets up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "italwaysgetsup"
SEED = 2950
NAME = "It Is Not Heavy at the Bottom, I Checked"
DESCRIPTION = "There is a toy that gets up when you push it over, and that is only because there is a weight in the bottom. That is cheating. But a man said there might be a thing that got up all by itself, that was the same all the way through, only because of what shape it was. And two other men went on holiday, to the beach, and they tried two thousand pebbles, and not one of them did it. And then they worked it out. It is a bit like a tortoise. And you put it on its back and it thinks about it, and then it goes over, and it rocks a lot, and then it is the right way up. It has only got one way to sit and only one way to not. And then they looked, and there is a tortoise that is that shape. It had got there first."
SUBJECT = "The Gomboc, a convex homogeneous body with exactly one stable and one unstable equilibrium, mono-monostatic, Domokos and Varkonyi, self righting like the Indian star tortoise shell"
ORIGIN = {
    "maker": "two men on their holiday, and before that a tortoise",
    "today": "it was on its back a minute ago, and it is thinking about it",
    "needs": "you to push it over, and then to stand well back",
}
SIDES, SAND, RIDGE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def shape(d):
    """How far out it goes, that way. It is nearly a ball, with a fold over the top like the back of a tortoise, and a keel."""
    x, y, z = d
    over = math.exp(-(x / 0.42) ** 2) * (0.62 + 0.38 * y)                    # the fold goes from the front, over the top, to the back
    round_ = 0.20 * math.exp(-((y + 0.55 - 0.5 * abs(x)) / 0.30) ** 2)        # and it is fat low down on both sides
    return 1.0 + 0.44 * over + round_


def one(w, c, k, turn, near, part, size, rows):
    """It. turn is how it is lying: three ways, as the rows of what its own x, y and z have become."""
    for i in range(rows):
        la = math.pi * ((i + 0.5) / rows - 0.5)
        m = max(4, round(math.tau * math.cos(la) * k * 1.25 / size))
        for j in range(m):
            lo = math.tau * (j + 0.5 * (i % 2)) / m
            f = lambda a, b: np.array([math.sin(a), math.cos(a) * math.cos(b), math.cos(a) * math.sin(b)])
            d = f(la, lo)
            r = shape(d)
            p = d * r
            u, v = f(la + 0.01, lo) * shape(f(la + 0.01, lo)) - p, f(la, lo + 0.01) * shape(f(la, lo + 0.01)) - p
            n = W.unit(np.cross(u, v))
            n = n if n @ d > 0 else -n
            dom = RIDGE if abs(d[0]) < 0.21 and d[1] > -0.55 else W.BLUE if i in (rows // 4, rows - 1 - rows // 4) else SIDES
            wide = k * np.linalg.norm(v) / 0.01 * math.tau / m
            tall = k * np.linalg.norm(u) / 0.01 * math.pi / rows
            fill(w, c + (p * k) @ turn, n @ turn, v @ turn, (tall * 0.86, 17 if k > 200 else 11, wide * 0.86), dom, part, near)


def tilt(a, yaw=0.0):
    """Lying over by a, the way that it rolls."""
    r = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1.0]])
    s = np.array([[math.cos(yaw), 0, math.sin(yaw)], [0, 1.0, 0], [-math.sin(yaw), 0, math.cos(yaw)]])
    return r @ s


def build(w):
    one(w, np.zeros(3), 456.0, tilt(1.02, 0.45), 440.0, "gomboc", 60, 21)
    for k in range(9):                                                       # all the goes that it has, one after another, until it is up
        t = k / 8
        a = (2.95, 2.75, 2.3, 1.6, 0.85, 0.25, -0.30, 0.14, 0.0)[k]
        g = -2.35 + 4.7 * t
        c = np.array([820 * math.sin(g), -590.0, -820 * math.cos(g)])
        one(w, c, 78.0, tilt(a, 0.0) @ tilt(0.0, -g * 0.9), 470.0, "little gomboc", 34, 9)
        for i in range(6):                                                   # it has made a mark, rocking
            e = (i - 2.5) * 0.24
            fill(w, c + np.array([math.cos(g) * 300 * math.sin(e), -126 + 26 * (1 - math.cos(e)) * 6, math.sin(g) * 300 * math.sin(e)]) - np.array([math.sin(g), 0, -math.cos(g)]) * 120, UP, X, (22, 12, 52), W.BLUE, "mark")
    for i in range(-17, 18):                                                 # the beach. They did two thousand
        for j in range(-17, 18):
            x, z = 60.0 * i, 60.0 * j
            r = math.hypot(x, z)
            y = -752 + 22 * math.sin(r / 74) + 12 * math.sin(x / 130 + 1) - 60 * max(0.0, (r - 800) / 300)
            fill(w, np.array([x, y, z]), UP - W.unit(np.array([x + 0.1, 0, z])) * 0.27 * math.cos(r / 74), Z, (55, 15, 55), SAND, "sand", 520, 1140)
    for i in range(130):
        g, r = i * W.GOLDEN, 330 + 760 * ((i * 0.7549) % 1)
        s = 20 + 24 * ((i * 0.5698) % 1)
        c = np.array([r * math.sin(g), -700.0 + s * 0.4, r * math.cos(g)])
        if abs(r - 820) < 130:
            continue
        for q in (UP, X, -X, Z, -Z):
            fill(w, c + q * s * (0.62 if q is UP else 1.0), q + UP * 0.3, Z if abs(q[2]) < 0.5 else X, (s * 1.35, 11, s * 1.35), (SAND, W.BLUE, SIDES)[i % 3], "pebble", 500, 1140)
    for x, z in ((-300, -590), (-190, -640)):                                # the two of them, still looking
        man(w, np.array([float(x), -742, float(z)]), UP, np.array([0.5, 0, 0.7]), RIDGE, 1.0, ((0.7, 0.3), (0.3, 0.0)), hat=None, part="man")
    c = np.array([330.0, -690, -560])                                         # and somebody who knew already
    for i in range(6):
        la = 0.12 + 0.24 * i
        m = max(4, round(math.tau * 92 * math.cos(la) / 34))
        for j in range(m):
            lo = math.tau * (j + 0.5 * (i % 2)) / m
            d = np.array([math.cos(la) * math.cos(lo), math.sin(la), math.cos(la) * math.sin(lo)])
            fill(w, c + d * np.array([104, 112, 84.0]), d, np.cross(d, UP + 0.01 * X), (30, 13, 30), RIDGE if (j + i) % 3 == 0 else SAND, "tortoise")
    T.limb(w, [c + np.array([-92.0, 18, 0]), c + np.array([-140.0, 40, -10]), c + np.array([-184.0, 52, -20])], 21, RIDGE, 26)
    for e in (-1, 1):
        for x in (-66, 66):
            T.limb(w, [c + np.array([float(x), 6, 60.0 * e]), c + np.array([x * 1.25, -44, 78.0 * e])], 19, RIDGE, 26)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tortoise", "man", "limb", "gomboc", "little gomboc", "mark", "pebble", "sand")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1172], [0, -60, 0], 114),
    "goes": eye([-960, -340, -520], [-300, -600, -640], 92),
    "tortoise": eye([160, -480, -960], [330, -660, -560], 84),
    "over": eye([620, 760, -560], [-40, -60, 0], 104),
}
PARTS = {"nucleus": "Swings", "membrane": "Mindthecarpet", "cytoplasm": ("Whelk", "even"), "sky": "Nodangeratall"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Lotus", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 3), ("Glasscud", "Mass", 3), ("Swift", "Space", 3), ("Crane", "Space", 2))]
HIVES = []
