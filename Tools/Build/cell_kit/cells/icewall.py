"""The front of a glacier with a piece the size of a street falling off it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "icewall"
SEED = 3951
NAME = "Stand Back a Bit Further Than That"
DESCRIPTION = "The front of a glacier calving into the sea, blue towers leaning out and a wave going away from the splash."
ORIGIN = {
    "maker": "ten thousand years of snow, being pushed from behind",
    "today": "a very loud noise",
    "needs": "another boat, further away",
}
G0 = 456.0
H = W.frame([0.95, 0.22, 0.14], [-0.20, 0.96, 0.18])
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


EDGE = 0.06
GO = 0.0


def rise(d):
    a = math.asin(max(-1, min(1, float(d @ Y))))
    return 466 + 3 * math.sin(9 * a + 3 * math.atan2(d @ Z, d @ X))


def front(q):
    """How high the ice is, just at the front."""
    return 706 + 30 * math.sin(3 * q + 1) + 15 * math.sin(8 * q) + 10 * math.sin(17 * q)


def wall(w):
    """It is as high as a cathedral, and it is leaning."""
    n = 78
    for i in range(n):
        q = math.remainder(math.tau * i / n, math.tau)
        if abs(q - GO) < 0.20:
            continue
        o, f = frame(q)
        T = front(q)
        back = 11 * math.sin(5.3 * i) + 8 * math.sin(2.1 * i)
        m = 5
        for h in range(m):
            y = Y * (30 + 6 * math.sin(3 * i + h) + back - 13 * h / m)      # the top is further out than the bottom
            r = 468 + (T - 468) * (h + 0.5) / m
            w.part = "ice"
            w.plate(o * r + y, W.unit(-Y + f * 0.45 * math.sin(2.7 * i)), o, (math.tau * r / n * 0.90, 24, (T - 468) / m * 0.96), (A, W.BLUE, A, W.BLUE, A)[h] if i % 3 else W.BLUE)


def glacier(w):
    """All of this is moving, but not so that you would notice."""
    rows = 17
    for r in range(rows):
        a = 0.17 + 1.32 * r / rows
        n = max(6, round(math.tau * 640 * math.cos(a) / 56))
        for i in range(n):
            q = math.tau * (i + 0.5 * (r % 2)) / n
            d = dirn(q, a)
            if abs(math.remainder(q - GO, math.tau)) < 0.17 and r == 0:
                continue
            H = front(q) + 70 * math.sin(a) + 9 * math.sin(4 * q + 5 * a)
            if r % 2 == 0 and r < 9:
                H -= 20
            dark = min(abs(math.remainder(q - g - 0.5 * a, math.tau)) for g in (0.7, 2.3, 3.4, 5.0)) < 0.09 / max(0.25, math.cos(a))
            w.part = "stripe" if dark else "snow"
            w.plate(d * H, W.unit(d + 0.10 * Y * math.sin(9 * a)), frame(q)[1], (1.32 * 650 / rows * (0.80 if r < 9 else 0.95), 13, math.tau * H * math.cos(a) / n * 0.95), B if dark else (W.BLUE if (r + i) % 5 else A))
            if (3 * r + i) % 17 == 0:
                w.sow(d * (H + 8), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def falling(w):
    """That one."""
    o, f = frame(GO)
    ax = W.unit(o * 0.80 - Y * 0.60)                              # over it goes
    n = np.cross(f, ax)
    n = n if n @ Y < 0 else -n
    c = o * 628 - Y * 112
    for h in range(5):
        for s in range(4):
            w.part = "piece"
            x = -84 + 56 * s
            y = -124 + 62 * h
            for z in (-1, 1):
                w.plate(c + f * x + ax * y + n * z * 42, n, ax, (53, 15, 58), C if (h + s) % 4 else W.BLUE)
        for z in (-1, 1):
            w.plate(c + f * z * 117 + ax * (-124 + 62 * h), f, ax, (68, 14, 58), A if h % 2 else C)
    for i in range(26):                                           # and little bits, which are the size of a van
        a = 2.39996 * i
        p = o * (500 + 170 * ((i * 0.618) % 1)) - Y * (150 + 70 * ((i * 0.37) % 1)) + f * (190 * math.sin(a))
        u = W.unit(o * math.cos(a) + f * math.sin(2 * a) + Y * math.sin(a))
        w.part = "bits"
        w.plate(p, u, W.tangent_pair(u)[0], (17, 13, 21), A if i % 3 else W.BLUE)
    d = W.unit(o * 470 - Y * 150)                                 # the sea gets out of the way as fast as it can
    x, y = W.tangent_pair(d)
    for h, (r, up) in enumerate(((86, 22), (106, 60), (132, 96), (162, 126))):
        m = 20
        for i in range(m):
            a = math.tau * (i + 0.5 * (h % 2)) / m
            if h == 3 and i % 2 or h == 2 and i % 5 == 0:
                continue
            e = x * math.cos(a) + y * math.sin(a)
            if (e @ Y) > 0.35:
                continue
            w.part = "splash"
            w.plate(d * (466 + up) + e * r, W.unit(e - d * 0.45), W.unit(d + e * 0.5), (math.tau * r / m * (0.86 - 0.14 * h), 8, 41), W.BLUE if (i + h) % 3 else A)


def wave(w):
    """And here comes the part that they had not thought about."""
    o, f = frame(GO)
    d = W.unit(o * 470 - Y * 150)
    x, y = W.tangent_pair(d)
    for k, (t, H) in enumerate(((0.62, 58), (0.92, 40), (1.24, 24))):
        n = round(math.tau * 480 * math.sin(t) / 44)
        for i in range(n):
            a = math.tau * i / n
            e = x * math.cos(a) + y * math.sin(a)
            u = W.unit(d * math.cos(t) + e * math.sin(t))
            if u @ Y > -0.02:
                continue
            out = W.unit(e * math.cos(t) - d * math.sin(t))
            s = np.cross(u, out)
            for g, (back, h) in enumerate(((-30, 0.35), (-6, 0.86), (15, 0.80))):
                w.part = "wave"
                w.plate(u * (470 + H * h) + out * back, W.unit((u * 1.0 - out * 0.9, u * 1.0 - out * 0.35, out * 1.0 + u * 0.3)[g]), s, ((32, 27, 26)[g] * (0.6 + 0.4 * H / 58), 9, 41), (B, B, W.BLUE)[g])


def boats(w):
    """She did say to stand back a bit further than that."""
    o, f = frame(GO)
    base = W.unit(o * 470 - Y * 150)
    for k, (t, a) in enumerate(((0.78, 0.25), (1.08, -0.35), (1.42, 0.5))):
        x = W.unit(-Y - base * (-Y @ base))
        y = np.cross(base, x)
        e = x * math.cos(a) + y * math.sin(a)
        u = W.unit(base * math.cos(t) + e * math.sin(t))
        fw = W.unit(e * math.cos(t) - base * math.sin(t))
        lean = W.unit(u - fw * (0.42, 0.25, 0.0)[k])
        fw = W.unit(fw - lean * (fw @ lean))
        s = np.cross(lean, fw)
        c = u * (508, 494, 474)[k]
        for i in range(6):
            wide = (30, 34, 34, 32, 24, 12)[i]
            for z in (-1, 1):
                w.part = "boat"
                w.plate(c + fw * (-62 + 26 * i) + s * z * wide + lean * 14, W.unit(s * z - lean * 0.4), fw, (28, 7, 26), C)
            w.plate(c + fw * (-62 + 26 * i) + lean * 6, lean, fw, (2 * wide - 16, 6, 25), W.BLUE)
        w.part = "people"
        for i in range(3):
            person(w, c + fw * (-46 + 42 * i) + lean * 11, lean, W.unit(-fw), (A, B, C)[i], W.BLUE, ((2.8, 2.8), (1.6, 0.5), (0.7, 0.7))[(i + k) % 3], 0.72)


def bergs(w):
    for i in range(24):
        q = 0.55 + 0.235 * i
        a = -0.30 - 0.62 * ((i * 0.618) % 1)
        if q > 5.75:
            continue
        d = dirn(q, a)
        x, y = W.tangent_pair(d)
        K = 0.7 + 0.8 * ((i * 0.37) % 1)
        lean = W.unit(d + x * 0.25 * math.sin(3 * i) + y * 0.2 * math.cos(2 * i))
        for h, R in enumerate((56, 43, 27)):
            m = 6
            for j in range(m):
                e = x * math.cos(math.tau * j / m + i) + y * math.sin(math.tau * j / m + i)
                w.part = "berg"
                w.plate(d * 474 + lean * (15 + 31 * h) * K + e * R * K, W.unit(e + d * 0.35), d, (R * K * 1.02, 8, 30 * K), A if (h + i) % 2 else W.BLUE)
        w.plate(d * 474 + lean * 96 * K, lean, x, (30 * K, 9, 30 * K), W.BLUE if i % 2 else C)
        if i % 3 == 0:
            e = W.unit(d + x * 0.17)
            w.sow(e * (rise(e) + 3), e, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])


def sea(w):
    def paint(d, i, h):
        if d @ Y > 0.12:
            return ("bed", W.BLUE, False, 0)
        return ("sea", (B, W.BLUE, B)[(i // 2 + h) % 3], d @ Y < -0.75 and (i + h) % 3 == 0, 0)
    ground(w, rise, 28, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    falling(w)
    boats(w)
    wave(w)
    wall(w)
    bergs(w)
    glacier(w)
    sea(w)
    core(w)
    air.fill(w, "flake", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="boat")
    land.first(w, "people", "piece", "boat", "bits", "splash", "wave", "ice", "berg", "stripe", "snow", "sea", "bed", "core")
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
    "whole": look(frame(GO + 0.62)[0] * 1010 - Y * 420, frame(GO)[0] * 420, 106, Y),
    "falling": look(frame(GO - 0.50)[0] * 820 - Y * 400, frame(GO)[0] * 600 - Y * 60, 104, frame(GO)[0]),
    "boat": look(dirn(GO + 0.42, -1.02) * 690, dirn(GO, -0.42) * 560, 108, dirn(GO, -0.6)),
    "wall": look(dirn(1.0, -0.12) * 590, dirn(1.75, 0.06) * 590, 108, dirn(1.3, 0)),
    "top": look(dirn(2.1, 0.55) * 900, dirn(1.6, 0.16) * 620, 106, dirn(1.8, 0.4)),
    "far": look(dirn(3.6, -0.25) * 1080, Y * 60, 106, Y),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Scales", "cytoplasm": ("Thaw", "streams"), "sky": "Perfectlysafe"}
FLORA = [
    {"species": "Holly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Spruce", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.43},
    {"species": "TableCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Flounder", "Charge", 4), ("Tridacna", "Space", 4), ("Smilodon", "Mass", 2), ("Cyanea", "Time", 4), ("FanWorm", "Mass", 4))]
HIVES = []
