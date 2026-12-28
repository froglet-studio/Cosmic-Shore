"""Pop-up books left open: every scene is flat card, and stands up only because the pages were opened far enough.

A pop-up is cut-outs one behind another, glued to both pages, so the fold that shuts the book is the same fold that raises the castle.
"""
import math

import numpy as np

import land
import world as W

KEY = "popup"
SEED = 967
NAME = "Once Upon a Page"
DESCRIPTION = "Books as big as houses lie open, and their stories have stood up. There is a castle, a ship in a storm, a wood, a city at night and a whale. Fly in between the layers, where nobody reading can see."
ORIGIN = {
    "maker": "flat growths that lie folded until something opens them",
    "today": "what grows here grows solid, a prism at a time (ECOSYSTEM 9)",
    "needs": "a plant that unfolds all at once",
}
H = W.frame([0.46, 0.36, 0.81], [0.9, -0.4, 0.0])
G0 = 456.0
BOOKS = [W.unit(H @ d) for d in W.fibonacci(8)]
# outlines standing on the page, across it in hundredths of its width, heights in the same measure
CUT = {
    "keep": [(-50, 0), (-50, 44), (-44, 44), (-44, 38), (-40, 38), (-40, 44), (-34, 44), (-34, 30), (-18, 30), (-18, 70), (-22, 70), (-10, 96), (2, 70), (-2, 70), (-2, 34), (16, 34), (16, 58), (12, 58), (22, 80), (32, 58), (28, 58), (28, 30), (38, 30), (38, 40), (44, 40), (44, 34), (50, 34), (50, 0), (9, 0), (9, 12), (0, 20), (-9, 12), (-9, 0)],
    "wall": [(-62, 0), (-62, 24), (-54, 24), (-54, 18), (-46, 18), (-46, 24), (-38, 24), (-38, 18), (-30, 18), (-30, 24), (-20, 24), (-20, 0), (20, 0), (20, 24), (30, 24), (30, 18), (38, 18), (38, 24), (46, 24), (46, 18), (54, 18), (54, 24), (62, 24), (62, 0)],
    "hills": [(-66, 0), (-66, 30), (-46, 52), (-30, 36), (-8, 66), (12, 40), (30, 58), (50, 34), (66, 44), (66, 0)],
    "wave1": [(-64, 0), (-64, 16), (-56, 28), (-44, 30), (-50, 20), (-40, 12), (-28, 24), (-14, 28), (-20, 18), (-8, 10), (6, 24), (18, 27), (12, 17), (24, 10), (38, 25), (50, 28), (45, 18), (56, 12), (64, 20), (64, 0)],
    "wave2": [(-64, 0), (-64, 30), (-50, 44), (-34, 46), (-42, 34), (-26, 24), (-8, 42), (10, 46), (2, 34), (16, 26), (34, 44), (50, 47), (43, 36), (64, 30), (64, 0)],
    "ship": [(-34, 22), (-44, 40), (-30, 38), (-28, 72), (-10, 78), (-8, 38), (-3, 38), (-2, 92), (22, 86), (20, 38), (26, 38), (27, 62), (38, 58), (38, 40), (46, 46), (40, 22)],
    "wood1": [(-66, 0), (-66, 4), (-54, 4), (-62, 22), (-56, 22), (-61, 40), (-48, 66), (-35, 40), (-40, 40), (-34, 22), (-42, 4), (-26, 4), (-33, 18), (-28, 18), (-32, 32), (-21, 52), (-10, 32), (-14, 32), (-9, 18), (-16, 4), (30, 4), (22, 22), (28, 22), (23, 42), (37, 72), (51, 42), (46, 42), (52, 22), (44, 4), (66, 4), (66, 0)],
    "wood2": [(-66, 0), (-66, 40), (-58, 70), (-48, 42), (-40, 60), (-30, 92), (-18, 60), (-22, 60), (-10, 34), (0, 58), (12, 88), (24, 56), (20, 56), (32, 36), (44, 66), (54, 84), (66, 50), (66, 0)],
    "city1": [(-64, 0), (-64, 34), (-50, 34), (-50, 20), (-42, 20), (-42, 48), (-28, 48), (-28, 26), (-12, 26), (-12, 14), (10, 14), (10, 40), (24, 40), (24, 22), (36, 22), (36, 52), (50, 52), (50, 28), (64, 28), (64, 0)],
    "city2": [(-64, 0), (-64, 58), (-52, 58), (-52, 44), (-38, 44), (-38, 78), (-33, 78), (-33, 92), (-29, 92), (-29, 78), (-24, 78), (-24, 50), (-8, 50), (-8, 84), (0, 100), (8, 84), (8, 54), (22, 54), (22, 72), (38, 72), (38, 46), (52, 46), (52, 64), (64, 64), (64, 0)],
    "whale": [(-56, 26), (-50, 48), (-28, 60), (2, 58), (24, 46), (38, 40), (44, 58), (38, 72), (52, 70), (62, 78), (64, 64), (56, 50), (50, 30), (34, 18), (6, 10), (-28, 10), (-48, 16)],
    "spout": [(-18, 0), (-10, 22), (-26, 34), (-40, 26), (-30, 44), (-12, 42), (-3, 30), (5, 46), (24, 48), (34, 32), (20, 38), (8, 24), (2, 0)],
    "dragon": [(-60, 40), (-48, 54), (-52, 64), (-38, 58), (-26, 62), (-20, 46), (-10, 40), (-22, 74), (-2, 96), (4, 72), (22, 90), (24, 62), (42, 66), (22, 38), (34, 28), (50, 32), (58, 48), (66, 44), (60, 20), (40, 12), (22, 14), (20, 0), (10, 0), (10, 12), (-10, 14), (-10, 0), (-20, 0), (-20, 16), (-32, 34), (-44, 34)],
}
# (outline, how far down the page from -1 to 1, how big, lift above the page)
SCENES = [
    [("hills", 0.72, 1.0, 0), ("keep", 0.18, 1.0, 0), ("wall", -0.38, 1.0, 0)],
    [("wave2", 0.66, 1.0, 0), ("ship", 0.18, 1.0, 0), ("wave1", -0.32, 1.05, 0)],
    [("wood2", 0.66, 1.0, 0), ("wood1", 0.10, 1.0, 0), ("wood1", -0.46, 0.72, 0)],
    [("city2", 0.62, 1.0, 0), ("city1", 0.02, 1.0, 0), ("wall", -0.50, 0.8, 0)],
    [("wave2", 0.68, 1.0, 0), ("whale", 0.16, 1.05, 10), ("wave1", -0.36, 1.05, 0)],
    [("hills", 0.72, 1.0, 0), ("dragon", 0.14, 1.1, 0), ("wood1", -0.44, 0.7, 0)],
    [("hills", 0.70, 1.0, 0), ("wood2", 0.22, 0.85, 0), ("keep", -0.34, 0.72, 0)],
    [("city2", 0.62, 1.0, 0), ("ship", 0.08, 0.95, 0), ("wave1", -0.42, 1.0, 0)],
]
WIDE, DEEP = 178.0, 168.0                                         # one page's width, and half its height


def book(w, k):
    d = BOOKS[k]
    a, b = W.tangent_pair(d)
    e = 1.3 * k
    x, y = a * math.cos(e) + b * math.sin(e), b * math.cos(e) - a * math.sin(e)
    team, trim, third = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    fold = d * (G0 + 46)
    open_ = 0.20

    def page(u, v, h=0.0):
        """u across the spread, -1 to 1 with the fold at 0; v down it; h above the paper."""
        g = 1 if u >= 0 else -1
        t = abs(u)
        out = x * g * math.cos(open_) + d * math.sin(open_)
        n = d * math.cos(open_) - x * g * math.sin(open_)
        belly = 20 * math.sin(math.pi * min(1, t) ** 0.6)
        return fold + out * WIDE * t + y * v * DEEP + n * (belly + h), n, out
    for g in (-1, 1):
        for i in range(5):
            for j in range(8):
                u, v = g * (i + 0.5) / 5, (j - 3.5) / 4
                c, n, out = page(u, v)
                w.part = "page"
                w.plate(c, n, out, (DEEP / 4 * 0.95, 6, WIDE / 5 * 0.95), W.BLUE)
                if j < 2 and i:                                  # a few lines of the story, at the foot of the page
                    w.part = "word"
                    for s in (-9, 9):
                        if (i + j + s + k) % 4:
                            w.plate(c + n * 7 + y * s, n, out, (6, 5, 14 + 13 * ((i * 0.618 + j * 0.3) % 1)), team)
        w.part = "leaves"                                        # the rest of the book: more pages below, fanned a little
        for s in range(1, 4):
            for j in range(8):
                c, n, out = page(g * 1.0, (j - 3.5) / 4, -9 * s)
                w.plate(c - out * (12 - 6 * s), n, y, (18, 5, DEEP / 4 * 0.95), W.BLUE if s % 2 else trim)
        w.part = "cover"
        for i in range(5):
            for j in range(9):
                c, n, out = page(g * (i + 0.6) / 4.85, (j - 4) / 4.2, -42)
                w.plate(c, n, out, (DEEP / 4.2 * 0.95, 9, WIDE / 4.85 * 0.95), team)
    for s, (name, v, size, lift) in enumerate(SCENES[k]):
        strips, step = land.slices(CUT[name], 25)
        colour = (third, team, trim)[s]
        L = 2.55 * size
        for (cx, lo, hi) in strips:
            u = cx * L / WIDE
            foot, _, _ = page(max(-0.98, min(0.98, u)), v)
            rise = (foot - fold) @ d
            low = lo * L + lift + (rise + 5 if lo < 1 else 34)
            top = hi * L + lift + 34
            if top - low < 5:
                continue
            m = max(1, round((top - low) / 62))
            for i in range(m):
                w.part = "card"
                w.plate(fold + x * cx * L + y * v * DEEP + d * (low + (top - low) * (i + 0.5) / m), y, d, (step * L * 0.94, 7, (top - low) / m * 0.95), colour)
        w.part = "tab"                                           # folded tabs that hold the card up
        for g in (-1, 1):
            p0, n, _ = page(g * 0.45, v + 0.20, 6)
            w.rod([p0, fold + x * g * 0.45 * WIDE + y * (v * DEEP + 7) + d * 62], 13, 5, 30, W.BLUE, normal=lambda _c: x, fill=0.93)
    if k in (3, 7):                                              # a moon on a wire
        w.part = "moon"
        c = fold + d * 262 + x * 92 + y * 92
        for r in (12, 34):
            m = 5 if r < 20 else 13
            for i in range(m):
                e = math.tau * (i + 0.5) / m
                o = x * math.cos(e) + d * math.sin(e)
                w.plate(c + o * r, y, o, (math.tau * r / m * 0.9, 7, 21), trim)
        w.rod([c - d * 48, fold + y * 92 + x * 60 + d * 30], 5, 5, 40, W.BLUE, normal=lambda _c: y)
    if SCENES[k][1][0] == "whale":
        w.part = "card"
        for (cx, lo, hi) in land.slices(CUT["spout"], 13)[0]:
            w.plate(fold + x * (cx - 20) * 2.2 + y * (SCENES[k][1][1] * DEEP) + d * (210 + (lo + hi) / 2 * 2.0), y, d, (9.5, 7, (hi - lo) * 1.9), third)
    w.part = "ribbon"                                            # the marker, hanging out of the bottom and curling
    pts = [fold - y * (DEEP * 0.9 + 16 * t) + d * (12 + 34 * math.sin(0.55 * t)) + x * 14 * math.sin(0.8 * t) for t in np.linspace(0, 8, 30)]
    w.rod(pts, 21, 5, 26, trim, normal=lambda c: d, fill=0.95)
    c, n, _ = page(0.82, -0.86, 9)
    w.sow(c, n, W.BASKET)


def loose(w):
    """Pages that blew out, each still trying to be a bird, and the letters that fell off them."""
    for k in range(26):
        d = W.unit(W.fibonacci(26)[k] + 0.15 * np.array([math.sin(5 * k), math.cos(3 * k), math.sin(2 * k)]))
        c = d * (860 + 210 * ((k * 0.618) % 1))
        a, b = W.tangent_pair(d)
        f = a * math.cos(k) + b * math.sin(k)
        s = np.cross(d, f)
        w.part = "loose"
        for i in range(-2, 2):                                   # a sheet, bowed like a wing
            for j in range(-1, 2):
                e = (i + 0.5) * 0.42
                o = s * math.sin(e) + d * math.cos(e)
                w.plate(c + (o - d) * 78 + s * 10 * (i + 0.5) + f * j * 37, o, f, (36, 5, 34), W.BLUE if j or i % 2 else W.TEAMS[k % 3])
        w.part = "letter"
        q = c + s * 150 + f * 40
        g = W.unit(d + 0.5 * f)
        u = W.unit(np.cross(s, g))
        t = W.TEAMS[(k + 1) % 3]
        shape = k % 5
        bars = {0: ((-13, 0, 0.42, 58), (13, 0, -0.42, 58), (0, -8, math.pi / 2, 24)), 1: ((-14, 0, 0, 56), (4, 26, math.pi / 2, 30), (2, 0, math.pi / 2, 26), (4, -26, math.pi / 2, 30)),
                2: ((0, 0, 0, 56), (0, 28, math.pi / 2, 46)), 3: ((-15, 0, 0, 56), (15, 0, 0, 56), (0, 0, math.pi / 2, 22)), 4: ((0, 0, 0.6, 62), (0, 0, -0.6, 62))}[shape]
        for px, py, turn, long in bars:
            w.plate(q + s * px * 1.15 + u * py * 1.15, g, u * math.cos(turn) + s * math.sin(turn), (12, 11, long * 1.1), t)


def printed(w):
    """The ground is a page as well: lines of print that run right round, with a bright letter to open each paragraph."""
    for j in range(38):
        la = math.pi * ((j + 0.5) / 38 - 0.5)
        r = math.cos(la) * G0
        n = max(3, round(math.tau * r / 37))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            p = H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)])
            t = H @ np.array([-math.sin(e), math.cos(e), 0.0])
            w.part = "paper"
            w.plate(p * (G0 - 8), p, t, (36, 6, 35), W.BLUE)
            h = (i * 0.618 + j * 0.37) % 1
            if j % 5 != 4 and h > 0.22:
                w.part = "print"
                w.plate(p * (G0 - 1), p, t, (10 if h < 0.93 else 25, 7, 12 + 19 * h), W.TEAMS[(j // 5) % 3])
            if (i * 7 + j * 3) % 43 == 0:
                w.sow(p * G0, p, (W.BED, W.CLIMB, W.WATER)[(i + j) % 3])


def build(w):
    for k in range(len(BOOKS)):
        start = len(w.c)
        book(w, k)
        land.grow(w, start, BOOKS[k] * (G0 + 2), 1.32)
    loose(w)
    printed(w)
    land.first(w, "card", "moon", "word", "page", "cover", "leaves", "ribbon", "tab", "letter", "loose")


def by(k, p, q, r, tr, fov=86):
    d = BOOKS[k]
    a, b = W.tangent_pair(d)
    e = 1.3 * k
    x, y = a * math.cos(e) + b * math.sin(e), b * math.cos(e) - a * math.sin(e)
    return {"pos": (d * r + x * p + y * q).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 900, "distance": 0.95, "centreOrigin": True, "fov": 52},
    "castle": by(0, 130, -480, 840, 660, 84),
    "ship": by(1, -140, -480, 820, 660, 84),
    "dragon": by(5, 150, -490, 840, 670, 84),
    "whale": by(4, 70, -500, 820, 670, 84),
}
PARTS = {"nucleus": "Iris", "membrane": "Bookstacks", "cytoplasm": ("Key", "streams"), "sky": "Moonring"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.6},
    {"species": "Foxglove", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Allium", "element": "Charge", "count": 3, "cap": 6, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Space", 7), ("Beetle", "Mass", 5), ("Crane", "Time", 4), ("Firefly", "Charge", 5), ("Swallow", "Space", 5))]
HIVES = []
