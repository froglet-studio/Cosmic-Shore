"""It is not anything, and you cannot do without it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nothingtohold"
SEED = 2861
NAME = "They Had to Have Something for Nothing"
DESCRIPTION = "You can count your sheep. There is one, and there is two, and there is a lot. And if you have got none then you do not need to say how many, you just go home. So nobody had a word for it for thousands of years. But then you write down a big number, and there are three hundreds and there are no tens and there are five ones, and you leave a gap. And somebody copies it out and does not leave such a big gap. And you have got thirty-five sheep, and there is a row. So a man put a dot. It was on a bit of bark, to do with camels. It was only to say, mind the gap. And then somebody in India looked at the dot, and he said, what if it is a number too, like the others. You can add it on, he said, and nothing happens. You can take a thing away from itself and there it is. He wrote down what it did. Then he tried to share something out among nobody at all, and he got that one wrong. In one town they made it against the law. It is the hole in the middle. All of the rest of them are standing round it."
SUBJECT = "The invention of zero, Brahmagupta, Bakhshali manuscript dot, place value, Hindu-Arabic numerals, sunya, Florence ban on numerals, division by zero"
ORIGIN = {
    "maker": "a man with some camels, and a bit of bark",
    "today": "somebody has asked what happens if you add it on",
    "needs": "a town where it is not against the law",
}
NOTHING, NUMBER, COUNTED = W.TEAMS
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

FONT = {
    1: (".##.", "..#.", "..#.", "..#.", "..#.", ".###"), 2: ("###.", "...#", "..#.", ".#..", "#...", "####"), 3: ("###.", "...#", ".##.", "...#", "...#", "###."),
    4: ("#..#", "#..#", "#..#", "####", "...#", "...#"), 5: ("####", "#...", "###.", "...#", "...#", "###."), 6: (".##.", "#...", "###.", "#..#", "#..#", ".##."),
    7: ("####", "...#", "..#.", "..#.", ".#..", ".#.."), 8: (".##.", "#..#", ".##.", "#..#", "#..#", ".##."), 9: (".##.", "#..#", "#..#", ".###", "...#", ".##."),
}
LOW = -700.0


def figure(w, c, n, f, s, px, dom):
    """A number, standing up on two little feet, looking at the one in the middle."""
    f = W.unit(f)
    for m, row in enumerate(FONT[n]):
        for x, dot in enumerate(row):
            if dot == "#":
                p = c + s * px * (x - 1.5) + UP * px * (5.5 - m)
                for e in (-1, 1):
                    w.part = "number"
                    w.plate(p + f * 13 * e, f, UP, (px * 0.92, 11, px * 0.92), dom if e > 0 else W.BLUE)
    for e in (-1, 1):
        w.part = "number"
        w.plate(c + s * px * 0.8 * e - UP * 12, f, UP, (13, 13, 32), W.BLUE)
        w.plate(c + s * px * 0.8 * e - UP * 32 + f * 11, UP, f, (20, 12, 36), W.BLUE)


def build(w):
    n = 66                                                                   # nothing, with a great deal of trouble taken over it
    for i in range(n):
        g = math.tau * i / n
        o = np.array([math.cos(g) * 0.86, math.sin(g), 0])
        t = W.unit(np.array([-math.sin(g) * 0.86, math.cos(g), 0]))
        out = np.cross(t, Z)
        fat = 78 + 26 * abs(math.cos(g))
        for m in range(10):
            a = math.tau * m / 10
            q = out * math.cos(a) * fat / 78 + Z * math.sin(a)
            p = o * 640 + q * 78 - Z * 60
            if fits(p, 425, 1165):
                w.part = "nought"
                w.plate(p, q, t, (47 * (0.8 + 0.2 * fat / 78), 12, 640 * math.tau / n * 0.92), NOTHING if (m + i // 3) % 4 == 0 or m == 0 else W.BLUE)
    for k in range(1, 10):                                                   # and all of the others, standing round it
        g = -1.28 + 2.56 * (k - 1) / 8
        p = np.array([1010 * math.sin(g) * 0.93, LOW - 0 + 400 * (1 - math.cos(g)) ** 1.0, -760 * math.cos(g)])
        p = p * min(1.0, 1000 / np.linalg.norm(p))
        figure(w, p, k, -Z, X, 38, NUMBER if k % 2 else COUNTED)
    for i in range(5):                                                       # sheep, being counted. There is one, and there is two
        g = 2.0 + 0.30 * i
        o = np.array([math.sin(g), 0, -math.cos(g)])
        c = o * 860 + UP * LOW
        t = np.cross(UP, o)
        for q in W.fibonacci(52):
            w.part = "sheep"
            w.plate(c + UP * 104 + t * q[0] * 92 + UP * q[1] * 60 + o * q[2] * 60, t * q[0] + UP * q[1] + o * q[2], W.tangent_pair(t * q[0] + UP * q[1] + o * q[2])[0], (37, 14, 37), W.BLUE if i % 2 else COUNTED)
        for q in W.fibonacci(14):
            w.plate(c + UP * 128 + t * 118 + q * 28, q, W.tangent_pair(q)[0], (22, 11, 22), NUMBER)
        for x in (-46, 46):
            for e in (-1, 1):
                w.plate(c + t * x + o * 28 * e + UP * 26, t, UP, (15, 15, 46), NUMBER)
    man(w, np.array([math.sin(1.78) * 830, LOW, -math.cos(1.78) * 830]), UP, np.array([0.1, 0, 1.0]), NOTHING, 1.4, ((0.9, 0.2), (0.3, 0.4)), part="man")
    for i in range(3):                                                       # and the camels. It was to do with camels
        g = 3.75 + 0.42 * i
        o = np.array([math.sin(g), 0, -math.cos(g)])
        c = o * 850 + UP * LOW
        t = -np.cross(UP, o)
        beast(w, c, UP, t, COUNTED if i % 2 else NUMBER, 1.35, legs=104, neck=(54, 74), ears=18, nose=38, tail=((-10, -20), (-10, -40)), part="camel", head_turn=0.4)
        for x in (-40, 28):
            for q in W.fibonacci(12):
                if q[1] > -0.1:
                    w.part = "camel"
                    w.plate(c + (t * x + UP * 178) * 1.35 + q * np.array([34, 46, 34]), q, W.tangent_pair(q)[0], (32, 13, 32), NOTHING)
    c = np.array([0.0, LOW - 60, -560.0])                                    # the dot
    for m in range(5):
        for i in range(max(1, 7 * m)):
            g = math.tau * i / max(1, 7 * m)
            w.part = "dot"
            w.plate(c + np.array([24 * m * math.cos(g), 0, 24 * m * math.sin(g)]), UP, [math.cos(g), 0, math.sin(g)], (21, 20, 21), NOTHING if m < 4 else W.BLUE)
    for i in range(430):                                                     # sand
        g = i * W.GOLDEN
        r = 930 * math.sqrt((i + 0.5) / 430)
        p = np.array([r * math.sin(g), LOW - 26 + 15 * math.sin(r / 60 + 2 * g), -r * math.cos(g)])
        if fits(p, 480, 1160) and p[2] > -150:
            w.part = "sand"
            w.plate(p, UP + 0.2 * np.array([math.sin(g), 0, math.cos(g)]), X, (27, 11, 66), W.BLUE if i % 4 else COUNTED)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "number", "dot", "nought", "man", "camel", "sheep", "sand")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1170], [0, -60, 0], 120),
    "row": eye([-660, -260, -960], [160, -540, -560], 100),
    "camels": eye([-300, -120, 1100], [-420, -520, 520], 104),
    "through": eye([300, 200, 1080], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Brassdiver", "membrane": "Pawprints", "cytoplasm": ("Ring", "even"), "sky": "Moonrise"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
