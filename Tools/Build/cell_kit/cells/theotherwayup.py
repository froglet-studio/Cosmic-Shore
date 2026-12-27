"""It is a book, and there is another book under it, and that one is going the other way.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theotherwayup"
SEED = 2926
NAME = "He Only Wanted Something to Write On"
DESCRIPTION = "He was a monk, and he had got to make a prayer book, and there was not any paper. There was only skin, off a goat, and it cost a lot. So he got an old book, that nobody was reading. It was only sums. And he scraped it. He got some milk, or it might have been some orange, and he rubbed it, and he scraped it with a stone, until all of the words had gone. And he cut the pages in half, and he turned them round, and he wrote his prayers going the other way. It was a very good prayer book. It had candle wax on it, and it went mouldy at one end, and somebody painted some saints in it, to make it look dearer. That was eight hundred years. And then somebody looked at it sideways, and he could see something. There was a circle. It was the sums. It was the only one that there was, in all the world. It was the cleverest man that there has ever been, telling his friend how he had done it, and he had never told anybody else. Some of it was behind the saints, where nobody could get at it. So they took it to a place with a machine as big as a football ground, and they shone a light on it that was not a light. And it can see the iron, in the ink. And the words came up, one line at a time. He says, I am writing this down because I think that somebody who is not born yet will want it."
SUBJECT = "Archimedes Palimpsest, The Method of Mechanical Theorems, Johannes Myronas prayer book 1229, Heiberg, X-ray fluorescence at SLAC, erased parchment"
ORIGIN = {
    "maker": "a monk who had not got any paper",
    "today": "it is a very good prayer book",
    "needs": "a light that is not a light",
}
COVER, PRAYER, SUMS = W.TEAMS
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


def page(u, v, h=0.0):
    """A place on the open book. u goes from one edge to the other one with the fold in the middle, and v is up the page."""
    a = abs(u)
    x = u * 830
    y = -640 + 330 * a ** 1.7 + 95 * math.exp(-((a - 0.20) / 0.14) ** 2)
    z = 500 * -v
    p = np.array([x, y + 60 * v, z])
    e = 0.004
    q = lambda b: -640 + 330 * abs(b) ** 1.7 + 95 * math.exp(-((abs(b) - 0.20) / 0.14) ** 2)
    n = W.unit(np.array([-(q(u + e) - q(u - e)) / (2 * e * 830), 1.0, 0.12]))
    return p + n * h, n


def ink(w, pts, wide, dom, part, h, step=30):
    """A line of ink, on the skin."""
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        a, _ = page(u0, v0, h)
        b, n = page(u1, v1, h)
        L = np.linalg.norm(b - a)
        k = max(1, round(L / step))
        for m in range(k):
            t = (m + 0.5) / k
            p, n = page(u0 + (u1 - u0) * t, v0 + (v1 - v0) * t, h)
            if fits(p, 460, 1165):
                w.part = part
                w.plate(p, n, b - a, (wide, 8, L / k * 0.9), dom)


def build(w):
    for i in range(-15, 16):                                                 # there was only skin, off a goat
        for j in range(-8, 9):
            u, v = i / 15.5, j / 8.4
            if i == 0:
                continue
            ragged = abs(j) == 8 and (i * 5) % 7 < 2 or abs(i) == 15 and (j * 3) % 5 == 0       # it went mouldy at one end
            p, n = page(u, v)
            if ragged or not fits(p, 460, 1160):
                continue
            w.part = "skin"
            w.plate(p, n, page(u, v + 0.02)[0] - page(u, v - 0.02)[0], (50, 11, 56), W.BLUE)
    for k in range(3):                                                       # and a cover, with boards in
        for i in range(-15, 16):
            for v in (-1.09, 1.09):
                p, n = page(i / 15.0, v, -30.0 - 26 * k)
                if fits(p, 460, 1165):
                    w.part = "cover"
                    w.plate(p, Z, X * 1.0 + UP * (page(i / 15.0 + 0.01, v)[0] - page(i / 15.0 - 0.01, v)[0])[1] / 16.6, (24, 25, 52), COVER if k == 0 else W.BLUE)
        for j in range(-8, 9):
            for e in (-1, 1):
                p, n = page(e * 1.045, j / 8.0, -30.0 - 26 * k)
                if fits(p, 460, 1165):
                    w.part = "cover"
                    w.plate(p, X * e, Z, (24, 25, 58), COVER if k == 0 else W.BLUE)
    for e in (-1, 1):                                                        # his prayers, going this way
        for r in range(9):
            v = 0.82 - 0.205 * r
            u0, u1 = 0.17, 0.90 - 0.18 * ((r * 0.618) % 1)
            if e < 0 and r < 5:
                u1 = 0.44
            u = u0
            k = r
            while u < u1:                                                    # one word, and then another word
                long = 0.05 + 0.055 * ((k * 0.7549) % 1)
                ink(w, [(e * u if e > 0 else -(u0 + u1) + u, v), ((e * min(u + long, u1)) if e > 0 else -(u0 + u1) + min(u + long, u1), v)], 30, PRAYER if k % 4 else W.BLUE, "prayer", 17)
                u += long + 0.028
                k += 5
    for cu, cv, r in ((0.52, 0.10, 0.36), (-0.50, -0.42, 0.24)):             # there was a circle. It was the sums
        ring = [(cu + r * 0.60 * math.cos(g), cv + r * math.sin(g)) for g in np.linspace(0, math.tau, 25)]
        ink(w, ring, 24, SUMS, "sums", 31)
        for a, b in ((0.4, 2.7), (2.7, 4.6), (4.6, 0.4)):
            ink(w, [(cu + r * 0.60 * math.cos(a), cv + r * math.sin(a)), (cu + r * 0.60 * math.cos(b), cv + r * math.sin(b))], 18, SUMS, "sums", 31)
    spiral = [(-0.24 + 0.014 * 0, -0.0)]
    for c in range(7):                                                       # and the words were going the other way
        u = 0.13 + 0.115 * c
        for e in (-1, 1):
            for m in range(5):
                v0 = -0.95 + 0.40 * m + 0.07 * ((c * 3 + m) % 3)
                if (c * 5 + m * 3 + e) % 4 == 0:
                    ink(w, [(e * u, v0), (e * u, v0 + 0.22)], 15, SUMS, "old words", 29)
    c, n = page(-0.70, 0.45, 14)                                             # somebody painted some saints in it, to make it look dearer
    a = W.unit(page(-0.66, 0.45)[0] - page(-0.74, 0.45)[0])
    b = np.cross(a, n) * (1 if np.cross(a, n)[2] < 0 else -1)
    b = W.unit(np.array([0, 0.12, -1.0]) * -1) * -1
    for x in range(-3, 4):
        for y in range(-4, 5):
            if abs(x) == 3 or abs(y) == 4:
                w.part = "saint"
                w.plate(c + a * 44 * x + Z * -44 * y, n, X, (39, 13, 39), COVER)
    for q in range(12):
        g = math.tau * q / 12
        w.part = "saint"
        w.plate(c + (a * math.cos(g) - Z * math.sin(g)) * 52 - Z * 74 + n * 8, n, -a * math.sin(g) - Z * math.cos(g), (13, 12, 25), SUMS)
    for m in range(9):
        r = 26 * math.sqrt((m + 0.5) / 9)
        g = m * W.GOLDEN
        w.plate(c + (a * math.cos(g) - Z * math.sin(g)) * r - Z * 74 + n * 8, n, a, (18, 11, 18), W.BLUE)
    for y in range(4):
        for x in range(-1 - (y > 1), 2 + (y > 1)):
            w.plate(c + a * 26 * x + Z * (4 + 34 * y) + n * 8, n, a, (24, 12, 31), PRAYER if x % 2 == 0 else COVER)
    p, n = page(0.33, -0.72, 16)                                             # and he scraped it with a stone
    man(w, p, W.unit(n + UP), np.array([0.7, 0, 0.6]), PRAYER, 1.75, ((0.9, -0.45), (0.8, -0.35)), stride=0.3, part="monk")
    q, n = page(0.49, -0.55, 40)
    w.part = "stone"
    for d in W.fibonacci(18):
        w.plate(q + d * np.array([42, 24, 30]), d, W.tangent_pair(d)[0], (26, 11, 26), COVER)
    for m in range(26):                                                      # curls of it, where all of the words have gone
        t = (m * 0.618) % 1
        s, n = page(0.42 + 0.30 * t, -0.86 + 0.38 * ((m * 0.7549) % 1), 26)
        w.part = "scrapings"
        w.plate(s, n + X * math.sin(m), [math.cos(2.4 * m), 0.4, math.sin(2.4 * m)], (13, 6, 31), PRAYER if m % 4 == 0 else W.BLUE)
    c, n = page(-0.90, -0.62, 0)                                             # a candle, that has dripped on it
    c = c + UP * 10
    for m in range(6):
        for i in range(8):
            g = math.tau * i / 8
            o = np.array([math.cos(g), 0, math.sin(g)])
            pp = c + UP * (24 + 40 * m) + o * (34 + 7 * (m == 0))
            if fits(pp, 440, 1165):
                w.part = "candle"
                w.plate(pp, o, UP, (25, 11, 36), W.BLUE if (i + m) % 3 else COVER)
    for m in range(5):
        w.part = "flame"
        w.plate(c + UP * (268 + 19 * m), Z, UP, (32 - 6 * m, 32 - 6 * m, 17), SUMS)
    src = np.array([560.0, 800.0, 330.0])                                    # a light that was not a light
    end, _ = page(0.52, 0.10, 40)
    for i in range(26):
        g = i * W.GOLDEN
        r = math.sqrt((i + 0.5) / 26)
        for m in range(7):
            t = (m + 0.5) / 7
            p = src + (end - src) * t + np.array([math.cos(g), 0, math.sin(g)]) * r * (20 + 150 * t)
            if (i + m) % 2 and fits(p, 470, 1165):
                w.part = "ray"
                w.plate(p, W.tangent_pair(W.unit(end - src))[0], end - src, (7, 7, 62), SUMS if i % 2 else W.BLUE)
    for q in W.fibonacci(60):
        p = src + q * 74
        if fits(p, 440, 1165):
            w.part = "machine"
            w.plate(p, q, W.tangent_pair(q)[0], (31, 13, 31), COVER if q[1] > 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "monk", "stone", "saint", "candle", "flame", "machine", "sums", "old words", "prayer", "cover", "skin", "scrapings", "ray")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 160, -1168], [0, -160, 0], 122),
    "page": eye([360, 120, -900], [420, -520, 0], 100),
    "saint": eye([-860, 200, -640], [-520, -480, 0], 96),
    "above": eye([60, 1100, -360], [0, -300, 0], 106),
}
PARTS = {"nucleus": "Torchlady", "membrane": "Comicpage", "cytoplasm": ("Reading", "even"), "sky": "Nave"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
