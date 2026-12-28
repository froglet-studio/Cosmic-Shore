"""A steel ball as high as a church with seven motorbikes going round inside it, over the top and all.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodybrake"
SEED = 4568
NAME = "The One Rule Is That Nobody Brakes"
DESCRIPTION = "A circus in a big tent. In the middle of the ring there is a ball made of steel net, as high as a church, with a door in the bottom of it. Seven people on motorbikes went in, and somebody shut the door, and now they are all going round at the same time, some of them sideways and some of them straight over the top, and a lady is standing very still in the middle. Fly in at the door and find a gap."
ORIGIN = {
    "maker": "a man who had a garage, and his seven sons",
    "today": "a very great many bits of steel, and one door",
    "needs": "everybody to go at the same speed",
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
    return table(d, 470, 0.98)


CY, CR = 246, 178                                                 # the ball


def at_ball(lat, q, r=CR):
    return G(r * math.cos(lat) * math.cos(q), CY + r * math.sin(lat), r * math.cos(lat) * math.sin(q))


def cage(w):
    w.part = "net"
    c = G(0, CY, 0)
    for j in range(24):                                           # bars from top to bottom
        q = math.tau * j / 24
        for i in range(16):
            lat = -1.36 + 2.72 * (i + 0.5) / 16
            if lat < -0.62 and min(q, math.tau - q) < 0.5:
                continue
            p = at_ball(lat, q)
            n = W.unit(p - c)
            v = W.unit(at_ball(lat + 0.01, q) - p)
            w.plate(p, n, v, (7, 7, 2.72 / 16 * CR * 0.97), C if j % 4 == 0 else W.BLUE)
    for i in range(1, 12):                                        # and bars round it
        lat = -1.36 + 2.72 * i / 12
        m = max(8, int(24 * math.cos(lat) + 0.5) // 2 * 2)
        for j in range(m):
            q = math.tau * (j + 0.5) / m
            if lat < -0.62 and min(q, math.tau - q) < 0.52:
                continue
            p = at_ball(lat, q, CR + 7)
            w.plate(p, W.unit(p - c), np.cross(W.unit(p - c), UP), (6, 6, math.tau * (CR + 7) * math.cos(lat) / m * 0.95), C if i % 4 == 2 else W.BLUE)
    w.part = "foot"
    for q in (0.8, 2.3, -0.8, -2.3):
        p = at_ball(-0.95, q, CR + 14)
        stick(w, p, G(150 * math.cos(q), 6, 150 * math.sin(q)), 15, 15, C)
    for e in (-1, 1):                                             # the door, which is shut now
        w.plate(G(96, CY - 148, 47 * e), W.unit(F - UP * 0.7), UP, (9, 9, 76), A)
    for i in range(9):
        w.plate(G(94 + 17 * i, 84 - 9 * i, 0), W.unit(UP + F * 0.5), F, (46, 6, 17), C if i % 2 else W.BLUE)


# which way round each one of them goes: the axis it goes round, where on it he is, and how far behind him you can still see it
WAYS = ((UP + F * 0.06, 0.4, 0), (UP * 0.5 + F, 1.3, 1), (S + UP * 0.12, 2.4, 2), (F * 0.9 - UP * 0.6, 3.6, 0), (S * 0.8 + F * 0.7, 4.5, 1), (S - UP * 0.8, 5.5, 2), (UP + S * 0.75, 2.0, 1))


def bikes(w):
    c = G(0, CY, 0)
    for i, (ax, q0, h) in enumerate(WAYS):
        n0 = W.unit(ax)
        a = W.unit(np.cross(n0, F if abs(n0 @ F) < 0.8 else S))
        b = np.cross(n0, a)
        r = CR - 14 - 9 * (i % 3)
        lat = (0.24, -0.2, 0.0, 0.1, -0.1, 0.16, 0.3)[i]
        rr, off = r * math.cos(lat), n0 * r * math.sin(lat)

        def at(q):
            return c + off + (a * math.cos(q) + b * math.sin(q)) * rr
        hue = TEAM[h]
        m = 46
        w.part = "streak"                                         # where he has just been
        for j in range(m):
            q = q0 - 0.34 - 0.105 * j
            p, v = at(q), W.unit(at(q + 0.01) - at(q))
            u = W.unit(c - p)
            w.plate(p - u * 1.0, u, v, (15 * (1 - 0.6 * j / m), 5, 0.105 * rr * 0.96), hue if j % 6 != 5 else W.BLUE)
        p, v = at(q0), W.unit(at(q0 + 0.01) - at(q0))
        u = W.unit(c - p)
        s = np.cross(u, v)
        w.part = "bike"
        for e in (-1, 1):
            hoop(w, p + v * 21 * e + u * 13, s, u, 11, 8, 9.4, 7, (W.BLUE,), flat=1)
        w.plate(p + u * 22, u, v, (12, 13, 34), hue)
        w.plate(p + u * 33 + v * 8, W.unit(u + v * 0.3), v, (14, 9, 18), hue)
        stick(w, p + v * 21 + u * 15, p + v * 12 + u * 43, 6, 6, W.BLUE)
        w.plate(p + v * 11 + u * 44, u, s, (6, 5, 32), W.BLUE)
        w.part = "rider"
        w.plate(p + u * 48 - v * 3, W.unit(v - u * 0.5), u, (17, 13, 25), TEAM[(h + 1) % 3])
        w.plate(p + u * 67 + v * 8, u, v, (15, 14, 16), hue)
        for e in (-1, 1):
            stick(w, p + u * 56 - v * 1 + s * 9 * e, p + u * 46 + v * 12 + s * 13 * e, 6, 6, TEAM[(h + 1) % 3])
            stick(w, p + u * 38 - v * 6 + s * 9 * e, p + u * 20 + v * 4 + s * 12 * e, 7, 7, W.BLUE)
    w.part = "lady"                                               # she is standing very still
    person(w, G(0, CY - 172, 0), UP, F, B, C, (2.7, 2.7), 1.25)


TEAM = (A, B, C)


def tent(w):
    w.part = "seat"
    for k in range(5):
        r, y = 246 + 42 * k, 16 + 27 * k
        m = int(math.tau * r / 46)
        for j in range(m):
            q = math.tau * j / m
            if min(q, math.tau - q) < 0.24 or abs(q - math.pi) < 0.2:
                continue
            o = F * math.cos(q) + S * math.sin(q)
            w.part = "seat"
            w.plate(G(0, y, 0) + o * r, UP, np.cross(UP, o), (40, 13, 43), B if (j // 3 + k) % 2 else W.BLUE)
            if (j * 7 + k * 3) % 5 < 3:
                w.part = "crowd"
                person(w, G(0, y + 7, 0) + o * r, UP, -o, TEAM[(j + 2 * k) % 3], TEAM[(j * 3 + k + 1) % 3], (0.4, 0.4) if (j + k) % 4 else (2.7, 2.7), 0.62)
    w.part = "pole"
    for q in (0.55, math.pi - 0.55, math.pi + 0.55, -0.55):
        o = F * math.cos(q) + S * math.sin(q)
        for h in range(9):
            w.plate(G(0, 30 + 58 * h, 0) + o * 232, o, UP, (15, 15, 56), C if h % 2 else W.BLUE)
    w.part = "tent"                                               # stripes, and a hole at the top
    for k in range(7):
        r = 466 - 62 * k
        y = 262 + 13 * k + 5.2 * k * k
        m = 32
        for j in range(m):
            q = math.tau * (j + 0.5) / m
            o = F * math.cos(q) + S * math.sin(q)
            if k > 0 and j % 4 == 3:                              # laced open, because it is hot
                continue
            sl = (13 + 5.2 * (2 * k + 1)) / 62
            w.plate(G(0, y, 0) + o * r, W.unit(UP + o * sl), W.unit(-o + UP * sl), (math.tau * r / m * 0.93, 7, 58 * math.sqrt(1 + sl * sl)), (B, C, B, A, B, A, B, A)[j % 8])
    for j in range(32):
        q = math.tau * (j + 0.5) / 32
        o = F * math.cos(q) + S * math.sin(q)
        w.plate(G(0, 232, 0) + o * 494, o, UP, (62, 7, 36), C if j % 2 else W.BLUE)
        if j % 2:
            stick(w, G(0, 212, 0) + o * 492, G(0, 4, 0) + o * 470, 9, 9, W.BLUE)
    w.part = "lamp"
    for j in range(20):
        q = math.tau * j / 20
        o = F * math.cos(q) + S * math.sin(q)
        w.plate(G(0, 452, 0) + o * 104, W.unit(UP * 0.7 + o), UP, (15, 13, 17), C)


def fair(w):
    def clear(d, x, z):
        return d @ UP > 0.52

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * rise(d)
        g = 1.2
        hue = TEAM[k % 3]
        w.part = "van"
        w.plate(c + d * 36 * g, d, f, (40 * g, 38 * g, 72 * g), hue)
        for i, t in enumerate((-0.7, 0, 0.7)):
            w.plate(c + d * (60 - 5 * abs(t)) * g + s * 17 * i * g - s * 17 * g, W.unit(d + s * t), f, (19 * g, 6 * g, 82 * g), W.BLUE if hue != C else A)
        for e in (-1, 1):
            w.part = "window"
            w.plate(c + d * 40 * g + s * 21.5 * e * g, s, f, (16 * g, 5, 22 * g), C if hue != C else B)
            w.part = "wheel"
            for t in (-1, 1):
                hoop(w, c + d * 13 * g + s * 24 * e * g + f * 22 * t * g, s, d, 9 * g, 7, 9 * g, 6, (W.BLUE,))
        if k % 3 == 0:
            w.part = "crowd"
            person(w, c + f * 66 * g, d, f, TEAM[(k + 1) % 3], TEAM[(k + 2) % 3], (2.4, 0.4), 0.8)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.6:
            return ("ring", (C if d @ UP > 0.9 else W.BLUE) if (i + h) % 3 else W.BLUE, (i + h) % 4 == 0, 0)
        return ("grass", (A if d @ S > 0 else B) if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(4 * q + 2 * lat)) < 0.16 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bikes(w)
    cage(w)
    tent(w)
    fair(w)
    core(w)
    air.fill(w, "wheel", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "lady", "rider", "bike", "streak", "foot", "net", "lamp", "pole", "crowd", "seat", "tent", "window", "wheel", "van", "ring", "grass", "core", "core")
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
    "whole": look(F * 620 + S * 460 + UP * 960, UP * 640, 104, UP),
    "inside": look(at_ball(-0.5, 0.2, 128), at_ball(0.5, 2.9, 90), 112, UP),
    "door": look(G(214, 60, 20), G(0, 250, 0), 106, UP),
    "seats": look(G(-250, 188, 190), G(0, 236, 0), 104, UP),
    "up": look(G(0, 190, 60), G(0, 440, -10), 108, F),
    "far": look(-F * 700 - S * 560 + UP * 960, UP * 600, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Pinball", "cytoplasm": ("Parade", "streams"), "sky": "Jugglers"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Space", 4), ("Harvestman", "Time", 4), ("Cacatua", "Charge", 4), ("Dryocopus", "Mass", 4), ("Starling", "Space", 5))]
HIVES = []
