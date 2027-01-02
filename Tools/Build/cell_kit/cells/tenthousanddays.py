"""A palace that one postman built by himself, out of stones that he found on his round.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "tenthousanddays"
SEED = 4140
NAME = "He Tripped Over It"
DESCRIPTION = "He was a postman, and he walked twenty miles a day. One morning he tripped over a stone. It was such a good stone that he put it in his pocket and took it home, and the next day he found a better one. He began to bring a wheelbarrow. It took him thirty-three years, and he did it at night, by a lamp. It has giants, and a waterfall, and palm trees, and a mosque, and a Swiss chalet, because he had seen them on the postcards. He had never been anywhere. Go in under the giants, along the tunnel, and up the stairs to the top."
ORIGIN = {
    "maker": "a postman's garden, at the end of a round of twenty miles",
    "today": "one stone that was too good to leave",
    "needs": "thirty-three years, and a lamp",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.23], [0.91, 0.03, 0.42])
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
B0 = R + 14                                                       # what he built it on


def at3(x, y, z):
    return UP * (B0 + y) + F * x + S * z


def stones(w, a, b, up, out, n, m, col, part, thick=10, skip=()):
    """a wall of the ones he liked. No two are the same size"""
    v = b - a
    L = np.linalg.norm(v)
    t = v / L
    for h in range(m):
        k = n + (h % 2)
        for i in range(k):
            if (i, h) in skip:
                continue
            q = 0.5 + 0.13 * math.sin(3.7 * i + 2.3 * h)
            x = (i + q) / k
            c = a + v * x + up * ((h + 0.5) / m)
            H = np.linalg.norm(up) / m
            w.part = part
            w.plate(c + out * 4 * math.sin(5 * i + 3 * h), W.unit(out + t * 0.12 * math.sin(4 * i + h)), t, (H * 0.88, thick, L / k * 0.80), col[(i * 2 + h) % len(col)])


def giant(w, z, k):
    """there are three of them, and they hold up the front"""
    c = at3(152, 0, z)
    K = 1.0
    for m in (-1, 1):
        for i in range(3):
            w.part = "giant"
            w.plate(c + S * m * 15 + UP * (21 + 41 * i), F, UP, (24, 25, 38), C)
    for i in range(3):
        w.part = "giant"
        w.plate(c + UP * (146 + 37 * i), F, S, (34, 34, 54 + 9 * i), C if i != 1 else B)
    w.plate(c + UP * 262 + F * 4, F, UP, (36, 34, 42), W.BLUE)
    w.plate(c + UP * 262 + F * 25, F, UP, (9, 12, 21), C)
    for m in (-1, 1):
        w.plate(c + UP * 270 + F * 23 + S * m * 11, F, S, (7, 6, 8), A)
        w.plate(c + UP * 199 + S * m * 45, S, UP, (22, 18, 76), C)
        w.plate(c + UP * 142 + S * m * 43 + F * 14, S, W.unit(F * m * (1 if k % 2 else -1) + UP * 0.6), (18, 16, 55), W.BLUE)
    for i in range(5):
        g = math.pi * (i + 0.5) / 5
        w.part = "giant"
        w.plate(c + UP * (287 + 9 * math.sin(g)) + S * 26 * math.cos(g), W.unit(UP + S * math.cos(g)), F, (17, 9, 38), B)


def palace(w):
    LX, LZ = 122.0, 226.0
    # the tunnel goes the whole way through, from end to end
    for y0, H, inset in ((0, 128, 0), (134, 104, 34)):
        x, z = LX - inset, LZ - inset
        for m in (-1, 1):
            stones(w, at3(m * x, y0, -z), at3(m * x, y0, z), UP * H, F * m, 11 if not inset else 9, 4, (W.BLUE, W.BLUE, B, W.BLUE, C), "stone", skip={(i, 1) for i in (2, 5, 8)} | {(i, 2) for i in (2, 5, 8)})
            for n in (-1, 1):
                stones(w, at3(n * 42, y0, m * z), at3(n * x, y0, m * z), UP * H, S * m, 3, 4, (W.BLUE, B, W.BLUE), "stone")
            stones(w, at3(-42, y0 + H * 0.72, m * z), at3(42, y0 + H * 0.72, m * z), UP * H * 0.26, S * m, 3, 1, (C, A), "stone")
        for i in range(9):
            for j in range(4):
                w.part = "floor"
                w.plate(at3((j - 1.5) * x / 2, y0 + H + 3, (i - 4) * z * 2 / 9), UP, S, (x / 2 * 0.93, 7, z * 2 / 9 * 0.93), W.BLUE if (i + j) % 2 else B)
        for i in range(7):                                        # with something on every wall of it
            zz = (i - 3) * z * 2 / 7.6
            for m in (-1, 1):
                w.part = "pillar"
                w.plate(at3(m * 46, y0 + H * 0.45, zz), F, UP, (17, 17, H * 0.82), C if i % 2 else A)
                w.part = "beast"
                for h in range(3):
                    w.plate(at3(m * (76 - inset * 0.5), y0 + 20 + 23 * h, zz + 9 * math.sin(2 * h + i)), F, W.unit(UP + S * 0.8 * (-1) ** h), (15, 14, 28), (A, B, C)[(i + h) % 3])
    for i in range(12):                                           # up the end wall to the top
        w.part = "stair"
        w.plate(at3(-LX - 30, 9 + 11 * i, -200 + 27 * i), UP, S, (46, 11, 29), W.BLUE if i % 2 else C)
    for i in range(10):
        w.part = "stair"
        w.plate(at3(-LX + 14, 143 + 10.4 * i, 168 - 25 * i), UP, S, (34, 10, 27), W.BLUE if i % 2 else C)


def roofs(w):
    """he had seen them all, on postcards"""
    T = 246
    c = at3(10, T, 150)                                           # a mosque
    for h in range(3):
        for j in range(8):
            g = math.tau * j / 8
            o = F * math.cos(g) + S * math.sin(g)
            t = 0.20 + 0.52 * h
            w.part = "dome"
            w.plate(c + UP * (22 + 50 * math.sin(t)) + o * 48 * math.cos(t), W.unit(o * math.cos(t) + UP * math.sin(t)), np.cross(UP, o), (28, 8, math.tau * 48 * math.cos(t) / 8 * 0.86), A)
    for m in (-1, 1):
        for h in range(6):
            for j in range(3):
                g = math.tau * j / 3 + 0.5 * h
                o = F * math.cos(g) + S * math.sin(g)
                w.part = "minaret"
                w.plate(c + F * m * 66 + UP * (18 + 32 * h) + o * 9, o, UP, (17, 6, 30), W.BLUE if h % 2 else C)
        w.plate(c + F * m * 66 + UP * 215, F, UP, (13, 13, 38), A)
    c = at3(0, T, -8)                                             # a chalet
    for m in (-1, 1):
        w.part = "chalet"
        w.plate(c + F * m * 42 + UP * 25, F, S, (47, 8, 80), B)
        w.plate(c + S * m * 42 + UP * 25, S, F, (47, 8, 76), B)
        w.plate(c + S * m * 33 + UP * 62, W.unit(UP + S * m * 0.5), F, (70, 8, 116), C)
        for i in range(3):
            w.plate(c + F * m * 49 + UP * 27 + S * (i - 1) * 22, F, UP, (13, 5, 18), A)
    c = at3(0, T, -146)                                           # and a temple, in steps, with a fig tree out of the top
    for h in range(6):
        r = 62 - 9 * h
        for j in range(4):
            o = (F, S, -F, -S)[j]
            w.part = "temple"
            w.plate(c + o * r + UP * (16 + 31 * h), W.unit(o + UP * 0.25), np.cross(UP, o), (29, 10, r * 1.85), W.BLUE if h % 2 else B)
            w.plate(c + o * (r + 9) + UP * (31 + 31 * h), UP, np.cross(UP, o), (13, 6, 15), C)
    for j in range(7):
        g = math.tau * j / 7
        o = F * math.cos(g) + S * math.sin(g)
        w.part = "palm"
        w.plate(c + UP * 214 + o * 28, W.unit(UP + o * 0.5), W.unit(o - UP * 0.5), (15, 6, 50), A)
    for m in (-1, 1):                                             # stone palms, at the corners
        for n in (-1, 1):
            c = at3(m * 158, 0, n * 268)
            for h in range(6):
                w.part = "palm"
                w.plate(c + UP * (17 + 33 * h), W.unit(F + S * 0.3 * h), UP, (20, 20, 30), W.BLUE if h % 2 else B)
            for j in range(7):
                g = math.tau * j / 7
                o = F * math.cos(g) + S * math.sin(g)
                w.plate(c + UP * 212 + o * 35, W.unit(UP + o * 0.5), W.unit(o - UP * 0.5), (19, 7, 62), A)
    for i in range(9):                                            # the waterfall. The first two years were the waterfall
        for j in range(3):
            w.part = "falls"
            w.plate(at3(LXF + 13 + 5 * i, 122 - 13 * i, -172 + (j - 1) * 21), W.unit(F + UP * 0.35), UP, (18, 6, 14), A if (i + j) % 3 else W.BLUE)


LXF = 122.0


def postman(w, d, f, K, barrow):
    s = np.cross(d, f)
    c = d * (R + 5)
    w.part = "postman"
    person(w, c, d, f, B, C, (0.9, 0.9) if barrow else (1.3, 1.3), 0.92 * K)
    w.part = "bag"
    w.plate(c + s * 33 * K + d * 44 * K, s, f, (31 * K, 13 * K, 38 * K), C)
    if not barrow:
        return
    w.part = "barrow"
    q = c + f * 86 * K
    for m in (-1, 1):
        w.plate(q - f * 34 * K + s * m * 24 * K + d * 38 * K, s, W.unit(f - d * 0.15), (7 * K, 7 * K, 88 * K), W.BLUE)
        w.plate(q + s * m * 25 * K + d * 46 * K, W.unit(s * m - d * 0.4), f, (29 * K, 6 * K, 57 * K), A)
        w.plate(q - f * 24 * K + s * m * 20 * K + d * 14 * K, s, d, (6 * K, 6 * K, 28 * K), W.BLUE)
    w.plate(q + d * 31 * K, d, f, (42 * K, 6 * K, 55 * K), A)
    for i in range(3):
        g = math.pi * i / 3
        w.plate(q + f * 47 * K + d * 17 * K, s, f * math.cos(g) + d * math.sin(g), (17 * K, 7 * K, 32 * K), B)
    for i in range(5):
        w.part = "find"
        w.plate(q + d * (52 + 14 * (i > 2)) * K + f * (i % 3 - 1) * 17 * K + s * 7 * (-1) ** i * K, W.unit(d + s * 0.4 * math.sin(i)), f, (19 * K, 15 * K, 16 * K), (C, W.BLUE, C, A, C)[i])


def way(t):
    """the round. It is twenty miles, and it comes back to where it started"""
    a = math.tau * t
    r = 1.62 + 0.42 * math.sin(3 * a)
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def giants(w):
    for k in range(3):
        giant(w, (k - 1) * 128.0, k)


def therounds(w):
    n = 96
    for i in range(n):
        d = way(i / n)
        f = W.unit(way((i + 0.5) / n) - way((i - 0.5) / n))
        w.part = "path"
        w.plate(d * (R + 1), d, f, (42, 8, np.linalg.norm(way((i + 0.5) / n) - way((i - 0.5) / n)) * R * 0.96), W.BLUE if i % 2 else C)
    for k in range(5):
        t = 0.07 + 0.2 * k
        d = way(t)
        postman(w, d, turned(d, way(t + 0.01) - d), 1.0, k % 2 == 0)
    d = W.unit(UP + F * 0.52 + S * 0.10)
    postman(w, d, turned(d, UP - d), 1.0, True)


def village(w):
    SEEN.clear()
    P = [way(i / 60) for i in range(60)]
    for k in range(260):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.70 or any(d @ p > math.cos(0.155) for p in P) or any(d @ q > math.cos(0.20) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        p = max(P, key=lambda p: p @ d)
        f = turned(d, p - d)
        s = np.cross(d, f)
        c = d * (R + 1)
        if n % 3 == 1:
            for i in range(9):
                g = 2.4 * i
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "tree"
                w.plate(c + d * (62 + 9 * i) + o * (30 - 2.4 * i), W.unit(o + d * 0.4), np.cross(d, o), (30, 8, 33), A)
            w.plate(c + d * 24, f, d, (15, 15, 46), B)
            continue
        for m in (-1, 1):
            w.part = "house"
            w.plate(c + f * m * 29 + d * 25, f, s, (47, 7, 76), W.BLUE if n % 2 else B)
            w.plate(c + s * m * 41 + d * 25, s, f, (47, 7, 50), W.BLUE if n % 2 else B)
            w.part = "roof"
            w.plate(c + f * m * 18 + d * 61, W.unit(d + f * m * 0.8), s, (45, 7, 92), C if n % 2 else W.BLUE)
        w.part = "letterbox"
        w.plate(c + f * 66 + s * 26 + d * 15, f, d, (7, 7, 28), W.BLUE)
        w.plate(c + f * 66 + s * 26 + d * 38, d, f, (17, 15, 25), A)

    def paint(d, i, h):
        return ("field", (B, W.BLUE, A, W.BLUE, C)[(i // 3 + h // 2) % 5], d @ UP < 0.6 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 6, 46, paint)
    for i in range(5):                                            # the yard, for the pile that he hasn't used yet
        for j in range(8):
            w.part = "yard"
            p = at3((i - 2) * 88, -6, (j - 3.5) * 78)
            r = np.linalg.norm(p)
            if r > R + 60:
                continue
            w.plate(p, UP, S, (82, 9, 73), W.BLUE if (i + j) % 2 else B)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    palace(w)
    roofs(w)
    giants(w)
    therounds(w)
    village(w)
    core(w)
    air.fill(w, "letter", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "find", "bag", "postman", "beast", "giant", "minaret", "pillar", "stair", "barrow", "falls", "dome", "palm", "chalet", "temple", "floor", "stone", "letterbox", "path", "tree", "roof", "house", "yard", "field", "core")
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
    "whole": look(F * 700 + S * 330 + UP * 860, UP * 640, 104, UP),
    "giants": look(at3(430, 90, 40), at3(150, 150, 0), 104, UP),
    "tunnel": look(at3(0, 74, -268), at3(0, 62, 100), 104, UP),
    "top": look(at3(-60, 470, 330), at3(0, 250, -20), 104, UP),
    "him": look(W.unit(UP + F * 0.86 + S * 0.16) * 600, at3(140, 110, 0), 104, UP),
    "far": look(F * -640 + S * 860 + UP * 520, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Coral", "membrane": "Ammonites", "cytoplasm": ("Fossils", "clumps"), "sky": "Knewhewouldcome"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.05},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hedgehog", "Charge", 2), ("Fox", "Time", 2), ("Badger", "Mass", 4), ("Llama", "Space", 2), ("Dimetrodon", "Space", 2))]
HIVES = []
