"""An iceberg at the tailor being let out at the top and taken in below
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "icebergtrousers"
SEED = 4926
NAME = "You Are Mostly Leg"
DESCRIPTION = "The iceberg is having trousers made. The tailor started at the top and thought that it would be quick. You are mostly leg, says the tailor, from under the water."
ORIGIN = {
    "maker": "an iceberg, with a wedding to go to",
    "today": "a tailor, in a diving suit",
    "needs": "more cloth than that",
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
    return R + 12


SEA = 452


def rest(w):
    for h in range(4):                                            # this is what everybody has seen of it
        r = (150, 118, 80, 38)[h]
        w.part = "ice"
        hoop(w, P(0, 0, SEA + 22 + 38 * h), UP, F, r, max(5, round(math.tau * r / 44)), 41, 15, (W.BLUE, A, W.BLUE), tilt=0.55, off=h % 2)
    for e in (-1, 1):
        for h in range(3):
            r = (58, 40, 18)[h]
            w.part = "ice"
            hoop(w, P(-30 * e, 118 * e, SEA + 20 + 34 * h), UP, F, r, max(5, round(math.tau * r / 38)), 36, 13, (A, W.BLUE), tilt=0.5, off=h % 2)
    for h in range(4):                                            # it has got a waist, further down
        r = (176, 172, 160, 152)[h]
        w.part = "ice"
        hoop(w, P(0, 0, SEA - 22 - 42 * h), UP, F, r, round(math.tau * r / 46), 43, 16, (A, A, W.BLUE), tilt=-0.08 * h, off=h % 2)
    for e in (-1, 1):                                             # and eyes just under the water, looking down
        w.part = "face"
        w.plate(P(176, 48 * e, SEA - 40), F, UP, (30, 14, 34), W.BLUE)
        w.plate(P(186, 44 * e, SEA - 50), F, UP, (14, 11, 15), B)
        w.plate(P(178, 50 * e, SEA - 12), F, W.unit(S * e + UP * 0.4), (9, 13, 38), B)
    w.part = "face"
    w.plate(P(176, 0, SEA - 82), F, S, (10, 14, 34), B)
    z1 = SEA - 180
    for h in range(2):                                            # the waistband, with pins in it
        w.part = "trousers"
        hoop(w, P(0, 0, z1 - 17 * h - 4), UP, F, 172, 24, 17 if h else 16, 18, (C, C, B), tilt=0, off=0)
    for i in range(12):
        a = math.tau * i / 12
        o = F * math.cos(a) + S * math.sin(a)
        w.part = "pin"
        w.plate(P(0, 0, z1 - 10) + o * 194, np.cross(o, UP), W.unit(o + UP * 0.6), (5, 5, 34), W.BLUE)
    for h in range(3):
        for e in (-1, 1):
            w.part = "trousers"
            r = 122 - 7 * h
            hoop(w, P(0, 74 * e, z1 - 56 - 38 * h), UP, F, r, round(math.tau * r / 40), 39, 15, (C, C, C, B), tilt=0, off=h % 2)
    for e in (-1, 1):                                             # one leg is done down to here
        n = 11
        for h in range(n):
            y = (92 + 11 * h) * e
            r = 92 - 2.5 * h
            z = z1 - 170 - 36 * h
            if z < low(0, y) + 30:
                break
            done = h < (5 if e > 0 else 1)
            w.part = "trousers" if done else "ice"
            hoop(w, P(14 * h * 0.6, y, z), W.unit(UP + S * e * -0.2), F, r, round(math.tau * r / 40), 37, 15, (C, C, C, B) if done else (A, A, W.BLUE), tilt=0, off=h % 2)
        d = W.unit(P(70, 206 * e, low(70, 206)))                  # these are its feet
        orb(w, d * (R + 52) + turned(d, F) * 40, d, turned(d, F), 62, ((A,), (A, W.BLUE)), "ice", 5, 34)
    for i in range(16):                                           # the sea, it only comes up to there
        a = math.tau * i / 16
        for m in range(5):
            r = 234 + 60 * m
            a1 = a + 0.196 * (m % 2)
            o = F * math.cos(a1) + S * math.sin(a1)
            if -1.25 < math.atan2(math.sin(a1 + 0.9), math.cos(a1 + 0.9)) < 0.3 and m > 0:
                continue
            w.part = "sea"
            w.plate(P(0, 0, SEA + 6 * math.sin(3 * a1 + m) - 0.10 * (r - 234)) + o * r, W.unit(UP + o * 0.2 * math.sin(2 * a + m)), o, (math.tau * r / 16 * 0.92, 9, 54), B if (i + m) % 5 else W.BLUE)
    for i in range(9):                                            # they live up there, nobody has told them
        a = 2.399 * i
        r = 30 + 13 * i
        x, y = r * math.cos(a), r * math.sin(a)
        z = SEA + 30 + max(0, 158 - 1.05 * r)
        w.part = "penguin"
        w.plate(P(x, y, z + 20), F, UP, (20, 17, 30), B)
        w.plate(P(x + 10, y, z + 18), F, UP, (12, 6, 22), W.BLUE)
        w.plate(P(x + 13, y, z + 34), UP, F, (6, 5, 14), C)
    for i, a in enumerate((1.7, 2.9)):                            # a ship that thinks it is quite a small one
        o = F * math.cos(a) + S * math.sin(a)
        c = P(0, 0, SEA + 20) + o * 372
        f1 = np.cross(UP, o)
        for m in range(6):
            for e in (-1, 1):
                w.part = "ship"
                w.plate(c + f1 * 34 * (m - 2.5) + o * e * (26 - 7 * abs(m - 2.5)), W.unit(o * e - UP * 0.4), f1, (36, 10, 33), C if m % 3 else W.BLUE)
        for m in range(3):
            w.part = "ship"
            w.plate(c + UP * 34 + f1 * 30 * (m - 1), o, f1, (30, 26, 28), W.BLUE)
            if m != 1:
                hoop(w, c + UP * 70 + f1 * 30 * (m - 1), UP, o, 11, 5, 34, 7, (C, B), tilt=0)
    tc = P(262, 96, low(262, 96))                                 # the tailor
    d = W.unit(tc)
    f1 = turned(d, -F - S * 0.2)
    s1 = np.cross(d, f1)
    for h in range(3):
        w.part = "stool"
        hoop(w, d * (R + 34 + 26 * h), d, f1, 44 - 4 * h, 8, 24, 10, (C, W.BLUE), tilt=0, off=h % 2)
    base = d * (R + 106)
    for e in (-1, 1):
        tube(w, [base + s1 * 22 * e, base + s1 * 24 * e + d * 68], 17, (B, W.BLUE), "tailor", 24)
        w.part = "tailor"
        w.plate(base + s1 * 24 * e + f1 * 12 + d * 4, d, f1, (32, 20, 52), C)
    for h in range(3):
        w.part = "tailor"
        hoop(w, base + d * (86 + 30 * h), d, f1, (40, 43, 36)[h], 8, 31, 12, (B, B, W.BLUE), tilt=(0, 0, 0.3)[h], off=h % 2)
    orb(w, base + d * 206, d, f1, 42, ((C,), (C, W.BLUE)), "tailor", 6, 25)
    w.part = "tailor"
    hoop(w, base + d * 206 + f1 * 48, f1, d, 22, 8, 13, 10, (W.BLUE,), tilt=0)
    q = [base + d * 156 + s1 * 42, base + d * 178 + s1 * 78 + f1 * 34, base + d * 204 + s1 * 48 + f1 * 92]
    tube(w, q, 12, (B, W.BLUE), "tailor", 20)
    q2 = [base + d * 156 - s1 * 42, base + d * 112 - s1 * 80 + f1 * 40, base + d * 96 - s1 * 40 + f1 * 92]
    tube(w, q2, 12, (B, W.BLUE), "tailor", 20)
    top = P(178, 60, z1 - 8)
    for m in range(12):                                           # it has not got a tape as long as that
        p = top + (q2[-1] - top) * (m + 0.5) / 12
        w.part = "tape"
        w.plate(p + F * 14 * math.sin(math.pi * m / 11), F, q2[-1] - top, (13, 6, float(np.linalg.norm(q2[-1] - top)) / 12 * 0.95), W.BLUE if m % 3 else C)
    for m in range(13):                                           # its air
        w.part = "hose"
        p = base + d * 250 + UP * 26 * m + F * 24 * math.sin(0.8 * m) + S * 5 * m
        if float(p @ UP) - R - 12 > SEA - 20:
            break
        w.plate(p, F, W.unit(UP + F * 0.7 * math.cos(0.8 * m)), (12, 12, 29), W.BLUE if m % 2 else B)
    for i in range(5):                                            # rolls and rolls of it, and it will still not be enough
        a = -0.9 - 0.42 * i
        d = W.unit(UP * 0.62 + (F * math.cos(a) + S * math.sin(a)))
        f1 = turned(d, UP)
        for q in range(3):
            for m in range(5):
                w.part = "cloth"
                hoop(w, d * (R + 48 + (44 if q == 2 else 0)) + np.cross(d, f1) * (54 * (q - 0.5) if q < 2 else 0) + f1 * 38 * (m - 2), f1, d, 25, 7, 36, 10, ((C, C, B), (B, B, W.BLUE), (C, W.BLUE))[(q + i) % 3], tilt=0, off=m % 2)
    md = W.unit(P(-20, -430, low(20, 430)))                       # the mirror
    f1 = turned(md, UP)
    s1 = np.cross(md, f1)
    n = W.unit(UP * 0.35 + S)
    v = turned(n, UP)
    x = np.cross(n, v)
    mc = md * (R + 40) + v * 150
    for h in range(8):
        for e in (-1, 1):
            w.part = "mirror"
            w.plate(mc + v * 38 * (h - 3.5) + x * 106 * e, n, v, (22, 20, 37), C)
    for m in range(5):
        for e in (-1, 1):
            w.part = "mirror"
            w.plate(mc + v * 162 * e + x * 42 * (m - 2), n, x, (22, 20, 41), C)
    for h in range(4):                                            # it is the first time that it has seen its legs
        for e in (-1, 1):
            w.part = "mirror"
            w.plate(mc + v * (10 - 34 * h) + x * (24 + 7 * h) * e, n, v, (30, 7, 32), A if h > 1 or e > 0 else C)
        w.plate(mc + v * (50 + 24 * h), n, x, (22, 7, 92 - 22 * h), A if h < 2 else W.BLUE)
    for i in range(13):                                           # fish, looking at the pattern
        a = 2.399 * i
        z = 60 + 24 * (i % 9)
        r = 330 + 16 * (i % 4)
        o = F * math.cos(a) + S * math.sin(a)
        p = P(0, 0, z) + o * r
        v2 = np.cross(UP, o)
        w.part = "fish"
        w.plate(p, o, v2, (24, 11, 38), (C, B)[i % 2])
        w.plate(p - v2 * 27, o, UP, (15, 6, 24), W.BLUE)

    def clear(d1, x, z):
        a = math.atan2(float(d1 @ S), float(d1 @ F))
        return d1 @ UP > 0.72 or d1 @ UP > 0.36 and -2.95 < a < -0.6 or d1 @ md > 0.92

    def prop(kind, c, u, f, m, k=1.0):
        s = np.cross(u, f)
        h1, h2 = ((A, C), (B, A), (C, B))[m % 3]
        P = lambda x, y, z: c + (s * x + f * y + u * z) * k
        L = lambda p, nn, l, a, b0, e, hue: w.plate(p, nn, l, (a * k, b0 * k, e * k), hue)
        w.part = "prop"
        if kind == "umbrella":
            for q in range(4):
                L(P(0, 0, 18 + 34 * q), f, u, 9, 9, 32, W.BLUE)
            for q in range(3):
                hoop(w, P(0, 0, 150 - 13 * q), u, f, (18 + 27 * q) * k, 8, 30 * k, 8 * k, (h1, h1, h2, h2), tilt=(1.25, 1.05, 0.8)[q])
            L(P(0, 0, 166), f, u, 6, 6, 20, W.BLUE)
        elif kind == "clock":
            for q in range(3):
                L(P(0, 0, 22 + 40 * q), f, u, 34, 26, 38, h1)
            hoop(w, P(0, 4, 150), f, u, 34 * k, 10, 26 * k, 15 * k, (h2,))
            L(P(0, 2, 150), f, u, 48, 10, 48, W.BLUE)
            L(P(0, 12, 161), f, u, 7, 6, 28, h1)
            L(P(10, 12, 150), f, s, 7, 6, 24, h1)
        elif kind == "lamp":
            for q in range(4):
                L(P(0, 0, 20 + 38 * q), f, u, 14 - 2 * q, 14 - 2 * q, 36, W.BLUE)
            for q, z in enumerate((168, 194, 216)):
                hoop(w, P(0, 0, z), u, f, (20, 24, 12)[q] * k, 6, 25 * k, 9 * k, (C if q == 1 else h1,), tilt=(-0.3, 0.1, 0.9)[q])
        elif kind == "bobbin":
            for z in (8, 118):
                hoop(w, P(0, 0, z), u, f, 36 * k, 9, 40 * k, 13 * k, (W.BLUE,), tilt=99.0)
            for q in range(4):
                hoop(w, P(0, 0, 26 + 25 * q), u, f, (36 + 5 * (q in (1, 2))) * k, 9, 23 * k, 13 * k, (h1, h1, h2) if q % 2 else (h1,))
        elif kind == "bouquet":
            for q in range(3):
                hoop(w, P(0, 0, 22 + 30 * q), u, f, (12 + 11 * q) * k, 7, 30 * k, 8 * k, (W.BLUE, h2), tilt=-0.35)
            for q in range(7):
                b0 = math.tau * q / 6
                rr = 38 if q else 0
                p = P(rr * math.cos(b0), rr * math.sin(b0), 118 + (22 if q == 0 else 0))
                L(p, u, W.unit(f * math.cos(b0) + s * math.sin(b0)), 34, 14, 34, h1 if q % 2 else (C if h1 != C else B))
                L(p + u * 11 * k, u, f, 13, 9, 13, W.BLUE)
        elif kind == "chairs":
            for e in (-1, 1):
                L(P(0, 40 * e, 38), u, f, 42, 9, 42, h1 if e > 0 else h2)
                L(P(0, 63 * e, 74), f, u, 42, 9, 62, h1 if e > 0 else h2)
                for x in (-1, 1):
                    for y in (-1, 1):
                        L(P(16 * x, (40 + 16 * y) * e, 16), f, u, 7, 7, 33, W.BLUE)
            hoop(w, P(0, 0, 58), u, f, 13 * k, 6, 24 * k, 8 * k, (W.BLUE,), tilt=99.0)
            L(P(0, 0, 27), f, u, 8, 8, 50, W.BLUE)
        elif kind == "bulb":
            for q, (z, rr) in enumerate(((14, 17), (34, 19), (58, 30), (86, 44), (116, 46), (142, 32))):
                hoop(w, P(0, 0, z), u, f, rr * k, 6 if q < 2 else 9, (19 if q < 2 else 27) * k, 9 * k, (W.BLUE,) if q < 2 else (h1, h1, h2) if m % 4 else (C,), tilt=(0, 0, -0.5, -0.2, 0.25, 0.95)[q])
            L(P(0, 0, 160), u, f, 26, 8, 26, C)
        elif kind == "boxes":
            for q in range(3 + m % 3):
                x = 8 * math.sin(2.1 * q + m)
                L(P(x, 0, 22 + 42 * q), f, s, 40, 62 - 6 * q, 78 - 9 * q, (h1, h2, W.BLUE)[q % 3])
                L(P(x, 0, 44 + 42 * q), u, f, 12, 5, 64 - 6 * q, C if h1 != C else B)
        elif kind == "teacup":
            hoop(w, P(0, 0, 7), u, f, 46 * k, 10, 36 * k, 8 * k, (W.BLUE, h2), tilt=1.35)
            for q in range(3):
                hoop(w, P(0, 0, 24 + 24 * q), u, f, (24, 33, 38)[q] * k, 9, 25 * k, 9 * k, (h1,) if q != 1 else (h2, W.BLUE), tilt=(-0.6, -0.25, -0.12)[q])
            hoop(w, P(53, 0, 48), f, u, 17 * k, 6, 10 * k, 9 * k, (h1,))
            L(P(0, 0, 70), u, f, 50, 6, 50, C if h1 != C else B)
        elif kind == "numbers":
            for q in range(3):
                L(P(7 * math.sin(q + m), 0, 30 + 58 * q), W.unit(f + s * 0.25 * math.sin(2.0 * q + m)), u, 56, 54, 55, (h1, h2, W.BLUE)[q])
                L(P(7 * math.sin(q + m), 30, 30 + 58 * q), f, u, 10, 8, 38, C if q != 1 or h2 == A else B)
        elif kind == "stool":
            for q in range(4):
                b0 = math.tau * q / 4 + 0.78
                L(P(26 * math.cos(b0), 26 * math.sin(b0), 36), f, u, 10, 10, 70, W.BLUE)
            hoop(w, P(0, 0, 76), u, f, 20 * k, 8, 38 * k, 12 * k, (h1, h2), tilt=99.0)
        elif kind == "tuft":
            for q in range(7):
                b0 = math.tau * q / 7
                o1 = f * math.cos(b0) + s * math.sin(b0)
                L(c + (o1 * 16 + u * 26) * k, W.unit(np.cross(o1, u)), W.unit(u + o1 * 0.55), 9, 7, 52, h1 if q % 3 else W.BLUE)
        elif kind == "coats":
            for q in range(4):
                L(P(0, 0, 20 + 40 * q), f, u, 11, 11, 38, W.BLUE)
            for q in range(4):
                b0 = math.tau * q / 4 + 0.4
                o1 = f * math.cos(b0) + s * math.sin(b0)
                L(c + (o1 * 30 + u * 112) * k, o1, W.unit(u - o1 * 0.18), 46, 16, 76, (h1, h2, W.BLUE, h1)[q])
                L(c + (o1 * 16 + u * 162) * k, np.cross(o1, u), W.unit(o1 + u * 0.6), 9, 9, 34, W.BLUE)
        elif kind == "barrel":
            for q in range(3):
                hoop(w, P(0, 0, 20 + 32 * q), u, f, (32, 38, 32)[q] * k, 9, 31 * k, 10 * k, (h1, h1, h2) if q == 1 else (h1,), tilt=(-0.25, 0, 0.25)[q])
            L(P(0, 0, 100), u, f, 40, 8, 40, W.BLUE)
        elif kind == "bell":
            for e in (-1, 1):
                L(P(46 * e, 0, 72), f, u, 12, 12, 142, W.BLUE)
            L(P(0, 0, 146), f, s, 13, 13, 108, W.BLUE)
            for q in range(3):
                hoop(w, P(0, 0, 60 + 26 * q), u, f, (34, 26, 18)[q] * k, 8, 27 * k, 9 * k, (h1, h1, h2) if q == 0 else (h1,), tilt=0.28)
            L(P(0, 0, 42), f, u, 12, 12, 16, C if h1 != C else B)
        elif kind == "flag":
            for q in range(5):
                L(P(0, 0, 20 + 39 * q), f, u, 10, 10, 37, W.BLUE)
            for q in range(3):
                L(P(24 + 36 * q, 9 * math.sin(1.7 * q + m), 176), W.unit(f + s * 0.4 * math.cos(1.7 * q + m)), u, 34, 7, 50, (h1, h2, h1)[q])
        elif kind == "mushroom":
            for q in range(2):
                hoop(w, P(0, 0, 20 + 34 * q), u, f, 14 * k, 6, 33 * k, 9 * k, (W.BLUE,))
            for q in range(3):
                hoop(w, P(0, 0, 74 + 17 * q), u, f, (50, 38, 19)[q] * k, 9 - 2 * (q == 2), 28 * k, 10 * k, (h1, h1, h2), tilt=(0.6, 0.85, 1.2)[q])
        elif kind == "books":
            for q in range(5):
                v = W.unit(f + s * 0.35 * math.sin(2.3 * q + m))
                L(P(0, 0, 11 + 21 * q), u, v, 74 - 6 * (q % 3), 18, 94 - 8 * (q % 2), (h1, h2, W.BLUE)[(q + m) % 3])
        elif kind == "bucket":
            for q in range(3):
                hoop(w, P(0, 0, 16 + 27 * q), u, f, (22, 27, 32)[q] * k, 8, 26 * k, 8 * k, (h1,) if q != 1 else (h1, h2), tilt=-0.18)
            for q in range(5):
                b0 = math.pi * (q + 0.5) / 5
                L(P(34 * math.cos(b0), 0, 84 + 34 * math.sin(b0)), f, W.unit(-s * math.sin(b0) + u * math.cos(b0)), 7, 7, 21, W.BLUE)
        elif kind == "boat":
            for q in range(5):
                x = q - 2
                for e in (-1, 1):
                    L(P((25 - 5.5 * x * x) * e, 33 * x, 24 + 2.4 * x * x), W.unit(s * e - u * 0.5), f, 34, 9, 33, h1)
            L(P(0, 0, 14), u, f, 22, 9, 120, W.BLUE)
            L(P(0, 6, 88), s, u, 9, 9, 130, W.BLUE)
            for q in range(3):
                L(P(0, -14 - 8 * (2 - q) * 0.5, 62 + 34 * q), s, f, 32, 7, 62 - 19 * q, h2)
        elif kind == "cake":
            for q in range(3):
                hoop(w, P(0, 0, 16 + 28 * q), u, f, (46, 34, 21)[q] * k, 10 - 2 * q, 27 * k, 11 * k, (h1, h1) if q % 2 == 0 else (h2,))
                hoop(w, P(0, 0, 31 + 28 * q), u, f, (40, 28, 13)[q] * k, 9 - 2 * q, 16 * k, 6 * k, (W.BLUE,), tilt=99.0)
            L(P(0, 0, 104), f, u, 8, 8, 24, C)
        elif kind == "cone":
            for q in range(4):
                hoop(w, P(0, 0, 18 + 30 * q), u, f, (8, 15, 23, 31)[q] * k, 6 + q, 29 * k, 8 * k, (W.BLUE, h2), tilt=-0.27)
            for q in range(3):
                hoop(w, P(0, 0, 134 + 21 * q), u, f, (36, 32, 17)[q] * k, 9 - 2 * (q == 2), 24 * k, 9 * k, (h1,), tilt=(0.0, 0.45, 1.0)[q])
        elif kind == "sign":
            for q in range(4):
                L(P(0, 0, 20 + 39 * q), f, u, 13, 13, 37, W.BLUE)
            for q in range(3):
                b0 = 1.9 * q + 0.8 * m
                v = f * math.cos(b0) + s * math.sin(b0)
                L(c + (u * (150 - 30 * q) + v * 42) * k, np.cross(u, v), v, 25, 9, 84, (h1, h2, C if h1 != C else B)[q])
        elif kind == "pot":
            for q in range(2):
                hoop(w, P(0, 0, 15 + 27 * q), u, f, (24, 30)[q] * k, 8, 26 * k, 9 * k, (h1,), tilt=-0.2)
            for q in range(5):
                b0 = math.tau * q / 5
                v = f * math.cos(b0) + s * math.sin(b0)
                L(c + (u * 86 + v * 22) * k, W.unit(np.cross(v, u)), W.unit(u + v * 0.5), 16, 7, 66, h2 if q % 2 else W.BLUE)
                L(c + (u * 122 + v * 40) * k, W.unit(u + v), W.unit(np.cross(v, u)), 25, 9, 25, C if h2 != C else B)
        elif kind == "candle":
            hoop(w, P(0, 0, 8), u, f, 34 * k, 8, 32 * k, 9 * k, (h2,), tilt=1.3)
            for q in range(3):
                hoop(w, P(0, 0, 30 + 38 * q), u, f, 16 * k, 7, 36 * k, 9 * k, (W.BLUE,) if q % 2 else (h1,))
            L(P(0, 0, 140), f, u, 18, 13, 26, C)
            L(P(0, 0, 160), f, u, 9, 9, 16, C)
        elif kind == "letterbox":
            for q in range(4):
                hoop(w, P(0, 0, 17 + 33 * q), u, f, 27 * k, 8, 32 * k, 9 * k, (h1,) if q else (W.BLUE,))
            for q in range(2):
                hoop(w, P(0, 0, 142 + 10 * q), u, f, (28, 13)[q] * k, 8 - 2 * q, 25 * k, 9 * k, (h1,), tilt=(0.9, 1.35)[q])
            L(P(0, 32, 104), f, s, 11, 8, 36, W.BLUE)
            L(P(0, 32, 82), f, u, 25, 7, 24, h2)
        elif kind == "drum":
            for z in (10, 74):
                hoop(w, P(0, 0, z), u, f, 45 * k, 10, 13 * k, 13 * k, (h2,))
            hoop(w, P(0, 0, 42), u, f, 42 * k, 10, 48 * k, 8 * k, (h1, h1, W.BLUE, h1, W.BLUE))
            L(P(0, 0, 80), u, f, 56, 7, 56, W.BLUE)
            for e in (-1, 1):
                L(P(14 * e, 0, 96), W.unit(np.cross(u, f + s * e)), W.unit(f + s * 0.7 * e + u * 0.25), 8, 8, 74, C)
        elif kind == "hat":
            hoop(w, P(0, 0, 9), u, f, 48 * k, 10, 36 * k, 9 * k, (h1,), tilt=99.0)
            for q in range(3):
                hoop(w, P(0, 0, 24 + 26 * q), u, f, 28 * k, 8, 25 * k, 9 * k, (h2,) if q == 0 else (h1,), tilt=-0.06)
            L(P(0, 0, 90), u, f, 40, 9, 40, h1)
        elif kind == "teapot":
            for q in range(4):
                hoop(w, P(0, 0, 16 + 21 * q), u, f, (32, 42, 40, 26)[q] * k, 9, 24 * k, 9 * k, (h1,) if q != 1 else (h1, h2), tilt=(-0.45, -0.1, 0.35, 0.8)[q])
            L(P(0, 0, 97), u, f, 34, 9, 34, h2)
            L(P(0, 0, 108), u, f, 13, 13, 13, C)
            for q in range(3):
                L(P(0, 46 + 13 * q, 40 + 17 * q), s, W.unit(f + u * 1.1), 15 - 2 * q, 14, 25, h1)
            hoop(w, P(0, -50, 52), s, f, 22 * k, 7, 10 * k, 9 * k, (h2,))
        elif kind == "ladder":
            for e in (-1, 1):
                for q in range(4):
                    L(P(21 * e, -30 + 10 * q, 24 + 45 * q), s, W.unit(u + f * 0.22), 9, 9, 44, h1)
            for q in range(6):
                L(P(0, -30 + 6.6 * q, 24 + 30 * q), u, s, 9, 8, 33, W.BLUE if q % 2 else h2)
        elif kind == "stone":
            for q in range(4):
                v = W.unit(f + s * 0.6 * math.sin(2.7 * q + m))
                L(P(6 * math.sin(3 * q + m), 5 * math.cos(2 * q + m), 14 + 25 * q), W.unit(u + s * 0.09 * math.sin(q + m)), v, 78 - 16 * q, 24, 64 - 12 * q, (h1, W.BLUE, h2, W.BLUE)[q])
        elif kind == "feather":
            for q in range(6):
                L(P(0, 3 * q * q * 0.5, 15 + 27 * q), s, W.unit(u + f * 0.11 * q), 7, 7, 27, W.BLUE)
                if q > 0:
                    for e in (-1, 1):
                        L(P(17 * e * (1.15 - 0.15 * q), 3 * q * q * 0.5, 24 + 27 * q), f, W.unit(s * e + u * 0.8), 23, 6, 42 - 4 * q, h1 if q % 3 else h2)
        elif kind == "wheel":
            hoop(w, P(0, 0, 56), f, u, 46 * k, 11, 14 * k, 15 * k, (h1,))
            for q in range(4):
                v = u * math.cos(q * 0.785) + s * math.sin(q * 0.785)
                L(P(0, 0, 56), f, v, 7, 7, 78, W.BLUE)
            L(P(0, 0, 56), f, u, 19, 24, 19, h2)


    def near(c):                                                  # keep the street out of every picture's way
        for q in SHOTS.values():
            v = c - np.asarray(q["pos"])
            far = np.linalg.norm(v)
            if far < 165 or (far < 300 and v @ W.unit(np.asarray(q["target"]) - np.asarray(q["pos"])) > 0.72 * far):
                return True
        return False

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k + F * 0.4)
        c1 = d1 * rise(d1)
        if near(c1 + d1 * 60):
            return
        if k % 9 == 2:
            hs(w, c1 + d1 * 2, d1, f1, (W.BLUE, B, A)[k // 9 % 3], (C, C, B)[k // 9 % 3], 1 + k // 9 % 2, 1.05)
        else:
            prop("bobbin" if k % 5 < 3 else "coats", c1 + d1 * 2, d1, f1, k, 0.92 + 0.12 * (k % 3))
    spread(w, 89, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", (C if d1 @ UP < 0.02 else B) if (i + 2 * h) % 6 else (W.BLUE if i % 2 else A), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 6) % 3 else C) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "button", "rope", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="flake")
    land.first(w, "face", "pin", "tape", "penguin", "hose", "tailor", "stool", "fish", "trousers", "ice", "mirror", "cloth", "ship", "sea", "weed", "prop", "window", "door", "house", "roof", "land", "core", "core")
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
    "whole": look(P(640, -560, 250), P(0, 0, 210), 108, UP),
    "fitting": look(P(420, -160, 190), P(80, 40, 210), 108, UP),
    "tailor": look(P(330, 330, 160), P(240, 70, 60), 104, UP),
    "up": look(P(250, -60, 60), P(60, 0, 400), 110, UP),
    "above": look(P(330, -330, 640), P(0, 0, 480), 106, UP),
    "mirror": look(P(150, -200, 260), P(-20, -430, 90), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Knitting", "cytoplasm": ("Plankton", "layers"), "sky": "Theyallwenthome"}
FLORA = [
    {"species": "Holly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "GlacierMouse", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "ReindeerLichen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Siskin", "Charge", 4), ("YetiCrab", "Space", 4), ("Walrus", "Mass", 1), ("Megaloceros", "Time", 2), ("MuskOx", "Charge", 2))]
HIVES = []
