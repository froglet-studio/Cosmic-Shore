"""It has been in fourteen times, and it is nearly fat enough.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "dipitagain"
SEED = 2958
NAME = "You Must Not Hurry It"
DESCRIPTION = "You start off with just a bit of string. And you put it in, and you take it out, and it looks like a bit of string. And you hang it up, and you do the next one, and by the time that you have done them all the first one is cold. So then you put it in again. It is only a tiny bit each time. It is like when you grow. And they hang in rows, all in twos over a stick, by the string, like socks, and they get rounder at the bottom than they are at the top, so you have to cut that off. If you leave it in too long then it all comes off again and you are back to the string. My gran says that is what happens if you hurry. There were bees in it, at the start."
SUBJECT = "Dipping candles by hand: wicks dipped again and again in a vat of melted beeswax, hung in pairs on rods on a turning rack, layers building up"
ORIGIN = {
    "maker": "my gran, and before that some bees",
    "today": "it has been round fourteen times, and the first ones are nearly done",
    "needs": "you not to hurry it",
}
VAT, WOODEN, WAX = W.TEAMS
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


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)

ARMS = 9


def candle(w, top, fat, long, part="candle"):
    """One, hanging by its string. It is rounder at the bottom than it is at the top."""
    for i in range(3):
        fill(w, top - UP * (11 + 22.0 * i), X, UP, (8, 8, 20), W.BLUE, "string", 455, 1160)
    n = max(4, round(math.tau * fat / 26))
    m = round(long / 44)
    for k in range(m):
        t = (k + 0.5) / m
        r = fat * (0.62 + 0.42 * t)
        for i in range(n):
            g = math.tau * (i + 0.5 * (k % 2)) / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            fill(w, top - UP * (66 + long * t) + o * r, o + UP * 0.1, UP, (math.tau * r / n * 0.9, 13, long / m * 0.92), WAX, part, 455, 1160)
    fill(w, top - UP * (66 + long + 9), UP, X, (fat * 1.15, 14, fat * 1.15), WAX, part, 455, 1160)


def build(w):
    for k in range(ARMS):                                                    # the wheel that they hang on. Each arm has been in once more than the next
        g = math.tau * k / ARMS - math.pi / 2
        o, t = np.array([math.cos(g), 0, math.sin(g)]), np.array([-math.sin(g), 0, math.cos(g)])
        dip = 0.0 if k else 175.0                                            # that one is in
        for i in range(13):
            r = 60 + 60.0 * i
            fill(w, o * r + UP * (640 - dip * (r / 780) ** 2), t, o, (34, 26, 55), WOODEN if i % 6 else W.BLUE, "arm", 455, 1160)
        fat = 12 + 4.6 * ((-k) % ARMS)
        for j, r in enumerate((600.0, 830.0)):
            wide = 104 + 26 * j
            m = 2 * round(wide / 44) + 1
            base = 640 - dip * (r / 780) ** 2 - 30
            for i in range(m):
                fill(w, o * r + t * (2 * wide * (i + 0.5) / m - wide) + UP * base, UP, t, (15, 15, 2 * wide / m * 0.9), VAT, "stick", 455, 1160)
            for e in (-1, 1):
                candle(w, o * r + t * e * wide * 0.62 + UP * (base - 8), fat, 390 - 60 * j)
    for r in (330.0, 905.0):
        n = round(math.tau * r / 62)
        for i in range(n):
            g = math.tau * i / n
            if r > 800 and abs(math.remainder(g + math.pi / 2, math.tau)) < 0.26:
                continue
            o = np.array([math.cos(g), 0, math.sin(g)])
            fill(w, o * r + UP * 676, UP, np.cross(o, UP), (40, 19, math.tau * r / n * 0.9), WOODEN, "rim", 455, 1160)
    for m in range(7):
        ring(w, UP * (690.0 + 46 * m), UP, 74 - 5 * m, 10, (18, 41), WOODEN if m % 3 else VAT, "post")
    c = np.array([0.0, -330.0, -740.0])                                       # the pot. It has got to be as deep as a candle
    for m in range(8):
        r = (232, 236, 238, 236, 230, 220, 206, 246)[m]
        y = -46.0 * m if m < 7 else 22.0
        ring(w, c + UP * y, UP, r, round(math.tau * r / 50), (18, 41), VAT if m != 7 else W.BLUE, "pot")
    for i in range(-5, 6):
        for j in range(-5, 6):
            p = np.array([42.0 * i, -10 + 5 * math.sin(i + 2 * j), 42.0 * j])
            if math.hypot(p[0], p[2]) < 212:
                fill(w, c + p, UP + 0.1 * X * math.cos(i + 2 * j), X, (38, 12, 38), WAX, "melted")
    for i in range(26):                                                      # a small fire
        g = i * W.GOLDEN
        r = 40 * math.sqrt(i * 0.9)
        a = c + np.array([r * math.cos(g), -430.0, r * math.sin(g)])
        for m in range(3):
            fill(w, a + UP * (30 + 34.0 * m - 0.10 * r) + X * 8 * math.sin(m + i), np.array([math.cos(g), 0, math.sin(g)]), UP, (30 - 8 * m, 11, 33), WAX if m < 2 else W.BLUE, "fire", 455, 1160)
    for k in range(5):
        g = math.tau * k / 5
        T.limb(w, [c + np.array([190 * math.cos(g), -330, 190 * math.sin(g)]), c + np.array([230 * math.cos(g), -440, 230 * math.sin(g)])], 14, WOODEN, 40)
    gran = np.array([-420.0, -770.0, -640.0])
    man(w, gran, UP, np.array([0.85, 0, -0.25]), VAT, 1.75, ((0.8, 0.5), (0.7, 0.3)), part="gran")
    for m in range(5):
        ring(w, gran + UP * (150 - 34.0 * m), UP, 62 + 15 * m, 15, (13, 32), VAT if m != 4 else W.BLUE, "gran")
    for q in W.fibonacci(16):
        fill(w, gran + UP * 1.75 * 176 + np.array([-36.0, 8, 10]) + q * 26, q, W.tangent_pair(q)[0], (20, 11, 20), W.BLUE, "bun")
    for i in range(-16, 17):                                                 # the kitchen floor
        for j in range(-16, 17):
            x, z = 62.0 * i, 62.0 * j
            fill(w, np.array([x, -806.0, z]), UP, X, (57, 15, 57), WOODEN if (i + j) % 2 else VAT, "floor", 480, 1135)
    c = np.array([0.0, -420.0, 760.0])                                        # and them, at the start of it all. That is where they live
    for m in range(9):
        t = (m + 0.5) / 9
        r = 210 * math.sin(math.pi * (0.16 + 0.80 * (1 - t))) ** 0.75
        for i in range(max(8, round(math.tau * r / 44))):
            g = math.tau * i / max(8, round(math.tau * r / 44)) + 0.1 * m
            o = np.array([math.cos(g), 0, math.sin(g)])
            if m in (1, 2) and o[2] < -0.86:
                continue
            fill(w, c + o * r + UP * (-250 + 45.0 * m), o + UP * (t - 0.4), np.cross(o, UP) + UP * 0.12, (39, 27, 41), WAX, "hive")
    for k in range(14):
        a = c + np.array([330 * math.sin(2.1 * k), 40 + 170 * math.cos(1.7 * k), -130 + 200 * math.cos(2.9 * k)])
        if not fits(a, 500, 1120):
            continue
        d = W.unit(np.array([math.cos(1.3 * k), 0.2, math.sin(1.3 * k)]))
        for i in range(4):
            fill(w, a + d * (22.0 * i - 33), UP, d, (30 - 5 * abs(i - 1), 26 - 4 * abs(i - 1), 19), WAX if i % 2 else WOODEN, "bee")
        for e in (-1, 1):
            fill(w, a + UP * 27 + np.cross(d, UP) * e * 26, UP + np.cross(d, UP) * e * -0.4, np.cross(d, UP), (20, 7, 42), W.BLUE, "bee")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bun", "gran", "string", "candle", "stick", "bee", "arm", "rim", "melted", "pot", "fire", "limb", "hive", "post", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -60, -1172], [0, 20, 0], 116),
    "dip": eye([330, -60, -1100], [-60, -200, -700], 88),
    "along": eye([-860, 120, -620], [300, 260, 200], 100),
    "hive": eye([360, -260, 1060], [-40, -380, 600], 96),
}
PARTS = {"nucleus": "Handsfull", "membrane": "Bakehouse", "cytoplasm": ("Bee", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "PaperLantern", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MuskOx", "Mass", 2), ("MoonMoth", "Time", 4), ("Caligo", "Space", 4), ("Peafowl", "Charge", 4), ("Duskbat", "Mass", 4))]
HIVES = []
