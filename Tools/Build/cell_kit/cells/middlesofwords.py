"""A tunnel through a very long book, and who has been making it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor, limb, loose, line

KEY = "middlesofwords"
SEED = 4339
NAME = "He Only Knows the Middles of Words"
DESCRIPTION = "He got in through the cover. It was a bit dry. Then it was page one, and he liked page one, and he went on. He has been going for nineteen years, in more or less a straight line, and he has eaten the same hole in every page, so that is all that he has read, which is the bit in the middle. He knows that somebody was ERWAR. He knows that there was a OSTLE, on a hill, and that nobody was to go in the ELLA. He cried on page two hundred and ten, and he could not tell you why. He has no idea who did it. He thinks that it is the best book that he has ever had. The core is a full stop. It is not the last one. It is only the end of a sentence, and there is another sentence straight after it. But he has gone right round it, very carefully, on every side, and he has not touched it. He wants to save it for later."
ORIGIN = {
    "maker": "a very long book and a very small appetite",
    "today": "if you only ever get the middle then you have to guess the rest",
    "needs": "rows of huge pages standing one behind another right through the cell, each with a round hole eaten in it a little further along than the last so that you can see down through them all, lines of printing in dark red and green running up to the edge of every hole and stopping in the middle of a word, a red ribbon, a pressed flower between two pages, a coffee ring, a fat gold ringed worm with small round glasses going round and round the middle, crumbs, and one very large round full stop",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
TEAM = {"J": JADE, "R": RUBY, "G": GOLD, "B": W.BLUE}
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def spot(front, x, y, r):
    """A place on the core's face: x to one side and y up, in radians, and the way out from there."""
    side = np.cross(UP, front)
    o = W.unit((front * math.cos(y) + UP * math.sin(y)) * math.cos(x) + side * math.sin(x))
    return o * r, o


def wall(w, team=lambda d: W.BLUE, hole=lambda d: False, rows=40, wide=118):
    w.part = "wall"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not hole(d):
                w.plate(d * (WALL + 12), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), team(d))

FACE = W.unit(Z + UP * 0.06)


def skin(w, team, bump=lambda d: 0.0, count=2600, size=(76, 15, 84), hole=lambda d: d @ Z > 0.80, rough=0.10, seed=1, base=1140):
    """The rock itself, in rough plates."""
    r = np.random.default_rng(seed)
    for d in W.fibonacci(count):
        if not hole(d):
            n = W.unit(d + r.normal(0, rough, 3))
            w.plate(d * (base - bump(d)), n, line(n, 5 * d[0] + 3 * d[1]), size, team(d))


def person(w, foot, up, fwd, coat, legs=W.BLUE, k=1.0, arms=((0.7, -0.5), (0.7, -0.5))):
    """Somebody about ninety tall. arms = (forward, up) of each hand from the shoulder."""
    p, f, u, s = loose(foot, up, fwd)
    for e in (-1, 1):
        limb(w, [p(0, 0, 9 * e * k), p(2 * k, 34 * k, 8 * e * k)], 7 * k, legs, 18 * k)
    limb(w, [p(0, 34 * k, 0), p(0, 68 * k, 0)], 14 * k, coat, 18 * k, lambda t: 1.1 - 0.2 * t)
    ball(w, p(2 * k, 84 * k, 0), 11 * k, up, GOLD if coat != GOLD else RUBY, 13 * k, 6 * k)
    for e, (a, b) in zip((-1, 1), arms):
        limb(w, [p(0, 62 * k, 14 * e * k), p(16 * a * k, (62 + 16 * b) * k, 18 * e * k), p(36 * a * k, (62 + 34 * b) * k, 13 * e * k)], 5 * k, coat, 15 * k)

def courses(w, team, lo=-math.pi / 2, hi=math.pi / 2, base=1126, tall=82, wide=86, thick=16, hole=lambda d: False, bump=lambda d: 0.0):
    """Rock in level courses."""
    rows = max(2, int((hi - lo) * base / tall))
    for i in range(rows):
        la = lo + (hi - lo) * (i + 0.5) / rows
        n = max(4, int(math.tau * math.cos(la) * base / wide))
        for k in range(n):
            d = at(la, math.tau * (k + 0.5 * (i % 2)) / n)
            if d @ Z < 0.80 and not hole(d):
                w.plate(d * (base - bump(d)), d, np.cross(UP, d), (tall * 0.93, thick, wide * 0.93), team(d, i, k))


def on_(a, y, r):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


PAGES = [z for z in np.arange(-990.0, 960.0, 118.0)]


def hole(z):
    """The same hole in every page, a little further along than the last."""
    m = abs(z)
    room = math.sqrt(max(0, 640 ** 2 - m * m)) if m < 640 else 0
    r = max(room, 215 + 60 * math.sin(0.011 * z))
    k = min(1, max(0, (m - 420) / 300))
    if z > 0:
        return r + 170 * k, 60 * k * math.sin(0.008 * z), 0.0
    return r, 170 * k * math.sin(0.0062 * z), 130 * k * math.cos(0.0071 * z)


def pages(w):
    for i, z in enumerate(PAGES):
        R = math.sqrt(max(0, 1088 ** 2 - z * z))
        hr, hx, hy = hole(z)
        n = Z
        step = 92
        w.part = "page"
        for ix in range(-12, 13):
            for iy in range(-12, 13):
                x, y = ix * step, iy * step
                d = math.hypot(x - hx, y - hy)
                if math.hypot(x, y) > R or d < hr + 26:
                    continue
                if (ix * 5 + iy * 3 + i) % 13 == 0:
                    continue
                w.plate(np.array([x, y, z - 13]), n, UP, (86, 7, 86), W.BLUE)
        w.part = "word"                                              # stopping in the middle of a word
        r = np.random.default_rng(40 + i)
        ink = (RUBY, JADE, RUBY, GOLD)[i % 4]
        for iy in range(-9, 10):
            y = iy * 104 + 20
            half = math.sqrt(max(0, R * R - y * y)) - 40
            if half < 90:
                continue
            x = -half
            if r.uniform() < 0.12:
                x += 160
            while x < half:
                L = r.uniform(34, 124)
                a, b = x, min(x + L, half)
                x += L + 27
                gap = hr * hr - (y - hy) ** 2                        # eaten
                if gap > 0:
                    g = math.sqrt(gap) + 9
                    lo, hi = hx - g, hx + g
                    if a >= lo and b <= hi:
                        continue
                    if a < lo < b:
                        b = lo
                    elif a < hi < b:
                        a = hi
                if b - a > 12:
                    w.plate(np.array([(a + b) / 2, y, z]), n, X, (27, 9, b - a), ink if r.uniform() < 0.93 else GOLD)
        w.part = "bite"                                              # and round the edge of it, his teeth
        m = max(9, int(math.tau * hr / 62))
        for k in range(m):
            g = math.tau * k / m
            q = np.array([hx + (hr + 13 + 8 * (k % 2)) * math.cos(g), hy + (hr + 13 + 8 * (k % 2)) * math.sin(g), z - 5])
            if np.linalg.norm(q) < 1100:
                w.plate(q, Z, np.array([-math.sin(g), math.cos(g), 0]), (22, 20, 46), GOLD if i % 2 else JADE)


def stop(w):
    """It is only the end of a sentence."""
    w.part = "ink"
    m = 330
    for i in range(m):
        y = 1 - 2 * (i + 0.5) / m
        g = 2.39996 * i
        d = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        q = math.sin(3.1 * d[0] + 1) + math.sin(3.7 * d[1] - 2 * d[2]) + math.sin(4.3 * d[2] + 2)
        w.plate(d * 494, d, W.tangent_pair(d)[0], (62, 15, 62), RUBY if q > -0.9 else JADE)
    w.part = "bleed"                                                 # where the ink has crept
    for k in range(26):
        a = 2.39996 * k
        d = at(0.9 * math.sin(1.7 * k), a)
        t1, t2 = W.tangent_pair(d)
        o = t1 * math.cos(k) + t2 * math.sin(k)
        w.rod([d * 508, W.unit(d + o * 0.10) * 512, W.unit(d + o * 0.20) * 512], 17, 12, 48, GOLD, normal=d, taper=lambda t: 1.2 - 0.8 * t)


def worm(w):
    """Very carefully, on every side."""
    def p(t):
        a = math.pi * 0.5 + 0.42 + 9.6 * t
        ax = W.unit(np.array([0.30, 0.90, 0.28]))
        e1 = W.unit(np.cross(ax, Z))
        e2 = np.cross(ax, e1)
        d = W.unit(e1 * math.cos(a) + e2 * math.sin(a) + ax * (0.62 - 1.05 * t))
        return d * 572
    q = W.resample([p(t) for t in np.linspace(0, 1, 170)], 39)
    n = len(q) - 1
    w.part = "worm"
    for i in range(n):
        c, f = (q[i] + q[i + 1]) / 2, W.unit(q[i + 1] - q[i])
        w.ring(c, f, (33 if i % 2 else 39) * min(1, 0.4 + 0.09 * (n - i)), 36, 15, 10, GOLD if i % 6 else RUBY)
    h, f = q[0], W.unit(q[0] - q[2])
    u = W.unit(h)
    s = np.cross(u, f)
    ball(w, h + f * 40 + u * 14, 49, u, GOLD, 30, 13)
    w.part = "glasses"
    for e in (-1, 1):
        w.ring(h + f * 88 + s * 25 * e + u * 24, f, 23, 10, 10, 11, JADE)
        w.plate(h + f * 86 + s * 25 * e + u * 24, f, u, (12, 6, 14), RUBY)
        w.rod([h + f * 40 + u * 58 + s * 16 * e, h + f * 62 + u * 92 + s * 30 * e], 8, 8, 32, RUBY, normal=f)
    w.rod([h + f * 82 - u * 12 - s * 18, h + f * 92 - u * 18, h + f * 82 - u * 12 + s * 18], 9, 9, 20, RUBY, normal=f)
    w.part = "crumb"
    r = np.random.default_rng(5)
    for i in range(70):
        d = W.unit(r.normal(0, 1, 3))
        c = d * r.uniform(640, 1000)
        if d @ Z < 0.7:
            w.plate(c, W.unit(r.normal(0, 1, 3)), d, (13, 5, 17), W.BLUE if i % 3 else GOLD)


def extras(w):
    w.part = "ribbon"
    pts = [np.array([-560 + 26 * math.sin(2.2 * t), 900 - 1500 * t, PAGES[13] + 58 + 14 * math.sin(5 * t)]) for t in np.linspace(0, 1, 30)]
    pts = [q for q in pts if np.linalg.norm(q) < 1085]
    w.rod(pts, 46, 9, 58, RUBY, normal=Z)
    w.part = "pressed"                                               # a flower between two pages
    c = np.array([560.0, -300.0, PAGES[13] + 52])
    for k in range(9):
        g = math.tau * k / 9
        o = X * math.cos(g) + UP * math.sin(g)
        w.rod([c + o * 26, c + o * 72, c + o * 112], 38, 8, 42, GOLD if k % 2 else JADE, normal=Z, taper=lambda t: 0.6 + 0.7 * math.sin(math.pi * min(0.95, t + 0.15)))
    w.ring(c + Z * 4, Z, 15, 11, 14, 7, RUBY)
    w.rod([c - UP * 116, c - UP * 200 + X * 20, c - UP * 300 + X * 70], 13, 8, 52, JADE, normal=Z)
    w.part = "coffee"
    for k in range(34):
        g = math.tau * k / 34
        if k % 11:
            q = np.array([500 + 132 * math.cos(g), 430 + 132 * math.sin(g), PAGES[14] + 26])
            if np.linalg.norm(q) < 1090:
                w.plate(q, Z, np.array([-math.sin(g), math.cos(g), 0]), (21, 7, 23), GOLD)


def build(w):
    stop(w)
    worm(w)
    extras(w)
    pages(w)
    w.part = "spine"
    courses(w, lambda d, i, k: W.BLUE, base=1156, tall=122, wide=160)
    w.part = "floor"
    floor(w, FACE, FLOOR, lambda d: None)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.4:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(28):
        d = at((-0.40, 0.42)[k % 2], math.tau * (k + 0.25) / 28)
        if d @ Z < 0.72:
            w.sow(d * 960, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "page", "word", "bite", "ink", "bleed", "worm", "glasses", "crumb", "ribbon", "pressed", "coffee")
    room.open_starts(w)



SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Script", "cytoplasm": ("Schoolroom", "layers"), "sky": "Spiral"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Cholla", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.55},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [
    {"species": "Silverfish", "element": "Mass", "count": 4},
    {"species": "Moth", "element": "Time", "count": 4},
    {"species": "Chelifer", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
]
HIVES = []
