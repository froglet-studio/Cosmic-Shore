"""Fires on the tops of the hills, each lit by somebody who had just seen the last one.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "beaconline"
SEED = 3969
NAME = "He Was Only Cooking His Supper"
DESCRIPTION = "A fire on every hill top, each one lit because of the one before, and all of it because somebody was cooking sausages."
ORIGIN = {
    "maker": "a man on a hill, a very long way from the next man on a hill",
    "today": "the fastest message there is, and it only says one thing",
    "needs": "somebody to remember what it means",
}
G0 = 456.0
H = W.frame([0.95, -0.17, -0.25], [0.16, 0.96, 0.23])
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


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)

HILLS = 11


def top(k):
    """Hill k. You can see it from hill k minus one, on a good night."""
    t = (k + 0.5) / HILLS
    z = 0.93 - 1.86 * t
    a = math.tau * 1.62 * t + 0.5
    m = math.sqrt(1 - z * z)
    return X * m * math.cos(a) + Y * m * math.sin(a) + Z * z


def rise(d):
    r = 466 + 6 * math.sin(6 * (d @ X) + 2) * math.sin(5 * (d @ Y))
    for k in range(HILLS):
        q = math.acos(max(-1, min(1, float(d @ top(k)))))
        r = max(r, 466 + 134 * math.exp(-(q / 0.185) ** 2) - 10)
    return r


def tower(w, k):
    d = top(k)
    x, y = W.tangent_pair(d)
    c = d * (rise(d) - 6)
    hue = (B, C, B)[k % 3]
    for h in range(6):
        R = 40 - 2.4 * h
        for i in range(9):
            a = math.tau * (i + 0.5 * (h % 2)) / 9
            o = x * math.cos(a) + y * math.sin(a)
            if h == 0 and i == 0:
                continue
            w.part = "tower"
            w.plate(c + o * R + d * (12 + 24 * h), o, d, (math.tau * R / 9 * 0.95, 11, 22), W.BLUE if (h + i) % 3 else hue)
    for i in range(8):
        o = x * math.cos(math.tau * i / 8) + y * math.sin(math.tau * i / 8)
        w.part = "crown"
        w.plate(c + o * 40 + d * 156, o, d, (18, 12, 26), hue)
        w.part = "basket"
        w.plate(c + o * 24 + d * 188, W.unit(o - d * 0.5), d, (9, 6, 38), B)
    return c + d * 200, x, y


def fire(w, c, u, x, y, K):
    for h in range(5):
        R = (15, 23, 22, 14, 6)[h] * K
        for i in range(7 if h < 4 else 4):
            a = math.tau * i / (7 if h < 4 else 4) + 0.5 * h
            o = x * math.cos(a) + y * math.sin(a)
            w.part = "fire"
            w.plate(c + o * R + u * (10 + 25 * h) * K + x * 5 * math.sin(2 * h) * K, W.unit(o + u * 0.25 * (h - 1.5)), u, (R * 0.86, 6, 31 * K), C if h < 3 else A)


def beacons(w):
    """That one saw that one, and that one saw that one."""
    for k in range(HILLS):
        c, x, y = tower(w, k)
        d = top(k)
        if k < HILLS - 2:
            fire(w, c, d, x, y, 1.0 + 0.10 * (k % 3))
            for i in range(5):                                    # and the smoke all goes the same way
                m = c + d * (138 + 21 * i) + turned(d, Y) * 34 * i
                for j in range(5):
                    o = x * math.cos(math.tau * j / 5 + i) + y * math.sin(math.tau * j / 5 + i)
                    w.part = "smoke"
                    w.plate(m + o * (9 + 4 * i), o, d, (13 + 4 * i, 5, 20), W.BLUE if i % 2 else B)
        f = turned(d, top(min(HILLS - 1, k + 1)) if k < HILLS - 1 else top(k - 1))
        g = np.cross(d, f)
        q = W.unit(d * 590 + g * 84)
        w.part = "people"
        person(w, q * (rise(q) + 4), q, turned(q, f), (A, C, B)[k % 3], C if k % 3 != 1 else A, ((2.0, 0.5), (0.5, 2.0), (2.8, 1.5))[k % 3] if k < HILLS - 2 else (0.5, 0.5), 0.9)


def message(w):
    """It goes like that, over everybody's roofs, in about a minute and a half."""
    for k in range(HILLS - 2):
        a, b = top(k), top(k + 1)
        n = 15
        for i in range(n):
            t = (i + 0.5) / n
            d = W.unit(a * (1 - t) + b * t)
            v = turned(d, b - a)
            w.part = "message"
            r = 836 + 116 * math.sin(math.pi * t)
            up = W.unit(v + d * 0.62 * math.cos(math.pi * t))
            for s in (-1, 1):                                     # an arrowhead, so that it does not go back
                g = np.cross(d, v)
                w.plate(d * r + g * s * 11, d, W.unit(up - g * s * 0.75), (8, 7, 33), A if (i + k) % 3 else W.BLUE)


def supper(w):
    """He was cooking. That is all. He was only cooking his supper."""
    d = top(0)
    f = turned(d, Y - X * 0.4)
    g = np.cross(d, f)
    q = W.unit(d * 590 + f * 118)
    c = q * (rise(q) + 5)
    x, y = W.tangent_pair(q)
    for i in range(6):
        o = x * math.cos(math.tau * i / 6) + y * math.sin(math.tau * i / 6)
        w.part = "log"
        w.plate(c + o * 21 + q * 9, W.unit(q + o * 0.4), o, (11, 11, 42), B)
    fire(w, c + q * 14, q, x, y, 0.55)
    w.part = "pan"
    for i in range(8):
        o = x * math.cos(math.tau * i / 8) + y * math.sin(math.tau * i / 8)
        w.plate(c + q * 106 + o * 27, W.unit(o - q * 0.4), np.cross(q, o), (18, 6, 21), W.BLUE)
    w.plate(c + q * 98, q, x, (40, 6, 40), W.BLUE)
    w.plate(c + q * 108 - turned(q, d - q) * 62, q, turned(q, d - q), (9, 8, 66), C)
    for i in range(3):
        w.part = "sausage"
        w.plate(c + q * 108 + x * (-12 + 12 * i), q, y, (9, 10, 33), C)
    w.part = "people"
    e = W.unit(c + f * 86)
    person(w, e * (rise(e) + 4), e, turned(e, c - e * 500), B, A, (2.9, 2.9), 1.0)


def asleep(w):
    """And the last one is asleep, so it stops here."""
    d = top(HILLS - 1)
    f = turned(d, Z)
    g = np.cross(d, f)
    q = W.unit(d * 590 + f * 128)
    c = q * (rise(q) + 10)
    u = turned(q, g)
    s = np.cross(q, u)
    w.part = "bed"
    w.plate(c + q * 16, q, u, (62, 12, 142), C)
    w.plate(c + q * 30 - u * 14, q, u, (60, 14, 100), A)
    w.plate(c + q * 34 + u * 50, q, u, (44, 14, 26), W.BLUE)
    w.plate(c + q * 48 + u * 48, q, u, (22, 21, 22), C)
    for a in (-1, 1):
        w.plate(c + q * 24 + u * a * 74, u, q, (62, 8, 54 if a > 0 else 34), B)
    for i in range(3):
        m = c + q * (92 + 46 * i) + u * (50 + 20 * i)
        K = 1.0 + 0.4 * i
        w.part = "snore"
        for t in (-1, 1):
            w.plate(m + q * 13 * t * K, s, u, (6 * K, 6, 27 * K), A)
        w.plate(m, s, W.unit(u + q * 0.9), (6 * K, 6, 31 * K), A)


def villages(w):
    for i, d in enumerate(W.fibonacci(180)):
        near = min(math.acos(max(-1, min(1, float(d @ top(k))))) for k in range(HILLS))
        if near < 0.34:
            if 0.20 < near and i % 3 == 0:
                w.sow(d * (rise(d) + 3), d, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])
            continue
        c = d * (rise(d) + 3)
        if i % 3 == 0:
            cottage(w, c, d, turned(d, X * math.sin(i) + Y * math.cos(i) + Z * 0.2), 0.95, W.BLUE, (C, B, A)[i // 3 % 3])
        elif i % 3 == 1:
            round_tree(w, c, d, 0.95, B if i % 2 else A)


def floor(w):
    def paint(d, i, h):
        r = rise(d)
        if r > 520:
            return ("hill", C if (h % 3) else W.BLUE, False, 0)
        return ("field", (B, W.BLUE, A, W.BLUE, B)[(i // 3 + h // 2) % 5], False, 0)
    ground(w, rise, 34, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    supper(w)
    asleep(w)
    beacons(w)
    message(w)
    villages(w)
    floor(w)
    core(w)
    air.fill(w, "lamp", "trail", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="star")
    land.first(w, "people", "snore", "bed", "sausage", "pan", "log", "fire", "smoke", "basket", "crown", "tower", "message", "wall", "roof", "door", "chimney", "window", "trunk", "leaf", "hill", "field", "core")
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
    "whole": look(X * 760 + Z * 720 - Y * 420, Z * 160, 108, Z),
    "line": look(W.unit(top(2) + top(3)) * 720 + Z * 330, W.unit(top(3) + top(4)) * 720, 106, W.unit(top(2) + top(3))),
    "supper": look(top(0) * 760 + turned(top(0), Y - X * 0.4) * 420, top(0) * 660, 102, top(0)),
    "close": look(top(4) * 860 + turned(top(4), top(3)) * 300, top(4) * 780, 104, top(4)),
    "asleep": look(top(10) * 760 + turned(top(10), Z) * 420, top(10) * 640, 102, top(10)),
    "far": look(-X * 960 - Y * 330 - Z * 200, Y * 0, 108, Z),
}
PARTS = {"nucleus": "Lamp", "membrane": "Highbridge", "cytoplasm": ("Ash", "streams"), "sky": "Sierra"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Styracosaurus", "Time", 2), ("Ankylosaur", "Space", 2), ("Pachycephalosaurus", "Mass", 2), ("Weta", "Charge", 4), ("Koala", "Space", 2))]
HIVES = []
