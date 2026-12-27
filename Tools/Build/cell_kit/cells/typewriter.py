"""Inside a typewriter: keys in rows round the core, a basket of type bars, a ribbon on two spools, and paper coming off the roller.

The bars stand in a half circle and one has swung to strike. Every bar is the same bar turned a little further. Lines of type run round
the paper, and loose letters that missed it drift about.
"""
import math

import numpy as np

import detail
import setting
import world as W

KEY = "typewriter"
SEED = 457
NAME = "Carriage Return"
DESCRIPTION = "You are inside a typewriter the size of a town. Skim the rows of keys, climb the fan of type bars to where one is striking, and ride the ribbon from spool to spool."
ORIGIN = {
    "maker": "a colony where each member has one mark to make and all of them share one place to make it",
    "today": "every creature acts for itself and leaves its trail wherever it goes (ECOSYSTEM 41.3.3)",
    "needs": "a shared page, and turns",
}
KEYS, INK, BRASS = W.JADE, W.RUBY, W.GOLD                        # one colour to a material; steel, paper and rims stay pale
F = W.frame([0.30, 0.86, 0.42], [0.92, -0.14, -0.37])
UP, X, Z = F[:, 1], F[:, 0], F[:, 2]


def at(lat, lon, r=1.0):
    return (UP * math.sin(lat) + (X * math.cos(lon) + Z * math.sin(lon)) * math.cos(lat)) * r


def keys(w):
    """Five rows of round keys right round the ball, each on its own lever, a few pressed down."""
    rng = np.random.default_rng(SEED)
    for j, lat in enumerate((-1.02, -0.72, -0.42, -0.12, 0.18)):
        n = round(math.tau * math.cos(lat) * 520 / 84)
        for k in range(n):
            lon = math.tau * (k + 0.5 * (j % 2)) / n
            d = at(lat, lon)
            down = rng.random() < 0.10
            r = 494 + 9 * j - (22 if down else 0)
            east = W.unit(np.cross(UP, d))
            north = np.cross(d, east)
            tilt = W.unit(d + north * 0.18)
            w.part = "key"
            for q, long in ((-1, 38), (0, 52), (1, 38)):         # the cap: three bars that fill its round rim
                w.plate(d * r + W.unit(np.cross(tilt, east)) * q * 17.5, tilt, east, (16.5, 7, long), INK if down else KEYS)
            m = 9
            a, b = W.tangent_pair(tilt)
            for g in range(m):
                e = math.tau * g / m
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(d * r + o * 32, o, np.cross(tilt, o), (13, 6, math.tau * 32 / m * 0.88), W.BLUE)
            w.part = "lever"
            w.plate(d * ((r + 446) / 2 - 3), east, d, (10, 7, r - 460), W.BLUE)
            if (k + 2 * j) % 9 == 0:
                w.sow(W.unit(d + north * 0.085 + east * 0.02) * 455, d, (W.BED, W.CLIMB, W.WATER)[j % 3])


def casing(w):
    """The body under the keys: plates between the rows, with a slot left along each row for its levers."""
    w.part = "casing"
    for j in range(18):
        lat = -1.395 + 0.15 * j                             # rows of keys lie midway between two of these
        n = max(5, round(math.tau * math.cos(lat) * 450 / 74))
        for k in range(n):
            d = at(lat, math.tau * (k + 0.5 * (j // 2 % 2)) / n)
            w.plate(d * 450, d, np.cross(UP, d), (56, 6, math.tau * math.cos(lat) * 450 / n * 0.94), W.BLUE)


HUB = UP * 640
R_IN, R_OUT = 96.0, 400.0


def bars(w):
    """The basket: a half circle of long bars leaning out, each with a head of type; the middle one is up and striking."""
    n = 27
    for k in range(n):
        e = math.pi * (0.06 + 0.88 * k / (n - 1))
        o = X * math.cos(e) - Z * math.sin(e)
        side = np.cross(UP, o)
        strike = k in (13,)
        half = k in (8, 19)
        lean = 1.38 if strike else 0.92 if half else 0.20 + 0.05 * math.sin(3 * e)
        way = W.unit(o * math.cos(lean) + UP * math.sin(lean))
        if strike or half:
            way = W.unit(o * math.cos(lean) + UP * math.sin(lean))
        foot = HUB + o * R_IN
        L = 330
        team = W.BLUE if strike else INK
        nn = np.cross(side, way)
        w.part = "bar"
        for q in range(6):
            bow = 16 * math.sin(math.pi * (q + 0.5) / 6)
            w.plate(foot + way * L * (q + 0.5) / 6 + nn * bow, side, way, (22 - 1.6 * q, 8, L / 6 * 0.95), team)
        w.part = "type"
        head = foot + way * (L + 14)
        for s in (-1, 1):
            w.plate(head + nn * s * 14, nn, way, (24, 14, 25), INK if strike else W.BLUE)
        w.plate(foot - o * 14, side, UP, (20, 6, 40), BRASS)
        if k % 6 == 0:
            w.sow(head + way * 20, way, W.BASKET)
    w.part = "segment"
    for q, r in enumerate((62, 82)):
        m = 15
        for g in range(m):
            e = math.pi * (g + 0.5) / m
            o = X * math.cos(e) - Z * math.sin(e)
            w.plate(HUB - UP * (34 + 16 * q) + o * r, UP, np.cross(UP, o), (18, 10, math.pi * r / m * 0.92), W.BLUE if q else BRASS)


AXLE = UP * 870 + Z * 250


def roller(w):
    """The platen on its rails, hollow from end to end, and the paper curling up off it with lines of type."""
    R, half = 92, 430
    m = 14
    w.part = "platen"
    for j in range(16):
        x = -half + 2 * half * (j + 0.5) / 16
        for g in range(m):
            e = math.tau * (g + 0.5) / m
            o = UP * math.cos(e) + Z * math.sin(e)
            c = AXLE + X * x + o * R
            if np.linalg.norm(c) < 1160:
                w.plate(c, o, X, (2 * R * math.tan(math.pi / m) * 0.94, 7, 2 * half / 16 * 0.94), KEYS if j not in (0, 15) else BRASS)
    for s in (-1, 1):                                            # knobs
        for g in range(12):
            e = math.tau * (g + 0.5) / 12
            o = UP * math.cos(e) + Z * math.sin(e)
            c = AXLE + X * s * (half + 38) + o * 62
            if np.linalg.norm(c) < 1165:
                w.plate(c, o, X, (29, 10, 44), BRASS if g % 2 else W.BLUE)
    rng = np.random.default_rng(SEED + 2)
    path = [(R + 7, -0.9 + 0.30 * q) for q in range(9)]          # round the roller, then away behind it
    pts = [AXLE + (UP * math.cos(e) + Z * math.sin(e)) * r for r, e in path]
    way = W.unit(pts[-1] - pts[-2])
    for q in range(14):
        way = W.unit(way + UP * -0.02 + Z * -0.17)
        pts.append(pts[-1] + way * 33)
    for q in range(len(pts) - 1):
        c, l = (pts[q] + pts[q + 1]) / 2, pts[q + 1] - pts[q]
        nn = W.unit(np.cross(X, l))
        for j in range(12):
            x = -330 + 60 * (j + 0.5) - 30 + 30
            p = c + X * x
            if not 452 < np.linalg.norm(p) < 1150:
                continue
            w.part = "paper"
            w.plate(p, nn, X, (np.linalg.norm(l) * 0.90, 4, 57), W.BLUE)
            w.part = "print"
            if q % 2 == 0 and q > 2 and 0 < j < 11:
                y = -24
                while y < 20:
                    t = rng.uniform(8, 19)
                    if rng.random() < 0.8:
                        w.plate(p + X * (y + t / 2) - nn * 7, nn, X, (12, 5, t), INK)
                    y += t + 5


def ribbon(w):
    """Two spools and the ribbon between them, in two colours, passing before the paper with a twist at each end."""
    w.part = "spool"
    S = [UP * 700 + X * s * 380 + Z * 30 for s in (-1, 1)]
    for c in S:
        for z in (-26, 26):
            for j, R in enumerate((38, 66, 94)):
                m = round(math.tau * R / 34)
                for g in range(m):
                    e = math.tau * (g + 0.5 * (j % 2)) / m
                    o = X * math.cos(e) + Z * math.sin(e)
                    if j == 1 and g % 4 == 0:
                        continue
                    w.plate(c + UP * z + o * R, UP, np.cross(UP, o), (24, 6, math.tau * R / m * 0.91), BRASS if j == 2 else W.BLUE)
        for j, R in enumerate((50, 62, 74)):
            m = round(math.tau * R / 36)
            for g in range(m):
                e = math.tau * g / m
                o = X * math.cos(e) + Z * math.sin(e)
                w.plate(c + o * R, o, np.cross(UP, o), (38, 4, math.tau * R / m * 0.92), INK)
        w.sow(c + UP * 34 + X * 60, UP, W.LEDGE)
    w.part = "ribbon"
    for lane, tm in ((-10, INK), (10, W.BLUE)):
        pts, nor = [], []
        for q in range(41):
            f = q / 40
            c = S[0] + X * 760 * f + Z * (90 + 45 * math.sin(math.pi * f)) + UP * 150 * math.sin(math.pi * f) ** 2
            g = math.pi * (1 - min(1, f / 0.30)) - math.pi * max(0, (f - 0.70) / 0.30)
            pts.append(c + (UP * math.cos(g) + Z * math.sin(g)) * lane)
            nor.append(Z * math.cos(g) - UP * math.sin(g))
        for q in range(40):
            l = pts[q + 1] - pts[q]
            w.plate((pts[q] + pts[q + 1]) / 2, nor[q], l, (18, 4, np.linalg.norm(l) * 0.94), tm)


def frame(w):
    """The machine's own ribs: arches from pole to pole outside it all, a bell, and a spring."""
    w.part = "frame"
    for k in range(6):
        lon = math.tau * k / 6 + 0.52
        pts = np.array([at(lat, lon, 1090) for lat in np.linspace(-1.35, 0.62, 22)])
        for s in (-1, 1):
            side = W.unit(np.cross(UP, at(0, lon)))
            w.rod(pts + side * s * 24, 17, 9, 58, BRASS, normal=lambda c: c)
        for q in range(1, 21, 2):
            w.plate(pts[q], pts[q], np.cross(UP, at(0, lon)), (11, 6, 34), W.BLUE)
    w.part = "bell"
    c = -UP * 880 + X * 120
    for q in range(6):
        t = 0.25 + 1.30 * q / 6
        R = 130 * math.sin(t)
        m = max(6, round(math.tau * R / 40))
        for g in range(m):
            e = math.tau * (g + 0.5 * (q % 2)) / m
            o = X * math.cos(e) + Z * math.sin(e)
            n = o * math.sin(t) - UP * math.cos(t)
            w.plate(c + n * 130, n, np.cross(UP, o), (130 * 1.30 / 6 * 0.93, 7, math.tau * R / m * 0.93), BRASS if q < 5 else W.BLUE)
    w.rod([c + UP * 90, c - UP * 20], 9, 9, 40, W.BLUE)
    w.part = "spring"
    pts = []
    for q in range(170):
        e = 0.42 * q
        pts.append(-UP * 760 - X * 420 + X * 3.1 * q * 0.9 + Z * (-330) + (UP * math.cos(e) + Z * math.sin(e)) * 46)
    w.rod(np.array([p for p in pts if 460 < np.linalg.norm(p) < 1140]), 8, 8, 24, W.BLUE)


GLYPHS = {"A": ["01110", "10001", "11111", "10001", "10001"], "S": ["11111", "10000", "11111", "00001", "11111"], "E": ["11111", "10000", "11110", "10000", "11111"],
          "H": ["10001", "10001", "11111", "10001", "10001"], "O": ["11111", "10001", "10001", "10001", "11111"], "R": ["11110", "10001", "11110", "10010", "10001"], "C": ["11111", "10000", "10000", "10000", "11111"]}


def letters(w):
    """Letters as big as houses that missed the page."""
    rng = np.random.default_rng(SEED + 4)
    room = detail.Room(w)
    w.part = "letter"
    names, laid = "COSHAREOSHREACHSHOREACES", 0
    for _ in range(4000):
        if laid == len(names):
            break
        c = W.unit(rng.normal(size=3)) * rng.uniform(640, 1040)
        if not room.free(c, 74, 12):
            continue
        n = W.unit(rng.normal(size=3))
        a = W.unit(np.cross(n, rng.normal(size=3)))
        b = np.cross(n, a)
        for i, row in enumerate(GLYPHS[names[laid]]):
            j = 0
            while j < 5:                                         # one plate to each unbroken stroke
                if row[j] == "1":
                    e = j
                    while e < 5 and row[e] == "1":
                        e += 1
                    w.plate(c + a * ((j + e) / 2 - 2.5) * 21 + b * (2 - i) * 21, n, a, (19, 13, (e - j) * 21 - 2), INK)
                    j = e
                else:
                    j += 1
        room.see()
        laid += 1


WHOLE = np.array([math.cos(math.radians(26)) * math.sin(math.radians(30)), math.sin(math.radians(26)), math.cos(math.radians(26)) * math.cos(math.radians(30))])


def pages(w):
    """Everything typed so far, torn off and thrown over a shoulder: sheets turning over in the air, each with its lines on it."""
    e = setting.Empty(w, WHOLE, 380)
    rng = np.random.default_rng(SEED + 9)
    for k, p in enumerate(e.places(48, 92, 225)):
        n = W.unit(W.unit(p) * (1 if k % 3 else -1) + 0.6 * W.unit(rng.normal(size=3)))
        size = min(190, 1.45 * float(e.clear(p)[0]))
        setting.page(w, p, n, W.unit(rng.normal(size=3)), size * 0.78, size * 1.1, INK, bend=0.5 + 0.7 * rng.random(), part="page", seed=k)


def build(w):
    bars(w)
    roller(w)
    ribbon(w)
    keys(w)
    casing(w)
    frame(w)
    pages(w)
    letters(w)


def view(p, t, fov=88, up=None):
    return {"pos": [float(q) for q in p], "target": [float(q) for q in t], "fov": fov, "up": (UP if up is None else up).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "bars": view(UP * 900 - Z * 420 + X * 120, HUB + UP * 60),
    "keys": view(at(-0.35, 0.3, 690), at(-0.30, 0.95, 500), 92, at(-0.35, 0.3)),
    "paper": view(UP * 930 - Z * 120 - X * 330, AXLE + X * 60, 90),
    "ribbon": view(UP * 780 - X * 560 + Z * 260, UP * 800 + X * 40 + Z * 120),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Lostproperty", "cytoplasm": ("Pencil", "layers"), "sky": "Knowsthistune"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Marram", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.45},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BASKET, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 5), ("Silkmoth", "Time", 4), ("Lacewing", "Space", 4), ("Cicada", "Charge", 4))]
HIVES = []
