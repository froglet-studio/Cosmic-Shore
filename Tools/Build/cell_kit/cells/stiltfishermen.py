"""Fishermen each sitting on a pole in the surf.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "stiltfishermen"
SEED = 3968
NAME = "He Has Had That Pole Since His Father"
DESCRIPTION = "Men perched on single poles in the breaking waves with rods, and one new pole with nobody on it."
ORIGIN = {
    "maker": "a grandfather, and a pole",
    "today": "a very small seat with a very good view",
    "needs": "a bite, about now",
}
G0 = 456.0
H = W.frame([0.96, 0.21, 0.18], [-0.24, 0.95, 0.20])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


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


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


SEATS = 34


def swell(d):
    """Where the sea is up. It comes from over there, in rows, and it never comes on its own."""
    return 9.5 * math.acos(max(-1, min(1, float(d @ Z)))) + 0.5 * math.sin(3 * math.atan2(d @ Y, d @ X))


def rise(d):
    return 474 + 17 * math.sin(swell(d))


def seats():
    """Two long rows of them, and they are all facing the wrong way for the sunset."""
    out = []
    for k in range(SEATS):
        a = math.tau * k / SEATS * 0.93 + 0.2
        q = 1.18 + 0.20 * (k % 2) + 0.05 * math.sin(3 * k)
        out.append(W.unit((X * math.cos(a) + Y * math.sin(a)) * math.sin(q) + Z * math.cos(q)))
    return out


def poles(w):
    for k, d in enumerate(seats()):
        g = turned(d, np.cross(Z, d))
        out = W.unit(np.cross(d, g))
        f = -out if out @ Z > 0 else out
        c = d * 462
        H = 205 + 34 * math.sin(2.4 * k)
        lean = W.unit(d + g * 0.10 * math.sin(3 * k) - f * 0.06)
        w.part = "pole"
        bar(w, c, c + lean * H, 5, 13, B, C)
        s = c + lean * (H - 62)
        w.plate(s + d * 4, d, g, (24, 9, 96), C)
        w.part = "brace"
        bar(w, s + g * 36, c + lean * (H - 118), 2, 7, B)
        if k == 13:
            continue
        w.part = "people"
        person(w, s + d * 11 + f * 7, W.unit(d + f * 0.10), turned(W.unit(d + f * 0.10), f), (C, A, B)[k % 3], (A, C, C)[k % 3], ((1.5, 0.5), (1.6, 0.4), (1.4, 1.4))[k % 3], 0.86)
        tip = s + d * 172 + f * 178 + g * 14
        w.part = "rod"
        bar(w, s + d * 76 + f * 30 + g * 10, tip, 5, 6, A, W.BLUE)
        q = W.unit(tip + f * 26)
        w.part = "line"
        bar(w, tip, q * (rise(q) + 16), 5, 3.5, W.BLUE)
        w.part = "float"
        w.plate(q * (rise(q) + 20), d, f, (15, 19, 15), C)
        if k % 7 == 3:                                            # there
            w.part = "fish"
            for i in range(4):
                w.plate(q * (rise(q) + 52 + 21 * i), f, d, ((12, 25, 23, 9)[i], 12, 19), A)
            w.plate(q * (rise(q) + 32), f, d, (32, 6, 14), A)


def empty(w):
    """That one is new. It is for his grandson, who has gone to be an accountant."""
    d = seats()[13]
    g = turned(d, np.cross(Z, d))
    c = d * 462 + d * 262
    for i in range(3):
        w.part = "ribbon"
        w.plate(c + g * (20 + 17 * i) - d * 9 * i, W.unit(d + g * 0.4), g, (22, 5, 24), A)
    for i, e in enumerate((0.9, 0.0, -0.9)):
        o = W.unit(g * math.sin(e) + d * math.cos(e))
        w.plate(c + o * 26, np.cross(o, W.unit(np.cross(d, g))), o, (20, 6, 34), C)


def breakers(w):
    """The top of each one falls over, all along."""
    for m in range(4):
        th = (math.tau * m + 0.95) / 9.5 + 0.20
        n = max(10, round(math.tau * 500 * math.sin(th) / 50))
        for i in range(n):
            a = math.tau * i / n
            q = th - 0.5 * math.sin(3 * a) / 9.5
            o = X * math.cos(a) + Y * math.sin(a)
            d = W.unit(o * math.sin(q) + Z * math.cos(q))
            out = W.unit(o * math.cos(q) - Z * math.sin(q))
            s = np.cross(d, out)
            if math.sin(5 * a + m) < -0.55:
                continue
            for j, (x, y, t) in enumerate(((-12, 30, 0.35), (10, 45, 1.0), (32, 42, 1.9), (42, 22, 2.8))):
                w.part = "breaker"
                v = W.unit(out * math.cos(t - 0.9) - d * math.sin(t - 0.9))
                w.plate(d * (472 + y) + out * x, W.unit(np.cross(v, s)), s, (25, 7, 46), W.BLUE if j > 1 else A)
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            q = th - 0.5 * math.sin(3 * a) / 9.5 + 0.13
            o = X * math.cos(a) + Y * math.sin(a)
            d = W.unit(o * math.sin(q) + Z * math.cos(q))
            if i % 2:
                u = W.unit(d + o * 0.5 * math.sin(3 * i))
                w.part = "spray"
                w.plate(d * (512 + 22 * math.sin(2.1 * i)), u, W.tangent_pair(u)[0], (15, 7, 19), W.BLUE)


def beach(w):
    """And everybody's bicycle, and the cat, who has been here since four."""
    for k in range(9):
        a = math.tau * k / 9
        o = X * math.cos(a) + Y * math.sin(a)
        d = W.unit(-Z * 0.88 + o * 0.52)
        f = turned(d, np.cross(d, Z) + o * 0.3)
        g = np.cross(d, f)
        c = d * 482
        if k % 3 == 0:                                            # a palm, which has been leaning on nothing for years
            p = c
            v = d
            for i in range(8):
                v = W.unit(v + f * 0.085)
                w.part = "trunk"
                w.plate(p + v * 17, f - v * (f @ v), v, (17 - i, 17 - i, 33), C if i % 2 else B)
                p = p + v * 34
            for i in range(9):
                e = f * math.cos(math.tau * i / 9) + g * math.sin(math.tau * i / 9)
                w.part = "leaf"
                for j in range(3):
                    r = W.unit(e - v * (0.1 + 0.45 * j))
                    w.plate(p + e * (30 + 44 * j) - v * (3 + 21 * j * j / 1.6), W.unit(v + e * (0.1 + 0.45 * j)), r, (27 - 6 * j, 6, 48), A if i % 2 else B)
            for i in range(3):
                e = f * math.cos(math.tau * i / 3) + g * math.sin(math.tau * i / 3)
                w.part = "nut"
                w.plate(p - v * 16 + e * 17, v, e, (17, 17, 17), C)
        elif k % 3 == 1:
            for s in (-1, 1):
                for i in range(8):
                    e = f * math.cos(math.tau * i / 8) + d * math.sin(math.tau * i / 8)
                    w.part = "bicycle"
                    w.plate(c + f * s * 42 + d * 34 + e * 27, e, np.cross(g, e), (7, 6, 19), W.BLUE)
            for p, q in ((f * -42 + d * 34, f * -12 + d * 76), (f * -12 + d * 76, f * 28 + d * 76), (f * 28 + d * 82, f * 42 + d * 34), (f * -12 + d * 74, f * 2 + d * 34), (f * 2 + d * 34, f * 27 + d * 72)):
                w.part = "bicycle"
                bar(w, c + p, c + q, 2, 6, (A, C, A)[k // 3])
            w.plate(c - f * 14 + d * 88, d, f, (12, 7, 26), B)
        else:
            w.part = "basket"
            for i in range(8):
                e = f * math.cos(math.tau * i / 8) + g * math.sin(math.tau * i / 8)
                for h in range(2):
                    w.plate(c + e * (29 + 5 * h) + d * (12 + 20 * h), W.unit(e - d * 0.2), np.cross(d, e), (18, 6, 22), C if (i + h) % 2 else B)
            for i in range(3):
                w.part = "fish"
                w.plate(c + d * (38 + 6 * i) + g * (-14 + 14 * i), W.unit(g + d * 0.3), W.unit(f + d * 0.4), (15, 11, 54), A)
            if k == 5:
                q = c - f * 78
                w.part = "cat"
                w.plate(q + d * 26, W.unit(f + d * 0.5), W.unit(d - f * 0.5), (29, 27, 50), C)
                w.plate(q + d * 62 + f * 9, f, d, (30, 25, 27), C)
                for s in (-1, 1):
                    w.plate(q + d * 82 + f * 9 + g * s * 10, f, d, (10, 6, 13), B)
                for i in range(3):
                    w.plate(q - f * (24 + 15 * i) + d * (8 + 5 * i), d, f, (9, 8, 16), B if i % 2 else C)
    for i, d in enumerate(W.fibonacci(80)):
        if d @ Z < -0.6:
            if i % 2 == 0 and d @ Z > -0.80:
                w.sow(d * 481, d, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])
        elif d @ Z > 0.72 and i % 2 == 0:
            w.sow(d * (rise(d) + 3), d, (W.BED, W.LEDGE)[i // 2 % 2])


def floor(w):
    def paint(d, i, h):
        if d @ Z < -0.62:
            return ("sand", C if (h // 2) % 2 else W.BLUE, False, 0)
        r = rise(d)
        return ("sea", A if r > 482 else (B if r < 464 else W.BLUE), False, 0)
    ground(w, rise, 42, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    empty(w)
    poles(w)
    beach(w)
    breakers(w)
    floor(w)
    core(w)
    air.fill(w, "fish", "shoal", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "people", "ribbon", "cat", "fish", "float", "line", "rod", "pole", "brace", "bicycle", "basket", "nut", "leaf", "trunk", "breaker", "spray", "sea", "sand", "core")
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




SHOTS = {
    "whole": look(X * 860 + Z * 560 - Y * 380, Y * 0, 106, Z),
    "row": look(seats()[3] * 640 + Z * 190 - Y * 160, seats()[8] * 610, 104, seats()[5]),
    "one": look(seats()[20] * 700 - Z * 250, seats()[20] * 600 + Z * 60, 100, seats()[20]),
    "new": look(seats()[13] * 740 + Z * 230, seats()[13] * 660, 98, seats()[13]),
    "beach": look(-Z * 790 + X * 420 + Y * 160, -Z * 500, 104, X),
    "far": look(Z * 960 - X * 420, Y * 0, 108, X),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Fishofthedayagain", "cytoplasm": ("Quayside", "even"), "sky": "Thatisabigone"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TubeSponge", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tursiops", "Space", 2), ("Chiton", "Mass", 4), ("Hymenocera", "Charge", 4), ("Harlequin", "Time", 4), ("Scallop", "Time", 4))]
HIVES = []
