"""A factory where they make thunder, with a very big drum and a chute full of cannon balls.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "pleasekeepthenoisedown"
SEED = 4575
NAME = "That One Was Only a Practice"
DESCRIPTION = "The order comes up on a bit of paper, and it says how long and how far away. For a near one they let forty iron balls go down a wooden chute that goes round and round the inside of the building and ends on a sheet of tin. For a far one a man just rolls a barrel about in the attic. Fly down the chute with the balls behind you."
ORIGIN = {
    "maker": "a man who does the weather for the theatre as well",
    "today": "forty iron balls, a chute and a sheet of tin",
    "needs": "a bit of paper that says how far away",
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
    return table(d, 470, 0.95) + 5 * math.sin(9 * (d @ X)) * math.sin(8 * (d @ Z))


TR, TH = 212, 430                                                 # the works: how wide, and how high


def chute(t):
    q = math.tau * 3.2 * t + 0.6
    r = 148
    return G(r * math.cos(q), 392 - 330 * t, r * math.sin(q))


def works(w):
    m = 26
    for h in range(14):
        for j in range(m):
            q = math.tau * (j + 0.5 * (h % 2)) / m
            o = F * math.cos(q) + S * math.sin(q)
            near = min(q % math.tau, math.tau - q % math.tau)
            if h < 4 and near < 0.36:                             # the big door
                continue
            if h % 4 == 2 and j % 3 == 0:
                w.part = "window"
                w.plate(G(0, 18 + 31 * h, 0) + o * (TR + 1), o, UP, (31, 6, 24), C)
                continue
            if h in (5, 9) and j % 3 == 1:                        # left open, or it would lift the roof off
                continue
            w.part = "wall"
            w.plate(G(0, 18 + 31 * h, 0) + o * TR, o, UP, (math.tau * TR / m * 0.96, 11, 29.5), B if (j + h) % 5 else W.BLUE)
    w.part = "beam"
    for h in (0, 1):
        for j in range(26):
            q = math.tau * j / 26
            o = F * math.cos(q) + S * math.sin(q)
            w.plate(G(0, 226 + 212 * h, 0) + o * (TR + 9), o, np.cross(UP, o), (22, 15, 51), C)
    for j in range(13):                                           # ribs of a roof, and the drum is up in the middle
        q = math.tau * j / 13
        o = F * math.cos(q) + S * math.sin(q)
        for k in range(4):
            r = TR - 12 - 30 * k
            w.plate(G(0, 456 + 11 * k, 0) + o * r, W.unit(UP + o * 0.36), o, (15 + 3 * k, 9, 31), C if k % 2 else W.BLUE)


def balls(w):
    m = 92
    for i in range(m):
        t = i / m
        a, b = chute(t), chute((i + 1) / m)
        v = W.unit(b - a)
        c = (a + b) / 2
        o = W.unit((c @ F) * F + (c @ S) * S)
        n = W.unit(UP - v * (UP @ v))
        L = np.linalg.norm(b - a)
        w.part = "chute"
        w.plate(c - n * 5, n, v, (42, 7, L * 0.98), W.BLUE if i % 4 == 0 else C)
        w.plate(c + o * 24 + n * 7, W.unit(o - n * 0.25), v, (25, 7, L * 1.06), C)
        w.plate(c - o * 24 + n * 3, W.unit(o + n * 0.25), v, (17, 7, L * 0.88), C)
        if i % 7 == 3:
            w.part = "beam"
            stick(w, c + o * 22 - n * 9, G(0, (c @ UP) - BASE - 24, 0) + o * (TR - 6), 12, 12, W.BLUE)
    w.part = "ball"
    for i in range(34):
        t = 0.03 + 0.93 * (i / 34) ** 0.9 + 0.004 * math.sin(5 * i)
        a, b = chute(t), chute(t + 0.004)
        n = W.unit(UP - W.unit(b - a) * (UP @ W.unit(b - a)))
        c = a + n * 13
        for k in range(3):
            x = (F, S, UP)[k]
            w.plate(c, x, (S, UP, F)[k], (16.5, 25, 16.5), A if k != 1 else W.BLUE)
    w.part = "tin"                                                # and this is where they land
    e = chute(1.0)
    v = W.unit(chute(1.0) - chute(0.99))
    for i in range(5):
        for j in range(4):
            u = np.cross(UP, v)
            w.plate(e + v * (46 + 9 * math.sin(2.1 * i)) + u * (-56 + 28 * i) + UP * (-34 + 30 * j), W.unit(v + u * 0.45 * math.cos(2.1 * i)), UP, (28, 5, 29), A if (i + j) % 4 else W.BLUE)


def drum(w):
    c = G(0, 566, 0)
    ax = W.unit(F + UP * 0.12)
    w.part = "skin"
    for e in (-1, 1):
        q0 = c + ax * 62 * e
        for r, n, wd in ((14, 5, 24), (38, 12, 25), (62, 18, 24)):
            hoop(w, q0, ax, UP, r, n, 6, wd, (W.BLUE, W.BLUE, A), flat=1)
    w.part = "drum"
    for i in range(4):
        hoop(w, c + ax * (-46 + 31 * i), ax, UP, 80, 20, 30, 9, (B, B, A, A) if i in (1, 2) else (C,), off=0.5 * (i % 2))
    for e in (-1, 1):
        stick(w, c - UP * 80 + S * 40 * e, G(0, 470, 104 * e), 16, 16, C)
    w.part = "stick"
    for e in (-1, 1):
        a = G(112, 520, 46 * e)
        b = c + ax * 84 + S * 26 * e + UP * 20 * e
        stick(w, a, b, 9, 9, C)
        hoop(w, b, ax, UP, 11, 6, 22, 11, (B,))
        w.part = "crew"
        person(w, a - UP * 70 + F * 12, UP, -F, (A, B)[e > 0], C, (1.8, 1.8), 1.1)
        w.part = "stick"


def weather(w):
    w.part = "crew"
    n = 0
    for i in range(46):
        a, r = 2.39996 * i, 60 + 53 * math.sqrt(i)
        x, z = r * math.cos(a), r * math.sin(a)
        if 176 < r < 250 or r > 420 or (110 < r < 190):
            continue
        n += 1
        g = 0.85 if n % 3 else 0.55
        person(w, G(x, 3, z), UP, W.unit(-F * x - S * z), (A, B, C)[n % 3], (B, C, A)[n % 3], (2.5, 2.5) if r < 200 else (2.6, 0.4), g)
        if r > 250 and n % 2:                                     # they do not believe it was only a practice
            w.part = "umbrella"
            hoop(w, G(x, 3 + 122 * g, z), UP, F, 21, 8, 5, 30, ((B, C, A)[n % 3], W.BLUE), tilt=1.2, flat=1)
            w.part = "crew"
    for i in range(9):
        w.part = "crate"
        w.plate(G(286 + 30 * (i % 3), 16 + 27 * (i // 5), 120 + 34 * (i // 3)), UP, F, (27, 25, 27), (C, B, W.BLUE)[i % 3])
    for i in range(7):                                            # today's, waiting to be sent out
        q = 0.75 + math.tau * i / 7
        c = G(370 * math.cos(q), 300 + 46 * math.sin(3 * i), 370 * math.sin(q))
        w.part = "cloud"
        for k, (x, z, g) in enumerate(((0, 0, 50), (52, 12, 36), (-50, -14, 40), (10, 44, 34))):
            p = c + F * x + S * z
            hoop(w, p + UP * g * 0.55, UP, F, g * 0.62, 8, g * 0.6, 8, (B if i % 2 else W.BLUE,), tilt=0.85)
            hoop(w, p + UP * g * 0.1, UP, F, g * 0.92, 9, g * 0.6, 8, (B, W.BLUE), tilt=0.12)
            w.plate(p - UP * g * 0.18, UP, F, (g * 1.2, 7, g * 1.2), W.BLUE if k else A)
        if i % 2:
            w.part = "bolt"
            p = c - UP * 16
            for k in range(5):
                r = p + F * (19 if k % 2 else -15) + S * 9 * math.sin(k) - UP * 30
                stick(w, p, r, 14 - 1.5 * k, 14 - 1.5 * k, C)
                p = r
        else:
            w.part = "rain"
            for k in range(14):
                w.plate(c + F * (-60 + 9.5 * k) + S * 24 * math.sin(3 * k) - UP * (46 + 25 * (k % 3)), F, UP, (4, 4, 26), A)

    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (C, B, W.BLUE)[k % 3], (A, C, B)[k % 3], 1.25, 1 + k % 3, C if k % 3 else A)
    spread(w, 120, clear, put)

    def paint(d, i, h):
        return ("street", (A if d @ S > 0 else C) if (i + 2 * h) % 5 < 2 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(2 * q + 2 * abs(((lat * 3) % 1) - 0.5))) < 0.17 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    drum(w)
    balls(w)
    works(w)
    weather(w)
    core(w)
    air.fill(w, "cloud", "road", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="bell")
    land.first(w, "ball", "tin", "bolt", "stick", "skin", "drum", "crew", "umbrella", "chute", "beam", "rain", "crate", "window", "wall", "cloud", "house", "roof", "street", "core", "core")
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
    "whole": look(F * 640 + S * 460 + UP * 960, UP * 700, 104, UP),
    "chute": look(chute(0.42) + UP * 44, chute(0.50) + UP * 6, 108, UP),
    "up": look(G(10, 44, -10), G(0, 400, 0), 110, F),
    "drum": look(G(250, 610, 90), G(0, 560, 0), 100, UP),
    "door": look(G(307, 117, 37), G(0, 170, 0), 106, UP),
    "far": look(-F * 700 - S * 560 + UP * 960, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Eighthands", "cytoplasm": ("Assemblyline", "streams"), "sky": "Jugglers"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Birch", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Space", 4), ("Cicada", "Charge", 3), ("Tapejara", "Time", 2), ("Microraptor", "Mass", 4), ("Nyctosaurus", "Space", 4))]
HIVES = []
