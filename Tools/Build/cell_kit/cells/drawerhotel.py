"""A hotel where the rooms are drawers in a wall, with feet sticking out of some of them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "drawerhotel"
SEED = 3996
NAME = "Yours Is the Third Drawer Up"
DESCRIPTION = "You get in and somebody pushes you shut. It is quite comfortable. It is best not to sneeze, or everybody has to say bless you."
ORIGIN = {
    "maker": "a chest of drawers, and an idea",
    "today": "a room with no floor, and only just a ceiling",
    "needs": "you to breathe in",
}
G0 = 456.0
H = W.frame([0.97, 0.12, 0.20], [-0.14, 0.98, 0.07])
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


N, ROWS, R, HIGH = 26, 5, 660, 104


def rise(d):
    return 467


def spot(i, h):
    q = math.tau * i / N
    o, s = frame(q)
    return o, s, Y * (h - (ROWS - 1) / 2) * HIGH


def state(i, h):
    """-1 there is no drawer there; 0 it is shut; and otherwise how far out it is, and which side."""
    k = (i * 7 + h * 11 + i * h) % 17
    if i % 13 == 5 and 0 < h < 4:
        return -1
    if (i, h) == (2, 2):
        return 1.0
    return {0: 0.9, 3: -0.8, 5: 0.6, 8: -1.0, 11: 0.4, 14: -0.5}.get(k, 0)


def chest(w):
    wide = math.tau * R / N
    for i in range(N):
        for h in range(ROWS + 1):
            o, s, y = spot(i, h)
            w.part = "frame"
            if not (state(i, min(h, ROWS - 1)) == -1 and h > 1):
                w.plate(o * R + y - Y * HIGH / 2, Y, s, (150, 9, wide * 0.94), A)
        for h in range(ROWS):
            o, s, y = spot(i + 0.5, h)
            w.part = "upright"
            w.plate(o * (R + 3) + y, s, Y, (138, 9, HIGH * 0.86), W.BLUE)
            o, s, y = spot(i, h)
            k = state(i, h)
            if k == -1:
                continue
            hue = (C, B, A, C, B)[h]
            for z in (-1, 1):
                out = 118 * abs(k) if k * z > 0 else 0
                w.part = "front"
                w.plate(o * (R + z * (79 + out)) + y, o, s, (HIGH * 0.80, 10, wide * 0.84), hue)
                w.part = "knob"
                for x in (-1, 1):
                    w.plate(o * (R + z * (90 + out)) + y + s * x * 34, o, s, (13, 12, 21), W.BLUE)
            if k:
                guest(w, o, s, y, 1 if k > 0 else -1, 118 * abs(k), hue, i + h)


def guest(w, o, s, y, z, out, hue, k):
    """Breakfast is at eight. They push you in, and then they push the tray in after."""
    m = o * (R + z * (79 + out / 2)) + y
    w.part = "tray"
    for x in (-1, 1):
        w.plate(m + s * x * 64 - Y * 12, s, o, (52, 7, out), hue)
    w.plate(m - Y * 38, Y, o, (122, 7, out), W.BLUE)
    if out < 60:
        return
    v = o * z                                                     # his feet are this way
    c = o * (R + z * (79 + out + 24)) + y - Y * 8
    if k % 3 == 0:                                                # and that one is sitting up, to say something
        w.part = "people"
        person(w, o * (R + z * (79 + out * 0.45)) + y - Y * 32, Y, v, (A, B, C)[(k + 1) % 3] if hue != (A, B, C)[(k + 1) % 3] else W.BLUE, W.BLUE, (2.4, 0.8), 0.95)
        return
    w.part = "bed"
    w.plate(m - Y * 23, Y, o, (88, 18, out * 0.9), W.BLUE)
    w.part = "people"
    for x in (-1, 1):
        w.plate(c + s * x * 13 - v * 6, s, v, (13, 13, 38), W.BLUE)
        w.plate(c + s * x * 13 + v * 17 + Y * 8, v, Y, (15, 9, 29), C if hue != C else B)


def ladders(w):
    for q, z in ((0.55, 1), (2.35, -1), (3.9, 1), (5.3, -1)):
        o, s = frame(q)
        r = R + z * 116
        for x in (-1, 1):
            for h in range(6):
                w.part = "ladder"
                w.plate(o * r + s * x * 22 + Y * (-250 + 100 * h), s, Y, (10, 10, 96), C)
        for h in range(17):
            w.plate(o * r + Y * (-280 + 35 * h), Y, s, (8, 8, 36), W.BLUE)
        w.part = "people"
        person(w, o * (r + z * 14) + Y * (40 - 90 * (z > 0)), Y, -o * z, W.BLUE, C, (2.4, 1.5), 1.1)
        w.part = "tea"
        w.plate(o * (r + z * 14) + s * 42 + Y * (118 - 90 * (z > 0)), Y, s, (30, 6, 36), B)
        w.plate(o * (r + z * 14) + s * 42 + Y * (130 - 90 * (z > 0)), s, Y, (13, 13, 16), W.BLUE)


def lobby(w):
    """Have you got a reservation. Have you got a shoehorn."""
    for z in (-1, 1):
        d = Y * z
        x, y = W.tangent_pair(d)
        for i in range(7):
            a = math.pi * (i - 3) / 7
            o = x * math.cos(a) + y * math.sin(a)
            w.part = "desk"
            w.plate(d * 497 + o * 84, o, d, (39, 13, 54), C if i % 2 else B)
            w.plate(d * 526 + o * 84, d, np.cross(d, o), (30, 7, 40), W.BLUE)
        w.part = "people"
        person(w, d * 471 + x * 22, d, x, A, C, (1.5, 1.5), 1.15)
        for i in range(5):
            for j in range(4):
                w.part = "key"
                w.plate(d * (510 + 33 * j) - x * 62 + y * (i - 2) * 31, x, y, (25, 11, 25), (B, W.BLUE, C)[(i + j) % 3])
        for i in range(6):
            p = W.unit(d * 470 + x * (160 + 42 * i) + y * 26 * math.sin(2 * i))
            w.part = "people"
            person(w, p * 471, p, turned(p, d), (B, W.BLUE, A)[i % 3], (C, A, B)[i % 3], (0.4, 0.4), 0.92)
            w.part = "case"
            w.plate(p * 489 + np.cross(p, turned(p, d)) * 36, turned(p, d), p, (39, 15, 33), (A, C, B)[i % 3])


def carpet(w):
    for i, d in enumerate(W.fibonacci(90)):
        if 0.25 < abs(d @ Y) < 0.86 and i % 2:
            w.sow(d * 474, d, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])

    def paint(d, i, h):
        return ("carpet", (B, W.BLUE, A, W.BLUE)[h % 4], False, 0)
    ground(w, rise, 28, paint, Y)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    ladders(w)
    lobby(w)
    chest(w)
    carpet(w)
    core(w)
    air.fill(w, "sock", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="key")
    land.first(w, "people", "tea", "key", "case", "desk", "ladder", "knob", "bed", "tray", "front", "upright", "frame", "carpet", "core")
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
    "whole": look(X * 960 + Y * 560 + Z * 340, Y * 0, 108, Y),
    "out": look(frame(0.05)[0] * 990 + Y * 60 + frame(0.05)[1] * 260, frame(0.42)[0] * 680, 104, Y),
    "in": look(frame(2.0)[0] * 545 + Y * 130, frame(2.75)[0] * 640, 108, Y),
    "desk": look(Y * 800 + W.tangent_pair(Y)[0] * 330, Y * 540, 102, Y),
    "ladder": look(frame(5.0)[0] * 545 - Y * 90, frame(5.5)[0] * 600 + Y * 40, 108, Y),
    "far": look(-X * 860 - Y * 600 - Z * 420, Y * 0, 108, Y),
}
PARTS = {"nucleus": "Village", "membrane": "Shutitquickly", "cytoplasm": ("Departures", "clumps"), "sky": "Lanterns"}
FLORA = [
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Charge", 4), ("WeaverBird", "Time", 4), ("Greyhound", "Mass", 4), ("Corgi", "Space", 4), ("Harvestman", "Mass", 4))]
HIVES = []
