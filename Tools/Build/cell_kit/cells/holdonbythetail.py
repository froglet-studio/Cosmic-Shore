"""Two buffalo, one plank and one farmer, going through a flooded rice field as fast as the buffalo want.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "holdonbythetail"
SEED = 4255
NAME = "The Buffalo Decide When It Is Over"
DESCRIPTION = "Two buffalo, one plank and one farmer, going through a flooded rice field as fast as the buffalo want. The farmer stands on the plank with bare feet and has hold of both of the tails. There are no reins. If the two of them disagree about which way it is, then it is both, and the farmer does the splits. Nobody has ever won it clean. The one who goes the straightest gets the most money, because a buffalo that goes straight can plough."
ORIGIN = {
    "maker": "a field, before it is ploughed",
    "today": "mud, and one plank",
    "needs": "somebody with bare feet",
}
G0 = 456.0
H = W.frame([0.24, 0.90, 0.36], [0.90, 0.14, 0.40])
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


UP = Y
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def L(t, q, h=0.0):
    # round the world at t, and q of the way over to one side
    return ((UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)) * (R + h)


def along(t):
    return F * math.cos(t) - UP * math.sin(t)


def rise(d):
    q = math.asin(max(-1.0, min(1.0, d @ S)))
    x = min(1.0, max(0.0, (abs(q) - 0.46) / 0.04))
    step = math.floor((abs(q) - 0.46) / 0.17) if abs(q) > 0.46 else 0
    return R - 3 + x * (18 + 27 * max(0, step))


def buffalo(w, c, d, f, k, i, wild=0.0):
    s = np.cross(d, f)

    def at(x, z, h):
        return c + (f * x + s * z + d * h) * k
    w.part = "horn"
    for m in (-1, 1):
        stick(w, at(70, m * 12, 72), at(56, m * 42, 82), 9 * k, 9 * k, C)
        stick(w, at(56, m * 42, 82), at(30, m * 48, 98), 7 * k, 7 * k, C)
    w.part = "buffalo"
    w.plate(at(76, 0, 56), W.unit(d + f * 0.7), W.unit(f - d * 0.7), (25 * k, 21 * k, 40 * k), B)
    for j, x in enumerate((-46, -14, 20, 50)):
        w.plate(at(x, 0, 48 + (3, 6, 8, 10)[j]), d, f, ((40, 46, 46, 34)[j] * k, (38, 45, 46, 36)[j] * k, 31 * k), B if j != 1 else W.BLUE)
    for j, x in enumerate((-46, 40)):
        for m in (-1, 1):
            g = (0.9 if (i + j) % 2 else -0.9) * (1 if m > 0 else 0.4)
            v = W.unit(-d + f * g)
            w.plate(at(x, m * 14, 26) + v * 6 * k, s, v, (13 * k, 13 * k, 34 * k), B)
    stick(w, at(-62, 0, 58), at(-104, 0, 66), 6 * k, 6 * k, A)


def pair(w, t, q, k, i, gap=1.0):
    d = W.unit(L(t, q))
    f = along(t)
    f = turned(d, f)
    s = np.cross(d, f)
    c = d * (R + 1)
    for m in (-1, 1):
        g = turned(d, f + s * m * 0.10 * gap)
        buffalo(w, c + s * m * 36 * gap * k, d, g, k, i + (m > 0), gap)
    w.part = "yoke"
    if gap < 1.3:
        w.plate(c + f * 48 * k + d * 84 * k, d, s, (9 * k, 9 * k, 100 * k), C)
    back = c - f * 138 * k
    w.part = "plank"
    w.plate(back + d * 8 * k, W.unit(d + f * 0.12), s, (26 * k, 7 * k, 92 * k), W.BLUE)
    w.part = "farmer"
    lean = W.unit(d - f * 0.55)
    p = back + d * 14 * k
    for m in (-1, 1):
        stick(w, p + s * m * 26 * k, p + s * m * 8 * k + lean * 44 * k, 11 * k, 11 * k, W.BLUE)
        stick(w, p + s * m * 17 * k + lean * 74 * k, c + s * m * 32 * k - f * 98 * k + d * 66 * k, 8 * k, 8 * k, W.BLUE)
    w.plate(p + lean * 64 * k, W.unit(f + d * 0.55), lean, (36 * k, 20 * k, 42 * k), C)
    w.plate(p + lean * 98 * k, f, d, (19 * k, 19 * k, 20 * k), W.BLUE)
    w.part = "hat"
    hoop(w, p + lean * 112 * k, lean, f, 15 * k, 9, 26 * k, 6 * k, (C,), 0.5)
    w.part = "splash"                                             # as fast as the buffalo want
    for m in (-1, 1):
        for j in range(11):
            x = 60 - 24 * j
            y = 22 + 9 * j
            o = W.unit(s * m * (1.0 - 0.03 * j) + d * (0.5 + 0.06 * j) - f * 0.4)
            root = c + s * m * (62 + 3 * j) * k + f * x * k + d * 8
            for h in range(1 + (j > 3) + (j > 7)):
                w.plate(root + o * (y + 34 * h) * k * 0.9 - d * 5 * h * h, np.cross(o, f), o, (12 * k, 7 * k, 26 * k), A)


def race(w):
    pair(w, 0.0, 0.05, 1.55, 0)
    pair(w, 1.25, -0.20, 1.0, 1)
    pair(w, 1.62, 0.18, 1.0, 0)
    pair(w, 2.65, 0.0, 1.0, 1, 1.9)                               # then it is both
    pair(w, -2.65, -0.18, 1.0, 0)
    pair(w, -1.75, 0.16, 1.0, 1)
    pair(w, -1.15, -0.16, 1.0, 0)


def banks(w):
    for i in range(110):                                          # everybody who has a buffalo, and their mother
        t = math.tau * (i // 2 + 0.3 + 0.4 * (i % 2)) / 55
        m = 1 if i % 2 else -1
        d = W.unit(L(t, m * 0.56))
        k = 0.8 if i % 5 else 0.5
        up = i % 4 == 0
        person(w, d * (rise(d) + 4), d, turned(d, -S * m), (B, W.BLUE, C)[i % 3], C if i % 3 else B, (2.5, 2.5) if up else (0.4, 0.4), k)
    for i in range(34):
        t = math.tau * (i + 0.5) / 34
        m = 1 if i % 2 else -1
        d = W.unit(L(t, m * (0.80 + 0.17 * (i % 3))))
        f = turned(d, -S * m)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if i % 3 == 0:
            w.part = "hut"
            for a in (-1, 1):
                for b in (-1, 1):
                    w.plate(c + f * a * 32 + s * b * 36 + d * 26, f, d, (8, 8, 48), W.BLUE)
                w.plate(c + f * a * 34 + d * 78, f, s, (50, 7, 74), B)
                w.plate(c + s * a * 38 + d * 78, s, f, (50, 7, 58), B)
                w.plate(c + f * a * 26 + d * 126, W.unit(d + f * a * 0.9), s, (76, 8, 108), C)
            w.plate(c + d * 49, d, f, (84, 6, 76), W.BLUE)
        else:
            w.part = "palm"
            for h in range(4):
                w.plate(c + d * (24 + 45 * h) + f * 4 * h * h, s, W.unit(d + f * 0.16 * h), (13, 13, 45), B)
            p = c + d * 186 + f * 34
            for j in range(8):
                g = math.tau * j / 8 + i
                o = f * math.cos(g) + s * math.sin(g)
                for y in range(2):
                    v = W.unit(o + d * (0.35 - 0.9 * y))
                    w.plate(p + o * (22 + 36 * y) + d * (8 - 8 * y), np.cross(v, np.cross(d, o)), v, (21 - 5 * y, 7, 40), A)
    for i in range(24):                                           # flags, so that they know which way it is
        t = math.tau * (i + 0.5) / 24
        for m in (-1, 1):
            d = W.unit(L(t, m * 0.485))
            w.part = "flag"
            w.plate(d * (rise(d) + 46), S, d, (7, 7, 88), W.BLUE)
            w.plate(d * (rise(d) + 76) + along(t) * 22, S, along(t), (30, 6, 38), C if (i + (m > 0)) % 2 else B)


def field(w):
    def paint(d, i, h):
        q = math.asin(max(-1.0, min(1.0, d @ S)))
        if abs(q) < 0.44:
            return ("field", A if h % 2 == 0 else W.BLUE, False, 0)
        if abs(q) < 0.51:
            return ("bund", B, False, 0)
        x = (abs(q) - 0.46) / 0.17
        return ("terrace", C if x % 1 > 0.72 else W.BLUE, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    race(w)
    banks(w)
    field(w)
    core(w)
    air.fill(w, "duck", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "horn", "hat", "farmer", "yoke", "buffalo", "plank", "splash", "flag", "hut", "palm", "bund", "field", "terrace", "man", "core")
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
    "whole": look(S * 620 + UP * 900 + F * 200, UP * 480, 104, UP),
    "front": look(L(0.62, 0.10, 100), L(0.0, 0.04, 90), 104, W.unit(L(0.3, 0))),
    "behind": look(L(-0.70, 0.02, 200), L(0.1, 0.05, 70), 104, W.unit(L(-0.3, 0))),
    "two": look(L(2.05, 0.05, 120), L(1.45, 0.0, 60), 104, W.unit(L(1.7, 0))),
    "splits": look(L(3.15, 0.12, 170), L(2.6, 0.0, 50), 104, W.unit(L(2.9, 0))),
    "far": look(-F * 820 + S * 600 + UP * 340, -F * 160 + UP * 120, 104, UP),
}
PARTS = {"nucleus": "Cattle", "membrane": "Notscared", "cytoplasm": ("Splashing", "streams"), "sky": "Foothills"}
FLORA = [
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Time", 4), ("Shieldbug", "Mass", 4), ("Alucita", "Charge", 4), ("Dynastes", "Space", 4), ("Panorpa", "Mass", 4))]
HIVES = []
