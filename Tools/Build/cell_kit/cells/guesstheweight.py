"""There were eight hundred of them, and not one of them was right.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "guesstheweight"
SEED = 2842
NAME = "They Were All Wrong and It Came Out Right"
DESCRIPTION = "There is an ox at the fair, and it is standing on a platform and thinking of nothing. You pay sixpence, and you write down on a card what you think it weighs. The butcher has a go. The vicar has a go. There is a lady who has never seen an ox from this side. One of them says it is as heavy as a piano, and one says a good deal more, and there is a small boy who puts nine. Nobody gets it. And an old man who thought very little of people went and asked if he could have all of the cards when they had done with them. He took them home and put them in a row, from the silliest little one to the silliest big one, and he looked at the one in the middle. It was out by nine pounds. When he added them up and shared them out it was out by one. He had been hoping to show that they were fools. He wrote it down all the same, and he sent it in."
SUBJECT = "Wisdom of crowds, Francis Galton, ox weight judging competition, Plymouth 1906, median of 787 guesses, county fair, vox populi"
ORIGIN = {
    "maker": "a fair with an ox in it, and everybody who had sixpence",
    "today": "the last card has just gone in",
    "needs": "somebody with nothing better to do than add them all up",
}
OX, CROWD, RIGHT = W.TEAMS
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


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)
LOW = -820.0
COLUMNS = 23


def place(g, r, y):
    """Round the core, starting from in front."""
    return np.array([r * math.sin(g), y, -r * math.cos(g)])


def build(w):
    for i in range(-COLUMNS, COLUMNS + 1):                                   # every card, on the pile for what it says
        g = 0.063 * i
        n = max(1, round(11.4 * math.exp(-(i / 9.5) ** 2) + (0.8 if i % 3 else 0.0)))
        for deep in range(2):
            r = 742 - 62 * deep
            o = place(g, 1.0, 0.0)
            for m in range(n):
                w.part = "card"
                dom = RIGHT if i == 0 or (abs(i) == 1 and m % 2) else W.BLUE if (i + m + deep) % 3 else CROWD
                w.plate(place(g, r, LOW + 31 * m + 15), o, UP, (r * 0.063 * 0.86, 13, 27), dom)
    top = LOW + 31 * 12 + 8
    beast(w, np.array([-40.0, top, -712.0]), UP, np.array([1.0, 0, -0.25]), OX, 1.95, legs=66, neck=(44, 22), ears=20, nose=34,
          tail=((-16, -8), (-20, -70)), horns=RIGHT, part="ox", head_turn=0.5)
    for i in range(24):                                                      # everybody, with a card up in the air
        g = 1.52 + (math.tau - 3.04) * (i + 0.5) / 24
        r = 800 if i % 2 else 640
        c = place(g, r, LOW + (0 if i % 2 else -20))
        f = W.unit(place(0, 700, 0) - place(g, r, 0) * 1.0)
        k = (1.35, 1.2, 1.45, 0.8)[i % 4]
        dom = CROWD if i % 4 else OX
        man(w, c, UP, f, dom, k, ((0.2, 1.1), (0.3, -0.5)), hat=RIGHT if i % 5 == 0 else None, part="crowd")
        s = np.cross(UP, f)
        w.part = "held"
        w.plate(c + (f * 14 + UP * 232 - s * 44) * k, f, UP, (44 * k, 12, 32 * k), RIGHT if i % 3 == 0 else W.BLUE)
    for g0, dom in ((2.35, RIGHT), (-2.35, CROWD)):                          # two tents, in stripes
        c = place(g0, 700, 130)
        for i in range(18):
            g = math.tau * i / 18
            o = np.array([math.cos(g), 0, math.sin(g)])
            for m in range(6):
                r = 215 * (1 - m / 6.4)
                w.part = "tent"
                w.plate(c + o * r + UP * (47 * m), W.unit(o + UP * 0.8), UP - o * 0.72, (max(14, math.tau * r / 18 * 0.94), 11, 52), dom if i % 2 else W.BLUE)
            for m in range(3):
                w.part = "tent"
                w.plate(c + o * 212 - UP * (36 + 47 * m), o, UP, (69, 11, 43), dom if i % 2 else W.BLUE)
        w.part = "flag"
        for m in range(5):
            w.plate(c + UP * (300 + 30 * m) + (X * 26 if m > 2 else 0), Z, UP, (46 if m > 2 else 15, 13, 27), OX if m > 2 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "ox", "card", "held", "crowd", "flag", "tent")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1168], [0, -160, 0], 118),
    "ox": eye([300, -260, -1100], [-20, -400, -650], 92),
    "crowd": eye([1080, -260, 200], [380, -560, 520], 100),
    "above": eye([0, 1060, -420], [0, -200, -60], 108),
}
PARTS = {"nucleus": "Highstriker", "membrane": "Bunting", "cytoplasm": ("Coin", "even"), "sky": "Dontreaditout"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
