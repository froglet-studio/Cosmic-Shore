"""Four winds at a card table, and nobody can keep the cards down.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "windcards"
SEED = 4875
NAME = "Whose Go Is It, and Shut That Door"
DESCRIPTION = "There are four of them and there is a chair for each. Whose go is it. Every time that one of them laughs they have to go and find the cards. The north one has got two aces and a hat that is not his."
ORIGIN = {
    "maker": "four winds, on their night off",
    "today": "one card table",
    "needs": "somebody to shut that door",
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


def card(w, c, n, u, k, pip, back=False):
    s = np.cross(u, n)
    w.part = "card"
    for e in (-1, 1):
        w.plate(c + s * 17 * e * k, n, u, (33 * k, 6, 98 * k), W.BLUE if not back else pip)
    if back:
        return
    for i, (a, b) in enumerate(((0, 0), (-0.6, 0.65), (0.6, -0.65))[:1 + int(k * 100 + abs(c[0])) % 3]):
        w.part = "pip"
        w.plate(c + n * 7 + s * a * 26 * k + u * b * 44 * k, n, W.unit(u + s), (17 * k, 6, 17 * k), pip)


def wind(w, a, hue, hat, puffed, tilt):
    """a big face with its cheeks out, and a coat made of weather"""
    o = F * math.cos(a) + S * math.sin(a)
    t = np.cross(UP, o)
    m0 = UP * (R + 262) + o * 372
    f = W.unit(-o - UP * 0.16)
    u = W.unit(UP - f * float(UP @ f))
    s = np.cross(u, f)
    orb(w, m0, u, f, 108, ((hue, hue, W.BLUE), (hue, hue, hue)), "wind", 8, 40)
    for e in (-1, 1):
        orb(w, m0 + f * 74 + s * 62 * e - u * 28, u, f, 40 * puffed, ((hue,), (hue, W.BLUE)), "cheek", 5, 25)
        w.part = "eye"
        w.plate(m0 + W.unit(f + s * 0.36 * e + u * 0.32) * 116, f, u, (21, 11, 32 if puffed < 1.1 else 11), W.BLUE if hue != A else B)
        w.plate(m0 + W.unit(f + s * 0.38 * e + u * 0.62) * 116, f, W.unit(s * e + u * tilt), (13, 12, 48), W.BLUE if hue != A else B)
        hand = UP * (R + 128) + o * 212 + t * 52 * e
        tube(w, [m0 - u * 110 + s * 92 * e, UP * (R + 118) + o * 330 + s * 150 * e, hand], 21, (hue, hue, W.BLUE), "wind", 24)
    w.part = "mouth"
    hoop(w, m0 + f * 120 - u * 46, f, u, 17, 8, 13, 13, (B if hue != B else C,), tilt=0)
    for h in range(4):                                            # the coat
        r = 92 + 27 * h
        w.part = "coat"
        hoop(w, m0 - UP * (112 + 52 * h) + o * 12 * h, UP, o, r, round(math.tau * r / 52), 50, 12, (hue, W.BLUE) if h % 2 else (hue,), tilt=0.5, off=h % 2)
    if hat == 0:                                                  # a hat that is not his
        for q, r in enumerate((122, 70, 66, 58)):
            w.part = "hat"
            hoop(w, m0 + u * (88 + (0, 8, 44, 78)[q]), u, f, r, round(math.tau * r / 36), (46, 38, 36, 34)[q], 12, (C if hue != C else B, W.BLUE) if q == 1 else (C if hue != C else B,), tilt=(4, 0, 0.05, 0.6)[q], off=q % 2)
    elif hat == 1:
        for q, r in enumerate((86, 70, 42)):
            w.part = "hat"
            hoop(w, m0 + u * (74 + 32 * q), u, f, r, round(math.tau * r / 36), 33, 12, (B if hue != B else A, W.BLUE), tilt=(0.2, 0.6, 1.2)[q], off=q % 2)
    elif hat == 2:
        for m in range(12):
            b = math.tau * m / 12
            w.part = "hat"
            w.plate(m0 + u * (82 + 22 * (m % 2)) + (f * math.cos(b) + s * math.sin(b)) * 66, W.unit(f * math.cos(b) + s * math.sin(b)), u, (30, 11, 50 + 30 * (m % 2)), C if hue != C else A)
    else:
        for m in range(17):
            b = 2.4 * m
            r = 15 * math.sqrt(m + 0.4)
            w.part = "hat"
            w.plate(m0 + u * (110 - 0.004 * r * r * 3) + (f * math.cos(b) + s * math.sin(b)) * r - o * 9, W.unit(u + (f * math.cos(b) + s * math.sin(b)) * 0.4), W.unit(o + t * 0.6 * math.sin(m) + u * 0.6), (13, 10, 58), W.BLUE if m % 3 else B)
    c = UP * (R + 172) + o * 196                                  # its cards, and it thinks that nobody can see them
    for m in range(4):
        b = 0.24 * (m - 1.5)
        card(w, c + t * 34 * (m - 1.5) + UP * (-5 * (m - 1.5) ** 2) + o * 3 * m, o, W.unit(UP + t * b), 0.78, (B, C)[m % 2] if hue != B else (A, C)[m % 2])
    for m in range(4 if puffed > 1.2 else 0):                     # and it has laughed
        q = m0 + f * (170 + 41 * m) - u * (50 - 13 * m)
        r = 17 + 8 * m
        for j in range(5):
            b = math.tau * j / 5 + 0.5 * m
            w.part = "gust"
            w.plate(q + UP * 40 * m + (u * math.cos(b) + s * math.sin(b)) * r, u * math.cos(b) + s * math.sin(b), W.unit(f + (np.cross(f, u * math.cos(b) + s * math.sin(b))) * 0.5), (8, 6, 33), W.BLUE)


def rest(w):
    for q, r in enumerate((26, 70, 114, 154)):                    # a card table
        k = max(6, round(math.tau * r / 44))
        for i in range(k):
            a = math.tau * (i + 0.5 * (q % 2)) / k
            o = F * math.cos(a) + S * math.sin(a)
            w.part = "table"
            w.plate(UP * (R + 108) + o * r, UP, o, (math.tau * r / k * 0.97, 13, 43), A if q < 3 else C)
    for i in range(4):
        a = math.pi / 2 * (i + 0.5)
        o = F * math.cos(a) + S * math.sin(a)
        for h in range(3):
            w.part = "table"
            w.plate(UP * (R + 20 + 32 * h) + o * (142 - 5 * h), o, UP, (19, 19, 31), C)
    wind(w, 0.0, B, 0, 1.0, 0.35)
    wind(w, math.pi / 2, C, 2, 1.25, -0.2)
    wind(w, math.pi, A, 3, 1.05, 0.0)
    wind(w, -math.pi / 2, C, 1, 1.15, -0.4)
    for i in range(104):                                          # every time that one of them laughs
        t = i / 104
        a = math.tau * 4.2 * t
        up = 130 + 440 * math.sin(math.pi * min(1, 1.15 * t)) if t < 0.8 else 60 + 120 * (1 - t) * 5
        th = 0.10 + 2.55 * t ** 1.25
        d = UP * math.cos(th) + (F * math.cos(a) + S * math.sin(a)) * math.sin(th)
        q = d * (R + 60 + 330 * math.sin(math.pi * min(1, t + 0.18)) ** 1.0)
        if 0.35 < th < 0.95 and abs(math.sin(2 * a)) < 0.62:
            continue
        n = W.unit(d + F * math.sin(2.1 * i) * 0.9 + S * math.cos(1.3 * i) * 0.9)
        card(w, q, n, W.unit(turned(n, F * math.cos(a + 1.6) + S * math.sin(a + 1.6))), 0.72, (B, C, A)[i % 3], i % 4 == 0)
    c, d, f, s = at_(1.62, 0, 0)                                  # and shut that door
    for e in (-1, 1):
        for h in range(7):
            w.part = "door"
            w.plate(d * (R + 40 + 48 * h) + s * 104 * e, f, d, (31, 31, 46), B)
    for m in range(6):
        w.part = "door"
        w.plate(d * (R + 368) + s * 41 * (m - 2.5), d, s, (31, 31, 40), B if m % 3 else W.BLUE)
    g = W.unit(f * 0.86 + s * 0.5)
    for i in range(4):
        for h in range(7):
            w.part = "door"
            w.plate(d * (R + 40 + 46 * h) - s * 88 + g * (26 + 45 * i), np.cross(d, g), d, (43, 11, 44), C if i in (0, 3) or h in (0, 3, 6) else W.BLUE)
    for k in range(26):
        a = 2.4 * k
        q = d * (R + 200 + 118 * math.sin(a)) + s * 70 * math.cos(a) - f * (30 + 17 * k)
        w.part = "gust"
        w.plate(q, d, W.unit(-f + s * 0.3 * math.sin(k)), (9, 6, 46), W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.52 or math.acos(min(1, max(-1, float(d @ at_(1.62)[1])))) < 0.5

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 2], C, 1 + k % 2, 1.0, A)
        else:                                                     # they are all leaning
            v = W.unit(d + np.cross(d, UP) * 0.5)
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + v * (42 + 33 * h), v, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + v * 14, f, v, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("floor", ((B if (i + h) % 2 else W.BLUE) if d @ UP > 0.55 else ((B, A, C)[(h // 3) % 3])) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B if (int((lat + 1.6) * 5) + int(q * 5)) % 2 else W.BLUE) if int(q * 5) % 5 else C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "card", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "eye", "mouth", "pip", "card", "hat", "cheek", "wind", "coat", "table", "door", "gust", "window", "house", "roof", "tree", "floor", "core", "core")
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
    "whole": look(P(560, 620, 560), P(0, 0, 180), 110, UP),
    "table": look(P(-190, 190, 330), P(120, -110, 170), 112, UP),
    "north": look(P(-60, 40, 240), P(372, 0, 262), 104, UP),
    "east": look(P(60, -120, 250), P(0, 380, 270), 106, UP),
    "up": look(P(40, 40, 170), P(-60, -200, 430), 114, UP),
    "door": look(at_(2.2, 60, 230)[0], at_(1.50, 0, 170)[0], 106, at_(1.9)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Itisthatway", "cytoplasm": ("Pockets", "streams"), "sky": "Brisk"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "JugVine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Heliconia", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Butterfly", "Space", 3), ("PeacockSpider", "Mass", 4), ("Paradisaea", "Time", 4), ("Hornet", "Charge", 4), ("Lyrebird", "Mass", 4))]
HIVES = []
