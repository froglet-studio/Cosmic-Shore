"""A mountain being put through a door, by people who measured it on a Friday.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itistoobigforthehole"
SEED = 4622
NAME = "It Went Out This Way"
DESCRIPTION = "It must have done. They have had the door off, and the other door, and they have tried it on its side. There is one man in the middle saying to me, to me, and it is stuck at the shoulder. They have been told to turn it. The snow has all come off on the wallpaper. A lady wants to know how long it will be, because she is on the wrong side of it and that is where the kettle is. Fly through the gap at the top of the door, over its shoulder, and out."
ORIGIN = {
    "maker": "two men, and one of them said to me",
    "today": "one door, and it is off",
    "needs": "somebody to take the top off",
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
    return table(d, 460, 1.1)


DW, DH = 116, 336                                                 # half as wide as the door is, and how high


def axis(x):
    """down the middle of the mountain, from the bottom of it at one end to the top of it at the other"""
    u = (x + 350) / 700
    return G(x, 232 - 96 * u, 10 * math.sin(4 * u))


def fat(x):
    u = (x + 350) / 700
    return 206 * (1 - u) ** 0.86 + 9


def mountain(w):
    n = 19
    v = W.unit(axis(10) - axis(-10))
    up = W.unit(UP - v * (UP @ v))
    s = np.cross(up, v)
    for i in range(n):
        x = -350 + 700 * (i + 0.5) / n
        r = fat(x)
        m = max(5, int(math.tau * r / 45))
        for j in range(m):
            q = math.tau * (j + 0.5 * (i % 2)) / m
            o = up * math.cos(q) + s * math.sin(q)
            rr = r * (1 + 0.07 * math.sin(3 * q + i) + 0.05 * math.sin(7 * q))
            if abs(x) < 30:
                rr = min(rr, 104)
            if i < 5 and 0.6 < math.cos(q) and (i + j) % 3 == 0:
                continue
            snow = x > 150 or (x > 90 and j % 2)
            w.part = "snow" if snow else "rock"
            hue = (W.BLUE if (i + j) % 4 else A) if snow else ((B, B, C, B, W.BLUE)[(2 * i + j) % 5] if x > -170 else (A, B, A, W.BLUE)[(i + j) % 4])
            w.plate(axis(x) + o * rr, W.unit(o + v * 0.32), v, (math.tau * rr / m * 0.93, 14, 700 / n * 0.98), hue)
    w.part = "tree"                                               # they did not think to take these off
    for i in range(26):
        x = -330 + 200 * ((i * 0.618) % 1)
        q = 2.4 * i
        o = up * math.cos(q) + s * math.sin(q)
        r = fat(x) * 1.08
        p = axis(x) + o * r
        if p @ UP < BASE + 40:
            continue
        w.plate(p + o * 10, v, o, (8, 8, 18), C)
        for h in range(2):
            hoop(w, p + o * (27 + 17 * h), o, v, 17 - 8 * h, 6 - h, 19, 6, (A, W.BLUE), tilt=0.7)
    w.part = "strap"                                              # and one round the middle
    for x in (-250, -110):
        r = fat(x) * 1.13 + 5
        for j in range(20):
            q = math.tau * j / 20
            o = up * math.cos(q) + s * math.sin(q)
            w.plate(axis(x) + o * r, o, np.cross(v, o), (17, 6, math.tau * r / 20 * 0.95), C)


def house_(w):
    w.part = "paper"                                              # the snow has all come off on this
    for i in range(18):
        for h in range(10):
            z, y = -404 + 47.5 * i, 23 + 46 * h
            if abs(z) < DW + 26 and y < DH + 22:
                continue
            spot = i > 4 and i < 13 and h in (2, 3, 7, 8) and (i + h) % 3 == 0
            w.plate(G(4, y, z), F, UP, (45, 9, 44), W.BLUE if spot else (C if i % 2 else B))
            if h == 0:
                w.part = "skirt"
                w.plate(G(15, 14, z), F, S, (26, 9, 46), W.BLUE)
                w.part = "paper"
    w.part = "frame"
    for e in (-1, 1):
        for h in range(8):
            w.plate(G(2, 21 + 42 * h, e * (DW + 13)), F, UP, (23, 26, 41), W.BLUE if h % 3 else A)
    for i in range(6):
        w.plate(G(2, DH + 13, -115 + 46 * i), F, S, (23, 26, 45), W.BLUE if i % 3 else A)
    w.part = "leaf"                                               # they have had the door off
    c, n, a = G(-60, 0, 330), W.unit(F - UP * 0.22), W.unit(UP + F * 0.22)
    for i in range(4):
        for h in range(7):
            w.plate(c - n * 24 + S * (i - 1.5) * 41 + a * (24 + 42 * h), n, a, (40, 11, 41), A if (i in (0, 3) or h % 3 == 0) else W.BLUE)
    hoop(w, c - n * 40 + S * 62 + a * 150, n, UP, 9, 6, 9, 8, (C,))
    w.part = "picture"
    for z in (-270, 262):
        c = G(24, 262, z)
        for e in (-1, 1):
            w.plate(c + S * 47 * e, F, UP, (13, 10, 76), C)
            w.plate(c + UP * 43 * e, F, S, (13, 10, 106), C)
        for i in range(3):
            w.plate(c + S * 27 * (i - 1) - UP * (18 - 14 * (i == 1)), F, W.unit(UP + S * 0.5 * (i - 1)), (21, 6, 36), (A, B, A)[i])


def helpers(w):
    n = 0
    w.part = "mover"
    for i in range(9):                                            # they have been told to turn it
        q = -1.25 + 2.5 * i / 8
        z = 236 * math.sin(q)
        n += 1
        x = -388 - 26 * math.cos(q) if abs(z) < 190 else -330
        g = W.unit(G(-200, 0, 0) - G(x, 0, z))
        g = W.unit(g - UP * (g @ UP))
        person(w, G(x, 5, z), W.unit(UP + g * 0.4), g, (A, B, C)[n % 3], (C, W.BLUE, B)[n % 3], (1.7, 1.7), 1.0)
    for i in range(6):
        e = 1 if i % 2 else -1
        x = 96 + 74 * (i // 2)
        n += 1
        person(w, G(x, 5, e * (fat(x) + 54)), W.unit(UP - S * e * 0.2), -S * e, (C, A, B)[n % 3], (B, C, W.BLUE)[n % 3], (2.2, 2.2), 1.0)
    person(w, axis(-190) + UP * (fat(-190) * 1.12 + 10), UP, F, C, B, (2.5, 2.0), 1.05)
    person(w, G(-30, 5, 208), UP, W.unit(-S - F * 0.3), B, C, (0.4, 3.0), 1.0)
    w.part = "lady"                                               # she is on the wrong side of it
    person(w, G(-168, 5, -300), UP, W.unit(F + S * 0.5), A, C, (1.0, 1.0), 1.0)
    w.part = "kettle"                                             # and that is where this is
    c = G(230, 0, -270)
    for a, b in ((F, S), (S, F)):
        for e in (-1, 1):
            for h in range(2):
                w.plate(c + UP * (24 + 46 * h) + a * 46 * e, a, b, (43, 10, 80), W.BLUE if h else A)
    w.plate(c + UP * 102, UP, F, (106, 9, 106), B)
    for h in range(3):
        hoop(w, c + UP * (120 + 17 * h), UP, F, 30 - 5 * h, 9, 18, 7, (C, C, W.BLUE), tilt=0.25)
    w.plate(c + UP * 164, UP, F, (15, 10, 15), B)
    w.plate(c + UP * 142 + F * 43, S, W.unit(F + UP), (11, 10, 32), C)
    for i in range(3):
        a = math.pi * (i + 0.5) / 3
        w.plate(c + UP * (164 + 26 * math.sin(a)) + F * 26 * math.cos(a), S, W.unit(F * math.sin(a) - UP * math.cos(a)), (7, 7, 26), W.BLUE)
    for i in range(6):
        w.plate(c + UP * (176 + 17 * i) + F * (60 + 9 * math.sin(2 * i)), S, W.unit(UP + F * math.cos(2 * i)), (8 + i, 5, 15), W.BLUE if i % 2 else A)
    w.part = "sofa"
    c = G(300, 0, 262)
    for j in range(3):
        w.plate(c + S * 46 * (j - 1) + UP * 34, UP, S, (60, 26, 44), B)
        w.plate(c + S * 46 * (j - 1) + F * 40 + UP * 70, W.unit(F - UP * 0.2), S, (66, 17, 44), B if j != 1 else W.BLUE)
    for e in (-1, 1):
        w.plate(c + S * 80 * e + UP * 44, S, F, (54, 17, 78), C)


def street(w):
    def clear(d, x, z):
        return d @ UP > 0.55

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        if k % 2:
            home(w, d, f, (B, C, W.BLUE, A)[k // 2 % 4], (C, B, C, C)[k // 2 % 4], 1.1, 1 + k % 3 % 2, C if k // 2 % 4 != 1 else A)
            return
        c = d * rise(d)
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 24), (1, 32), (2, 20)):
            hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.7:
            x = (d @ F) / (d @ UP)
            return ("floor", (C if int((d @ S) / (d @ UP) * 14 + 40) % 2 else W.BLUE) if x < 0 else (A if (i + h) % 2 else W.BLUE), False, 0)
        return ("land", (A, W.BLUE, B, C, A)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE if lat > 0.7 else (B if int((lat + 2) * 5 + math.sin(3 * q)) % 2 else A), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    helpers(w)
    mountain(w)
    house_(w)
    street(w)
    core(w)
    air.fill(w, "parcel", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "mover", "lady", "kettle", "strap", "leaf", "picture", "sofa", "tree", "frame", "snow", "rock", "skirt", "paper", "window", "door", "house", "roof", "floor", "land", "core", "core")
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
    "whole": look(-F * 640 + S * 820 + UP * 900, UP * 640, 104, UP),
    "behind": look(G(-420, 330, -230), G(-40, 200, 0), 104, UP),
    "gap": look(G(-120, 470, -20), G(60, 280, 0), 104, UP),
    "peak": look(G(420, 210, 90), G(30, 170, 0), 104, UP),
    "under": look(G(210, 60, 150), G(20, 170, -40), 106, UP),
    "far": look(F * 860 - S * 480 + UP * 860, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Trellis", "cytoplasm": ("Confetti", "clumps"), "sky": "Halfwayisfar"}
FLORA = [
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Saiga", "Space", 4), ("Dachshund", "Time", 4), ("Mammuthus", "Charge", 2), ("YetiCrab", "Mass", 4), ("Dryocopus", "Space", 4))]
HIVES = []
