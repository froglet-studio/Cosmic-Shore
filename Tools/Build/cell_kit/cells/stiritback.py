"""It went in white and it is going round, and if you stirred it the other way it would not come out again.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "stiritback"
SEED = 2781
NAME = "You Can't Stir It Back"
DESCRIPTION = "He puts the milk in second. There is a moment when it is white in one place and brown everywhere else, and it goes down and comes up again like a cloud. You can still see which is which. Then he stirs. It pulls it out long, and folds it over, and pulls it out again, and it is all in stripes, and the stripes get thinner till there are more of them than anybody could count, and it is just tea. He tried it when he was small. He stirred it eleven times one way, and then eleven times back, very carefully. There is only one way for it to be milk and tea. There are more ways to be a cup of tea than there are stars. That is what the time is. It is only the milk going in."
SUBJECT = "Entropy, milk stirred into tea, mixing by stretching and folding, the arrow of time, the second law."
ORIGIN = {
    "maker": "somebody with a spoon",
    "today": "it is just tea",
    "needs": "a biscuit",
}
SPOON, CUP, TEA = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def cup(w):
    """The cup, with a pattern round it, and a saucer."""
    rows = 17
    for m in range(rows):
        t = m / (rows - 1)
        y = -760 + 760 * t
        r = 380 + 520 * math.sin(math.pi / 2 * t) ** 0.8
        n = int(math.tau * r / 62)
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            p = o * r + UP * y
            if not fits(p, 470, 1165):
                continue
            flower = 8 <= m <= 13 and ((f * 9 / math.tau) % 1 - 0.5) ** 2 * 7 + ((m - 10.5) / 3.2) ** 2 < 0.9
            rim = m >= rows - 1
            w.part = "cup"
            w.plate(p, W.unit(o - UP * (1.1 - 1.0 * t)), UP + o * (1.1 - t), (math.tau * r / n - 4, 5 if flower or rim or m == 3 else 13, 47), CUP if flower or rim or m == 3 else W.BLUE)
    for m in range(7):
        r = 330 + 62 * m
        n = int(math.tau * r / 66)
        for i in range(n):
            f = math.tau * i / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            p = o * r + UP * (-900 + 2.2 * m * m)
            if fits(p, 470, 1168):
                w.part = "saucer"
                w.plate(p, UP - 0.07 * m * o, o, (math.tau * r / n - 4, 7, 57), CUP if m == 5 else W.BLUE)
    s = np.array([1.0, 0, -0.25])
    s = W.unit(s)
    q = np.cross(s, UP)
    for k in range(17):                                                      # the handle
        g = -1.35 + 2.55 * k / 16
        p = s * (840 + 235 * math.cos(g)) + UP * (-250 + 190 * math.sin(g))
        u = -s * math.sin(g) * 235 + UP * 190 * math.cos(g)
        o = np.cross(u, q)
        for e in range(6):
            h = math.tau * e / 6
            v = W.unit(o) * math.cos(h) + q * math.sin(h)
            if fits(p + v * 34, 460, 1165):
                w.part = "handle"
                w.plate(p + v * 34, v, u, (33, 9, 42), CUP)


def tea(w):
    """Pulled out long and folded over: gold is the tea and the pale is the milk, and it is nearly too thin to see at the outside."""
    for m in range(24):
        r = 446 + 18.5 * m
        n = int(math.tau * r / 34)
        for i in range(n):
            f = math.tau * i / n
            wind = 9.5 * (r / 880.0) ** 1.4 + 0.45 * math.sin(3 * f + r / 90) + 0.30 * math.sin(5 * f - r / 60)
            c = math.sin(2 * f - wind * 2.0)
            milk = c > 0.10 + 0.5 * (r - 446) / 440
            o = np.array([math.cos(f), 0, math.sin(f)])
            y = -34 + 24 * (r - 446) / 440 + (15 if milk else 0) + 9 * math.sin(2 * f - r / 50)
            p = o * r + UP * y
            if fits(p, 440, 1100):
                w.part = "milk" if milk else "tea"
                w.plate(p, W.unit(UP - 0.1 * o), np.cross(UP, o), (17, 14 if milk else 10, math.tau * r / n - 2), W.BLUE if milk else TEA)


def spoon(w):
    """The spoon, which has done it now."""
    a = np.array([-560.0, -60.0, -230.0])
    b = np.array([-760.0, 760.0, -330.0])
    u = W.unit(b - a)
    s = W.unit(np.cross(u, [0, 0, 1.0]))
    n = np.cross(s, u)
    for k in range(21):
        p = a + (b - a) * k / 20
        big = 1.0 + 1.3 * max(0.0, (k - 15) / 5)
        for e in (-1, 1):
            if fits(p, 455, 1160):
                w.part = "spoon"
                w.plate(p + n * 9 * e, n * e, u, (38 * big, 15, 40), SPOON if k % 7 != 6 else W.BLUE)
    for i in range(-3, 4):                                                   # the bowl of it
        for j in range(-4, 5):
            if (i / 3.4) ** 2 + (j / 4.4) ** 2 > 1:
                continue
            p = a - u * (120 - 27 * j) + s * 27 * i - n * 34 * (1 - (i / 3.4) ** 2 - (j / 4.4) ** 2) ** 0.5
            if fits(p, 450, 1160):
                w.part = "spoon"
                w.plate(p, W.unit(-n * 1.2 + s * i / 3.4 + u * j / 4.4), u, (25, 12, 25), SPOON)


def jug(w):
    """The jug, tipping, and the last of it still coming down."""
    c = np.array([430.0, 760.0, 210.0])
    u = W.unit([-0.62, 0.62, -0.25])                                         # which way its mouth points
    s, t = W.tangent_pair(u)
    for m in range(9):
        r = (92, 122, 140, 146, 140, 124, 106, 104, 118)[m]
        n = int(math.tau * r / 40)
        for i in range(n):
            g = math.tau * i / n
            o = s * math.cos(g) + t * math.sin(g)
            p = c + u * (40 * (m - 4)) + o * r
            if fits(p, 455, 1165):
                w.part = "jug"
                w.plate(p, o, u, (math.tau * r / n - 3, 12, 37), SPOON if m in (2, 3, 4) else W.BLUE)
    lip = c + u * 185 - UP * 96 + np.array([-30.0, 0, -10.0])
    for k in range(26):
        t_ = k / 25
        p = lip + np.array([-120 * t_ ** 0.6 * 0.6, -690 * t_ ** 1.7, 60 * t_])
        for i in range(5):
            g = math.tau * i / 5 + 0.7 * k
            o = np.array([math.cos(g), 0, math.sin(g)])
            if fits(p + o * 15, 450, 1160):
                w.part = "pour"
                w.plate(p + o * (17 - 6 * t_), o, UP, (18 - 6 * t_, 11, 30), W.BLUE)


def steam(w):
    for i in range(7):
        f = 0.9 * i + 1.2
        r = 560 + 40 * (i % 3)
        last = None
        for k in range(22):
            y = 90 + 36 * k
            p = np.array([math.cos(f + 0.4 * math.sin(k / 4)) * (r - 6 * k), y, math.sin(f + 0.4 * math.sin(k / 4)) * (r - 6 * k)])
            if last is not None and fits(p, 460, 1120) and fits(last, 460, 1120) and p[2] > -300:
                w.part = "steam"
                w.plate((p + last) / 2, [math.cos(f), 0, math.sin(f)], p - last, (22 - 0.7 * k, 9, np.linalg.norm(p - last) - 3), CUP if i % 2 else W.BLUE)
            last = p


def build(w):
    spoon(w)
    jug(w)
    tea(w)
    steam(w)
    cup(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "spoon", "jug", "pour", "tea", "milk", "handle", "steam", "cup", "saucer")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 620, -1000], [0, -120, 0], 114),
    "tea": eye([240, 860, -560], [0, -40, 0], 104),
    "jug": eye([-240, 760, -860], [420, 560, 160], 88),
    "cup": eye([700, -160, -940], [0, -300, 0], 108),
}
PARTS = {"nucleus": "Allofthem", "membrane": "Swirl", "cytoplasm": ("Snowflake", "layers"), "sky": "Nursery"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
