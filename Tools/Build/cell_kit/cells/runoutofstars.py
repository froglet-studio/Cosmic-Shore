"""People on very tall ladders putting up the night, which comes on rolls, like wallpaper.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "runoutofstars"
SEED = 4573
NAME = "They Have Run Out of Stars on This Side"
DESCRIPTION = "It is dark blue with stars on it, and it comes in rolls as wide as a street, and it has to be pasted on to the sky from the bottom to the top before everybody goes to bed. They start in the east. There are forty ladders up already, with a man at the top of each one with a big brush, and somebody down in the garden shouting that it is not straight. Fly up under the paper and along to where the day is still showing."
ORIGIN = {
    "maker": "whoever puts the lamps out in the shop",
    "today": "forty ladders and one very big pot of paste",
    "needs": "another box of stars",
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


def rise(d):
    return 470 + 14 * smooth(0.95, 0.6, d @ UP) * math.sin(6 * (d @ X) + 1) * math.cos(5 * (d @ Z))


N = 34                                                            # rolls to go right round
SKY = 938


def up(el, az):
    return UP * math.sin(el) + (F * math.cos(az) + S * math.sin(az)) * math.cos(el)


def done(j):
    """how high up they have got with this one: they began in the east"""
    a = abs(((j + 0.5) / N * math.tau - math.pi / 2 + math.pi) % math.tau - math.pi) / math.pi
    return -0.55 + 1.93 * smooth(0.99, 0.42, a) - 0.13 * (j % 2)


def night(w):
    for j in range(N):
        az = math.tau * (j + 0.5) / N
        top = done(j)
        if top < -0.38:
            continue
        rows = max(1, int((top + 0.55) * SKY / 84))
        for i in range(rows):
            el = -0.55 + (top + 0.55) * (i + 0.5) / rows
            d = up(el, az)
            v = W.unit(up(el + 0.01, az) - d)
            s = np.cross(d, v)
            wide = math.tau * SKY * math.cos(el) / N * 0.985
            if wide < 16:
                continue
            w.part = "paper"
            w.plate(d * SKY, d, v, (wide, 6, (top + 0.55) * SKY / rows * 0.99), W.BLUE if (i + 3 * j) % 6 == 0 else B)
            w.part = "star"
            if (j * 5 + i * 3) % 4 < 2 and wide > 50:
                o = d * (SKY - 9) + s * wide * 0.27 * math.sin(4 * i + j) + v * 18 * math.cos(3 * j + i)
                g = 13 + 11 * ((i * 0.618 + j * 0.37) % 1)
                a = 0.5 * math.sin(i + j)
                for k in range(2):
                    x = v * math.cos(a + k * math.pi / 2) + s * math.sin(a + k * math.pi / 2)
                    w.plate(o - d * 6 * k, d, x, (g * 0.34, 5, g * 1.9), C)
        if top < 1.2:                                             # the rest of the roll
            d = up(top + 0.02, az)
            v = W.unit(up(top + 0.03, az) - d)
            s = np.cross(d, v)
            wide = math.tau * SKY * math.cos(top) / N * 0.96
            w.part = "roll"
            r = 17 + 7 * (1.2 - top)
            for i in range(2):
                hoop(w, d * (SKY - r - 5) + s * wide * (i - 0.5) / 2, s, v, r, 8, wide / 2 * 0.97, 7, (C, C, A))


def crew(w):
    for j in range(N):
        az = math.tau * (j + 0.5) / N
        top = done(j)
        if not -0.3 < top < 1.2:
            continue
        el = min(top - 0.045, 1.12)
        q1 = up(el, az) * (SKY - 44)
        d0 = up(el - 0.32 if el > 0.3 else el + 0.3, az)
        q0 = d0 * (rise(d0) + 2)
        v = W.unit(q1 - q0)
        L = np.linalg.norm(q1 - q0)
        s = W.unit(np.cross(W.unit(q1), v))
        n = W.unit(np.cross(s, v))
        w.part = "ladder"
        m = 6
        for e in (-1, 1):
            for k in range(m):
                w.plate(q0 + v * L * (k + 0.5) / m + s * 17 * e * (1.3 - 0.4 * k / m), n, v, (8, 8, L / m * 0.99), A)
        for k in range(int(L / 26)):
            w.plate(q0 + v * 26 * (k + 0.5), v, s, (7, 6, 32 * (1.3 - 0.4 * 26 * k / L)), W.BLUE if k % 2 else A)
        w.part = "crew"
        u = W.unit(v)
        out = W.unit(up(el, az) - u * (up(el, az) @ u))
        p = q0 + v * (L - 74) - out * 9
        person(w, p, u, out, (C, W.BLUE, A)[j % 3], (A, C)[j % 2], (2.3, 1.3), 1.05)
        w.part = "brush"
        t = p + u * 100 + out * 22
        stick(w, p + u * 66 + out * 12, t, 6, 6, W.BLUE)
        w.plate(t, u, s, (13, 17, 42), C)


def garden(w):
    w.part = "table"                                              # where it is being cut and pasted
    d, f = UP, F
    for i in range(6):
        w.plate(G(-110 + 44 * i, 42, 0), UP, F, (62, 8, 43), W.BLUE if i % 2 else C)
        if i % 5 == 0:
            for e in (-1, 1):
                stick(w, G(-110 + 44 * i, 38, 24 * e), G(-110 + 44 * i, 0, 34 * e), 8, 8, W.BLUE)
    w.part = "paper"
    for i in range(7):
        w.plate(G(-90 + 40 * i, 50 - (14 if i > 5 else 0), 0), W.unit(UP + F * (0.7 if i > 5 else 0)), F, (44, 5, 39), B)
    w.part = "star"
    for i in range(6):
        for k in range(2):
            w.plate(G(-80 + 36 * i, 56 + 4 * k, 10 * math.sin(4 * i)), UP, F * math.cos(1.57 * k + i) + S * math.sin(1.57 * k + i), (5, 4, 20), C)
    w.part = "pot"
    for h in range(3):
        hoop(w, G(30, 18 + 27 * h, 118), UP, F, 42 + 5 * h, 11, 27, 8, (A, W.BLUE) if h == 1 else (A,), off=0.5 * (h % 2))
    w.plate(G(30, 74, 118), UP, F, (72, 6, 72), W.BLUE)
    stick(w, G(30, 66, 118), G(70, 164, 150), 10, 10, C)
    w.part = "roll"
    for i in range(15):                                           # still to do
        k, row = (i, 0) if i < 8 else (i - 8, 1)
        hoop(w, G(-40 + 0 * k, 20 + 34 * row, -108 - 39 * k - 19 * row), F, UP, 18, 8, 120, 7, (C, C, W.BLUE))
    w.part = "crew"                                               # it is not straight
    for i, (x, z, a, g) in enumerate(((-150, 90, (2.7, 2.4), 1.0), (-176, 60, (0.4, 0.4), 0.55), (90, 60, (1.2, 1.2), 0.9), (-60, 62, (1.2, 1.2), 0.9), (150, -60, (2.7, 0.4), 0.9), (-190, -60, (0.4, 0.4), 0.9))):
        person(w, G(x, 3, z), UP, W.unit(S * (1 if z < 0 else -1) + F * 0.4 * math.sin(i)), (A, C, B)[i % 3], (C, A, A)[i % 3], a, g)

    def clear(d, x, z):
        return d @ UP > 0.82

    def put(k, d, x, z):
        f = turned(d, UP)
        if k % 4 == 3:
            w.part = "trunk"
            c = d * rise(d)
            w.plate(c + d * 22, f, d, (12, 12, 42), W.BLUE)
            w.part = "leaf"
            for h in range(3):
                hoop(w, c + d * (54 + 23 * h), d, f, (27, 34, 18)[h], (7, 8, 5)[h], 26, 8, (A, A, W.BLUE), tilt=(-0.5, 0.2, 1.0)[h])
            return
        home(w, d, f, (C, A, W.BLUE)[k % 3], (A, C, C)[k % 3], 1.25, 1 + k % 3, C if k % 3 else A)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        return ("lawn", (A if d @ S < 0.25 else W.BLUE) if (i + h) % 3 else (C if d @ S > 0.25 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(5 * q)) < 0.12 or abs(lat) < 0.07 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    crew(w)
    night(w)
    garden(w)
    core(w)
    land.first(w, "crew", "brush", "star", "pot", "table", "roll", "ladder", "paper", "window", "house", "roof", "leaf", "trunk", "lawn", "core", "core")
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
    "whole": look(up(0.35, -1.75) * 900, up(0.55, 1.4) * 620, 108, UP),
    "ladders": look(up(0.72, -0.35) * 720, up(0.62, 0.45) * 880, 106, UP),
    "table": look(G(-250, 110, 150), G(40, 70, -20), 104, UP),
    "under": look(up(0.6, 1.0) * 640, up(0.9, 1.9) * 930, 108, UP),
    "edge": look(up(0.95, 2.6) * 800, up(0.55, 3.3) * 900, 106, UP),
    "far": look(up(-0.05, -1.4) * 1010, up(0.4, 1.6) * 500, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Lampions", "cytoplasm": ("Midnight", "clumps"), "sky": "Lamplighters"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Whale", "Space", 2), ("Vipera", "Charge", 4), ("SeaAngel", "Time", 4), ("Tarsier", "Mass", 4), ("Deinopis", "Space", 4))]
HIVES = []
