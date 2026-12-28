"""It is for wiping your chin.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisforwipingyourchin"
SEED = 2874
NAME = "It Would Be Quicker to Do It Yourself"
DESCRIPTION = "He has got soup on his chin, and here is what happens. He lifts the spoon, and there is a string on the spoon. The string pulls a ladle, and the ladle throws a biscuit, and it goes past a parrot. So the parrot jumps after it. And that tips up the perch, and some seeds go in a bucket, and now the bucket is heavy, so down it comes, and it pulls a cord, and the cord lights a lighter. And that sets off a rocket. And there is a knife tied on to the rocket, so it cuts the thread, and then the clock can swing, and there is a napkin on the end of it. So he has got a clean chin. It works every time, if the parrot is well. There were two of them who used to draw these, one on each side of the sea, and neither one had ever heard of the other. One of them had been to school to do drains. He used to say that people would sooner do a thing the hard way. Nobody ever made one for him, he only drew them. They do now. They do it for a prize, and it has got to take twenty goes, at the very least, to put a plaster on."
SUBJECT = "Rube Goldberg machine, self-operating napkin, Heath Robinson contraption, chain reaction machine, parrot, ladle, bucket, pendulum, needlessly complicated"
ORIGIN = {
    "maker": "somebody who had been to school to do drains",
    "today": "he has just lifted up the spoon",
    "needs": "the parrot to be well",
}
WORKS, CATCH, FINE = W.TEAMS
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


def way(t):
    """The shelf that it all stands on. It goes down, once and a half round."""
    g = -0.75 + math.tau * 1.42 * t
    r = 740 + 40 * math.sin(3 * g)
    return np.array([r * math.sin(g), 430 - 900 * t, -r * math.cos(g)])


def frame(t):
    p = way(t)
    d = W.unit(way(min(1, t + 0.003)) - way(max(0, t - 0.003)))
    o = W.unit(p * np.array([1.0, 0, 1.0]))
    return p, d, o


def tube(w, a, b, r, dom, part, sides=7, step=36):
    d = b - a
    L = np.linalg.norm(d)
    d = d / L
    e1, e2 = W.tangent_pair(d)
    n = max(1, round(L / step))
    for m in range(n):
        for i in range(sides):
            g = math.tau * (i + 0.5 * (m % 2)) / sides
            o = e1 * math.cos(g) + e2 * math.sin(g)
            p = a + d * L * (m + 0.5) / n + o * r
            if fits(p, 430, 1168):
                w.part = part
                w.plate(p, o, d, (math.tau * r / sides * 0.9, 11, L / n * 0.9), dom if m % 3 != 1 else W.BLUE)


def round_thing(w, c, r, dom, part, n=26, squash=(1, 1, 1)):
    for q in W.fibonacci(n):
        s = r * math.sqrt(4 * math.pi / n) * 0.88
        p = c + q * r * np.array(squash)
        if fits(p, 430, 1168):
            w.part = part
            w.plate(p, q, W.tangent_pair(q)[0], (s, 12, s), dom)


def wheel(w, c, axis, r, dom, part, spokes=6):
    a, b = W.tangent_pair(axis)
    n = max(10, round(math.tau * r / 38))
    for i in range(n):
        g = math.tau * i / n
        o = a * math.cos(g) + b * math.sin(g)
        if fits(c + o * r, 430, 1168):
            w.part = part
            w.plate(c + o * r, o, np.cross(axis, o), (26, 15, math.tau * r / n * 0.92), dom)
    for i in range(spokes):
        g = math.tau * i / spokes
        o = a * math.cos(g) + b * math.sin(g)
        if fits(c + o * r * 0.55, 430, 1168):
            w.plate(c + o * r * 0.52, axis, o, (13, 11, r * 0.72), W.BLUE)


class Bigger:
    """Draws what it is given B times as big, about one place on the shelf."""

    def __init__(self, w, at, by):
        self.__dict__.update(w=w, at=at, by=by)

    def __setattr__(self, k, v):
        setattr(self.w, k, v)

    def plate(self, p, n, d, size, dom):
        p = self.at + (np.asarray(p) - self.at) * self.by
        if fits(p, 445, 1160):
            self.w.plate(p, n, d, tuple(x * self.by for x in size), dom)


def build(w0):
    w = w0
    n = 150
    for i in range(n):                                                       # the shelf, on brackets
        t = (i + 0.5) / n
        p, d, o = frame(t)
        u = np.cross(d, o)
        if u[1] < 0:
            u = -u
        for x in (-1, 1):
            q = p + o * 40 * x - u * 14
            if fits(q, 430, 1168):
                w.part = "shelf"
                w.plate(q, u, d, (15, 15, 45), WORKS if i % 6 == 0 else W.BLUE)
        if i % 3 == 0 and fits(p, 430, 1168):
            w.plate(p - u * 14, u, d, (58, 9, 15), W.BLUE)
    for i in range(70):                                                      # dominoes, for in between. They have got as far as this
        t = 0.03 + 0.94 * i / 70
        if any(abs(t - s) < 0.048 for s in (0.10, 0.25, 0.40, 0.55, 0.70, 0.86)):
            continue
        p, d, o = frame(t)
        lean = max(0.0, 1.0 - abs(t - 0.02) / 0.40)
        u = W.unit(UP + d * 1.5 * lean)
        c = p + u * 58
        if fits(c, 430, 1168):
            w.part = "domino"
            w.plate(c, np.cross(o, u), u, (62, 15, 98), FINE if i % 2 else W.BLUE)
    p, d, o = frame(0.10)                                                    # a ladle, that throws a biscuit
    w = Bigger(w0, p, 1.55)
    tube(w, p + UP * 12, p + UP * 120, 14, CATCH, "ladle")
    tube(w, p + UP * 130 - d * 120, p + UP * 180 + d * 110, 11, WORKS, "ladle")
    round_thing(w, p + UP * 165 + d * 150, 44, WORKS, "ladle", 18, (1, 0.6, 1))
    for m in range(4):
        g = 0.5 * m
        c = p + d * (190 + 60 * m) + UP * (260 + 90 * math.sin(g + 0.5))
        w.part = "biscuit"
        if fits(c, 430, 1160):
            w.plate(c, UP + d * math.sin(3 * m), d, (44, 13, 44), CATCH)
    p, d, o = frame(0.25)                                                    # it goes past a parrot
    w = Bigger(w0, p, 1.55)
    c = p + UP * 150
    tube(w, p + UP * 10, p + UP * 96, 11, W.BLUE, "perch")
    tube(w, p + UP * 100 - o * 80, p + UP * 100 + o * 80, 10, WORKS, "perch")
    round_thing(w, c, 46, CATCH, "parrot", 24, (1, 1.35, 1))
    round_thing(w, c + UP * 86 + d * 14, 33, CATCH, "parrot", 16)
    for m in range(3):
        w.part = "beak"
        w.plate(c + UP * (92 - 13 * m) + d * (52 + 10 * (m == 1)), d, UP, (22 - 5 * m, 13, 14), FINE)
    for e in (-1, 1):
        for m in range(5):
            w.part = "feather"
            w.plate(c + o * e * (60 + 27 * m) + UP * (24 + 23 * m) - d * 12, d, o * e + UP * 0.8, (62 - 6 * m, 11, 36), CATCH if m % 2 else W.BLUE)
    for m in range(4):
        w.plate(c - UP * (74 + 33 * m) - d * (22 + 12 * m), d, UP, (34 - 4 * m, 11, 31), CATCH if m % 2 == 0 else FINE)
    p, d, o = frame(0.40)                                                    # some seeds go in a bucket, and down it comes
    w = Bigger(w0, p, 1.55)
    top = p + UP * 330
    wheel(w, top, o, 62, WORKS, "pulley")
    tube(w, p + o * 40 + UP * 10, top + o * 40, 12, WORKS, "post")
    for m in range(6):
        for i in range(12):
            g = math.tau * i / 12
            q = np.array([math.cos(g), 0, math.sin(g)])
            c = p + d * 62 + UP * (40 + 24 * m) + q * (42 + 4 * m)
            if fits(c, 430, 1168):
                w.part = "bucket"
                w.plate(c, q, UP, (math.tau * (42 + 4 * m) / 12 * 0.9, 10, 22), CATCH if m in (0, 5) else W.BLUE)
    for m in range(5):
        w.part = "rope"
        w.plate(p + d * 62 + UP * (192 + 30 * m), o, UP, (10, 10, 27), FINE)
        w.plate(p - d * 62 + UP * (120 + 42 * m), o, UP, (10, 10, 38), FINE)
    p, d, o = frame(0.55)                                                    # and that sets off a rocket, with a knife tied on
    w = Bigger(w0, p, 1.55)
    a = W.unit(UP + d * 0.35)
    tube(w, p + a * 60, p + a * 260, 38, CATCH, "rocket", 9)
    for m in range(3):
        for i in range(7):
            g = math.tau * i / 7
            e1, e2 = W.tangent_pair(a)
            q = e1 * math.cos(g) + e2 * math.sin(g)
            w.part = "rocket"
            w.plate(p + a * (282 + 27 * m) + q * (30 - 11 * m), q + a * 0.5, a, (27 - 8 * m, 11, 26), FINE)
    for i in range(22):
        g = i * W.GOLDEN
        e1, e2 = W.tangent_pair(a)
        h = i / 22
        q = p + a * (40 - 190 * h) + (e1 * math.cos(g) + e2 * math.sin(g)) * (12 + 80 * h)
        if fits(q, 430, 1165):
            w.part = "fire"
            w.plate(q, e1 * math.cos(g) + e2 * math.sin(g), a, (20 + 14 * h, 13, 34), FINE)
    p, d, o = frame(0.70)                                                    # so that the clock can swing
    w = Bigger(w0, p, 1.55)
    for e in (-1, 1):
        tube(w, p + d * 95 * e + UP * 10, p + UP * 370, 12, WORKS, "clock")
    f = -Z if p[2] < 0 else o
    wheel(w, p + UP * 330 + o * 46, o, 74, WORKS, "clock", 8)
    for m in range(6):
        w.part = "pendulum"
        w.plate(p + o * 46 + UP * (232 - 27 * m) + d * 19 * m, o, UP - d * 0.7, (13, 11, 30), W.BLUE)
    round_thing(w, p + o * 46 + UP * 66 + d * 124, 40, FINE, "pendulum", 18, (1, 1, 1))
    p, d, o = frame(0.86)                                                    # with a fan, to cool the soup
    w = Bigger(w0, p, 1.55)
    tube(w, p + UP * 10, p + UP * 130, 13, WORKS, "fan")
    for i in range(5):
        g = math.tau * i / 5
        q = d * math.cos(g) + UP * math.sin(g)
        for m in range(3):
            w.part = "fan"
            w.plate(p + UP * 160 + q * (36 + 31 * m), o + np.cross(o, q) * 0.5, q, (34 + 10 * m, 12, 29), CATCH if i % 2 else FINE)
    w = w0
    low = -760.0                                                             # and here he is, with soup on his chin
    c = np.array([0.0, low - 110, -640.0])
    man(w, c, UP, np.array([0.25, 0, -1.0]), FINE, 1.9, ((0.7, 0.55), (0.8, -0.15)), part="him")
    for m in range(4):                                                       # the napkin
        for x in range(3):
            w.part = "napkin"
            w.plate(c + np.array([-40.0 + 40 * x + 58, 268 - 30 * m, -104.0 - 5 * math.sin(2 * x + m)]), Z, UP, (37, 9, 28), CATCH if (m + x) % 2 else W.BLUE)
    for r in range(4):                                                       # his table, and his soup
        for i in range(max(1, 7 * r)):
            g = math.tau * i / max(1, 7 * r)
            q = c + np.array([30 + 47 * r * math.cos(g), 118, -170 + 47 * r * math.sin(g)])
            if fits(q, 430, 1168):
                w.part = "table"
                w.plate(q, UP, [math.cos(g), 0, math.sin(g)], (40, 13, 43), WORKS if r == 3 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "him", "napkin", "parrot", "beak", "rocket", "bucket", "ladle", "biscuit", "clock", "pendulum", "pulley", "fan", "domino", "feather", "fire", "rope", "perch", "post", "shelf", "table")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 120, -1172], [0, -90, 0], 122),
    "him": eye([-120, -480, -1120], [40, -700, -560], 92),
    "parrot": eye([1080, 330, -200], [520, 200, 200], 100),
    "above": eye([-300, 1040, -420], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Finishedwithpeas", "membrane": "Clockwork", "cytoplasm": ("Spoon", "even"), "sky": "Tiles"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
