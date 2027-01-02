"""There are houses all along the minute hand, and every hour they are upside down.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "streetontheminutehand"
SEED = 4664
NAME = "Everything Off the Shelves, It Is Nearly Half Past"
DESCRIPTION = "They nail the beds down. The milk is delivered at a quarter to because it is level. The ones who live by the middle hardly notice and will not stop talking about it. On the hour hand it is cheaper and nothing has ever happened. The two streets meet twenty-two times a day and hand things over. There is a girl who jumps off at the twelve to go to school. In the seconds there is only one man and he is holding on. Fly along the street from the middle to the end, and in behind the numbers."
ORIGIN = {
    "maker": "whoever thought it was a good address",
    "today": "one clock, at twenty-four minutes past",
    "needs": "another nail in the bed",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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


def at(x, z, h, t0=0.0):
    # x along the river, z across it, h above the water, all bent round the world
    t = t0 + x / (R + 40)
    q = z / (R + 40)
    d = (UP * math.cos(t) + F * math.sin(t)) * math.cos(q) + S * math.sin(q)
    return d * (R + h)


def axes(x, z, t0=0.0):
    d = W.unit(at(x, z, 0, t0))
    f = W.unit(at(x + 1, z, 0, t0) - at(x - 1, z, 0, t0))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def home(w, d, f, hue, tile, k, floors=1, glass=A):
    s = np.cross(d, f)
    c = d * (rise(d) + 2)
    high = 50 * floors
    w.part = "window"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * 37 + s * g * 21 + d * (28 + 48 * h)) * k, f, d, (17 * k, 5 * k, 23 * k), glass)
    w.part = "house"
    for h in range(floors):
        for g in (-1, 1):
            w.plate(c + (f * g * 29 + d * (25 + 49 * h)) * k, f, s, (46 * k, 9 * k, 84 * k), hue)
            w.plate(c + (s * g * 40 + d * (25 + 49 * h)) * k, s, f, (46 * k, 9 * k, 47 * k), hue)
    w.part = "roof"
    for g in (-1, 1):
        w.plate(c + (f * g * 23 + d * (high + 15)) * k, W.unit(d + f * g * 0.7), s, (56 * k, 9 * k, 100 * k), tile)


def spread(w, n, clear, put):
    # the rest of the world, evenly, keeping out of the way
    k = 0
    for v in W.fibonacci(n):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R
        if clear(d, x, z):
            continue
        k += 1
        put(k, d, x, z)


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def on(x, z):
    """the ground there, and up"""
    d = W.unit(at(x, z, 0))
    return d * rise(d), d


BASE = R + 10.0


def G(x, y, z):
    """a flat floor, laid on the top of the world, so that what stands on it stands up straight"""
    return UP * (BASE + y) + F * x + S * z


def table(d, reach, down):
    """how high the ground is: level out to reach, and then down to the ball by an angle"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    e = math.atan2(reach, BASE)
    if t < e:
        return BASE / math.cos(t)
    top = BASE / math.cos(e)
    return R + 6 + (top - R - 6) * smooth(down, e, t)


class Bigger:
    """draws what it is given, k times as big, round c"""

    def __init__(self, w, c, k):
        self.w, self.c, self.k = w, c, k

    @property
    def part(self):
        return self.w.part

    @part.setter
    def part(self, name):
        self.w.part = name

    def plate(self, p, n, along, size, team):
        self.w.plate(self.c + (p - self.c) * self.k, n, along, tuple(x * self.k for x in size), team)


def at_(t, z=0.0, y=0.0):
    """t along the street, z across it, y up"""
    d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(z / R) + S * math.sin(z / R))
    f = W.unit(F * math.cos(t) - UP * math.sin(t))
    return d * (R + 12 + y), d, f, np.cross(d, f)


def hs(w, c, u, f, hue, tile, fl=1, k=1.0, glass=None):
    """a house that can stand on anything"""
    s = np.cross(u, f)
    glass = glass if glass is not None else (C if hue != C else A)
    w.part = "roof"
    for e in (-1, 1):
        w.plate(c + (u * (48 * fl + 22) + s * 21 * e) * k, W.unit(u + s * 0.75 * e), f, (54 * k, 8 * k, 92 * k), tile)
    w.part = "door"
    w.plate(c + (f * 45 + u * 20) * k, f, u, (19 * k, 6 * k, 38 * k), tile)
    w.part = "window"
    for h in range(fl):
        for e in (-1, 1):
            for x in (-22, 22):
                w.plate(c + (s * 38 * e + f * x + u * (27 + 48 * h)) * k, s, u, (17 * k, 6 * k, 22 * k), glass)
            if h or e:
                w.plate(c + (f * 45 + s * 21 * e + u * (28 + 48 * h)) * k, f, u, (12 * k, 6 * k, 20 * k), glass)
    w.part = "house"
    for h in range(fl):
        for e in (-1, 1):
            w.plate(c + (s * 30 * e + u * (24 + 48 * h)) * k, s, f, (45 * k, 8 * k, 78 * k), hue)
            w.plate(c + (f * 37 * e + u * (24 + 48 * h)) * k, f, s, (45 * k, 8 * k, 50 * k), hue)


def rise(d):
    """and this is the middle, where they hardly notice"""
    return R + 9


def out(m):
    """which way it is, m minutes past"""
    a = math.tau * m / 60
    return UP * math.cos(a) - S * math.sin(a), W.unit(UP * math.sin(a) + S * math.cos(a))


def hand(w, m, r0, r1, half, hue, off):
    """v goes along the street, and u is up, for now"""
    v, u = out(m)
    n = int((r1 - r0) / 38)
    w.part = "hand"
    for i in range(n):
        r = r0 + (r1 - r0) * (i + 0.5) / n
        wide = half * (1 if i < n - 4 else (n - i) / 5)
        for j in range(4):
            w.plate(v * r + F * (off + wide * (j - 1.5) / 2), u, v, (wide / 2 * 0.96, 26, (r1 - r0) / n * 0.96), hue if (i + j) % 3 else W.BLUE)
    return v, u


def houses(w):
    v, u = hand(w, 24, 486, 1086, 118, C, 40)
    n = 0
    for side in (1, -1):                                          # there is a street underneath as well
        q = u * side
        for i in range(5):
            for e in (-1, 1):
                n += 1
                r = 536 + 98 * i
                hs(w, v * r + F * (40 + 74 * e) + q * 14, q, -F * e, (B, A, W.BLUE)[n % 3], (A, C, B)[n % 3], 1 + (n % 3 == 1), 0.88)
        for i in range(7):
            r = 520 + 70 * i
            w.part = "man"
            person(w, v * r + F * (40 + 13 * (-1) ** i) + q * 14, q, v * (-1) ** i, (A, C, W.BLUE)[i % 3], (B, C, A)[i % 3], (2.7, 2.7) if i % 2 else (1.5, 1.5), 0.72)
        w.part = "lamp"                                           # they hang the way they like
        for i in range(5):
            p = v * (585 + 98 * i) + F * 40 + q * 14
            for h in range(3):
                w.plate(p + q * (17 + 32 * h), F, q, (8, 8, 30), W.BLUE)
            k = p + q * 106
            w.plate(k - UP * 13, F, UP, (4, 4, 20), W.BLUE)
            w.plate(k - UP * 33, F, UP, (20, 20, 22), C)
    v, u = hand(w, 7, 486, 826, 104, A, -96)                      # it is cheaper here
    for i in range(3):
        for e in (-1, 1):
            n += 1
            hs(w, v * (540 + 96 * i) + F * (-96 + 62 * e) + u * 14, u, -F * e, (B, W.BLUE, C)[n % 3], (C, B, B)[n % 3], 1, 0.84)
    for i in range(4):
        w.part = "man"
        person(w, v * (530 + 80 * i) - F * 96 + u * 14, u, -v, W.BLUE, (B, C)[i % 2], (0.3, 0.3), 0.72)
    v, u = out(41)                                                # there is only one man in the seconds
    w.part = "second"
    for i in range(17):
        w.plate(v * (490 + 35 * i) + F * 158, u, v, (15, 11, 33), B)
    hoop(w, v * 1000 + F * 158, F, v, 34, 10, 21, 10, (B, W.BLUE), tilt=9)
    w.part = "man"
    c = v * 842 + F * 172
    person(w, c - UP * 104, UP, -F, C, A, (2.95, 2.95), 0.95)


def face(w):
    for i in range(60):                                           # they can see right up the numbers
        v, u = out(i + 0.5)
        for j in range(8):
            r = 520 + 77 * j
            wide = math.tau * r / 60
            if (i + j) % 2 and j < 4:
                continue
            w.part = "face"
            w.plate(v * r - F * 208, F, v, (min(wide * (1.96 if j < 4 else 0.97), 112), 9, 73), B if (i // 5 + j) % 4 else W.BLUE)
        v, u = out(i)
        w.part = "tick"
        w.plate(v * 1112 - F * 180, F, v, (19 if i % 5 else 34, 22, 40 if i % 5 else 58), C)
    for i in range(12):
        v, u = out(5 * i if i else 0)
        c = v * 985 - F * 178
        text = ("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")[i]
        across = -u                                               # so that it reads from the front
        x = -(len(text) - 1) * 13.0
        w.part = "number"
        for ch in text:
            legs = {"I": ((0, 0),), "V": ((0.17, 8), (-0.17, -8)), "X": ((0.3, 0), (-0.3, 0))}[ch]
            for h, (lean, dx) in enumerate(legs):
                w.plate(c + across * (x + dx) + F * 9 * h, F, W.unit(v + across * lean), (11, 9, 84), C)
            x += 26


def rest(w):
    """round the back it is all wheels"""
    for k, (y, x, r, hue) in enumerate(((230, 180, 150, C), (-190, 250, 120, A), (-60, -290, 170, B), (330, -170, 105, A), (-360, -60, 130, C))):
        c = UP * y + S * x - F * (505 + 38 * (k % 3))
        w.part = "wheel"
        n = int(r / 7)
        hoop(w, c, F, UP, r, n, math.tau * r / n * 0.98, 25, (hue, hue, W.BLUE))
        hoop(w, c, F, UP, r + 19, n, math.tau * r / n * 0.5, 25, (hue,))
        for h in range(6):
            o = UP * math.cos(math.tau * h / 6 + k) + S * math.sin(math.tau * h / 6 + k)
            w.plate(c + o * (r * 0.55), F, o, (16, 18, r * 0.72), hue if h % 2 else W.BLUE)
        hoop(w, c, F, UP, 20, 7, 18, 40, (W.BLUE,))

    def clear(d, x, z):
        return abs(d @ F) < 0.34 or d @ F < -0.3

    def put(k, d, x, z):                                          # and on the front, in the middle
        f = turned(d, UP)
        if k % 3 == 0:
            hs(w, d * (rise(d) + 4), d, f, (W.BLUE, B, A)[k // 3 % 3], C, 1, 0.9)
        elif k % 3 == 1:
            w.part = "man"
            person(w, d * (rise(d) + 4), d, f, (C, A)[k % 2], B, (0.4, 0.4), 0.8)
        else:
            w.part = "bolt"
            hoop(w, d * (rise(d) + 10), d, f, 22, 6, 24, 18, (C,))
    spread(w, 90, clear, put)

    def paint(d, i, h):
        return ("hub", (A, W.BLUE, C, A)[(h + i // 4) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, F)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int(q * 24 / math.tau) % 2 else B), 0) if abs(lat) < 0.3 else (W.BLUE if int((lat + 2) * 7) % 2 else A, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    houses(w)
    face(w)
    rest(w)
    core(w)
    air.fill(w, "clock", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "man", "lamp", "second", "window", "door", "house", "roof", "number", "tick", "hand", "face", "bolt", "wheel", "hub", "core", "core")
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
    "whole": look(F * 1080 + UP * 120 + S * 160, UP * 0 - F * 100, 104, UP),
    "street": look(out(24)[0] * 484 + F * 40 + out(24)[1] * 122, out(24)[0] * 900 + F * 40 + out(24)[1] * 50, 106, out(24)[1]),
    "below": look(out(24)[0] * 1120 + F * 200 - out(24)[1] * 190, out(24)[0] * 700 + F * 20 - out(24)[1] * 60, 104, UP),
    "second": look(out(41)[0] * 760 + F * 420 + UP * 60, out(41)[0] * 860 + F * 120, 100, UP),
    "numbers": look(out(12)[0] * 960 + F * 60, out(18)[0] * 900 - F * 130, 106, UP),
    "back": look(-F * 1060 + UP * 260 + S * 100, -F * 300, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Orbits", "cytoplasm": ("Splinter", "even"), "sky": "Quarterpast"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WeaverBird", "Mass", 4), ("Dachshund", "Time", 4), ("Earwig", "Charge", 4), ("Starling", "Space", 4), ("Tapirus", "Space", 2))]
HIVES = []
