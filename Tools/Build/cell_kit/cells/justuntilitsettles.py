"""A volcano with a saucepan lid on it, and people sitting on the lid.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "justuntilitsettles"
SEED = 4581
NAME = "Just Until It Settles Down"
DESCRIPTION = "It was making a noise, so they made a lid. It took nine blacksmiths. It fits quite well, except that it rattles, and a bit of red keeps coming out round the edge and running down, and so everybody in the town takes turns to go up and sit on it, forty at a time, with a cushion. Somebody has suggested turning down the heat. Fly in under the rim where it has lifted up."
ORIGIN = {
    "maker": "nine blacksmiths",
    "today": "a lid that nearly fits",
    "needs": "forty people and forty cushions",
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
    return table(d, 470, 0.9)


RT, RB, HT = 138, 404, 330                                        # the mountain: its mouth, its foot, its height


def slope(t):
    """down the side of it, nought at the rim"""
    return RT + (RB - RT) * t ** 0.8, HT * (1 - t) ** 1.25


def about(q):
    return F * math.cos(q) + S * math.sin(q)


RUNS = (0.1, 1.0, 1.75, 2.9, 3.9, 4.6, 5.5)


def mountain(w):
    m0 = 13
    for i in range(m0):
        r0, y0 = slope(i / m0)
        r1, y1 = slope((i + 1) / m0)
        m = int(math.tau * (r0 + r1) / 2 / 46)
        for j in range(m):
            q = math.tau * (j + 0.5 * (i % 2)) / m
            o = about(q)
            v = W.unit(o * (r1 - r0) + UP * (y1 - y0))
            n = np.cross(np.cross(v, o), v)
            n = W.unit(o * (y0 - y1) + UP * (r1 - r0))
            near = min(abs((q - x - 0.13 * math.sin(3 * i / m0 + x) + math.pi) % math.tau - math.pi) for x in RUNS)
            red = near * r1 < 26 and i < 5 + 7 * ((q * 1.7) % 1)
            w.part = "lava" if red else "rock"
            w.plate(G(0, (y0 + y1) / 2 + (5 if red else 0), 0) + o * (r0 + r1) / 2, n, v, (math.tau * (r0 + r1) / 2 / m * 0.97, 11, math.hypot(r1 - r0, y1 - y0) * 0.98), C if red else B if (i + 2 * j) % 4 else W.BLUE)
    w.part = "pot"                                                # it is hollow, all the way down
    for i in range(7):
        r = RT - 5 - 5 * i
        m = 18
        for j in range(m):
            q = math.tau * (j + 0.5 * (i % 2)) / m
            w.plate(G(0, HT - 26 - 37 * i, 0) + about(q) * r, about(q), UP, (math.tau * r / m * 0.96, 9, 35), (C if (i + j) % 3 == 0 else B) if i > 2 else W.BLUE if (i + j) % 2 else B)
    w.part = "lava"
    for r, m in ((24, 6), (62, 13), (92, 17)):
        for j in range(m):
            q = math.tau * j / m
            w.plate(G(0, 52 + 6 * math.sin(3 * j), 0) + about(q) * r, W.unit(UP + about(2 * q) * 0.2), about(q), (math.tau * r / m * 0.94, 8, 34), C if j % 4 else W.BLUE)
    w.part = "bubble"
    for i in range(9):
        q, r = 2.4 * i, 26 * math.sqrt(i * 0.9)
        hoop(w, G(0, 70 + 22 * (i % 4), 0) + about(q) * r, UP, F, 9 + 3 * (i % 3), 6, 14, 6, (C, A), tilt=0.5)


TILT = W.unit(UP - F * 0.17)                                      # it has lifted up on this side
LX = W.unit(F - TILT * (F @ TILT))


def on(r, q, y=0.0):
    s = np.cross(TILT, LX)
    return G(0, HT + 34, 0) + (LX * math.cos(q) + s * math.sin(q)) * r + TILT * (y + 34 * (1 - (r / 160) ** 2))


def lid(w):
    w.part = "lid"
    for k, r in enumerate((26, 58, 90, 122, 150)):
        m = max(6, int(math.tau * r / 38))
        for j in range(m):
            q = math.tau * (j + 0.5 * (k % 2)) / m
            a, b = on(r - 16, q), on(r + 16, q)
            v = W.unit(b - a)
            c = on(r, q)
            t = W.unit(np.cross(TILT, W.unit(on(r, q) - on(0, 0) - TILT * ((on(r, q) - on(0, 0)) @ TILT))))
            w.plate(c, W.unit(np.cross(v, t)), v, (math.tau * r / m * 0.97, 9, 32), W.BLUE if (j + k) % 4 == 0 else A)
    for j in range(30):
        q = math.tau * j / 30
        c = on(164, q, -8)
        o = W.unit(c - on(0, 0, -34 + 34 * (1 - (164 / 160) ** 2)))
        w.plate(c, o, W.unit(np.cross(TILT, o)), (24, 9, 33), A if j % 3 else W.BLUE)
    w.part = "knob"
    for h in range(4):
        hoop(w, on(0, 0, 14 + 17 * h), TILT, LX, (11, 21, 26, 14)[h], (6, 8, 9, 6)[h], 17, 9, (B, W.BLUE) if h == 0 else (B,), tilt=(0, -0.5, 0.2, 1.0)[h])
    w.part = "handle"
    for e in (-1, 1):
        for k in range(5):
            a = math.pi * (k + 0.5) / 5
            w.plate(on(168, math.pi / 2 * e) + np.cross(TILT, LX) * e * 26 * math.sin(a) + LX * 36 * math.cos(a), TILT, W.unit(-LX * math.sin(a) + np.cross(TILT, LX) * e * math.cos(a)), (12, 11, 25), B)
    n = 0
    for r, m in ((62, 9), (100, 13), (138, 18)):
        for j in range(m):
            q = math.tau * (j + 0.3) / m
            c = on(r, q, 5)
            o = W.unit(c - on(0, 0) - TILT * ((c - on(0, 0)) @ TILT))
            n += 1
            w.part = "cushion"
            w.plate(c + TILT * 4, TILT, o, (22, 8, 22), (C, B)[n % 2])
            w.part = "sitter"
            hue = (B, C, W.BLUE)[n % 3]
            w.plate(c + TILT * 20, o, TILT, (18, 13, 26), hue)
            w.plate(c + TILT * 41, TILT, o, (13, 14, 13), W.BLUE)
            w.plate(c + TILT * 50, TILT, o, (15, 6, 15), (C, B, B)[n % 3])
            for e in (-1, 1):
                t = np.cross(TILT, o)
                w.plate(c + TILT * 12 + o * 17 + t * 6 * e, TILT, o, (7, 7, 24), W.BLUE)
                stick(w, c + TILT * 28 + t * 10 * e, c + TILT * 14 + t * 17 * e - o * 3, 5, 5, hue)


def out(w):
    w.part = "steam"
    for i in range(26):
        q = -0.8 + 1.6 * ((i * 0.618) % 1)
        t = (i % 5) / 5
        p = on(186 + 110 * t, q, -12 + 46 * t)
        g = 17 + 20 * t
        w.plate(p, W.unit(UP + S * math.sin(3 * i)), F, (g, g * 0.6, g), W.BLUE)
    w.part = "spark"
    for i in range(44):
        q = -0.7 + 1.4 * ((i * 0.618) % 1)
        t = ((i * 0.37) % 1)
        p = on(176 + 150 * t, q, 6 + 130 * t - 190 * t * t)
        w.plate(p, W.unit(about(i) + UP), W.unit(about(q) + UP * (0.8 - 2 * t)), (7, 6, 21), C)


def town(w):
    w.part = "stair"                                              # the way up, and it is their turn next
    for i in range(34):
        t = 0.98 - 0.93 * i / 33
        r, y = slope(t)
        q = math.pi + 0.5 * math.sin(4 * t)
        o = about(q)
        w.plate(G(0, y + 11, 0) + o * (r + 6), UP, np.cross(UP, o), (17, 8, 40), W.BLUE if i % 2 else C)
        if i % 3 == 1:
            w.part = "sitter"
            person(w, G(0, y + 15, 0) + o * (r + 6), UP, -o, (A, C, B)[i // 3 % 3], (B, A, C)[i // 3 % 3], (0.4, 1.4), 0.62)
            w.part = "cushion"
            w.plate(G(0, y + 48, 0) + o * (r - 6) + np.cross(UP, o) * 14, UP, o, (17, 7, 17), (C, B)[i % 2])
            w.part = "stair"

    def clear(d, x, z):
        return d @ UP > 0.72

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (A, W.BLUE, C)[k % 3], (C, B, A)[k % 3], 1.2, 1 + k % 3, C if k % 3 != 2 else A)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        return ("land", (A if d @ S > -0.1 else B) if (i + 2 * h) % 5 < 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(2 * q + 3 * math.sin(2 * lat))) < 0.25 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lid(w)
    out(w)
    mountain(w)
    town(w)
    core(w)
    air.fill(w, "pot", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="chair")
    land.first(w, "sitter", "cushion", "knob", "handle", "spark", "bubble", "steam", "stair", "lid", "lava", "pot", "rock", "window", "house", "roof", "land", "core", "core")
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
    "whole": look(F * 700 + S * 380 + UP * 960, UP * 700, 104, UP),
    "lifted": look(G(296, 306, 9), G(20, 350, 0), 104, UP),
    "pot": look(G(40, 110, 20), G(-10, 400, 0), 110, F),
    "sitting": look(G(-130, 470, -190), G(30, 390, 20), 102, UP),
    "stair": look(G(-420, 130, 110), G(-170, 260, 0), 104, UP),
    "far": look(-F * 700 + S * 600 + UP * 900, UP * 660, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Lidwasloose", "cytoplasm": ("Cinders", "streams"), "sky": "Notyetthought"}
FLORA = [
    {"species": "Acacia", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.5},
    {"species": "DragonTree", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Oryx", "Charge", 2), ("Watusi", "Time", 2), ("Betta", "Space", 4), ("Solifuge", "Mass", 4), ("Sidewinder", "Time", 3))]
HIVES = []
