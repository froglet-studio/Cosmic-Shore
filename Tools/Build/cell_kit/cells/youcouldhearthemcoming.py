"""A choir of lighthouses, being taught to sing by a man in a rowing boat.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "youcouldhearthemcoming"
SEED = 4621
NAME = "From the Top, and Watch Me"
DESCRIPTION = "They only know the one note each, and it is a sad one. He has got nine of them, in a half circle, on their rocks, and he stands up in the boat, which he should not do. The big one is the bass. The little red one comes in early. They all breathe in together, and you can see the sea go down, and then every ship for forty miles goes the wrong way. They are doing it for Christmas. Fly round in front of them all, along the light, while they hold the last one."
ORIGIN = {
    "maker": "a man who should sit down",
    "today": "nine lights, one note each",
    "needs": "the red one to wait for it",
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
    return table(d, 420, 1.15) + 6 * math.sin(11 * (d @ X) + 2) * math.sin(10 * (d @ Z))


#   where on the half circle, how high, how fat, which hue
CHOIR = [(-1.75, 214, 38, 2), (-1.32, 270, 42, 1), (-0.9, 316, 46, 0), (-0.45, 380, 54, 2), (0.02, 440, 72, 1), (0.5, 370, 52, 0), (0.93, 306, 45, 2), (1.34, 262, 42, 0), (1.76, 172, 36, 2)]


def lights(w):
    for k, (q, high, fat, kind) in enumerate(CHOIR):
        o = F * math.cos(q) + S * math.sin(q)
        r = 336 if k != 4 else 352
        c = G(0, 0, 0) + o * r
        f = -o
        s = np.cross(UP, f)
        hue, band = ((A, W.BLUE), (B, W.BLUE), (C, W.BLUE))[kind]
        n = int(high / 36)
        m = 9 if fat < 60 else 12
        eyes, mouth = n - 1, n - 3
        w.part = "tower"
        for h in range(n):
            y = 40 + high * (h + 0.5) / n
            rr = fat * (1 - 0.32 * h / n)
            for j in range(m):
                a = math.tau * j / m
                p = f * math.cos(a) + s * math.sin(a)
                front = math.cos(a)
                if h in (mouth, mouth - 1) and front > 0.7:
                    continue                                      # they all sing
                w.plate(c + UP * y + p * rr, W.unit(p + UP * 0.05), UP, (math.tau * rr / m * 0.94, 10, high / n * 0.95), hue if (h // 2) % 2 == 0 else band)
        ym = 40 + high * mouth / n
        w.part = "mouth"
        hoop(w, c + UP * ym + f * (fat * 0.92), f, UP, fat * 0.44, 10, 10, 11, (C if kind != 2 else B,))
        w.part = "eye"
        for e in (-1, 1):
            p = W.unit(f + s * 0.52 * e)
            t = np.cross(UP, p)
            y = 40 + high * (eyes + 0.45) / n
            w.plate(c + UP * y + p * (fat * 0.76 + 6), p, W.unit(t + UP * 0.25 * e), (8, 6, fat * 0.36), C if kind != 2 else A)
            w.plate(c + UP * (y + 17) + p * (fat * 0.74 + 6), p, W.unit(t - UP * 0.5 * e), (6, 6, fat * 0.4), W.BLUE)
        top = c + UP * (44 + high)
        w.part = "rail"
        hoop(w, top + UP * 4, UP, f, fat * 0.92, m, 6, 18, (C if kind != 2 else B,))
        hoop(w, top + UP * 22, UP, f, fat * 1.02, m, 6, 5, (W.BLUE,))
        w.part = "lamp"
        hoop(w, top + UP * 30, UP, f, fat * 0.42, 6, 38, 7, (C, W.BLUE))
        w.part = "cap"
        for h in range(3):
            hoop(w, top + UP * (60 + 15 * h), UP, f, fat * (0.62 - 0.22 * h), 7 - h, 19, 8, (hue,), tilt=0.7)
        w.part = "beam"                                           # and they are all looking at him
        v = W.unit(f * 0.8 + UP * (0.62 - 0.03 * k % 0.2))
        a = W.unit(np.cross(v, s))
        for h in range(7):
            x = 62 + 47 * h
            rr = 12 + 0.13 * x
            for j in range(4):
                g = math.tau * (j + 0.5 * (h % 2)) / 4
                p = s * math.cos(g) + a * math.sin(g)
                pos = top + UP * 30 + v * x + p * rr
                if np.linalg.norm(pos) < 1130:
                    w.plate(pos, p, v, (9, 4, 42), W.BLUE if h % 2 else C)
        w.part = "rock"
        for h in range(2):
            hoop(w, c + UP * (12 + 24 * h), UP, f, fat * (1.72 - 0.38 * h), 11, 28, 14, (B, W.BLUE, B), tilt=0.6, off=0.4 * k)
        w.part = "sheet"                                          # it is only the one note
        g = c + f * (fat * 1.9 + 16)
        w.plate(g + UP * 26, s, UP, (6, 6, 44), C)
        w.plate(g + UP * 56, W.unit(-f + UP * 0.6), s, (27, 5, 40), W.BLUE)


def boat(w):
    c = G(-40, 8, 0)
    f = F
    w.part = "boat"
    for h in range(7):
        x = -84 + 28 * h
        half = 31 * (1 - (abs(x) / 118) ** 2.4)
        w.plate(c + f * x, UP, f, (half * 1.5, 8, 27), W.BLUE)
        for e in (-1, 1):
            w.plate(c + f * x + S * e * half + UP * 17, W.unit(S * e - UP * 0.45), f, (30, 8, 27), C)
    w.part = "man"                                                # which he should not do
    person(w, c + UP * 5 + f * 8, W.unit(UP - S * 0.1), f, B, C, (2.4, 1.9), 1.5)
    w.part = "stick"
    p = c + UP * 226 + f * 34 + S * 48
    for h in range(2):
        w.plate(p + (UP * 0.5 + F * 0.6) * 27 * h, S, W.unit(UP * 0.5 + F * 0.6), (6, 6, 20), W.BLUE)
    w.part = "stand"
    q = c + f * 96
    for h in range(3):
        w.plate(q + UP * (16 + 33 * h), S, UP, (8, 8, 31), C)
    w.plate(q + UP * 122, W.unit(-f + UP * 0.7), S, (44, 6, 70), W.BLUE)
    for i in range(4):
        w.plate(q + UP * (116 + 3 * i) - f * (9 - 1 * i) + S * (15 * i - 22), W.unit(-f + UP * 0.7), S, (8, 6, 8), B)
    w.part = "ring"                                               # you can see the sea go down
    for r in range(5):
        rr = 124 + 32 * r
        m = int(math.tau * rr / 50)
        for j in range(m):
            a = math.tau * (j + 0.5 * (r % 2)) / m
            o = F * math.cos(a) + S * math.sin(a)
            if (j + r) % 3 == 0:
                continue
            w.plate(G(-40, 11 + 5 * (r % 2), 0) + o * rr, W.unit(UP + o * 0.3 * (-1) ** r), np.cross(UP, o), (17, 6, 44), A if j % 2 else W.BLUE)


def notes(w):
    w.part = "note"
    for i in range(27):
        k = i % 9
        q, high, fat, kind = CHOIR[k]
        t = (i // 9 + 1) / 4 + 0.04 * k
        o = F * math.cos(q) + S * math.sin(q)
        n = int(high / 36)
        c = G(0, 40 + high * (n - 3) / n + 74 * t * t * 1.6, 0) + o * (336 - fat - 230 * t)
        v = W.unit(np.cross(UP, o))
        hue = (A, B, C)[kind]
        hoop(w, c, W.unit(o), UP, 12, 7, 10, 8, (hue,))
        w.plate(c + v * 13 + UP * 25, o, UP, (5, 5, 46), hue)
        w.plate(c + v * 21 + UP * 42, o, W.unit(v - UP * 0.7), (7, 5, 19), W.BLUE)


def wide_sea(w):
    def clear(d, x, z):
        return d @ UP > 0.55

    def put(k, d, x, z):
        f = turned(d, UP * math.cos(2.4 * k) + F * math.sin(2.4 * k) + S * 0.3)
        s = np.cross(d, f)
        c = d * (rise(d) + 6)
        if k % 5 == 0:                                            # every ship goes the wrong way
            w.part = "ship"
            for h in range(2):
                for i in range(5):
                    x = -64 + 32 * i
                    half = (17 + 5 * h) * (1 - max(0, (x + 6) / 84) ** 2.2)
                    for e in (-1, 1):
                        w.plate(c + f * x + s * e * half + d * (11 + 23 * h), W.unit(s * e - d * 0.3), f, (24, 8, 32), (B, C)[h])
            for i in range(4):
                w.plate(c + f * (32 * i - 58) + d * 42, d, f, (34, 7, 30), W.BLUE)
            for h in range(2):
                hoop(w, c - f * 24 + d * (58 + 24 * h), d, f, 15, 4, 23, 8, (W.BLUE,) if h == 0 else (A,), off=0.5)
                hoop(w, c + f * 16 + d * (58 + 24 * h), d, f, 10, 7, 23, 7, (C,) if h == 0 else (B,))
        elif k % 5 == 2:
            w.part = "rock"
            for h in range(2):
                hoop(w, c + d * (8 + 22 * h), d, f, 34 - 14 * h, 8, 26, 11, (B, W.BLUE), tilt=0.6)
            w.part = "gull"
            for e in (-1, 1):
                w.plate(c + d * 78 + s * 13 * e, W.unit(d - s * e * 0.5), W.unit(s * e - f * 0.4), (10, 4, 28), W.BLUE)
        else:
            w.part = "wave"
            for i in range(3):
                w.plate(c + s * (i - 1) * 36 + d * (6 + 5 * (i == 1)), W.unit(d - f * 0.6), s, (22, 7, 34), A if i != 1 else W.BLUE)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.72:
            return ("sea", (B, B, W.BLUE, A)[(i + h // 2) % 4], (i + h) % 2 == 0, 0)
        return ("sea", (A, B, C, W.BLUE, B)[(i // 3 + h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C, W.BLUE, B, W.BLUE)[int((lat + 1.6) * 3.2) % 4], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    boat(w)
    lights(w)
    notes(w)
    wide_sea(w)
    core(w)
    air.fill(w, "note", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="gulls")
    land.first(w, "man", "stick", "note", "stand", "eye", "mouth", "lamp", "rail", "cap", "sheet", "boat", "beam", "ring", "tower", "ship", "gull", "wave", "rock", "sea", "core", "core")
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
    "whole": look(-F * 900 + S * 300 + UP * 900, UP * 640, 104, UP),
    "choir": look(G(-250, 190, 40), G(280, 230, 0), 108, UP),
    "man": look(G(230, 270, -30), G(-40, 130, 0), 104, UP),
    "bass": look(G(96, 130, 46), G(340, 330, 0), 104, UP),
    "beam": look(G(130, 560, 260), G(-20, 330, -80), 106, UP),
    "far": look(F * 940 - S * 420 + UP * 780, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Thistimeanet", "cytoplasm": ("Note", "layers"), "sky": "Trench"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Amphiprion", "Time", 4), ("Porpita", "Space", 4), ("CombJelly", "Charge", 4), ("AngelShark", "Mass", 4), ("Scallop", "Time", 4))]
HIVES = []
