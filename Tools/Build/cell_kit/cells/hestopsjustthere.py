"""A big square in a hot town at sunset, with storytellers, acrobats, drummers, snakes and forty stalls all smoking at once.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hestopsjustthere"
SEED = 4494
NAME = "He Always Stops Just There"
DESCRIPTION = "At four o'clock it is only a car park. Then somebody puts down a carpet. By sunset there are nine rings of people with something in the middle of each one, and a tower of acrobats, and a man with a snake who will put it round your neck before you can say no. Forty stalls have lit forty fires, and the smoke goes straight up and turns pink. The best one is the old man in the corner, with no drum and no snake. He has got as far as the princess and the locked door. Now he has stopped, and he is passing round his hat, and nobody will be able to sleep."
ORIGIN = {
    "maker": "one man, a carpet and a hat",
    "today": "forty fires and somebody else's snake",
    "needs": "the next bit, tomorrow",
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


def rise(d):
    return table(d, 470, 1.0)


RINGS = ((-20, 0, 92, "tower"), (190, -170, 66, "snake"), (220, 90, 66, "drum"), (-210, 210, 66, "story"), (10, 262, 62, "fire"), (-60, -262, 64, "drum"), (-262, -90, 62, "rope"), (330, -40, 40, "tea"))


def crowd(w, x, z, r, n0):
    k = int(math.tau * r / 33)
    n = n0
    for lay in range(2):
        rr = r + 30 * lay
        k = int(math.tau * rr / 36)
        for m in range(k):
            a = math.tau * (m + 0.5 * lay) / k
            px, pz = x + rr * math.cos(a), z + rr * math.sin(a)
            if math.hypot(px, pz) > 440 or m == 0:
                continue
            n += 1
            person(w, G(px, 3, pz), UP, W.unit(G(x, 0, z) - G(px, 0, pz)), (B, W.BLUE, A, B)[n % 4], (C, A, W.BLUE)[n % 3], ((0.4, 0.4), (0.9, 0.9), (0.4, 2.5))[n % 3 if n % 5 == 0 else 0], 0.66 + 0.12 * lay)
    return n


def shows(w):
    n = 0
    for x, z, r, kind in RINGS:
        w.part = "carpet"                                         # somebody puts down a carpet
        for i in range(4):
            v = 0.62 * r
            w.plate(G(x, 3, z + v * ((i + 0.5) / 2 - 1)), UP, F, (v / 2 * 0.94, 5, v * 1.5), C if i % 2 else B)
        n = crowd(w, x, z, r, n)
        c = G(x, 7, z)
        if kind == "tower":
            for lev, k in enumerate((5, 4, 3, 2, 1)):             # five, four, three, two, one
                for m in range(k):
                    a = math.tau * m / k + 0.4 * lev
                    rr = 0 if k == 1 else 13 + 7.4 * k
                    v = F * math.cos(a) + S * math.sin(a)
                    person(w, c + v * rr + UP * 82 * lev, UP, v, C if lev % 2 == 0 else A, W.BLUE, (1.6, 1.6) if lev < 4 else (2.7, 2.7), 0.98)
            for g in (-1, 1):                                     # and one going over
                person(w, c + S * 62 * g + UP * 96 + F * 40, W.unit(-UP * 0.5 + S * g), F, C, W.BLUE, (2.6, 2.6), 0.8)
        elif kind == "snake":
            person(w, c - F * 18, UP, F, A, C, (1.4, 1.4), 1.0)
            w.part = "snake"
            for i in range(3):
                hoop(w, c + F * 24 + UP * (10 + 10 * i), UP, F, 17, 9, 9, 5, (B, W.BLUE))
            for m in range(11):
                a = 0.62 * m
                p = c + F * (24 + 9 * math.sin(a)) + UP * (36 + 12 * m) + S * 9 * math.cos(a)
                w.plate(p, F, W.unit(UP + S * 0.4 * math.cos(a)), (11, 11, 12), C if m % 2 else B)
            w.plate(c + F * 30 + UP * 170, W.unit(UP + F), W.unit(F - UP * 0.4), (24, 9, 28), C)
        elif kind == "drum":
            for m in range(3):
                a = math.tau * m / 3
                v = F * math.cos(a) + S * math.sin(a)
                person(w, c + v * 28, UP, v, C, B, (1.3, 1.7), 0.95)
                w.part = "drum"
                hoop(w, c + v * 48 + UP * 38, W.unit(UP + v * 0.3), F, 13, 9, 26, 5, (A, C), tilt=0.12)
        elif kind == "story":
            w.part = "stool"
            w.plate(c + UP * 12, UP, F, (34, 20, 34), C)
            person(w, c + UP * 22, UP, W.unit(F - S * 0.4), W.BLUE, A, (0.8, 2.3), 1.15)      # and now he has stopped
            w.part = "tale"                                       # the princess, and the locked door
            o = c + UP * 262
            for g in (-1, 1):
                for m in range(4):
                    w.plate(o + S * 36 * g + UP * (31 * (m - 1.5)), F, UP, (13, 10, 29), C)
                w.plate(o + S * 15 * g, F, UP, (27, 6, 112), B)
            for m in range(5):
                a = math.pi * (m + 0.5) / 5
                w.plate(o + UP * 62 + S * 36 * math.cos(a) + UP * 36 * math.sin(a), F, W.unit(-S * math.sin(a) + UP * math.cos(a)), (13, 10, 22), C)
            w.plate(o - UP * 6 + F * 8, F, UP, (13, 7, 17), A)
            for m in range(5):
                hoop(w, c + UP * (128 + 16 * m) + S * 5 * math.sin(m), UP, F, 5 + 2.6 * m, 6, 8, 4, (W.BLUE,))
        elif kind == "fire":
            person(w, c, UP, F, C, B, (1.8, 1.8), 1.05)
            w.part = "flame"
            for m in range(10):                                   # going round
                a = math.tau * m / 10
                w.plate(c + UP * 98 + (S * math.cos(a) + UP * math.sin(a)) * 46 + F * 24, F, W.unit(-S * math.sin(a) + UP * math.cos(a)), (13 if m % 2 else 21, 8, 25), C)
        elif kind == "rope":
            for g in (-1, 1):
                w.part = "pole"
                for e in (-1, 1):
                    stick(w, c + S * 46 * g + F * 16 * e, c + S * 40 * g + UP * 118, 6, 6, W.BLUE)
            w.part = "pole"
            for m in range(3):
                stick(w, c + UP * 118 + S * 26 * (m - 1.5) , c + UP * 118 + S * 26 * (m - 0.5), 4, 4, C)
            person(w, c + UP * 121, UP, S, A, C, (1.6, 1.6), 0.9)


def stalls(w):
    n = 0
    for m in range(34):                                           # forty stalls, all smoking at once
        a = math.tau * (m + 0.5) / 34
        r = 412 if m % 2 else 356
        x, z = r * math.cos(a), r * math.sin(a)
        if any(math.hypot(x - q[0], z - q[1]) < q[2] + 52 for q in RINGS):
            continue
        n += 1
        c = G(x, 0, z)
        v = -(F * math.cos(a) + S * math.sin(a))
        s = np.cross(UP, v)
        hue = (C, B, A)[n % 3]
        w.part = "stall"
        w.plate(c + UP * 27, UP, s, (24, 7, 52), W.BLUE)
        w.plate(c + UP * 12 + v * 9, v, s, (20, 5, 52), hue)
        for g in (-1, 1):
            stick(w, c + s * 26 * g - v * 8, c + s * 26 * g - v * 8 + UP * 86, 5, 5, W.BLUE)
        for i in range(3):
            w.plate(c + UP * 88 + s * 19 * (i - 1) + v * 4, W.unit(UP + v * 0.4), v, (18, 5, 46), hue if i != 1 else W.BLUE)
        w.part = "fruit"
        for i in range(3):
            w.plate(c + UP * 36 + s * 16 * (i - 1), UP, v, (13, 13, 15), C if hue != C else A)
        w.part = "smoke"                                          # and it goes straight up and turns pink
        for i in range(5):
            hoop(w, c + UP * (124 + 40 * i) + s * 6 * math.sin(i + m), UP, v, 8 + 4.2 * i, 6 + i // 2, 27, 5, (W.BLUE,) if i < 2 else (B,), tilt=-0.10)


def minaret(w):
    c = G(-404, 0, 40)
    w.part = "minaret"
    for m in range(7):
        for g in range(4):
            v = (F, S, -F, -S)[g]
            t = np.cross(UP, v)
            for e in (-1, 1):
                w.plate(c + v * 36 + t * 18 * e + UP * (30 + 56 * m), v, UP, (34, 9, 53), C if (m + g + e) % 5 else W.BLUE)
    w.part = "crown"
    y = 400
    for g in range(4):
        v = (F, S, -F, -S)[g]
        t = np.cross(UP, v)
        for e in (-1, 0, 1):
            w.plate(c + v * 42 + t * 30 * e + UP * (y + 14), v, UP, (18, 9, 26), B)
    for m in range(3):
        for g in range(4):
            v = (F, S, -F, -S)[g]
            w.plate(c + v * 20 + UP * (y + 24 + 26 * m), v, UP, (34, 7, 24), C if m != 1 else A)
    for m in range(3):
        hoop(w, c + UP * (y + 104 + 18 * m), UP, F, (13, 17, 8)[m], 8, 17, 6, (B,), tilt=(-0.4, 0.1, 0.7)[m])


def city(w):
    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        c = d * (rise(d) + 4)
        f = turned(d, UP)
        s = np.cross(d, f)
        hh = 60 + 34 * (k % 3)
        w.part = "flat"                                           # flat roofs, and somebody on them
        for g in (-1, 1):
            for e in (-1, 1):
                w.plate(c + f * 44 * g + s * 22 * e + d * hh / 2, f, d, (41, 8, hh), C if k % 4 else B)
                w.plate(c + s * 44 * g + f * 20 * e + d * hh / 2, s, d, (37, 8, hh), C if k % 4 else B)
        w.plate(c + d * (hh - 8), d, f, (78, 7, 78), W.BLUE)
        w.plate(c + f * 50 + d * 26, f, d, (24, 5, 44), A)
        if k % 2:
            person(w, c + d * hh, d, f, B, A, (0.4, 2.6), 0.8)
    spread(w, 118, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("square", W.BLUE if (i + h) % 5 else A, False, 0)
        return ("land", (A if d @ S > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(6 * q) * math.sin(6 * lat) > -0.3 else (C, 0))


def build(w):
    shows(w)
    stalls(w)
    minaret(w)
    city(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    shows(w)
    stalls(w)
    minaret(w)
    city(w)
    core(w)
    air.fill(w, "drum", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="teapot")
    land.first(w, "snake", "drum", "flame", "tale", "stool", "pole", "hat", "arm", "man", "carpet", "fruit", "stall", "crown", "minaret", "smoke", "flat", "square", "land", "core", "core")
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
    "whole": look(F * 700 + S * 420 + UP * 1130, UP * 640, 104, UP),
    "tower": look(G(180, 130, 60), G(-40, 220, -10), 108, UP),
    "story": look(G(-90, 170, 130), G(-215, 190, 214), 106, UP),
    "snake": look(G(100, 120, -90), G(214, 90, -174), 106, UP),
    "smoke": look(G(290, 380, 200), G(-110, 120, -30), 106, UP),
    "far": look(-F * 740 - S * 480 + UP * 980, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Zellige", "cytoplasm": ("Kitchen", "clumps"), "sky": "Soot"}
FLORA = [
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.9},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "DragonTree", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Orycteropus", "Time", 4), ("Solifuge", "Charge", 4), ("Chlamyphorus", "Mass", 4), ("Watusi", "Space", 2), ("Ceratotherium", "Space", 2))]
HIVES = []
