"""The moon having a ring sized for its finger, and the jeweller up on a stepladder.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "moonringfit"
SEED = 4864
NAME = "It Will Not Go over the Knuckle"
DESCRIPTION = "It is a very big day on Saturday. The ring is lovely. It will not go over the knuckle. He has sent the boy for some soap. Everybody has said congratulations to the wrong planet."
ORIGIN = {
    "maker": "the moon, before a very big day",
    "today": "one lovely ring",
    "needs": "some soap",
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


def band(w, c, n, u, r, gem, hue=C):
    """a ring with a stone in it; the stone is on the side u"""
    k = max(10, round(math.tau * r / 27))
    for q in range(2):
        w.part = "ring"
        hoop(w, c + n * (11 if q else -11), n, u, r, k, 19, 15, (hue, hue, W.BLUE), tilt=0, off=q % 2)
    s = np.cross(n, u)
    o = c + u * (r + gem * 0.9)
    for h, (rr, z) in enumerate(((gem, 0), (gem * 0.72, gem * 0.42), (gem * 0.62, -gem * 0.5))):
        for i in range(6):
            a = math.tau * (i + 0.5 * (h % 2)) / 6
            v = n * math.cos(a) + s * math.sin(a)
            w.part = "gem"
            w.plate(o + u * z + v * rr * 0.62, W.unit(v + u * (0.4, 1.3, -1.0)[h]), W.unit(np.cross(v, u)), (gem * 0.5, 9, rr * 0.70), (B, W.BLUE, B)[h])
    w.part = "gem"
    w.plate(o + u * gem * 0.66, u, n, (gem * 0.7, 8, gem * 0.7), W.BLUE)


def rest(w):
    for m, y in enumerate((-114, -38, 38, 114)):                  # its hand, which it is holding very still
        tall = (330, 402, 440, 372)[m]
        lean = W.unit(UP + S * 0.05 * (m - 1.5))
        tube(w, [P(0, y * 0.94, 170), P(0, y, 170) + lean * (tall - 300 + 62), P(6, y * 1.03, tall)], 33, (A, A, A, W.BLUE), "hand", 33)
        orb(w, P(6, y * 1.04, tall + 4), UP, F, 32, ((A,), (A, W.BLUE)), "hand", 5, 25)
        k = P(0, y, 170) + lean * (tall - 300 + 62)               # the knuckle
        w.part = "hand"
        hoop(w, k + UP * 12, UP, F, 45, 10, 29, 11, (A,), tilt=0)
        w.plate(P(41, y * 1.03, tall - 4), F, UP, (37, 7, 45), W.BLUE)
    for h in range(5):
        z = 6 + 42 * h - 56 * (h == 0)
        half = (112, 126, 142, 150, 150)[h]
        n = 2 * round(half / 21)
        for i in range(n):
            y = half * (2 * (i + 0.5) / n - 1)
            for e in (-1, 1):
                w.part = "hand"
                w.plate(P(43 * e * math.sqrt(1 - 0.55 * (y / 160) ** 2), y, z), W.unit(F * e + S * y / 260), UP, (2 * half / n * 0.96, 13, 41 + 52 * (h == 0)), A if (i + 2 * h) % 5 else W.BLUE)
    tube(w, [P(10, -150, 40), P(30, -236, 120), P(40, -268, 224)], 33, (A, A, A, W.BLUE), "hand", 33)
    orb(w, P(41, -270, 232), UP, F, 31, ((A,), (A, W.BLUE)), "hand", 5, 25)
    ring = P(3, 38, 318)                                          # it will not go over the knuckle
    band(w, ring, W.unit(UP + F * 0.08), F, 56, 46)
    m0 = P(-430, 60, 330)                                         # the moon, looking the other way
    g = W.unit(F + S * 0.35 + UP * 0.05)
    q = np.cross(UP, g)
    orb(w, m0, UP, g, 176, ((W.BLUE, A, W.BLUE), (W.BLUE, W.BLUE, A)), "moon", 11, 47)
    for a, b, r in ((0.6, 0.75, 34), (-0.8, 0.55, 26), (0.7, -0.55, 22)):
        v = W.unit(g + q * a + UP * b)
        w.part = "moon"
        hoop(w, m0 + v * 184, v, q, r, 9, 13, 11, (B,), tilt=0)
    for e in (-1, 1):
        w.part = "face"
        o = W.unit(g + q * 0.30 * e + UP * 0.16)
        w.plate(m0 + o * 190, o, UP, (27, 11, 46), B)
        w.plate(m0 + W.unit(g + q * 0.32 * e + UP * 0.52) * 190, g, W.unit(q * e - UP * 0.35), (12, 11, 52), B)
        orb(w, m0 + W.unit(g + q * 0.52 * e - UP * 0.16) * 176, UP, g, 23, ((C,), (C, W.BLUE)), "face", 3, 19)
        for m in range(3):
            w.plate(m0 + W.unit(g + q * 0.11 * (m + 0.5) * e - UP * (0.40 - 0.03 * m * m)) * 190, g, W.unit(q * e + UP * 0.2 * m), (13, 11, 23), B)
    tube(w, [m0 - UP * 90 + S * 130, P(-260, 250, 130), P(-90, 90, 10)], 33, (A, A, W.BLUE), "hand", 33)
    c = P(196, 62, 0)                                             # he is up a stepladder
    for e in (-1, 1):
        for x, lean in ((-34, 0.20), (62, -0.16)):
            for h in range(6):
                w.part = "ladder"
                z = 26 + 44 * h
                xx = x + lean * z
                w.plate(P(196 + xx, 62 + 42 * e, z - 30), F, W.unit(UP + F * lean), (11, 13, 42), C if h % 3 else W.BLUE)
        w.part = "ladder"
    for h in range(6):
        w.part = "ladder"
        w.plate(P(196 - 34 + 0.20 * (40 + 40 * h), 62, 10 + 40 * h), UP, S, (24, 8, 76), C)
    w.part = "man"
    person(w, P(206, 62, 226), UP, W.unit(-F - S * 0.1), B, C, (1.9, 1.7), 1.0)
    d, e1 = W.unit(P(300, 330, low(300, 330))), None              # everybody has said congratulations to this one
    b = d * (R + 178)
    orb(w, b, d, F, 84, ((C, C, W.BLUE), (C, B)), "planet", 8, 38)
    for r in (118, 146, 172):
        w.part = "planet"
        hoop(w, b, W.unit(d + F * 0.35), S, r, round(math.tau * r / 36), 7, 24, (B, C, W.BLUE)[(r // 28) % 3:][:1], tilt=0)
    for k in range(9):
        a = math.tau * k / 9
        v = W.unit(d * R + (F * math.cos(a) + np.cross(d, F) * math.sin(a)) * 205)
        w.part = "guest"
        person(w, v * (R + 18), v, turned(v, d), (A, B, C)[k % 3], (C, A, B)[k % 3], (2.6, 0.6) if k % 2 else (1.6, 2.7), 0.92)
    v = W.unit(P(330, -230, low(330, 230)))                       # the boy, with some soap
    w.part = "guest"
    person(w, v * (R + 18), v, turned(v, -F + S * 0.5), C, A, (2.4, 0.5), 1.15)
    w.part = "guest"
    w.plate(v * (R + 170), v, F, (34, 25, 52), B)
    for k in range(9):
        a = 2.4 * k
        puff(w, v * (R + 196 + 17 * k) + (F * math.cos(a) + S * math.sin(a)) * (17 + 5 * k), v, F, 11 + 2 * (k % 4), W.BLUE, "bubble", k, 0.95, 6, A)

    def clear(d, x, z):
        return d @ UP > 0.46

    def put(k, d, x, z):                                          # they have tried all of these
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 2 == 0:
            hue = (B, A)[k // 2 % 2]
            for i in range(2):
                for e in (-1, 1):
                    w.part = "box"
                    w.plate(c + s * 58 * e + f * 30 * (2 * i - 1) + d * 25, s, d, (57, 11, 48), hue)
                    w.plate(c + f * 58 * e + s * 28 * (2 * i - 1) + d * 25, f, d, (52, 11, 48), hue if i else W.BLUE)
                    w.plate(c + s * 28 * e + f * 30 * (2 * i - 1) + d * 42, d, f, (54, 9, 56), W.BLUE)
                    w.plate(c - f * 74 + s * 29 * e + d * (72 + 46 * i), W.unit(f + d * 0.2), d, (56, 11, 44), hue)
            band(w, c + d * 86, f, d, 39, 21)
        elif k % 4 == 1:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 8 == 1], C, 1 + k % 3 // 2, 1.0, A)
        else:
            k = k // 4
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("floor", (B if d @ UP > 0.5 or (h // 3) % 2 else (A if h % 2 else C)) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 5) % 2 else C) if int(q * 5) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "star", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="clock")
    land.first(w, "face", "gem", "man", "ladder", "bubble", "guest", "ring", "planet", "hand", "moon", "box", "window", "door", "house", "roof", "tree", "floor", "core", "core")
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
    "whole": look(P(790, -330, 380), P(-40, 20, 250), 106, UP),
    "knuckle": look(P(250, -130, 410), P(0, 40, 340), 104, UP),
    "hand": look(P(460, -60, 170), P(-60, 0, 290), 106, UP),
    "moon": look(P(-90, -250, 380), P(-430, 60, 340), 106, UP),
    "wrong": look(P(560, 190, 30), P(400, 440, -260), 104, UP),
    "boxes": look(at_(1.75, 150, 220)[0], at_(1.25, -40, 80)[0], 108, at_(1.5)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Halfofitsgone", "cytoplasm": ("Midnight", "layers"), "sky": "Twilight"}
FLORA = [
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "PaperLantern", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Acherontia", "Space", 4), ("Duskbat", "Mass", 4), ("Opabinia", "Time", 4), ("Caligo", "Charge", 4), ("StarMole", "Time", 4))]
HIVES = []
