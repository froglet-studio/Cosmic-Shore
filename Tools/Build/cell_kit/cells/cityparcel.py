"""A whole city done up in brown paper and string, with one finger on the knot.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cityparcel"
SEED = 4862
NAME = "Put Your Finger There"
DESCRIPTION = "It is a present. They are doing the last bit of string. Put your finger there, says somebody. You can hear trams in it. It says on the label that it is not to be shaken."
ORIGIN = {
    "maker": "a city that is somebody's present",
    "today": "brown paper, and most of a ball of string",
    "needs": "one finger",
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
    return R + 14


LONG, WIDE, HIGH = 330, 240, 340


def sheet(w, at, n, along, a0, a1, b0, b1, cut=None):
    """a flat side of the paper: at(a, b), tiles about fifty across"""
    na, nb = max(1, round((a1 - a0) / 52)), max(1, round((b1 - b0) / 52))
    for i in range(na):
        for j in range(nb):
            a, bb = a0 + (a1 - a0) * (i + 0.5) / na, b0 + (b1 - b0) * (j + 0.5) / nb
            if cut and cut(a, bb):
                continue
            w.part = "paper"
            w.plate(at(a, bb), n, along, ((b1 - b0) / nb * 0.98, 11, (a1 - a0) / na * 0.98), C if (2 * i + 3 * j) % 13 else W.BLUE)


def cord(w, pts, r=17):
    for p, q in zip(pts, pts[1:]):
        n = max(1, round(float(np.linalg.norm(q - p)) / 34))
        v = W.unit(q - p)
        side = np.cross(v, S) if abs(v @ S) < 0.8 else np.cross(v, F)
        for m in range(n):
            w.part = "string"
            w.plate(p + (q - p) * (m + 0.5) / n, W.unit(side), v, (r, r, float(np.linalg.norm(q - p)) / n * 0.96), A if m % 2 else W.BLUE)


def tram(w, c, u, f):
    s = np.cross(u, f)
    for m in range(4):
        for e in (-1, 1):
            for h in range(2):
                w.part = "tram"
                w.plate(c + f * 33 * (m - 1.5) + s * 21 * e + u * (18 + 29 * h), s * e, u, (31, 7, 27), B if h == 0 else (A if m % 2 else W.BLUE))
        w.part = "tram"
        w.plate(c + f * 33 * (m - 1.5) + u * 66, u, f, (47, 8, 32), B)
    for e in (-1, 1):
        w.part = "tram"
        w.plate(c + f * 69 * e + u * 34, f, u, (40, 7, 58), A)
    w.plate(c + u * 88, f, W.unit(u + f * 0.5), (7, 7, 44), W.BLUE)


def rest(w):
    for e in (-1, 1):
        sheet(w, lambda a, z: P(a, WIDE * e, z), S * e, F, -LONG, LONG, -90, HIGH)
        sheet(w, lambda a, y: P(a, y * e, HIGH + 6), UP, F, -LONG, LONG, 0, WIDE)
    sheet(w, lambda y, z: P(-LONG, y, z), -F, S, -WIDE, WIDE, -60, HIGH)
    for m in range(9):                                            # this end has not been folded in yet
        y = (m - 4) * 52
        for h in range(3):
            w.part = "flap"
            t = 0.55 + 0.45 * h
            w.plate(P(LONG + 24 + 41 * h, y * (1 + 0.05 * h), HIGH + 16 + 19 * h - 9 * h * h), W.unit(UP * math.cos(t - 0.5) + F * math.sin(t - 0.5)), W.unit(F * math.cos(t - 0.5) - UP * math.sin(t - 0.5)), (50, 10, 45), C if (m + h) % 4 else W.BLUE)
    for e in (-1, 1):
        for h in range(7):
            for m in range(3):
                w.part = "flap"
                a = 0.5 + 0.30 * m
                w.plate(P(LONG + 21 + 40 * m, (WIDE + 15 + 21 * m) * e, -40 + 56 * h), W.unit(S * e * math.cos(a) - F * math.sin(a) * 0.6), UP, (43, 10, 54), C if (m + h) % 4 else W.BLUE)
    cord(w, [P(-LONG - 16, 0, -60), P(-LONG - 16, 0, HIGH + 22), P(LONG, 0, HIGH + 22), P(LONG + 60, 0, HIGH + 40), P(LONG + 130, 40, HIGH - 30), P(LONG + 150, 60, 60)])
    cord(w, [P(0, -WIDE - 16, -90), P(0, -WIDE - 16, HIGH + 22), P(0, WIDE + 16, HIGH + 22), P(0, WIDE + 16, -90)])
    for m in range(12):                                           # it is going to be a bow
        for e in (-1, 1):
            a = math.pi * 2 * m / 12
            o = W.unit(F * 0.75 + S * 0.55 * e)
            p = P(0, 0, HIGH + 60) + o * (78 - 74 * math.cos(a)) * 0.9 + UP * 36 * math.sin(a)
            w.part = "bow"
            w.plate(p, W.unit(np.cross(S, o)) , W.unit(o * math.sin(a) + UP * 0.55 * math.cos(a)), (19, 11, 38), A if m % 3 else W.BLUE)
    orb(w, P(0, 0, HIGH + 42), UP, F, 29, ((A,), (A, W.BLUE)), "bow", 4, 21)
    tip = P(0, 26, HIGH + 78)                                     # put your finger there
    knuckle, wrist = P(-30, 190, HIGH + 208), P(-70, 330, HIGH + 190)
    tube(w, [tip, (tip + knuckle) / 2 + UP * 16, knuckle], 33, (B, B, W.BLUE), "finger", 32)
    w.part = "finger"
    w.plate(tip + UP * 33 + S * 22, W.unit(UP + S * 0.2), S, (39, 8, 45), W.BLUE)
    for q in range(3):
        c = P(-78 - 52 * q, 196 + 5 * q, HIGH + 182 - 8 * q)
        tube(w, [wrist - F * 44 * q, c, c + UP * -66 + S * 40], 29, (B, B, W.BLUE), "finger", 30)
    tube(w, [wrist, P(-90, 440, HIGH + 110), P(-110, 560, HIGH - 60)], 62, (B, B, B, W.BLUE), "finger", 42)
    for h in range(2):
        w.part = "finger"
        hoop(w, P(-92 - 6 * h, 452 + 38 * h, HIGH + 94 - 48 * h), W.unit(P(-110, 560, HIGH - 60) - P(-90, 440, HIGH + 110)), F, 82, 14, 41, 15, (C, W.BLUE) if h else (C,), tilt=0, off=h)
    for i in range(8):                                            # you can hear trams in it
        x = -285 + 80 * i
        for e in (-1, 1):
            d = W.unit(P(x, 158 * e, low(x, 158)))
            b = d * (R + 16)
            hs(w, b, d, W.unit(-S * e), (A, B, W.BLUE)[(i + e) % 3], (B, A)[i % 2], 1 + (i + (e > 0)) % 2, 1.05, C)
    for i in range(26):
        x = -300 + 27 * i
        for e in (-1, 0, 1):
            d = W.unit(P(x, 44 * e, low(x, 44)))
            w.part = "track"
            w.plate(d * (R + 23), d, turned(d, F), (40, 8, 26), (A if i % 2 else W.BLUE) if e else B)
    for x, y, e in ((-170, 44, 1), (60, -44, -1), (250, 44, 1), (470, -44, -1)):
        d = W.unit(P(x, y, low(x, y)))
        tram(w, d * (R + 30), d, turned(d, F * e))
    for i in range(6):
        for e in (-1, 1):
            d = W.unit(P(-270 + 108 * i, 92 * e, low(-270 + 108 * i, 92)))
            for h in range(3):
                w.part = "lantern"
                w.plate(d * (R + 40 + 48 * h), F, d, (8, 8, 46), W.BLUE)
            orb(w, d * (R + 176), d, F, 15, ((C,), (C,)), "lantern", 3, 15)
    d = W.unit(P(-262, 0, low(262, 0)))                           # the town hall, right at the back
    for h in range(5):
        for e in (-1, 1):
            for q in (0, 1):
                w.part = "hall"
                o = (S if q else F) * e
                w.plate(d * (R + 40 + 48 * h) + o * 34, o, d, (66 - 12 * q, 11, 46), (A, B)[h % 2])
    for h in range(3):
        w.part = "hall"
        hoop(w, d * (R + 282 + 24 * h), d, F, 38 - 14 * h, 8 - 2 * h, 27, 9, (C, W.BLUE), tilt=0.5, off=h % 2)
    c = P(LONG + 150, 60, -20)                                    # it says that it is not to be shaken
    v, n = W.unit(-UP + S * 0.2), W.unit(F + UP * 0.3)
    for i in range(3):
        for j in range(4):
            w.part = "label"
            w.plate(c + v * 42 * j + np.cross(n, v) * 40 * (i - 1), n, v, (38, 9, 40), W.BLUE if i != 1 or j in (0, 3) else B)

    def clear(d, x, z):
        p = d * R
        return d @ UP > 0 and abs(p @ F) < 430 and abs(p @ S) < 300 or d @ UP > 0.2 and d @ F > 0 and abs(d @ S) < 0.24

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 5 == 0:                                            # some of the others
            s = np.cross(d, f)
            r = 34 + 7 * (k % 3)
            for o, a in ((f, s), (-f, s), (s, f), (-s, f)):
                w.part = "gift"
                w.plate(c + d * (r + 4) + o * r, o, d, (2 * r * 0.94, 11, 2 * r), (B, A)[k % 2])
                w.plate(c + d * (r + 4) + o * (r + 10), o, d, (13, 7, 2 * r), C)
            w.plate(c + d * (2 * r + 8), d, f, (2 * r, 11, 2 * r), (B, A)[k % 2])
            for e in (-1, 1):
                w.part = "ribbon"
                w.plate(c + d * (2 * r + 29) + s * 19 * e, f, W.unit(s * e + d * 0.6), (21, 11, 38), C)
        elif k % 5 in (1, 3):
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 2], C, 1 + k % 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 120, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("floor", ((B if (i + h) % 3 else A) if d @ UP > 0.4 else (A if (h // 3) % 2 else B)) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if abs(math.sin(2 * q)) > 0.2 and abs(lat) > 0.12 else A) if int((lat + 1.6) * 6) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "parcel", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="letter")
    land.first(w, "label", "tram", "lantern", "hall", "ribbon", "gift", "bow", "finger", "string", "track", "window", "door", "house", "roof", "flap", "paper", "tree", "floor", "core", "core")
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
    "whole": look(P(830, 520, 420), P(0, 60, 210), 106, UP),
    "in": look(P(400, 0, 170), P(-200, 0, 150), 112, UP),
    "street": look(P(120, 8, 150), P(-240, -10, 190), 114, UP),
    "finger": look(P(230, -190, 520), P(-40, 130, 440), 106, UP),
    "out": look(P(-150, 10, 230), P(300, 0, 130), 112, UP),
    "back": look(P(-700, -300, 330), P(0, 60, 230), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Signforhim", "cytoplasm": ("Parade", "layers"), "sky": "Fifteenlove"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.3},
    {"species": "Cherry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dachshund", "Time", 4), ("Harvestman", "Charge", 4), ("Dryocopus", "Space", 4), ("Musca", "Mass", 4), ("Tapirus", "Mass", 2))]
HIVES = []
