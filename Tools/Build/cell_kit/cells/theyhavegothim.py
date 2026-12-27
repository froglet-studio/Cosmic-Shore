"""He is not going to say anything, and nor is the other one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhavegothim"
SEED = 2824
NAME = "He Says That You Have Already Told Them"
DESCRIPTION = "There are two of you, and you are in two rooms. You both did it. They can't prove it, and they have been very nice, and there was a biscuit. If you say it was him, and he says nothing, then you can go home and he gets ten years. He is being told just the same about you. If neither of you says a word it is six months each, and that is nothing, you could do it standing on your head. So of course you will not say anything. You know him. You have known him since school. But then he knows you as well. He is through that wall now, and he is looking at his biscuit, and he is thinking about that business with the bicycle. If you both tell, it is five years. It is always the clever ones who get five years. The way to win at it was found out long after. Be nice first, and then do whatever he did last time."
SUBJECT = "The prisoner's dilemma, game theory, two suspects in separate cells, cooperate or defect, tit for tat, Nash equilibrium, payoff matrix, Merrill Flood, interrogation rooms"
ORIGIN = {
    "maker": "two people, who have known each other since school",
    "today": "there has been a biscuit, and nobody has said anything yet",
    "needs": "one of them to be nice first",
}
ONE, OTHER, LAW = W.TEAMS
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


def panel(w, c, a, b, n, la, lb, dom, thick=13, step=46, part="room", gap=None):
    """A wall, or a floor: la along a and lb along b, with n through it."""
    i, j = max(1, round(la / step)), max(1, round(lb / step))
    for x in range(i):
        for y in range(j):
            p, q = (x + 0.5) / i - 0.5, (y + 0.5) / j - 0.5
            if gap is not None and gap(p * la, q * lb):
                continue
            at = c + a * la * p + b * lb * q
            if fits(at, 455, 1165):
                w.part = part
                w.plate(at, n, b, (la / i * 0.93, thick, lb / j * 0.93), dom if (x + y) % 3 else W.BLUE)


def cubby(w, e, dom):
    """One of the two rooms. They are just the same, except for who is in it."""
    f = W.unit(np.array([-0.30 * e, 0, -0.95]))                              # the open side
    s = np.cross(UP, f)
    c = np.array([690.0 * e, 20.0, -330.0])
    lo = c - UP * 250
    panel(w, lo, s, f, UP, 470, 430, dom, part="floor")
    window = lambda x, y: abs(x) < 105 and 40 < y < 150
    panel(w, c - f * 215 + UP * 10, s, UP, f, 470, 500, dom, gap=window)     # the back, with a window that you can see in by and not out
    for i in range(5):
        w.part = "bars"
        w.plate(c - f * 215 + s * (-84 + 42 * i) + UP * 106, f, UP, (13, 13, 112), LAW)
    panel(w, c + s * 235 * (1 if (s @ X) * e > 0 else -1) + UP * 10, f, UP, s, 430, 500, dom)
    t = lo + f * 30 + UP * 96                                                # the table, and one biscuit
    for i in (-1, 0, 1):
        for j in (-1, 1):
            w.part = "table"
            w.plate(t + s * 62 * i + f * 28 * j, UP, s, (53, 13, 58), LAW if i else W.BLUE)
    for i in (-1, 1):
        for m in range(2):
            w.part = "table"
            w.plate(t + s * 78 * i - UP * (30 + 40 * m), s, UP, (40, 13, 37), LAW)
    w.part = "biscuit"
    for k in range(6):
        g = math.tau * k / 6
        w.plate(t + UP * 17 + s * (20 + 11 * math.cos(g)) + f * 11 * math.sin(g), UP, s * math.cos(g) + f * math.sin(g), (11, 9, 13), OTHER if dom == ONE else ONE)
    for m in range(6):                                                       # the lamp on its wire
        w.part = "lamp"
        w.plate(t + UP * (380 - 34 * m), f, UP, (11, 11, 31), W.BLUE)
    for k in range(14):
        g = math.tau * k / 14
        o = s * math.cos(g) + f * math.sin(g)
        for r, y in ((22, 186), (44, 166), (64, 144)):
            if r > 30 or k % 2:
                w.part = "lamp"
                w.plate(t + UP * y + o * r, W.unit(o + UP * 0.9), np.cross(UP, o), (25, 10, math.tau * r / (14 if r > 30 else 7) * 0.9), LAW)
    man(w, lo - s * 128 * e + UP * 9 - f * 26, UP, W.unit(s * e + f * 0.55), dom, 1.42, ((0.55, -0.55), (0.55, -0.55)), part="man")
    man(w, lo + s * 140 * e + UP * 9 - f * 40, UP, W.unit(-s * e + f * 0.4), LAW, 1.42, ((0.9, 0.15), (0.3, -0.8)), hat=LAW, part="law")


def build(w):
    cubby(w, -1, ONE)
    cubby(w, 1, OTHER)
    n = 46                                                                   # what each of them is thinking about: the other one, all the way round
    for e, dom in ((-1, ONE), (1, OTHER)):
        for k in range(n):
            t = (k + 0.5) / n
            g = math.pi * (0.5 + e * (0.5 - t)) if False else math.pi * t
            o = np.array([-math.cos(g) * e, math.sin(g) * 0.93, 0.32 * math.sin(g)])
            p = W.unit(o) * (930 + 60 * math.sin(math.pi * t)) + Z * 60
            if p[1] < 330 or not fits(p, 480, 1140):
                continue
            for i in (-1, 1):
                q = p + Z * (46 * e + 17 * i)
                w.part = "thought"
                w.plate(q, W.unit(q), np.array([math.sin(g) * e, 0.93 * math.cos(g), 0.32 * math.cos(g)]), (19, 14, 40), dom if k % 4 else W.BLUE)
    for i in range(4):                                                       # and the sum they are both doing, in years, on four slates
        c = np.array([(-1 if i % 2 else 1) * 150.0, -560 - 170.0 * (i // 2), -700.0 + 60 * (i // 2)])
        f = W.unit(np.array([0, 0.45, -1.0]))
        u = W.unit(UP - f * (UP @ f))
        s = np.cross(u, f)
        for x in range(-2, 3):
            for y in (-1, 0, 1):
                if fits(c, 480, 1130) and (abs(x) == 2 or y):
                    w.part = "slate"
                    w.plate(c + s * 46 * x + u * 46 * y, f, u, (43, 10, 43), W.BLUE)
        a, b = ((0, 10), (5, 5), (1, 1), (10, 0))[i]
        for v, dom, y in ((a, ONE, 24), (b, OTHER, -24)):
            for m in range(v):
                w.part = "tally"
                w.plate(c + s * (-92 + 20 * m) + u * y + f * 13, f, u, (13, 15, 40), dom)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "law", "biscuit", "tally", "table", "lamp", "bars", "floor", "room", "slate", "thought")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1174], [0, -30, 0], 118),
    "one": eye([-330, 60, -1090], [-700, -120, -150], 80),
    "other": eye([330, 60, -1090], [700, -120, -150], 80),
    "sum": eye([60, -420, -1080], [0, -700, -480], 90),
}
PARTS = {"nucleus": "Falseteeth", "membrane": "CityLights", "cytoplasm": ("Coin", "even"), "sky": "Hush"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
