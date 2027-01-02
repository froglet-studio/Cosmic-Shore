"""Two men carrying a sunset down a flight of stairs.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sunsetremoval"
SEED = 4848
NAME = "They Have Had to Take the Legs Off It"
DESCRIPTION = "To me, says one, and to you, says the other one. They have got the whole sunset, and it has got to go down four floors and round the bend by the tap. They have taken the legs off it. There is orange all up the wall."
ORIGIN = {
    "maker": "two men, and a cousin",
    "today": "the sunset, and four floors",
    "needs": "somebody to hold the door",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)



def tube(w, pts, r, hue, part, tile=36):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        n = max(1, round(L / 42))
        for m in range(n):
            w.part = part
            hoop(w, a + v * L * (m + 0.5) / n, v, S if abs(v @ S) < 0.9 else F, r, max(6, round(math.tau * r / tile)), L / n * 0.96, 13, hue if m % 2 else hue[:1], tilt=0, off=m % 2)


def rise(d):
    return R + 14


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


N = 46
TURN = 2.25


def tread(q):
    """down four floors, and round the bend"""
    a = 0.4 + math.tau * TURN * q
    return a, 540 - 552 * q


def step_at(q, r):
    a, z = tread(q)
    o = F * math.cos(a) + S * math.sin(a)
    t = -F * math.sin(a) + S * math.cos(a)
    drop = max(0.0, R - math.sqrt(max(1.0, R * R - r * r))) if q > 0.86 else 0.0
    return P(0, 0, z - drop * smooth(0.86, 1.0, q)) + o * r, o, t


def sunset(w, c, a, n, r):
    """a is along it, n is the way it faces; it is flat along the bottom"""
    u = np.cross(n, a)
    if u @ UP < 0:
        u = -u
    for m in range(5):
        q = r * (m + 0.5) / 5
        k = max(3, round(math.pi * q / 34))
        for i in range(k):
            g = math.pi * (i + 0.5) / k
            o = a * math.cos(g) + u * math.sin(g)
            w.part = "sunset"
            w.plate(c + o * q, n, o, (math.pi * q / k * 0.95, 20, r / 5 * 0.95), (C, C, W.BLUE, C, B)[m] if (i + m) % 7 else W.BLUE)
    for i in range(9):                                            # rays, folded in
        g = math.pi * (i + 0.5) / 9
        o = a * math.cos(g) + u * math.sin(g)
        w.part = "sunset"
        w.plate(c + o * (r + 26), n, o, (13, 12, 42), C if i % 2 else B)
    for i in range(7):                                            # the sea came with it
        w.part = "sunset"
        w.plate(c + a * (2 * r + 30) / 7 * (i - 3) - u * 13, n, a, (24, 28, (2 * r + 30) / 7 * 0.96), A if i % 3 else W.BLUE)


def rest(w):
    for h in range(14):                                           # the post in the middle
        w.part = "newel"
        hoop(w, P(0, 0, 14 + 42 * h), UP, F, 42, 8, 41, 14, (A, A, W.BLUE), tilt=0, off=h % 2)
    orb(w, P(0, 0, 628), UP, F, 42, ((A,), (A, W.BLUE)), "newel", 5, 30)
    for i in range(N):
        q = i / (N - 1)
        for j in range(4):
            c, o, t = step_at(q, 74 + 47 * j)
            w.part = "stair"
            w.plate(c, UP, o, (18 + 14.5 * j, 15, 45), B if (i + j) % 5 else W.BLUE)
        c, o, t = step_at(q, 252)
        w.part = "rail"                                           # and the banister
        w.plate(c + UP * 34, o, UP, (9, 9, 60), W.BLUE if i % 2 else A)
        w.plate(c + UP * 72, W.unit(UP + t * 0.33), W.unit(t - UP * 0.33), (24, 13, 68), A)
        if i % 2 == 0 and i < N - 6 and not 0.40 < q < 0.80:                              # orange all up the wall
            c, o, t = step_at(q, 330)
            for h in range(2):
                w.part = "wall"
                w.plate(c + UP * (28 + 48 * h), o, UP, (86, 11, 46), C if (h == 1 and i % 4 == 0) else (W.BLUE if (i // 2 + h) % 4 == 0 else B) if h != 1 else W.BLUE)
            if i % 6 == 0:
                w.part = "smear"
                w.plate(c + UP * 70 - o * 13, o, W.unit(t - UP * 0.4), (15, 8, 74), C)
    for q, hue in ((0.18, C), (0.40, A), (0.62, C)):              # a door on every floor
        c, o, t = step_at(q, 318)
        w.part = "door"
        w.plate(c + UP * 52, o, UP, (54, 12, 98), hue)
        w.plate(c + UP * 52 - o * 10 + t * 18, o, UP, (9, 8, 9), W.BLUE)
        w.part = "folk"
        person(w, c - o * 34 + UP * 9, UP, -o, W.BLUE, hue, (0.6, 2.3), 0.80)
    qa, qb = 0.500, 0.585                                         # to me, to you
    ca, oa, ta = step_at(qa, 172)
    cb, ob, tb = step_at(qb, 172)
    a = W.unit(cb - ca)
    n = W.unit(np.cross(a, UP))
    w.part = "man"
    person(w, ca + UP * 9, UP, W.unit(tb), A, C, (1.8, 1.8), 1.55)
    person(w, cb + UP * 9, UP, W.unit(-ta), A, B, (1.8, 1.8), 1.55)
    mid = (ca + cb) / 2
    sunset(w, mid + UP * 136 + n * 6, a, n, 150)
    c, o, t = step_at(0.655, 150)
    w.part = "man"
    person(w, c + UP * 9, UP, -t, B, W.BLUE, (2.7, 0.7), 1.2)     # mind the tap
    c, o, t = step_at(0.70, 306)
    for m in range(3):
        w.part = "tap"
        w.plate(c + UP * (64 - 14 * (m == 2)) - o * (12 + 17 * min(m, 1.4)), o if m < 2 else UP, o if m < 2 else UP, (13, 13, 24), C)
    for m in range(4):                                            # and that is where the legs are
        c, o, t = step_at(0.985, 120 + 34 * m)
        w.part = "leg"
        tube(w, [c + t * 60 + UP * 26, c + t * 60 + UP * 150], 13, (C, W.BLUE), "leg", 15)

    q = P(330, -60, -150)                                         # the van is outside
    d = W.unit(q)
    b = d * (R + 18)
    f = W.unit(turned(d, S))
    s = np.cross(d, f)
    for i in range(5):
        for e in (-1, 1):
            for h in range(3):
                if i == 4 and h == 2:
                    continue
                w.part = "van"
                w.plate(b + f * 46 * (i - 2) + s * 56 * e + d * (48 + 42 * h), s, f, (40, 13, 44), (A if h != 1 else W.BLUE) if i < 4 else B)
            if i in (0, 3):
                hoop(w, b + f * 46 * (i - 2) + s * 66 * e + d * 22, s, d, 20, 8, 15, 11, (B, W.BLUE), tilt=0)
        for j in range(3):
            w.plate(b + f * 46 * (i - 2) + s * 37 * (j - 1) + d * (158 if i < 4 else 116), d, f, (35, 13, 44), A if i < 4 else B)
    for j in range(3):
        for h in range(2):
            w.part = "van"
            w.plate(b + f * 118 + s * 37 * (j - 1) + d * (48 + 42 * h), f, d, (35, 13, 40), W.BLUE if h else B)
    w.plate(b - f * 172 + d * 24, W.unit(d + f * 0.35), W.unit(-f + d * 0.35), (96, 9, 110), C)

    for i in range(5):                                            # there are other days going in and out
        t0 = 1.75 + 0.72 * i
        c, d, f, s = at_(t0, 120 * (-1) ** i, 0)
        c = d * (R + 18)
        g = f if i % 2 else -f
        v = W.unit(s + d * 0.05)
        sunset(w, c + d * 126, v, g, 88)
        for e in (-1, 1):
            w.part = "man"
            person(w, c + s * 116 * e, d, -s * e, (A, B)[i % 2], (B, C)[i % 2], (1.8, 1.8), 1.3)

    def clear(d, x, z):
        t0, y = math.atan2(d @ F, d @ UP) % math.tau, (d @ S) * R
        return d @ UP > 0.68 or float(d @ W.unit(P(330, -60, -150))) > 0.88 or any(abs(t0 - (1.75 + 0.72 * i)) < 0.20 and abs(y - 120 * (-1) ** i) < 185 for i in range(5))

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 3 == 0:                                            # boxes
            for m in range(4):
                z0 = (44, 38, 34, 46)[m]
                w.part = "box"
                w.plate(c + s * 50 * (m % 2 * 2 - 1) * 0.55 + f * (12 * (m // 2)) + d * (z0 / 2 + 46 * (m // 2)), d, W.unit(f + s * 0.2 * m), (z0, z0, z0), (C, B, A, W.BLUE)[(m + k) % 4])
        elif k % 3 == 1:                                          # a chair for the morning
            for a0 in (-1, 1):
                for e in (-1, 1):
                    w.part = "box"
                    w.plate(c + f * 21 * a0 + s * 21 * e + d * 19, f, d, (8, 8, 36), W.BLUE)
            w.plate(c + d * 42, d, f, (54, 11, 54), (C, A)[k % 2])
            for h in range(2):
                w.plate(c - f * 26 + d * (66 + 34 * h), f, s, (30, 9, 54), (C, A)[k % 2])
        else:
            hs(w, c + d * 2, d, f, (A, W.BLUE)[k % 2], (C, B)[k % 2], 1 + k % 2, 0.95, C if k % 2 else A)
    spread(w, 104, clear, put)
    ground(w, rise, 54, lambda d, i, h: ("floor", ((A if (i // 2 + h) % 2 else (B if d @ UP > 0 else C)) if (i + 2 * h) % 7 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if q < math.pi else B) if int((lat + 1.6) * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "lamp", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="case")
    land.first(w, "tap", "smear", "folk", "man", "sunset", "leg", "rail", "stair", "door", "newel", "wall", "van", "box", "window", "house", "roof", "floor", "core", "core")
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
    "whole": look(step_at(0.54, 760)[0] + UP * 260, P(0, 0, 240), 104, UP),
    "carry": look(step_at(0.54, 470)[0] + UP * 170, step_at(0.54, 120)[0] + UP * 110, 104, UP),
    "down": look(P(120, -100, 610), P(10, 60, 130), 112, F),
    "stairs": look(P(300, -300, 190), P(0, 0, 270), 106, UP),
    "van": look(P(600, 200, 60), P(300, -80, -60), 104, UP),
    "others": look(at_(2.0, -330, 300)[0], at_(2.1, 0, 90)[0], 108, at_(2.05)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "PaperChains", "cytoplasm": ("Workbench", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "OldManCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hoodia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Oryx", "Mass", 2), ("Bactrianus", "Time", 2), ("Phrynosoma", "Space", 4), ("Solifuge", "Charge", 4), ("Warthog", "Charge", 4))]
HIVES = []
