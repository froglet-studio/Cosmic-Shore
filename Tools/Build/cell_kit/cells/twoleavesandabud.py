"""Hills of tea, clipped into long rows that go round every hill like the lines on a thumb, with people picking.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "twoleavesandabud"
SEED = 3750
NAME = "Two Leaves and One That Has Not Made Up Its Mind"
DESCRIPTION = "All of this is hedges. They go round the hills in lines, one below another, and when they come to another hill they join up and go round that as well, so that from up here it looks as if somebody has pressed a thumb on it. If you left one alone it would be a tree. Nobody has ever left one alone. Every nine days they come along the rows with a basket on their backs and take the top off. It is only two leaves, and the one at the end that has not opened and has not made up its mind. The rest is no good. It takes two thousand of those to fill a pot for the office. There is a shed where they dry it, and you can smell it from the other side of the world. Go along the rows. Mind the baskets."
ORIGIN = {
    "maker": "a lot of small hills",
    "today": "rows that never cross, and never go up or down",
    "needs": "somebody who has put the kettle on",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.26], [0.95, -0.16, -0.26])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


PEAKS = [(W.unit(np.asarray(d, float)), 0.30 + 0.09 * math.sin(2.3 * i), 150 + 60 * math.sin(1.7 * i + 1)) for i, d in enumerate(W.fibonacci(13))]
LOW, STEP = 500.0, 19.0


def high(d):
    """How far out the ground is. A row is wherever it is the same."""
    return LOW + sum(h * math.exp(-(math.acos(max(-1, min(1, d @ p))) / a) ** 2) for p, a, h in PEAKS) + 8 * math.sin(3 * (d @ X) + 4 * (d @ Z))


def slope(d):
    x, y = W.tangent_pair(d)
    g = [(high(W.unit(d + e * 0.012)) - high(W.unit(d - e * 0.012))) / 0.024 for e in (x, y)]
    return x * g[0] + y * g[1]


def rows(w):
    """Walk along every line of the same height, laying hedge as you go."""
    done = []
    grid = {}

    def near(p, far):
        c = tuple(np.floor(p / 40).astype(int))
        return any(np.linalg.norm(p - o) < far for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) for o in grid.get((c[0] + i, c[1] + j, c[2] + k), ()))

    def put(p):
        grid.setdefault(tuple(np.floor(p / 40).astype(int)), []).append(p)

    piece = 46.0
    for s, d in enumerate(W.fibonacci(2600)):
        d = W.unit(np.asarray(d, float))
        level = round((high(d) - LOW) / STEP) * STEP + LOW
        for _ in range(6):                                        # on to the line
            g = slope(d)
            m = g @ g
            if m < 260:
                break
            d = W.unit(d + g * max(-0.05, min(0.05, (level - high(d)) / m)))
        if abs(high(d) - level) > 1.5 or near(d * level, 31):
            continue
        new = []
        for sign in (1, -1):
            e = d
            for i in range(90):
                g = slope(e)
                if g @ g < 260:
                    break
                t = W.unit(np.cross(g, e)) * sign
                n = W.unit(e + t * piece / level)
                g = slope(n)
                n = W.unit(n + g * max(-0.03, min(0.03, (level - high(n)) / max(260, g @ g))))
                if near(n * level, 27) or i > 3 and any(np.linalg.norm(n * level - q) < 27 for q in new[:-2]):
                    break
                a, b = e * level, n * level
                new.append((a + b) / 2)
                done.append((a, b, round((level - LOW) / STEP), sign))
                e = n
        for p in new:
            put(p)
    return done


def hedges(w):
    for i, (a, b, h, sign) in enumerate(rows(w)):
        c = (a + b) / 2
        u, f = W.unit(c), W.unit(b - a)
        s = np.cross(u, f)
        L = np.linalg.norm(b - a)
        hue = C if h % 5 == 2 else A if h % 5 in (0, 3) else W.BLUE        # the orange ones are what they are picking today
        w.part = "hedge"
        w.plate(c + u * 14, u, f, (25, 24, L * 0.94), hue)
        if i % 26 == 9:
            w.sow(c + u * 27, u, (W.BED, W.CLIMB, W.LEDGE)[i // 26 % 3])


def earth(w):
    w.part = "earth"
    for i, d in enumerate(W.fibonacci(900)):
        d = np.asarray(d, float)
        g = slope(d)
        r = high(d)
        w.plate(d * (r - 9), W.unit(d - g / r), W.tangent_pair(d)[0], (0.098 * r, 7, 0.098 * r), B if r < 548 else W.BLUE)


def pickers(w):
    for k, d in enumerate(W.fibonacci(34)):
        d = np.asarray(d, float)
        g = slope(d)
        if g @ g < 4000:
            continue
        u = d
        f = W.unit(-g + d * (g @ d))
        c = d * (high(d) + 14)
        s = np.cross(u, f)
        w.part = "people"
        person(w, c, u, f, (C, B, C)[k % 3], (B, C, B)[k % 3], (0.9, 1.1), 0.72)
        w.part = "basket"
        w.plate(c - f * 27 + u * 47, f, u, (30, 21, 40), C)
        w.part = "hat"
        w.plate(c + u * 92, u, f, (46, 7, 46), C)
        w.plate(c + u * 102, u, f, (22, 10, 22), C)


def sheds(w):
    """On the tops, where they dry it, and one with the kettle on."""
    for k in (0, 3, 6, 9, 12):
        u = PEAKS[k][0]
        f = W.unit(np.cross(u, X + Z * 0.4))
        s = np.cross(u, f)
        c = u * (high(u) + 4)
        w.part = "shed"
        for z in (-1, 1):
            for j in (-1, 1):
                w.plate(c + s * z * 40 + f * j * 40 + u * 27, s, f, (54, 9, 76), B)
            w.plate(c + f * z * 82 + u * 27, f, s, (54, 9, 70), W.BLUE)
            for j in (-1, 1):
                w.plate(c + s * z * 26 + f * j * 47 + u * 74, W.unit(u + s * z * 0.8), f, (68, 9, 90), C)
        w.part = "smoke"
        for j in range(9):
            g = j / 8
            w.plate(c + f * 50 + u * (108 + 250 * g) + s * 26 * math.sin(5 * g + k) * g, W.unit(u + s * math.sin(j)), f, (18 + 30 * g, 12, 18 + 26 * g), W.BLUE)


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int((lat + 1.6) * 8) % 3 else (B, 0))


def build(w):
    pickers(w)
    sheds(w)
    hedges(w)
    earth(w)
    core(w)
    air.fill(w, "leaf", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="cup")
    land.first(w, "people", "basket", "hat", "shed", "smoke", "hedge", "earth", "core")
    room.open_starts(w)


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




def up(k, r, side=0.0, on=0.0):
    u = PEAKS[k][0]
    x, y = W.tangent_pair(u)
    return u * r + x * side + y * on


SHOTS = {
    "whole": look(eye(0.6, 860, 640), Y * 0, 108, Y),
    "hill": look(up(6, 860, 330, 60), up(6, 600), 104, PEAKS[6][0]),
    "thumb": look(up(4, 1010, 60, 40), up(4, 560), 100, X),
    "along": look(up(8, 700, 300, 150), up(8, 600, 0, -160), 106, PEAKS[8][0]),
    "shed": look(up(3, 860, 210, 170), up(3, 720), 96, PEAKS[3][0]),
    "valley": look(up(5, 640, 330, -200), up(5, 610, -100, 200), 108, PEAKS[5][0]),
}
PARTS = {"nucleus": "Sheaves", "membrane": "Vineyard", "cytoplasm": ("Brewup", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PixieCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "Maize", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Time", 4), ("Manis", "Charge", 4), ("Styracosaurus", "Space", 2), ("Panda", "Mass", 2), ("Gallus", "Space", 4))]
HIVES = []
