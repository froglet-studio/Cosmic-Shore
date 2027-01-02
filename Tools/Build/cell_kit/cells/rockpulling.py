"""Seaside rock being made: a fat roll with the letters in it, pulled out thin and long.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "rockpulling"
SEED = 4008
NAME = "It Has Got the Name All the Way Through"
DESCRIPTION = "It starts as a lump as fat as a cottage, with the letters in it as big as you are. Then they pull it, and pull it, until it is a mile long and you can put it in your pocket."
ORIGIN = {
    "maker": "a pan of sugar, and a great deal of leaning back",
    "today": "a lump with letters in it",
    "needs": "a dentist",
}
G0 = 456.0
H = W.frame([0.34, 0.86, 0.38], [-0.60, -0.20, 0.77])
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


def drum(w, part, p, q, r0, r1, m, hue, other=None):
    """A round thing from p to q, of plates."""
    v = W.unit(q - p)
    e, g = W.tangent_pair(v)
    size = np.linalg.norm(q - p)
    w.part = part
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        o = e * math.cos(b) + g * math.sin(b)
        t = W.unit(v * size + o * (r1 - r0))
        s = np.cross(v, o)
        w.plate((p + q) / 2 + o * (r0 + r1) / 2, W.unit(np.cross(s, t)) * (1 if np.cross(s, t) @ o > 0 else -1), t, (math.tau * (r0 + r1) / 2 / m * 0.93, 6, math.hypot(size, r1 - r0) * 0.96), hue if other is None or i % 2 else other)


def flat(d, f):
    return W.unit(f - d * (f @ d))


UP = Y
S1, S2 = X, Z


def rise(d):
    return 468.0


def shop(w):
    def paint(d, i, h):
        if (i // 2 + h // 2) % 2:
            return ("tile", B, (i + h) % 5 == 0, 0)
        return ("tile", W.BLUE if h % 6 else A, (i * 3 + h) % 13 == 0, 0)
    ground(w, rise, 34, paint)


TURNS = 2.62


def way(t):
    """The rock, from the fat end to the thin end, going round the world as it is pulled."""
    a = -0.35 - math.tau * TURNS * t ** 0.86
    lat = 0.62 - 1.62 * t ** 0.9
    d = (S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat)
    return d * (492 + fat(t) * 1.02 + 34 * math.exp(-9 * t))


def fat(t):
    return 9 + 158 * (1 - t) ** 5.2


N = 168


def rock(w):
    side = None
    twist = 0.0
    for i in range(N):
        t0, t1 = i / N, (i + 1) / N
        p, q = way(t0), way(t1)
        v = W.unit(q - p)
        side = W.tangent_pair(v)[0] if side is None else W.unit(side - v * (side @ v))
        up = np.cross(v, side)
        r0, r1 = fat(t0), fat(t1)
        m = 20 if r0 > 90 else 16 if r0 > 48 else 10 if r0 > 24 else 6
        for j in range(m):
            b = math.tau * (j + 0.5) / m + twist
            o = side * math.cos(b) + up * math.sin(b)
            s = np.cross(v, o)
            k = j * 10 // m
            w.part = "rock"
            w.plate((p + q) / 2 + o * (r0 + r1) / 2, o, W.unit(v * np.linalg.norm(q - p) + o * (r1 - r0)), (math.tau * (r0 + r1) / 2 / m * 0.95, 7, np.linalg.norm(q - p) * 0.96), W.BLUE if k in (2, 7) else C)
        twist += 0.012 + 0.10 * t0
    return


FONT = {"B": ("110", "101", "110", "101", "110"), "Y": ("101", "101", "010", "010", "010"), "T": ("111", "010", "010", "010", "010"), "H": ("101", "101", "111", "101", "101"),
        "E": ("111", "100", "110", "100", "111"), "S": ("111", "100", "111", "001", "111"), "A": ("010", "101", "111", "101", "101"), " ": ("000",) * 5}


def name(w):
    """BY THE SEA. It is a mile long, and it says that all the way."""
    c = way(0.0)
    n = W.unit(c - way(1 / N))                                    # the end that looks at you
    top = W.unit(UP - n * (UP @ n))
    right = np.cross(top, -n)
    c = c + n * 4
    text = "BY THE SEA "
    for k, ch in enumerate(text):
        a = math.tau * (k - 4.5) / len(text)
        u = top * math.cos(a) + right * math.sin(a)
        s = right * math.cos(a) - top * math.sin(a)
        for y in range(5):
            for x in range(3):
                if FONT[ch][y][x] == "1":
                    w.part = "letter"
                    z = 144 - 14 * y
                    w.plate(c + u * z + s * (x - 1) * 14.5 * (z / 120) ** 0.6, n, u, (13.5, 8, 13), B)
    for ring, (r, m) in enumerate(((66, 14), (44, 10), (22, 6))):
        for j in range(m):
            a = math.tau * (j + 0.5 * ring) / m
            o = top * math.cos(a) + right * math.sin(a)
            w.part = "middle"
            w.plate(c + o * r, n, o, (math.tau * r / m * 0.93, 7, 20), C if ring % 2 else A)
    w.plate(c, n, top, (22, 7, 22), C)
    for j in range(22):
        a = math.tau * (j + 0.5) / 22
        o = top * math.cos(a) + right * math.sin(a)
        w.plate(c + o * 159, n, o, (42, 7, 12), C)


def pullers(w):
    """Lean. No, more than that."""
    for i in range(30):
        t = 0.13 + 0.83 * i / 30
        p = way(t)
        v = W.unit(way(t + 0.004) - p)
        d = W.unit(p)
        s = W.unit(np.cross(d, v))
        z = (-1, 1)[i % 2]
        q = W.unit(p + s * z * (fat(t) + 34))
        f = W.unit(v - q * (v @ q))
        u = W.unit(q + f * 0.42)
        w.part = "people"
        person(w, q * 476 - f * 20, u, -f, W.BLUE if i % 3 else B, B if i % 3 else A, (1.5, 1.5), 0.98)


def sticks(w):
    """Chop, chop, chop. It says it on every one."""
    end = way(1.0)
    v = W.unit(end - way(0.995))
    d = W.unit(end)
    s = np.cross(d, v)
    for i in range(9):
        q = W.unit(end + v * (30 + 31 * i) + s * (17 * (-1) ** i))
        f = turned(q, s + v * 0.3 * math.sin(2 * i))
        w.part = "stick"
        w.plate(q * 488, q, f, (15, 15, 72), C)
        w.plate(q * 488 + f * 39, f, q, (13, 5, 13), W.BLUE)
    for k in range(10):                                           # boxes of it, for the shops
        a = math.tau * k / 10
        lat = -1.18
        b = W.unit((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))
        f = turned(b, UP)
        s = np.cross(b, f)
        for z in (-1, 1):
            w.part = "box"
            w.plate(b * 502 + s * z * 27, s, f, (50, 6, 74), B)
            w.plate(b * 502 + f * z * 37, f, s, (50, 6, 50), B)
        for j in range(6):
            w.part = "stick"
            w.plate(b * 520 + s * (j % 3 - 1) * 15 + f * (j // 3 - 0.5) * 30, s, W.unit(b + f * 0.12 * math.sin(j + k)), (12, 12, 78), (C, A, C)[(j + k) % 3])


def pans(w):
    """Do not touch that. It is a hundred and fifty degrees."""
    for k in range(5):
        a = 1.9 + 0.62 * k
        lat = 0.98 if k % 2 else 0.62
        d = W.unit((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))
        if min(np.linalg.norm(way(t / 60) - d * 500) - fat(t / 60) for t in range(61)) < 80:
            continue
        c = d * 474
        x, y = W.tangent_pair(d)
        drum(w, "pan", c + d * 34, c + d * 86, 42, 62, 11, A)
        drum(w, "pan", c + d * 6, c + d * 32, 48, 48, 9, B)
        for j in range(5):
            b = math.tau * j / 5
            o = x * math.cos(b) + y * math.sin(b)
            w.part = "sugar"
            w.plate(c + d * 78 + o * 26, W.unit(d + o * 0.2), o, (30, 9, 36), C)
        for j in range(8):
            R = 17 + 7 * j
            b = 1.9 * j + k
            w.part = "steam"
            w.plate(c + d * (112 + 44 * j) + (x * math.cos(b) + y * math.sin(b)) * (6 + 6 * j), d, x * math.cos(b) - y * math.sin(b), (R * 1.3, R * 0.6, R), W.BLUE)


def hung(w):
    """Coils of it, hung up to cool, from the ceiling."""
    for k in range(7):
        a = math.tau * k / 7 + 0.3
        lat = 0.34 * math.sin(2.3 * k)
        d = W.unit((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))
        x, y = W.tangent_pair(d)
        n = 40
        P = lambda f: d * (850 + 34 * 5 * f) + (x * math.cos(math.tau * 5 * f) + y * math.sin(math.tau * 5 * f)) * (30 + 58 * math.sin(math.pi * f))
        for i in range(n):
            p, q = P(i / n), P((i + 1) / n)
            w.part = "coil"
            v = W.unit(q - p)
            w.plate((p + q) / 2, W.unit((p + q) / 2 - d * (((p + q) / 2) @ d)), v, (17, 14, np.linalg.norm(q - p) * 0.94), (C, W.BLUE, C, C)[i % 4] if k % 2 else (A, A, W.BLUE, B)[i % 4])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    name(w)
    sticks(w)
    rock(w)
    pullers(w)
    pans(w)
    hung(w)
    shop(w)
    core(w)
    air.fill(w, "shell", "rope", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="letter")
    land.first(w, "letter", "middle", "stick", "people", "rock", "sugar", "pan", "box", "coil", "steam", "tile", "core")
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
    "whole": look(W.unit(W.unit(way(0.0)) + W.unit(way(0.0) - way(0.01)) * 1.25 + UP * 0.35) * 1010, UP * 60, 104, UP),
    "name": look(way(0.0) + W.unit(way(0.0) - way(0.01)) * 300 + W.unit(way(0.0)) * 40, way(0.02), 96, UP),
    "along": look(way(0.05) + W.unit(way(0.05)) * 250, way(0.17), 104, W.unit(way(0.1))),
    "pull": look(way(0.36) + W.unit(way(0.36)) * 120, way(0.42), 104, W.unit(way(0.4))),
    "sticks": look(-UP * 760 + S1 * 260 + S2 * 160, -UP * 480 + S1 * 60, 104, S1),
    "far": look(-way(0.0) * 1.35 + UP * 330, UP * 0, 108, UP),
}
PARTS = {"nucleus": "Feast", "membrane": "Bookstacks", "cytoplasm": ("Promenade", "layers"), "sky": "Seaside"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Amphiprion", "Time", 4), ("CoconutCrab", "Space", 4), ("Physalia", "Charge", 4), ("SeaDragon", "Mass", 4), ("Pagurus", "Charge", 4))]
HIVES = []
