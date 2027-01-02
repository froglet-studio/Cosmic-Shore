"""It is only glass, and it thinks that you are a sausage.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itthinksyouareasausage"
SEED = 2867
NAME = "It Will Do It for a Sausage but Not for a Glove"
DESCRIPTION = "There is a cloth under there that is all threads, some of them going along and some of them going down, and they never touch. They are as thin as anything. And there is a little bit of electric sitting on every place where one goes over another. It is just sitting there, minding its own business. And then you come along with your great finger. You are mostly salty water, so some of it would sooner sit on you. It does not hurt. You do not know that you are doing it. And somebody goes along all of the threads, one after another, a hundred times in a second, asking, is everybody there? Is everybody there? And just where you are they say, no, there are a few gone. So that is where you are. It never felt you press. It cannot feel you press at all. It is no good doing it in gloves, and it is no good doing it with a pencil. But you can do it with a sausage, and in one country, when it was very cold, they all did. The shops ran out of a particular kind."
SUBJECT = "Capacitive touchscreen, projected capacitance grid, indium tin oxide electrodes rows and columns, finger drawing charge, controller scanning, sausage stylus in South Korea winter"
ORIGIN = {
    "maker": "a finger, and a great many threads that never touch",
    "today": "somebody has got a sausage out",
    "needs": "a cold day in a country where they like sausages",
}
ACROSS, DOWN_, YOU = W.TEAMS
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

N = W.unit(np.array([0.0, 0.86, -0.51]))         # the glass lies on a slope, for you to see it
A = X
B = np.cross(N, A)
SPOTS = ((-430.0, 120.0), (430.0, 20.0))         # where the finger is, and where the sausage is


def on(x, y, up=0.0):
    return A * x + B * y - N * (640 - up)


def gone(x, y):
    """How much of the electric has gone over to you."""
    return max(math.exp(-((x - sx) ** 2 + (y - sy) ** 2) / 170.0 ** 2) for sx, sy in SPOTS)


def finger(w, tip, way, r, long, dom, part, ends=0):
    """A long round thing with a round end, coming down."""
    way = W.unit(way)
    a, b = W.tangent_pair(way)
    step = 50.0
    n = int(long / step)
    for m in range(n):
        s = m * step
        rr = r * math.sqrt(max(0.10, 1 - max(0.0, 1 - s / r) ** 2))
        if ends and s > long - r:
            rr = r * math.sqrt(max(0.10, 1 - (1 - (long - s) / r) ** 2))
        k = max(7, round(math.tau * rr / 54))
        for i in range(k):
            g = math.tau * (i + 0.5 * (m % 2)) / k
            o = a * math.cos(g) + b * math.sin(g)
            p = tip + way * s + o * rr
            if fits(p, 440, 1165):
                tilt = max(0.0, 1 - s / r)
                w.part = part
                w.plate(p, o - way * tilt, way + o * tilt, (math.tau * rr / k * 0.9, 13, 46), dom if (m % 4 == 0 or i % 3 == 0) else W.BLUE)


def build(w):
    xs = [94.0 * i for i in range(-8, 9)]
    for i, x in enumerate(xs):                                               # some going down
        for j in range(-17, 18):
            p = on(x, 47.0 * j, -36)
            if fits(p, 450, 1165):
                w.part = "down"
                diamond = j % 2 == 0
                w.plate(p, N, B, (44 if diamond else 15, 11, 40), DOWN_ if diamond else W.BLUE)
    for i, y in enumerate(xs):                                               # and some going along, and they never touch
        asked = i == 5
        for j in range(-17, 18):
            p = on(47.0 * j, y, 0)
            if fits(p, 450, 1165):
                w.part = "across"
                diamond = j % 2 == 0
                w.plate(p, N, A, (44 if diamond or asked else 15, 12, 40), ACROSS if diamond or asked else W.BLUE)
    for x in xs:                                                             # a little bit of electric on every place. It stands up like corn
        for y in xs:
            g = gone(x, y)
            n = int(round(3.4 * (1 - 1.25 * g)))
            for m in range(max(0, n)):
                p = on(x + 24, y + 24, 34 + 27 * m)
                if fits(p, 440, 1165):
                    w.part = "charge"
                    w.plate(p, A, N, (13, 13, 23), ACROSS if m == n - 1 else W.BLUE)
    f = on(*SPOTS[0], 78)
    way = W.unit(np.array([-0.34, 0.72, -0.10]))
    finger(w, f, way, 108, 760, YOU, "finger")
    a, b = W.tangent_pair(way)                                               # with a nail on it
    o = W.unit(-Z - way * (-Z @ way))
    s = np.cross(way, o)
    for y in range(4):
        for x in (-1, 0, 1):
            w.part = "nail"
            w.plate(f + way * (84 + 33 * y) + o * (120 - 9 * abs(x)) + s * 42 * x, o + s * 0.4 * x, way, (40, 14, 30), DOWN_)
    finger(w, on(*SPOTS[1], 78), np.array([0.30, 0.80, 0.06]), 78, 560, YOU, "sausage", 1)
    for x, y in SPOTS:                                                       # this is where they said no, there are a few gone
        for r in (150, 205, 262):
            n = round(math.tau * r / 46)
            for i in range(n):
                g = math.tau * i / n
                p = on(x + r * math.cos(g), y + r * math.sin(g), 40)
                if fits(p, 440, 1165):
                    w.part = "ring"
                    w.plate(p, N, B * math.cos(g) - A * math.sin(g), (13, 13, 36), YOU)
    for i in range(9):                                                       # is everybody there? he says. Is everybody there?
        g = 1.55 + (math.tau - 3.1) * (i + 0.5) / 9
        p = on(870 * math.sin(g), -870 * math.cos(g), 0)
        if fits(p, 480, 1160) and fits(p + UP * 200, 480, 1160):
            man(w, p, UP, -W.unit(p * np.array([1.0, 0, 1.0])), DOWN_ if i % 2 else ACROSS, 0.95, ((0.7, 0.7), (0.3, -0.4)), part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nail", "finger", "sausage", "man", "ring", "charge", "across", "down")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 260, -1140], [0, -140, 0], 118),
    "finger": eye([-760, -60, -880], [-330, -420, -160], 100),
    "sausage": eye([980, 240, -420], [340, -380, 0], 104),
    "threads": eye([60, -200, -1000], [0, -560, -160], 86),
}
PARTS = {"nucleus": "Onceroundtheblock", "membrane": "Departmentstore", "cytoplasm": ("Spark", "even"), "sky": "Coal"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
