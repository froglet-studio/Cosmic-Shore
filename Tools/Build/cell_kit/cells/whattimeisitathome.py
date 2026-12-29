"""It was ten seconds slow, and that is three miles.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "whattimeisitathome"
SEED = 2817
NAME = "What Time Is It at Home"
DESCRIPTION = "You can tell how far up you are, because you can look at the stars. Nobody could tell how far round. So ships ran into things. Four of them ran into the same island on the same night, and it was foggy, and two thousand sailors were drowned, and the government said that it would give a great deal of money to anybody who could think of something. Most of it was silly. Somebody wanted to use a barking dog. But if you knew what time it was at home, then you could look at the sun, and do a sum. You only needed a clock that would keep time on a ship, and there was not one. A carpenter made it. It took him forty years, and he made one as big as a dog kennel, and another, and another, and then he made one like a big pocket watch, and that was the one. It lost five seconds going to Jamaica. They were not at all nice about the money."
SUBJECT = "The longitude problem, John Harrison's marine chronometer H1 and H4, sea clock with balances and springs, navigation, Scilly shipwreck, Board of Longitude, grasshopper escapement, Greenwich time"
ORIGIN = {
    "maker": "a carpenter, and forty years",
    "today": "it is ten past eleven at home, whatever it is here",
    "needs": "somebody to be a bit nicer about the money",
}
BRASS, SEA, WATCH = W.TEAMS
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


def tube(w, a, b, r, dom, part, course=40):
    d = b - a
    n = max(1, round(np.linalg.norm(d) / course))
    f = W.unit(d)
    s, t = W.tangent_pair(f)
    k = max(6, int(r / 4.2))
    for m in range(n):
        c = a + d * (m + 0.5) / n
        for j in range(k):
            g = math.tau * j / k
            o = s * math.cos(g) + t * math.sin(g)
            if fits(c + o * r, 455, 1168):
                w.part = part
                w.plate(c + o * r, o, f, (math.tau * r / k * 0.92, 11, np.linalg.norm(d) / n * 0.93), W.BLUE if m % 4 == 2 else dom)


def balance(w, x, lean):
    """One of the two long arms with a weight at each end. When one leans in, so does the other, and the ship can do what it likes."""
    c = np.array([x, 0.0, -90.0])
    d = np.array([math.sin(lean), math.cos(lean), 0.0])
    tube(w, c - d * 640, c + d * 640, 27, BRASS, "balance", 46)
    for e in (-1, 1):
        for q in W.fibonacci(90):
            p = c + d * 735 * e + q * 98
            if fits(p, 455, 1168):
                w.part = "balance"
                w.plate(p, q, W.tangent_pair(q)[0], (37, 14, 37), BRASS if abs(q @ d) < 0.72 else W.BLUE)
    return c + d * 610, c - d * 610


def spring(w, a, b):
    """Between the two of them, at the top and at the bottom."""
    d = b - a
    f = W.unit(d)
    s, t = W.tangent_pair(f)
    n = 190
    for k in range(n):
        g = math.tau * k / 15
        o = s * math.cos(g) + t * math.sin(g)
        u = -s * math.sin(g) + t * math.cos(g)
        p = a + d * (0.06 + 0.88 * k / n) + o * 54
        if fits(p, 455, 1168):
            w.part = "spring"
            w.plate(p, o, u + f * 0.18, (13, 13, 22), WATCH if k % 5 else W.BLUE)


def face(w, c, n, r, dom, hands, part="dial"):
    """A dial. n is the way it looks."""
    n = W.unit(n)
    up = W.unit(UP - n * (UP @ n))
    s = np.cross(up, n)
    for m, q in enumerate(np.arange(r * 0.16, r * 0.90, 37.0)):
        k = max(5, int(math.tau * q / 38))
        for j in range(k):
            g = math.tau * j / k
            o = s * math.cos(g) + up * math.sin(g)
            w.part = part
            w.plate(c + o * q, n, o, (33, 9, math.tau * q / k * 0.0 + 34), W.BLUE)
    k = max(12, int(math.tau * r / 36))
    for j in range(k):
        g = math.tau * j / k
        o = s * math.cos(g) + up * math.sin(g)
        w.part = part
        w.plate(c + o * r + n * 6, o, np.cross(n, o), (42, 15, math.tau * r / k * 0.93), dom)
    for j in range(12):
        g = math.tau * j / 12
        o = s * math.cos(g) + up * math.sin(g)
        w.part = "hand"
        w.plate(c + o * r * 0.80 + n * 19, n, o, (13, 12, r * (0.2 if j % 3 else 0.28)), dom)
    for g, long, fat in hands:
        o = up * math.cos(g) + s * math.sin(g) * -1
        o = up * math.cos(g) + np.cross(n, up) * math.sin(g)
        m = max(2, int(long * r / 36))
        for j in range(m):
            w.part = "hand"
            w.plate(c + o * long * r * (j + 0.5) / m + n * 36, n, o, (fat * (1 - 0.4 * j / m), 14, long * r / m * 0.93), dom)


def works(w):
    """The wheels in the middle, which he made of oak, and they never needed oil."""
    for z, r, teeth, dom in ((250.0, 520.0, 60, BRASS), (150.0, 610.0, 72, BRASS)):
        for k in range(teeth):
            g = math.tau * k / teeth
            o = np.array([math.cos(g), math.sin(g), 0.0])
            t = np.array([-math.sin(g), math.cos(g), 0.0])
            w.part = "works"
            w.plate(o * r + np.array([0, 0, z]), [0, 0, -1], t, (50, 19, math.tau * r / teeth * 0.92), dom if k % 5 else W.BLUE)
            if k % 2 == 0:
                w.plate(o * (r + 38) + np.array([0, 0, z]), [0, 0, -1], o, (27, 19, 24), dom)


def watch(w):
    """The last one. It is thirteen centimetres across, and it was the one."""
    c = np.array([560.0, -560.0, -560.0])
    n = np.array([-0.42, 0.40, -0.82])
    face(w, c, n, 190, WATCH, ((-0.45, 0.50, 26), (1.05, 0.74, 19)), "watch")
    n = W.unit(n)
    up = W.unit(UP - n * (UP @ n))
    for m in range(3):
        for j in range(8):
            g = math.tau * j / 8
            o = np.cross(up, n) * math.cos(g) + n * math.sin(g)
            w.part = "watch"
            w.plate(c + up * (232 + 24 * m) + o * 22, o, up, (17, 11, 22), WATCH)
    for j in range(14):
        g = math.tau * j / 14
        o = np.cross(up, n) * math.cos(g) + up * math.sin(g)
        w.part = "watch"
        w.plate(c + up * 338 + o * 50, o, np.cross(n, o), (17, 15, 21), WATCH if j % 2 else W.BLUE)


def ship(w):
    """The deck, and it will not keep still. And the sea."""
    rng = np.random.default_rng(3)
    for i in range(-10, 11):
        for j in range(-6, 9):
            x, z = 74.0 * i + 37 * (j % 2), 72.0 * j
            y = -600 - 0.22 * x - 40 * (x / 700) ** 2 * -1
            p = np.array([x, y - 250, z])
            if fits(p, 480, 1150):
                w.part = "deck"
                swell = 34 * math.sin(x / 115 + z / 160)
                w.plate(p + UP * swell, UP - np.array([0.3 * math.cos(x / 115 + z / 160), 0, 0.2 * math.cos(x / 115 + z / 160)]), [1, 0, 0], (60, 15, 69), SEA if swell > -8 else W.BLUE)
    man(w, np.array([-520.0, -760.0, -520.0]), W.unit(UP + np.array([0.12, 0, 0])), np.array([-0.4, 0, -0.9]), SEA, 1.7, ((0.8, 0.85), (0.8, 0.7)), hat=None, part="sailor")
    c = np.array([-545.0, -470.0, -665.0])                                   # looking at the sun, to see what time it is here
    for k in range(13):
        g = -0.35 + 1.3 * k / 12
        w.part = "sailor"
        w.plate(c + np.array([-math.cos(g) * 0 + 120 * math.sin(g) - 60, -115 * math.cos(g) + 60, -30]), [0, 0, -1], [math.cos(g), math.sin(g), 0], (17, 13, 15), WATCH)
    sun = np.array([-690.0, 640.0, -330.0])
    for q in W.fibonacci(60):
        w.part = "sun"
        w.plate(sun + q * 84, q, W.tangent_pair(q)[0], (36, 13, 36), WATCH)
    for q in W.fibonacci(22):
        for m in range(2):
            p = sun + q * (128 + 36 * m)
            if fits(p, 455, 1165):
                w.part = "sun"
                w.plate(p, W.tangent_pair(q)[0], q, (19 - 7 * m, 12, 30), WATCH if m else W.BLUE)


def build(w):
    a, b = balance(w, -590.0, 0.13)
    c, d = balance(w, 590.0, -0.13)
    spring(w, a, c)
    spring(w, b, d)
    watch(w)
    for x, y, r, h in ((-200, 470, 105, 0.7), (200, 470, 105, 2.2)):
        face(w, np.array([x, y, -300.0]), np.array([0, 0.1, -1.0]), r, BRASS, ((h, 0.62, 15),))
    works(w)
    ship(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "sailor", "hand", "watch", "dial", "sun", "balance", "spring", "works", "deck")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1174], [0, 0, 0], 118),
    "watch": eye([140, -260, -1080], [520, -500, -560], 88),
    "side": eye([-1000, 380, -460], [0, 0, 0], 108),
    "behind": eye([260, 420, 1060], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Bigtelescope", "membrane": "Rigging", "cytoplasm": ("Gull", "even"), "sky": "Horizon"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
