"""A lighthouse on its holidays inland, sitting in a field with its trousers rolled up.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lighthouseholiday"
SEED = 4858
NAME = "It Keeps Looking for Ships"
DESCRIPTION = "They have sent it inland for a fortnight, for its nerves. It has got a deck chair and a hanky with knots. It keeps looking for ships. A cow came round the corner last night and it saved it."
ORIGIN = {
    "maker": "a lighthouse, for its nerves",
    "today": "one field, with no sea in it at all",
    "needs": "a hanky with four knots",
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


def puff(w, c, u, f, r, hue, part, seed=0, tile=0.62, n=13, alt=W.BLUE):
    """a lump of cloud"""
    g = np.cross(u, f)
    for j in range(n):
        y = 1 - 2 * (j + 0.5) / n
        b = 2.39996 * j + seed
        q = math.sqrt(1 - y * y)
        o = u * y + f * q * math.cos(b) + g * q * math.sin(b)
        w.part = part
        w.plate(c + o * r, o, turned(o, u + f * 0.4), (r * tile, 12, r * tile), hue if j % 5 else alt)


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def low(x, y):
    return math.sqrt(max(1.0, R * R - x * x - y * y)) - R


def rise(d):
    return R + 16 + 10 * math.sin(6 * float(d @ F) + 4 * float(d @ S)) * (1 - smooth(0.75, 0.9, float(d @ UP)))


SEAT = 128                                                        # how high the chair holds it
LEAN = W.unit(UP - F * 0.32)


def cow(w, c, u, f, k, hue, spot):
    s = np.cross(u, f)
    b = c + u * 62 * k
    for m in range(4):
        w.part = "cow"
        hoop(w, b + f * (-48 + 32 * m) * k, f, u, (25, 33, 32, 25)[m] * k, 8, 31 * k, 12, (hue, spot) if m % 2 else (hue,), tilt=0, off=m % 2)
    for e in (-1, 1):
        for q in (-1, 1):
            w.part = "cow"
            w.plate(c + f * 42 * q * k + s * 17 * e * k + u * 17 * k, f, u, (13 * k, 13, 34 * k), W.BLUE)
        w.plate(b + f * 82 * k + u * 36 * k + s * 23 * e * k, u, s, (12 * k, 8, 22 * k), spot)
    orb(w, b + f * 84 * k + u * 17 * k, u, f, 21 * k, ((spot,), (hue,)), "cow", 4, 18 * k)


def rest(w):
    a0 = P(0, 0, SEAT)
    rows = 9
    for h in range(rows):                                         # it has got its stripes on
        r = 104 - 4.6 * h
        w.part = "stripe"
        hoop(w, a0 + LEAN * (28 + 44 * h), LEAN, F, r, round(math.tau * r / 40), 43, 15, (C, C, C, W.BLUE) if h % 2 == 0 else (B, B, B, W.BLUE), tilt=0.10, off=h % 2)
    top = a0 + LEAN * (28 + 44 * rows)
    v = W.unit(np.cross(S, LEAN)) * (1 if np.cross(S, LEAN) @ F > 0 else -1)
    w.part = "gallery"
    hoop(w, top - LEAN * 14, LEAN, F, 88, 15, 13, 46, (B, B, W.BLUE), tilt=0)
    for i in range(12):
        a = math.tau * i / 12
        o = v * math.cos(a) + S * math.sin(a)
        w.part = "gallery"
        w.plate(top + LEAN * 12 + o * 106, o, LEAN, (8, 8, 40), W.BLUE)
        w.plate(top + LEAN * 48 + o * 58, o, LEAN, (9, 9, 96), C)
    w.part = "gallery"
    hoop(w, top + LEAN * 34, LEAN, F, 106, 16, 9, 9, (B,), tilt=0)
    orb(w, top + LEAN * 46, LEAN, F, 30, ((A,), (A, W.BLUE)), "lamp", 5, 18)
    for h, r in enumerate((68, 44, 20)):                          # a hanky with knots
        w.part = "hanky"
        hoop(w, top + LEAN * (108 + 26 * h - 4 * h * h), LEAN, F, r, 12 - 3 * h, 35, 11, (B, W.BLUE), tilt=(0.5, 0.8, 1.2)[h], off=h % 2)
    for i in range(4):
        a = math.tau * (i + 0.5) / 4
        o = v * math.cos(a) + S * math.sin(a)
        for m in range(2):
            w.part = "hanky"
            w.plate(top + LEAN * (104 + 12 * m) + o * (92 + 13 * m), LEAN, W.unit(o + S * 0.7 * (-1) ** m), (17, 11, 32), B)
    for e in (-1, 1):                                             # dark glasses, on the third stripe down
        c = a0 + LEAN * 342 + v * 86 + S * 34 * e
        w.part = "eye"
        hoop(w, c, v, LEAN, 24, 8, 12, 15, (A,), tilt=0)
        w.plate(c, v, LEAN, (30, 9, 30), A)
    w.part = "eye"
    w.plate(a0 + LEAN * 342 + v * 92, v, S, (11, 11, 24), A)
    for m in range(5):
        x = (m - 2) / 2
        w.part = "eye"
        w.plate(a0 + LEAN * (286 + 13 * x * x) + v * 92 + S * 27 * (m - 2), v, W.unit(S + LEAN * 0.5 * x), (12, 11, 26), A)
    for e in (-1, 1):                                             # its trousers are rolled up
        hip, knee, foot = P(70, 62 * e, SEAT + 10), P(262, 78 * e, SEAT + 40), P(330, 84 * e, low(330, 84) + 46)
        tube(w, [hip, knee], 39, (B, B, W.BLUE), "leg", 34)
        for h in range(2):
            w.part = "leg"
            hoop(w, knee + W.unit(foot - knee) * (26 + 25 * h), W.unit(foot - knee), S, 45, 10, 27, 15, (W.BLUE, B), tilt=0, off=h)
        tube(w, [knee + (foot - knee) * 0.32, foot], 23, (C, C, W.BLUE), "leg", 26)
        for m in range(4):
            w.part = "leg"
            w.plate(foot + F * (16 + 25 * m) - UP * (18 + 9 * m), UP, F, (43 - 5 * m, 21, 25), C)
        hand = P(120, 214 * e, SEAT + 96)
        tube(w, [a0 + LEAN * 214 + S * 88 * e, P(-6, 206 * e, SEAT + 120), hand], 21, (C, C, W.BLUE), "leg", 25)
    for i in range(20):                                           # a deck chair, which it got up the second time
        t = i / 19
        x = -300 + 420 * t
        z = SEAT - 16 + 400 * max(0, (0.72 - t) / 0.72) ** 1.5 + 60 * max(0, t - 0.72)
        t2 = t + 0.02
        z2 = SEAT - 16 + 400 * max(0, (0.72 - t2) / 0.72) ** 1.5 + 60 * max(0, t2 - 0.72)
        g = W.unit(F * 420 * 0.02 + UP * (z2 - z))
        step = 420 / 19 * math.hypot(1, (z2 - z) / 8.4)
        for j in range(7):
            w.part = "canvas"
            w.plate(P(x - 26, 44 * (j - 3), z - 10), np.cross(g, S), g, (42, 11, step * 0.96), (A, W.BLUE)[j % 2] if j not in (1, 5) else B)
    for e in (-1, 1):
        for p0, p1 in ((P(-370, 176 * e, SEAT + 420), P(230, 176 * e, low(230, 176))), (P(-250, 196 * e, low(250, 196)), P(150, 196 * e, SEAT + 30))):
            n = 15
            for m in range(n):
                w.part = "frame"
                w.plate(p0 + (p1 - p0) * (m + 0.5) / n, S, W.unit(p1 - p0), (19, 17, float(np.linalg.norm(p1 - p0)) / n * 0.96), C if m % 4 else W.BLUE)
    for m in range(8):
        w.part = "frame"
        w.plate(P(-372, 44 * (m - 3.5), SEAT + 424), UP, S, (19, 19, 42), C)
    for h in range(2):                                            # a bowl of sea, so that it does not feel strange
        w.part = "bowl"
        hoop(w, P(392, 0, low(392, 0) + 34 + 30 * h), UP, F, 118 + 12 * h, 21, 29, 11, (B, B, W.BLUE), tilt=-0.25, off=h % 2)
    for q in (22, 62, 98):
        n = round(math.tau * q / 42)
        for i in range(n):
            a = math.tau * i / n
            o = F * math.cos(a) + S * math.sin(a)
            w.part = "bowl"
            w.plate(P(392, 0, low(392, 0) + 44) + o * q, UP, o, (39, 8, 36), A if i % 3 else W.BLUE)
    lamp = top + LEAN * 46                                        # it keeps looking for ships
    d1 = W.unit(P(560, -330, low(560, 330) if 560 * 560 + 330 * 330 < R * R else -120))
    c, d, f, s = at_(0.86, -300, 0)
    aim = d * (R + 70)
    way = W.unit(aim - lamp)
    long = float(np.linalg.norm(aim - lamp))
    e1 = W.unit(np.cross(way, UP))
    e2 = np.cross(way, e1)
    for i in range(12):
        t = (i + 0.9) / 13
        r = 20 + 78 * t
        for j in range(9):
            a = math.tau * (j + 0.5 * (i % 2)) / 9
            o = e1 * math.cos(a) + e2 * math.sin(a)
            w.part = "beam"
            w.plate(lamp + way * long * t + o * r, o, way, (12 + 32 * t, 7, long / 13 * 0.85), A if j % 3 else W.BLUE)
    cow(w, c + d * (rise(d) - R - 0), d, W.unit(-f + s * 0.4), 1.15, C, W.BLUE)          # it was only a cow, and it has been saved
    for k in range(8):
        a = 0.9 * k
        o = f * math.cos(a) + s * math.sin(a)
        w.part = "ring"
        w.plate(d * (rise(d) + 74) + o * 100, d, W.unit(np.cross(d, o)), (31, 21, 74), C if k % 2 else W.BLUE)
    b = P(170, 232, low(170, 232))                                # an ice cream, for later
    for h in range(4):
        w.part = "ice"
        hoop(w, b + UP * (22 + 34 * h), UP, F, 12 + 10 * h, 5 + h, 33, 10, (C, W.BLUE), tilt=-0.3, off=h % 2)
    orb(w, b + UP * 176, UP, F, 47, ((B,), (B, W.BLUE)), "ice", 5, 24)

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), (d @ S) * R
        return d @ UP > 0.70 or d @ UP > 0.2 and d @ F > 0 and abs(d @ S) < 0.36 or abs(t - 0.86) < 0.42 and abs(y + 300) < 170

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 4 == 0:                                            # they have come to look
            cow(w, c, d, f, 0.9, (C, B)[k % 8 == 0], W.BLUE)
        elif k % 4 == 1:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 8 == 1], C, 1, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)

    def paint(d, i, h):
        q = int(math.floor((d @ S) * 5.2)) + int(math.floor((d @ F) * 4.2))
        return ("land", (A if d @ UP > 0.72 else (A, B, A, C)[q % 4]) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 5) % 2 else W.BLUE), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "tent", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="sheep")
    land.first(w, "eye", "hanky", "lamp", "cow", "ring", "ice", "gallery", "leg", "stripe", "canvas", "frame", "bowl", "beam", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(690, 120, 420), P(40, -60, 230), 106, UP),
    "face": look(P(330, 110, 430), P(-90, 0, 460), 96, UP),
    "feet": look(P(640, -110, 110), P(230, 0, 160), 108, UP),
    "cow": look(at_(1.32, -330, 170)[0], at_(0.60, -240, 190)[0], 108, at_(1.0)[1]),
    "behind": look(P(-620, 200, 300), P(-60, 0, 330), 108, UP),
    "beam": look(P(-70, 170, 560), P(330, -260, 120), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Heisstandingin", "cytoplasm": ("Hedgerow", "even"), "sky": "Vigil"}
FLORA = [
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MermaidCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chimaera", "Space", 4), ("Hammerhead", "Time", 2), ("Cyanea", "Charge", 4), ("FanWorm", "Mass", 4), ("Physalia", "Mass", 4))]
HIVES = []
