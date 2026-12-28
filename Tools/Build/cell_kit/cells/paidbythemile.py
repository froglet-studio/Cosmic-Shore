"""Two railways being built towards each other from both ends of a country, which have just gone past each other.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "paidbythemile"
SEED = 4111
NAME = "They Are Being Paid by the Mile"
DESCRIPTION = "The two gangs met in 1869, waved, and carried on building side by side in opposite directions, because nobody had told them where to stop."
ORIGIN = {
    "maker": "a country with an ocean at each end",
    "today": "two railways, and one letter that got lost in the post",
    "needs": "somebody to say when to stop",
}
G0 = 456.0
H = W.frame([0.18, 0.95, 0.26], [0.93, -0.06, 0.36])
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
S1, S2 = X, Z
R = 468.0


def at(b, y=0.0, r=1.0):
    return ((S1 * math.cos(b) + S2 * math.sin(b)) * math.cos(y) + UP * math.sin(y)) * r


def seat(b, y=0.0, way=1):
    d = at(b, y)
    f = turned(d, at(b + 0.02 * way, y) - d)
    return d * (R + 5), d, f, np.cross(d, f)


def lat(d):
    return math.asin(max(-1.0, min(1.0, d @ UP)))


TOP = R + 158
HALF = 0.105
END = 1.05


def land_at(d):
    b = math.atan2(d @ S2, d @ S1)
    y = lat(d)
    near = math.exp(-(y / 0.42) ** 2)
    return R + 62 * (1 + math.sin(3 * b + 1.2)) * near + 78 * abs(math.sin(2.5 * b + 5 * y)) * min(1.0, max(0.0, abs(y) - 0.36) * 2.4) * math.cos(y)


def line(m, b, h=0.0, x=0.0):
    d = at(b, m * HALF + x / R)
    f = at(b + math.pi / 2)
    return d * (TOP + h), d, f, np.cross(d, f)


def cover(m):
    """The one on this side came from the west, and the one on that side came from the east."""
    return (-math.pi + 0.10, END) if m > 0 else (-END, math.pi - 0.10)


def track(w):
    for m in (-1, 1):
        lo, hi = cover(m)
        col = C if m > 0 else A
        n = 112
        for i in range(n):
            b = lo + (hi - lo) * (i + 0.5) / n
            p, d, f, s = line(m, b)
            L = (hi - lo) * TOP / n
            for e in (-1, 1):
                w.part = "rail"
                w.plate(p + s * e * 19, s, f, (11, 8, L * 0.95), col)
            w.part = "sleeper"
            w.plate(p - d * 10, d, s, (17, 9, 76), col if i % 3 else W.BLUE)
            if i % 4 == 1:                                        # and each of them built its own bridge
                g = land_at(at(b, m * HALF))
                if g > TOP - 40:
                    continue
                H = TOP - 18 - g
                k = max(1, round(H / 50))
                for e in (-1, 1):
                    for j in range(k):
                        w.part = "trestle"
                        t = (j + 0.5) / k
                        w.plate(d * (TOP - 18 - H * t) + s * e * (20 + 24 * t * H / 160), W.unit(f), W.unit(d - s * e * 0.15), (11, 11, H / k * 0.95), B)
                for j in range(1, k + 1):
                    w.plate(d * (TOP - 18 - H * (j - 0.3) / k), f, s, (9, 8, 58), B)


def engine(w, m, b, way, k):
    p, d, f, s = line(m, b, 4)
    f = f * way
    s = np.cross(d, f)
    col = C if m > 0 else A
    w.part = "engine"
    for i in range(3):
        for j in range(7):
            g = math.tau * j / 7
            o = d * math.cos(g) + s * math.sin(g)
            w.plate(p + d * 52 + f * (i * 38 - 8) + o * 22, o, f, (19, 7, 36), col if i % 2 == 0 else W.BLUE)
    w.plate(p + d * 52 + f * 88, f, d, (38, 7, 38), B)
    for h in range(3):
        w.plate(p + d * (86 + 19 * h) + f * 72, f, d, ((14, 20, 32)[h], (14, 20, 32)[h], 18), B)
    w.plate(p + d * 92 + f * 28, f, d, (18, 18, 28), C if col is A else A)
    for e in (-1, 1):
        w.plate(p + d * 58 - f * 48 + s * e * 29, s, d, (44, 6, 70), col)
        for i in range(3):
            w.part = "wheel"
            for t in (0, 1):
                g = math.pi / 4 * t
                w.plate(p + d * 17 + f * (i * 36 - 34) + s * e * 25, s, f * math.cos(g) + d * math.sin(g), (30, 7, 30), C if col is A else A)
        w.part = "engine"
        w.plate(p + d * 14 + f * 104 + s * e * 13, W.unit(f + s * e * 0.8 + d * 0.5), W.unit(s * e - f * 0.8), (27, 7, 37), B)
    w.plate(p + d * 97 - f * 48, d, f, (74, 7, 58), W.BLUE)
    for c in range(3):                                            # and a great many more rails
        q = p - f * (126 + 92 * c)
        w.part = "wagon"
        w.plate(q + d * 24, d, f, (52, 9, 82), B if c % 2 else W.BLUE)
        for e in (-1, 1):
            for z in (-1, 1):
                w.plate(q + d * 10 + f * e * 26 + s * z * 23, s, f, (20, 7, 20), W.BLUE)
        for j in range(4):
            w.plate(q + d * (35 + 10 * (j // 2)) + s * (j % 2 - 0.5) * 24, d, f, (11, 8, 78), col)
    for j in range(8):
        w.part = "smoke"
        t = 1.7 * j + k
        w.plate(p + d * (150 + 19 * j) + f * (66 - 23 * j) + s * 9 * math.sin(t), W.unit(d + s * math.sin(t)), f, (20 + 5 * j, 15, 22 + 5 * j), W.BLUE if j % 3 else B)


def gang(w, m):
    lo, hi = cover(m)
    end, way = (hi, 1) if m > 0 else (lo, -1)
    col = C if m > 0 else A
    engine(w, m, end - way * 0.28, way, m)
    for k in range(5):                                            # six men to a rail, and one to shout
        b = end + way * (0.035 + 0.032 * k)
        p, d, f, s = line(m, b)
        g = d * (land_at(d) + 2)
        for e in (-1, 1):
            w.part = "man"
            person(w, g + s * e * 34, d, f * way, (col, B)[k % 2], W.BLUE if k % 2 else B, (0.8, 0.8), 0.76)
    p, d, f, s = line(m, end + way * 0.10)
    w.part = "rail"
    for e in (-1, 1):
        for i in range(3):
            w.plate(d * (land_at(d) + 40) + s * e * 19 + f * (i - 1) * 58, s, f, (10, 8, 55), col)
    for k in range(6):
        p, d, f, s = line(m, end - way * (0.02 + 0.033 * k), 1)
        w.part = "man"
        x = 42 if k % 2 else -42
        w.plate(p + s * x * 0.9 - d * 10, d, f, (27, 7, 40), W.BLUE)
        person(w, p + s * x - d * 5, d, -s * np.sign(x), (B, col)[k % 2], W.BLUE, (2.9, 2.9) if k % 3 else (1.0, 1.0), 0.70)
        if k % 3:
            w.part = "hammer"
            w.plate(p + s * x + d * 80, f, W.unit(d + s * 0.5), (6, 6, 58), W.BLUE)
            w.plate(p + s * x + d * 105 + s * 12, f, s, (13, 13, 27), C if col is A else A)
    w.part = "man"                                                # waving to the others. It would be rude not to
    p, d, f, s = line(m, end - way * 0.95, 78)
    person(w, line(m, end - way * 0.62, 2)[0] + line(m, 0)[3] * 0, line(m, end - way * 0.62)[1], -line(m, 0)[3] * m if False else turned(line(m, end - way * 0.62)[1], UP * -m), B, C, (2.8, 0.5), 0.95)


def country(w):
    for m in (-1, 1):
        gang(w, m)
        lo, hi = cover(m)
        engine(w, m, (lo if m > 0 else hi) + (0.95 if m > 0 else -0.95), 1 if m > 0 else -1, 3 + m)
    for k in range(44):
        b = math.tau * ((k * 0.618) % 1.0)
        y = (0.42 + 0.62 * ((k * 0.377) % 1.0)) * (1 if k % 2 else -1)
        d = at(b, y)
        f = turned(d, UP * math.sin(k) + at(b + 1.6))
        s = np.cross(d, f)
        c = d * (land_at(d) - 2)
        if k % 3:                                                 # these were here first
            K = 1.0 + 0.25 * math.sin(3 * k)
            w.part = "bison"
            w.plate(c + d * 42 * K + f * 16 * K, d, f, (38 * K, 46 * K, 44 * K), B)
            w.plate(c + d * 34 * K - f * 24 * K, d, f, (30 * K, 34 * K, 38 * K), B)
            w.plate(c + d * 30 * K + f * 48 * K, W.unit(f - d * 0.4), W.unit(d + f * 0.4), (26 * K, 24 * K, 32 * K), W.BLUE)
            for e in (-1, 1):
                w.plate(c + d * 46 * K + f * 48 * K + s * e * 17 * K, f, W.unit(d + s * e * 0.7), (6 * K, 6 * K, 17 * K), C)
                for z in (-1, 1):
                    w.plate(c + d * 9 * K + f * z * 26 * K + s * e * 10 * K, s, d, (9 * K, 9 * K, 20 * K), W.BLUE)
        else:
            w.part = "tent"
            col = (W.BLUE, C, A)[k % 9 // 3]
            for j in range(6):
                g = math.tau * j / 6
                o = f * math.cos(g) + s * math.sin(g)
                w.plate(c + o * 27 + d * 40, W.unit(o + d * 0.42), W.unit(d - o * 0.42), (21, 6, 78), col if j % 2 else W.BLUE)

    def paint(d, i, h):
        y = abs(lat(d))
        z = land_at(d) - R
        if y < 0.30:
            return ("plain", W.BLUE if z > 40 else A, y > 0.2 and (i + h) % 4 == 0, 0)
        return ("plain", (W.BLUE, B, W.BLUE, A)[int(z / 24) % 4], (i + 2 * h) % 4 == 0, 0)
    ground(w, lambda d: land_at(d) - 4, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    country(w)
    track(w)
    core(w)
    air.fill(w, "post", "train", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "hammer", "man", "wheel", "engine", "wagon", "smoke", "rail", "sleeper", "bison", "trestle", "tent", "plain", "core")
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
    "whole": look(at(0.0, 0.50, 1140), at(0.0, 0.0, 560), 104, at(math.pi / 2)),
    "west": look(at(END + 0.42, 0.10, 660), at(END - 0.12, 0.08, 640), 104, at(END)),
    "under": look(at(0.55, 0.19, TOP - 30), at(-0.25, 0.0, TOP - 40), 104, at(0.0)),
    "pass": look(at(0.62, 0.0, 730), at(0.05, 0.0, 640), 104, at(0.3)),
    "bison": look(at(2.0, 0.55, 640), at(2.25, 0.05, 640), 104, at(2.1)),
    "far": look(at(2.6, -0.8, 1140), at(2.6, 0.0, 540), 104, UP),
}
PARTS = {"nucleus": "Signposts", "membrane": "Signals", "cytoplasm": ("Trainset", "streams"), "sky": "Tenpaces"}
FLORA = [
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "SeaHolly", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("HorseshoeCrab", "Space", 4), ("Haliclystus", "Time", 4), ("Physalia", "Mass", 4), ("BoxJelly", "Charge", 4), ("Mola", "Space", 2))]
HIVES = []
