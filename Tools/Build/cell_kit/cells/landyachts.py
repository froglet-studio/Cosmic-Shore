"""Boats with wheels on, racing round a beach in a great wind.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "landyachts"
SEED = 3994
NAME = "There Are No Brakes As Such"
DESCRIPTION = "Three wheels, a plank and a sail, on a beach as flat as a table. Twenty-six of them are all going for the same flag, some on two wheels, and there is a woman in the middle of it with a very small dog."
ORIGIN = {
    "maker": "three wheels, a plank and a sail",
    "today": "twenty-six people who all think that they are going to turn first",
    "needs": "brakes, as such",
}
G0 = 456.0
H = W.frame([0.93, 0.33, 0.14], [-0.33, 0.94, 0.04])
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


def shore(a):
    return -0.46 + 0.06 * math.sin(3 * a) + 0.03 * math.sin(7 * a + 1)


def rise(d):
    a = math.atan2(d @ Z, d @ X)
    t = d @ Y - shore(a)
    if t < 0:
        return 464 + 5 * math.sin(34 * t + 1.2 * math.sin(3 * a))
    return 468 + 62 * max(0.0, t - 0.98) ** 1.3 * (1 + 0.6 * math.sin(6 * a))


def course(a):
    return dirn(a, 0.20 + 0.20 * math.sin(2 * a) + 0.07 * math.sin(5 * a))


def yacht(w, d, f, K, hue, heel, k):
    """There is a rope. You pull it, and then you go faster."""
    s = np.cross(d, f)
    u = W.unit(d + s * heel)
    s = np.cross(u, f)
    c = d * (rise(d) + 4) + d * abs(heel) * 62 * K
    P = lambda x, y, z: c + (f * x + s * y + u * z) * K
    for i in range(4):
        w.part = "hull"
        w.plate(P(-58 + 42 * i, 0, 27), u, f, ((25, 29, 23, 13)[i] * K, 14 * K, 40 * K), W.BLUE if i == 1 else hue)
    w.part = "beam"
    for z in (-1, 1):
        w.plate(P(-38, z * 42, 25), u, W.unit(s * z - u * 0.12), (13 * K, 7 * K, 58 * K), W.BLUE)
    for x, y in ((-38, -76), (-38, 76), (98, 0)):
        for i in range(8):
            o = f * math.cos(math.tau * i / 8) + u * math.sin(math.tau * i / 8)
            w.part = "wheel"
            w.plate(P(x, y, 20) + o * 15 * K, o, s, (9 * K, 8 * K, 12 * K), hue)
    w.part = "mast"
    w.plate(P(28, 0, 132), f, u, (7 * K, 7 * K, 205 * K), W.BLUE)
    e = W.unit(-f + s * (0.34 if heel < 0 else -0.34))            # and the sail, which is most of it
    n = np.cross(e, u)
    for h in range(6):
        L = 96 * (1 - (h / 6.3) ** 1.5) + 8
        w.part = "sail"
        w.plate(P(24, 0, 58 + 29 * h) + e * L * K / 2 + n * 7 * K * math.sin(h), W.unit(n + u * 0.05 * h), e, (27 * K, 5 * K, L * K), W.BLUE if h == 3 else hue)
    w.part = "people"
    person(w, P(-26, -8 if heel > 0 else 8, 30), W.unit(u - f * 0.55), f, (C if hue != C else B), W.BLUE, (1.4, 1.4), 0.58 * K)
    for j in range(5):
        w.part = "spray"
        w.plate(P(-82 - 21 * j, 76 * (-1) ** j, 14 + 7 * j), W.unit(s + u * 0.4 * math.sin(j)), W.unit(-f + u * 0.7), (13 * K, 4 * K, (30 - 3 * j) * K), W.BLUE)


def race(w):
    for k in range(26):
        a = math.tau * k / 26 + 0.05 * math.sin(3 * k)
        off = 0.105 * ((k * 2) % 3 - 1)
        c = course(a)
        f = turned(c, course(a + 0.04) - c)
        d = W.unit(c + np.cross(c, f) * off)
        f = turned(d, f + np.cross(d, f) * 0.10 * math.sin(2 * k))
        yacht(w, d, f, 0.82 + 0.10 * (k % 3), (B, C, A)[k % 3], (0.10, -0.12, 0.42)[k % 3] if k % 5 else -0.45, k)


def flags(w):
    """You go round that one. You do not go through it. Somebody has."""
    for k in range(6):
        a = math.tau * k / 6 + 0.3
        c = course(a)
        f = turned(c, course(a + 0.04) - c)
        for z in (-1, 1):
            d = W.unit(c + np.cross(c, f) * z * 0.30)
            w.part = "pole"
            w.plate(d * (rise(d) + 84), f, d, (9, 9, 168), W.BLUE)
            for j in range(4):
                w.part = "flag"
                w.plate(d * (rise(d) + 143) + f * (17 + 25 * j) + d * 7 * math.sin(1.6 * j), np.cross(d, f), f, (47 - 4 * j, 5, 24), C if (j + k) % 2 else B)


def dogwalker(w):
    """It is called Admiral, and it has got a ball."""
    a = 1.42
    d = course(a)
    f = turned(d, course(a + 0.04) - d)
    s = np.cross(d, f)
    c = d * (rise(d) + 4)
    w.part = "people"
    person(w, c, d, -f, C, A, (0.6, 1.2), 1.15)
    m = c - f * 66 + s * 30
    w.part = "dog"
    w.plate(m + d * 17, d, f, (14, 14, 32), B)
    w.plate(m + d * 29 - f * 17, d, f, (13, 13, 17), B)
    w.plate(m + d * 27 + f * 18, s, W.unit(d + f * 0.4), (5, 5, 19), B)
    for x in (-10, 10):
        w.plate(m + d * 5 + f * x, f, d, (12, 5, 10), W.BLUE)
    w.plate(m + d * 12 - f * 37, d, f, (12, 12, 12), C)


def kites(w):
    for k in range(9):
        q = math.tau * k / 9 + 0.2
        g = dirn(q, 0.78)
        d = dirn(q + 0.16, 0.62 - 0.10 * (k % 2))
        p = g * (rise(g) + 4)
        top = d * (850 + 75 * (k % 3))
        w.part = "people"
        person(w, p, g, turned(g, top - p), (A, B, C)[k % 3], W.BLUE, (2.2, 2.2), 1.05)
        w.part = "string"
        bar(w, p + g * 90 + turned(g, top - p) * 32, top, 9, 4, W.BLUE)
        x, y = W.tangent_pair(d)
        hue = (C, A, B)[k % 3]
        n = W.unit(d + x * 0.55)
        e = W.unit(np.cross(n, y))
        for z in (-1, 1):
            w.part = "kite"
            w.plate(top + y * z * 23 + e * 13, W.unit(n + y * z * 0.3), W.unit(e + y * z * -0.35), (41, 6, 58), hue)
            w.plate(top + y * z * 15 - e * 38, W.unit(n + y * z * 0.3), W.unit(-e - y * z * 0.30), (27, 6, 48), W.BLUE)
        for j in range(7):
            w.part = "tail"
            w.plate(top - e * (76 + 27 * j) + y * 15 * math.sin(1.3 * j + k) - d * 5 * j, n, W.unit(e + y * math.cos(1.3 * j + k)), (15, 5, 23), hue if j % 2 else W.BLUE)


def castles(w):
    k = 0
    for i, d in enumerate(W.fibonacci(240)):
        a = math.atan2(d @ Z, d @ X)
        t = d @ Y - shore(a)
        if t < 0.05 or np.linalg.norm(d - course(a)) < 0.34:
            continue
        k += 1
        if t > 0.95 and k % 2:
            w.sow(d * (rise(d) + 8), d, (W.BED, W.CLIMB, W.LEDGE)[k // 2 % 3])
        elif k % 6 == 0:
            w.sow(d * (rise(d) + 8), d, (W.BED, W.CLIMB, W.LEDGE)[k // 6 % 3])
        elif k % 6 == 3:
            x, y = W.tangent_pair(d)
            for j in range(5):
                o = (x * math.cos(math.tau * j / 4) + y * math.sin(math.tau * j / 4)) * (31 if j < 4 else 0)
                H = 33 if j < 4 else 62
                w.part = "castle"
                w.plate(d * (rise(d) + H / 2) + o, x, d, (25, 25, H), C)
                w.plate(d * (rise(d) + H + 9) + o, x, d, (12, 12, 17), W.BLUE)


def beach(w):
    def paint(d, i, h):
        a = math.atan2(d @ Z, d @ X)
        t = d @ Y - shore(a)
        if t < 0:
            return ("sea", W.BLUE if -0.045 < t else (A if int(-t * 15) % 2 else W.BLUE), t < -0.3 and (i + h) % 19 == 0, 0)
        c = course(a)
        q = np.linalg.norm(d - c)
        if t > 0.98:
            return ("grass", B if (i + h) % 3 else A, False, 0)
        return ("sand", (B if h % 2 else W.BLUE) if q < 0.22 else (C if (i + h) % 4 == 0 else W.BLUE), False, 0)
    ground(w, rise, 34, paint, Y)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    dogwalker(w)
    race(w)
    flags(w)
    kites(w)
    castles(w)
    beach(w)
    core(w)
    air.fill(w, "wheel", "road", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="kite")
    land.first(w, "people", "dog", "wheel", "beam", "hull", "mast", "sail", "spray", "string", "flag", "pole", "kite", "tail", "castle", "sand", "grass", "sea", "core")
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
    "whole": look(X * 740 + Y * 640 + Z * 560, Y * 60, 106, Y),
    "race": look(course(0.40) * 600, course(0.95) * 540, 106, course(0.7)),
    "dog": look(course(1.20) * 575 + Y * 60, course(1.48) * 530, 100, course(1.4)),
    "kites": look(dirn(2.6, 0.95) * 700, dirn(3.3, 0.60) * 800, 108, dirn(3.0, 0.8)),
    "turn": look(course(4.4) * 760 + Y * 150, course(4.7) * 520, 104, course(4.6)),
    "far": look(-X * 820 + Y * 330 - Z * 660, Y * 0, 108, Y),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Kites", "cytoplasm": ("Drought", "streams"), "sky": "Leaningonit"}
FLORA = [
    {"species": "SeaHolly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chimaera", "Space", 4), ("Cotylorhiza", "Time", 4), ("CoconutCrab", "Charge", 4), ("SpinyLobster", "Mass", 4), ("Solaster", "Time", 4))]
HIVES = []
