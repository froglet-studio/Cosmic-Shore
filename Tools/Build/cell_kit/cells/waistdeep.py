"""A theatre on a pond, with dragons dancing on the water and nobody to be seen.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "waistdeep"
SEED = 4142
NAME = "There Is Nobody Holding It"
DESCRIPTION = "The stage is a pond. The dragons come out from under a curtain and chase each other over the water, spitting, and there is a farmer with his ducks, and a fox goes after one, up a tree. There are no strings. If you go under the curtain there are eight people standing in the water up to their waists, in the dark, each with a very long pole. They have been doing it for a thousand years, and they won't tell you how the fire works. Come in low over the pond between the dragons, and then go behind the curtain."
ORIGIN = {
    "maker": "a village with more water in it than ground",
    "today": "a pond for a stage, and a curtain",
    "needs": "eight people, up to their waists, who are not there",
}
G0 = 456.0
H = W.frame([0.23, 0.94, 0.25], [0.92, 0.03, 0.39])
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
R = 466.0
POND = 0.80


def on(x, z, h=0.0):
    """x towards the people watching, z across, on the pond"""
    r = math.hypot(x, z) / R
    a = math.atan2(z, x)
    d = UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)
    return d * (R + h), d


def dragon(w, k):
    """there were four of them, and they are all the best one"""
    cx, cz, rad, w0, way = ((70, -118, 88, 0.3, 1), (70, 118, 88, 2.0, -1), (214, 0, 76, 1.2, 1), (-66, 0, 74, 4.0, -1))[k]
    col = (C, B, C, B)[k]
    n = 17
    P = []
    for i in range(n + 1):
        a = w0 + way * 5.1 * i / n
        p, d = on(cx + rad * math.cos(a), cz + rad * math.sin(a), 30 + 38 * math.sin(1.35 * i))
        P.append((p, d))
    for i in range(n):
        p, d = P[i]
        q, _ = P[i + 1]
        f = W.unit(p - q)                                         # the head is at the start
        u = W.unit(d - f * (d @ f))
        s = np.cross(u, f)
        c = (p + q) / 2
        r = 24 * (1 - 0.55 * i / n)
        L = np.linalg.norm(p - q)
        for m in (-1, 1):
            w.part = "dragon"
            w.plate(c + s * m * r * 0.8, W.unit(s * m + u * 0.4), f, (r * 1.7, 7, L * 0.98), col)
        w.plate(c + u * r * 1.05, u, f, (r * 1.1, 6, L * 0.95), W.BLUE if i % 2 else col)
        w.part = "fin"
        w.plate(c + u * (r * 1.3 + 11), s, W.unit(u - f * 0.5), (12, 4, 21), A)
    p, d = P[0]
    f = W.unit(turned(d, p - P[1][0]) + d * 0.35)
    u = W.unit(d - f * (d @ f))
    s = np.cross(u, f)
    c = p + f * 26 + u * 13
    w.part = "head"
    w.plate(c + u * 9, W.unit(u + f * 0.15), f, (38, 17, 54), col)
    w.plate(c - u * 13 + f * 4, W.unit(u - f * 0.35), f, (29, 8, 46), col)
    for m in (-1, 1):
        w.plate(c + u * 25 + s * m * 15 - f * 7, f, u, (15, 15, 17), A)
        w.plate(c + u * 34 + s * m * 13 - f * 32, s, W.unit(u - f * 1.0), (8, 7, 38), W.BLUE)
        w.plate(c + f * 27 + u * 15 + s * m * 10, f, u, (9, 9, 9), W.BLUE)
    for i in range(6):                                            # nobody will tell you how the fire works
        t = i / 5
        w.part = "fire"
        w.plate(c + f * (46 + 27 * i) + u * (4 + 60 * t - 74 * t * t) + s * 7 * math.sin(4 * i), W.unit(u + s * 0.3), f, (10 + 9 * t, 6, 23), A if i % 2 else C)


def dragons(w):
    for k in range(4):
        dragon(w, k)


def small(w):
    for i in range(6):                                            # some ducks, that belong to the farmer
        p, d = on(150 + 23 * math.sin(2 * i), -258 + 38 * i * 0.9, 4)
        f = turned(d, S * -1 + F * 0.3)
        s = np.cross(d, f)
        w.part = "duck"
        w.plate(p + d * 11, d, f, (19, 17, 32), W.BLUE)
        w.plate(p + d * 28 + f * 14, d, f, (13, 15, 15), W.BLUE)
        w.plate(p + d * 27 + f * 26, d, f, (11, 5, 12), C)
    p, d = on(160, 196, 4)
    f = turned(d, F - S)
    w.part = "farmer"
    person(w, p, d, f, B, C, (2.6, 1.2), 0.82)
    w.plate(p + d * 95, d, f, (62, 6, 62), C)
    p, d = on(-10, 262, 0)                                        # and that is where the fox went
    f = turned(d, F)
    s = np.cross(d, f)
    for h in range(5):
        w.part = "tree"
        w.plate(p + d * (20 + 36 * h) + s * 3 * h, f, d, (19 - 2 * h, 19 - 2 * h, 35), B)
    for j in range(7):
        g = math.tau * j / 7
        o = f * math.cos(g) + s * math.sin(g)
        w.plate(p + d * 196 + s * 12 + o * 35, W.unit(d + o * 0.45), W.unit(o - d * 0.45), (28, 6, 60), A)
    q = p + d * 122 + s * -22
    w.part = "fox"
    w.plate(q, s, d, (17, 16, 42), C)
    w.plate(q + d * 29 + f * 5, d, f, (17, 17, 23), C)
    w.plate(q - d * 32 - f * 9, s, W.unit(d + f * 0.4), (13, 13, 35), C)
    w.plate(q + d * 27 + f * 22, d, f, (8, 8, 13), W.BLUE)


def house(w):
    """from here it looks as if there is no one in it"""
    B1 = -196.0
    c0, d = on(B1, 0, 0)
    u = d
    s = S
    f = np.cross(s, u)
    f = f if f @ F > 0 else -f
    for i in range(6):
        for e in (0, 1):
            q = c0 + s * (i - 2.5) * 78 - f * 128 * e
            w.part = "post"
            for h in range(5):
                w.plate(q + u * (18 + 38 * h - 9 * abs(i - 2.5)), f, u, (15, 15, 36), C)
    n = 17
    for i in range(n):                                            # a bamboo curtain, down to the water
        if i % 6 == 4:
            continue
        for h in range(3):
            w.part = "curtain"
            w.plate(c0 + s * (i - (n - 1) / 2) * 23 + f * (6 if i % 2 else 0) + u * (15 + 35 * h - 0.35 * abs(i - 8) ** 1.4), f, u, (20, 5, 32), B if (i + h) % 2 else W.BLUE)
    for lift, sc in ((198, 1.0), (276, 0.62)):                    # with the corners turned up, twice
        for m in (-1, 1):
            for i in range(9):
                x = (i - 4) / 4
                for j in range(3):
                    w.part = "roof"
                    y = lift + 56 * sc - 27 * sc * j + (30 * abs(x) ** 3 + 5) * (j + 1) / 3 * sc
                    w.plate(c0 - f * 64 + f * m * (17 + 37 * j) * sc + s * x * 228 * sc + u * y, W.unit(u + f * m * 0.72 - s * x * 0.25 * abs(x)), s, (44 * sc, 8, 53 * sc), C if (i + j) % 2 else (B if sc < 1 else C))
        for i in range(7):
            w.part = "ridge"
            w.plate(c0 - f * 64 + s * (i - 3) * 66 * sc + u * (lift + 72 * sc), u, s, (13, 13, 60 * sc), A)
        for m in (-1, 1):
            w.plate(c0 - f * 64 + s * m * 226 * sc + u * (lift + 92 * sc), s, W.unit(u + s * m * 0.7), (11, 11, 54 * sc), A)
    for i in range(6):
        w.part = "lantern"
        w.plate(c0 + f * 17 + s * (i - 2.5) * 78 + u * (155 - 6 * abs(i - 2.5)), f, u, (24, 24, 30), A)
    for i in range(8):                                            # here they are
        q = c0 - f * (48 + 34 * (i % 2)) + s * (i - 3.5) * 49
        w.part = "puppeteer"
        w.plate(q + u * 16, f, u, (33, 21, 30), B)
        w.plate(q + u * 43, f, u, (30, 19, 23), (A, C)[i % 2])
        w.plate(q + u * 65, f, u, (17, 17, 17), W.BLUE)
        for m in (-1, 1):
            w.plate(q + s * m * 18 + f * 18 + u * 40, u, W.unit(f - s * m * 0.4), (9, 9, 36), W.BLUE)
        for j in range(3):
            w.part = "pole"
            w.plate(q + f * (52 + 47 * j) + u * (33 - 9 * j), u, W.unit(f - u * 0.18), (6, 6, 45), C)


def bank(w):
    n = 44
    for i in range(n):
        a = math.tau * i / n
        d = UP * math.cos(POND) + (F * math.cos(a) + S * math.sin(a)) * math.sin(POND)
        w.part = "bank"
        w.plate(d * (R + 9), d, np.cross(UP, d), (32, 15, math.tau * R * math.sin(POND) / n * 0.94), W.BLUE if i % 2 else B)
    k = 0
    for row in range(4):                                          # everybody has seen it before. The front row still gets wet
        r = POND + 0.10 + 0.095 * row
        m = 13 + 2 * row
        for i in range(m):
            a = -0.98 + 1.96 * i / (m - 1)
            d = UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)
            f = turned(d, UP)
            s = np.cross(d, f)
            c = d * (R + 8 + 24 * row)
            w.part = "bench"
            w.plate(c, d, s, (31, 9, 46), W.BLUE if row % 2 else B)
            if (i * 5 + row) % 9 == 0:
                continue
            w.part = "watcher"
            col = (A, C, B, W.BLUE)[(i + row) % 4]
            w.plate(c + d * 24, f, d, (25, 17, 33), col)
            w.plate(c + d * 50, f, d, (16, 16, 16), W.BLUE if col is not W.BLUE else C)
            if k % 5 == 0:
                w.plate(c + d * 62, d, f, (43, 5, 43), C)
            k += 1
    for m in (-1, 1):                                             # drums on this side, gongs on that
        for i in range(3):
            a = m * (1.62 + 0.17 * i)
            r = POND + 0.13
            d = UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)
            f = turned(d, UP)
            s = np.cross(d, f)
            c = d * (R + 5)
            w.part = "player"
            person(w, c, d, f, (C, A)[i % 2], B, (1.4, 2.4), 0.66)
            w.part = "drum"
            for j in range(6):
                g = math.tau * j / 6
                o = f * math.cos(g) + s * math.sin(g)
                w.plate(c + f * 44 + o * 21 + d * 23, o, d, (21, 6, 34), C if m > 0 else A)
            w.plate(c + f * 44 + d * 44, d, f, (32, 6, 32), W.BLUE)
    AT.clear()
    for i in range(26):
        a = 2.4 * i
        r = POND * (0.72 + 0.20 * math.sin(3 * i))
        d = UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)
        if d @ F < -0.30 and abs(d @ S) < 0.55 or any(abs(d @ d2) > math.cos(0.12) for d2 in AT):
            continue
        AT.append(d)
        f = turned(d, F)
        w.part = "lily"
        w.plate(d * (R + 8), d, f, (32, 5, 32), B)
        for j in range(5):
            g = math.tau * j / 5
            o = f * math.cos(g) + np.cross(d, f) * math.sin(g)
            w.plate(d * (R + 21) + o * 8, W.unit(o + d * 0.3), W.unit(d + o * 0.4), (10, 4, 20), C)


def village(w):
    SEEN.clear()
    for k in range(280):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > math.cos(POND + (0.58 if d @ F > 0 else 0.24)) or any(d @ q > math.cos(0.19) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 5)
        if n % 2:
            for h in range(3):
                w.part = "palm"
                w.plate(c + d * (18 + 32 * h) + s * 4 * h, f, d, (13, 13, 31), W.BLUE)
            for j in range(6):
                g = math.tau * j / 6
                o = f * math.cos(g) + s * math.sin(g)
                w.plate(c + d * 108 + s * 11 + o * 30, W.unit(d + o * 0.5), W.unit(o - d * 0.5), (21, 5, 52), A)
        else:
            for m in (-1, 1):
                w.part = "hut"
                w.plate(c + f * m * 27 + d * 23, f, s, (42, 7, 74), W.BLUE)
                w.plate(c + s * m * 40 + d * 23, s, f, (42, 7, 46), W.BLUE)
                w.part = "thatch"
                w.plate(c + f * m * 19 + d * 57, W.unit(d + f * m * 0.9), s, (52, 9, 96), C if n % 4 else B)

    def paint(d, i, h):
        if d @ UP > math.cos(POND):
            return ("pond", A if (i + 2 * h) % 6 else W.BLUE, False, 0)
        return ("paddy", (B, W.BLUE, W.BLUE, B, C)[(i // 2 + h) % 5], d @ UP < math.cos(POND + 0.2) and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 5 if d @ UP > math.cos(POND) else R + 2, 46, paint)


AT, SEEN = [], []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dragons(w)
    small(w)
    house(w)
    bank(w)
    village(w)
    core(w)
    air.fill(w, "lantern", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="flower")
    land.first(w, "fire", "fin", "head", "pole", "puppeteer", "dragon", "duck", "fox", "farmer", "lantern", "ridge", "drum", "player", "watcher", "lily", "bench", "tree", "curtain", "post", "roof", "bank", "palm", "thatch", "hut", "pond", "paddy", "core")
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
    "whole": look(F * 700 + S * 330 + UP * 900, UP * 520 + F * 40, 104, UP),
    "low": look(on(330, 30, 62)[0], on(-60, 0, 52)[0], 104, UP),
    "curtain": look(on(-60, 40, 60)[0], on(-250, -10, 60)[0], 104, UP),
    "behind": look(on(-370, 60, 88)[0], on(-150, -20, 44)[0], 104, UP),
    "audience": look(on(640, 60, 250)[0], on(60, 0, 40)[0], 104, UP),
    "far": look(F * 560 - S * 860 + UP * 480, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Fountains", "membrane": "Dragonhoard", "cytoplasm": ("Lilypond", "clumps"), "sky": "Pagodas"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.48},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Charge", 4), ("Dytiscus", "Mass", 4), ("Hydrochoerus", "Space", 4), ("Paddlefish", "Time", 4), ("Catfish", "Time", 4))]
HIVES = []
