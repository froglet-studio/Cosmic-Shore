"""It is there every time, and it has gone before you can say so.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itmakesacrown"
SEED = 2897
NAME = "It Was Wearing a Crown All Along"
DESCRIPTION = "It is only a drop of milk, and it has gone plop. You have seen that. You have seen it a hundred times, and you never saw what it did, because it is too quick for you. It is too quick for anybody. So a man got a lamp that goes on and off again before it has properly come on, and he put a camera by it, and a red tin, and some milk. And he let one drop fall, and then he let another one fall into that. And there it was. It stands up all the way round, like a wall, and it goes into points, and there is a little ball on the end of every point, and it is a crown. It is the best crown that you ever saw. And then it has gone and there is a wet tin. He was very pleased, but he counted the points, and they were not quite even. So he did it again. He did it for twenty years. His friends said, it is lovely, stop. And there has been one of those every time that it rained, since there was rain, in every puddle, on every drop, and nobody had once been told."
SUBJECT = "Harold Edgerton milk drop coronet 1957, stroboscope, high speed flash photography, crown splash, fluid dynamics"
ORIGIN = {
    "maker": "one drop of milk, and another one",
    "today": "it is up, and there are twenty-four of them",
    "needs": "you to be a great deal quicker",
}
TIN, BEAD, LAMP = W.TEAMS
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

LOW = -700.0
RED = 24


def ring(w, r, y, n, size, part, dom, tilt=0.0, every=0, wob=0.0):
    for i in range(n):
        g = math.tau * i / n
        o = np.array([math.cos(g), 0, math.sin(g)])
        rr = r * (1 + wob * math.sin(RED * g))
        p = o * rr + UP * (y(g) if callable(y) else y)
        if fits(p, 470, 1165):
            w.part = part
            w.plate(p, o * math.cos(tilt) + UP * math.sin(tilt), np.cross(UP, o), (size[0], size[1], math.tau * rr / n * 0.92), dom if not every or i % every == 0 else W.BLUE)


def build(w):
    for k in range(9):                                                       # it stands up all the way round, like a wall
        t = k / 8
        r = 560 + 150 * t ** 1.7
        lean = -0.10 - 0.55 * t
        high = lambda g, t=t: LOW + 20 + 420 * t + 46 * t ** 3 * math.cos(RED * g)
        ring(w, r, high, 96, (52, 20 - 8 * t, 0), "wall", BEAD if k == 8 else W.BLUE, lean, 0, 0.0)
        if k in (2, 4, 6):
            ring(w, r - 26, high, 72, (18, 13, 0), "crease", W.BLUE, lean)
    for i in range(RED):                                                     # and it goes into points, and there is a little ball on the end of every point
        g = math.tau * i / RED
        o = np.array([math.cos(g), 0, math.sin(g)])
        long = 150 + 46 * math.sin(2.7 * i) + 24 * math.cos(5.1 * i)
        for m in range(5):
            t = (m + 0.5) / 5
            r = 26 - 14 * t
            c = o * (714 + long * 0.62 * t) + UP * (LOW + 480 + long * (t - 0.12 * t * t))
            d = W.unit(o * 0.62 + UP * (1 - 0.24 * t))
            e1, e2 = np.cross(UP, o), np.cross(d, np.cross(UP, o))
            for j in range(4):
                a = math.tau * j / 4 + 0.4
                v = e1 * math.cos(a) + e2 * math.sin(a)
                if fits(c + v * r, 440, 1165):
                    w.part = "point"
                    w.plate(c + v * r, v, d, (r * 1.35, 10, long / 5 * 0.9), W.BLUE if m < 4 else BEAD)
        size = 37 + 9 * math.sin(3.3 * i)
        for k in range(1 if i % 3 else 2):                                   # some of them have let go
            c = o * (714 + (long + 60) * 0.66 + 130 * k) + UP * (LOW + 480 + (long + 60) * 0.95 + 90 * k)
            s = size * (1 - 0.4 * k)
            for q in W.fibonacci(20 if s > 26 else 12):
                if fits(c + q * s, 440, 1168):
                    w.part = "bead"
                    w.plate(c + q * s, q, W.tangent_pair(q)[0], (s * (0.72 if s > 26 else 0.92), 9, s * (0.72 if s > 26 else 0.92)), BEAD)
    for k in range(9):                                                       # the milk that was there already
        r = 60 + 57 * k
        ring(w, r, LOW - 26 + 13 * math.cos(k * 1.9), max(6, round(math.tau * r / 56)), (15, 52, 0), "milk", BEAD if k % 4 == 3 else W.BLUE)
    for k in range(4):                                                       # and the tin. It was a red one
        r = 780 + 62 * k
        n = round(math.tau * r / 66)
        for i in range(n):
            g = math.tau * (i + 0.5 * (k % 2)) / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = o * r + UP * (LOW - 40 + (26 if k == 3 else 0))
            if fits(p, 480, 1165):
                w.part = "tin"
                w.plate(p, UP - o * (0.7 if k == 3 else 0), np.cross(UP, o), (57, 15, math.tau * r / n * 0.92), TIN if k in (0, 3) or i % 6 == 0 else W.BLUE)
    for m in range(4):                                                       # there is another one coming
        c = UP * (575 + 118 * m)
        s = 66 - 13 * m
        for q in W.fibonacci(34 if s > 40 else 18):
            v = q * np.array([1, 1.12, 1]) * s
            if fits(c + v, 500, 1168):
                w.part = "drop"
                w.plate(c + v, q, W.tangent_pair(q)[0], (s * (0.56 if s > 40 else 0.76), 11, s * (0.56 if s > 40 else 0.76)), BEAD if m % 2 else W.BLUE)
    for e in (-1, 1):                                                        # a lamp that goes off before it has come on
        c = np.array([e * 830.0, 450.0, -300.0])
        look = W.unit(np.array([0.0, -300.0, 0.0]) - c)
        e1, e2 = W.tangent_pair(look)
        for k in range(6):
            r = 40 + 27 * k
            n = max(8, round(math.tau * r / 42))
            for i in range(n):
                g = math.tau * i / n
                o = e1 * math.cos(g) + e2 * math.sin(g)
                p = c + look * (0.0042 * r * r - 40) + o * r
                if fits(p, 440, 1168):
                    w.part = "lamp"
                    w.plate(p, look - o * 0.0084 * r, np.cross(look, o), (28, 13, math.tau * r / n * 0.92), LAMP if k in (0, 1, 5) else W.BLUE)
        for m in range(8):
            for i in range(7):
                g = math.tau * i / 7 + 0.45 * m
                p = c + look * (150 + 46 * m) + (e1 * math.cos(g) + e2 * math.sin(g)) * (112 + 5 * m)
                if fits(p, 470, 1165) and m % 2 == 0:
                    w.part = "flash"
                    w.plate(p, e1 * math.cos(g) + e2 * math.sin(g), look, (12, 12, 42), LAMP)
    man(w, np.array([0.0, LOW - 22, -815.0]), UP, Z, TIN, 1.2, ((0.8, 0.6), (0.8, 0.6)), part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bead", "point", "drop", "wall", "crease", "man", "lamp", "milk", "tin", "flash")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 180, -1165], [0, -120, 0], 122),
    "crown": eye([-520, -40, -1010], [0, -360, 0], 104),
    "above": eye([240, 1080, -360], [0, -300, 0], 104),
    "under": eye([760, -860, -180], [0, -200, 0], 108),
}
PARTS = {"nucleus": "Itsuitsyou", "membrane": "Itisallhers", "cytoplasm": ("Ring", "even"), "sky": "Raindrop"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
