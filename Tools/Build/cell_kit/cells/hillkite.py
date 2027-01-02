"""A small house flying a hill on a string.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hillkite"
SEED = 4863
NAME = "It Wants a Bit More Tail"
DESCRIPTION = "It took all of the uncles to get it up. There is a hill on the end of the string, with sheep on it, and they do not mind. It wants a bit more tail, says Grandad. Do not let go when it pulls."
ORIGIN = {
    "maker": "all of the uncles",
    "today": "one hill, and a good wind",
    "needs": "a bit more tail",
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


HILL = P(270, 40, 400)
LIFT = W.unit(UP - F * 0.34 + S * 0.10)                           # it is leaning back on the wind


def sheep(w, c, u, f, k):
    s = np.cross(u, f)
    puff(w, c + u * 27 * k, u, f, 21 * k, W.BLUE, "sheep", 1, 0.85, 9, W.BLUE)
    w.part = "sheep"
    w.plate(c + u * 31 * k + f * 27 * k, u, f, (15 * k, 13 * k, 21 * k), B)
    for e in (-1, 1):
        w.plate(c + u * 6 * k + s * 9 * e * k, f, u, (6 * k, 20 * k, 17 * k), B)


def rest(w):
    g = turned(LIFT, F)
    q = np.cross(LIFT, g)
    for h in range(8):                                            # there is a hill on the end of the string
        r, z = (206, 192, 172, 148, 120, 88, 54, 20)[h], (12, 44, 74, 101, 124, 142, 154, 160)[h]
        w.part = "hill"
        hoop(w, HILL + LIFT * z, W.unit(LIFT), g, r, max(5, round(math.tau * r / 42)), 41, 13, (A, A, A, W.BLUE), tilt=(0.4, 0.6, 0.8, 1.1, 1.6, 2.4, 4, 9)[h], off=h % 2)
    for h in range(8):                                            # and what it was standing on, which came too
        r, z = (204, 184, 156, 126, 98, 70, 44, 20)[h], (-22, -58, -94, -130, -166, -200, -232, -260)[h]
        w.part = "earth"
        hoop(w, HILL + LIFT * z, LIFT, g, r + 5 * math.sin(3 * h), max(5, round(math.tau * r / 44)), 39, 14, (C, C, W.BLUE) if h % 2 else (C,), tilt=-0.65, off=h % 2)
    for k in range(9):
        a = 2.39996 * k
        o = g * math.cos(a) + q * math.sin(a)
        r = 60 + 14 * k
        tube(w, [HILL - LIFT * (240 - 0.9 * r) + o * r * 0.6, HILL - LIFT * (290 - r) + o * r * 0.75, HILL - LIFT * (330 - r) + o * r * 0.7], 7, (B, W.BLUE), "root", 8)
    for k in range(9):                                            # the sheep do not mind
        a = 2.39996 * k + 0.5
        r = 30 + 15 * k
        o = g * math.cos(a) + q * math.sin(a)
        n = W.unit(LIFT + o * r / 190)
        z = 164 - 118 * (r / 206) ** 2
        if k % 4 == 3:
            for h, rr in ((0, 25), (1, 20), (2, 12)):
                w.part = "wood"
                hoop(w, HILL + LIFT * (z + 34 + 23 * h) + o * r, LIFT, g, rr, 8 - h, 25, 9, (B, B, W.BLUE), tilt=0.5, off=h % 2)
        else:
            sheep(w, HILL + LIFT * (z + 9) + o * r, n, turned(n, g + q * math.sin(k)), 1.0)
    for m, (a, b) in enumerate(((g, q), (q, g))):                 # it has been done properly, with a cross
        for i in range(12):
            t = (i - 5.5) / 5.5
            w.part = "spar"
            w.plate(HILL - LIFT * (4 + 19 * m) + a * 262 * t, LIFT, a, (19, 16, 46), C if i % 4 else W.BLUE)
    p0 = HILL - g * 250                                           # it wants a bit more tail
    tail = []
    for i in range(64):
        t = i / 63
        a = 0.40 + 0.30 * t - 2.9 * t
        r = 850 - 300 * t + 40 * math.sin(13 * t)
        d = W.unit(UP * math.cos(a) + F * math.sin(a))
        tail.append(d * r + S * (44 + 110 * math.sin(11 * t) * (0.25 + t)))
    tail[0] = HILL - g * 262
    for i in range(63):
        v = tail[i + 1] - tail[i]
        w.part = "tail"
        w.plate((tail[i] + tail[i + 1]) / 2, W.unit(np.cross(v, S)), W.unit(v), (10, 9, float(np.linalg.norm(v)) * 0.96), W.BLUE)
        if i % 4 == 2:
            for e in (-1, 1):
                for j in range(2):
                    w.part = "tail"
                    w.plate((tail[i] + tail[i + 1]) / 2 + S * (27 + 31 * j) * e, W.unit(np.cross(v, S)), S, (27 + 23 * j, 9, 29), (C, B, A)[i // 4 % 3])
    d = W.unit(P(-330, -70, low(330, 70)))                        # a small house
    f = turned(d, F + S * 0.2)
    s = np.cross(d, f)
    b = d * (R + 16)
    hs(w, b, d, f, B, C, 2, 1.9, A)
    for h in range(3):
        w.part = "chimney"
        w.plate(b + d * (208 + 30 * h) + s * 26, f, d, (25, 25, 28), C if h % 2 else B)
    hand = b + d * 142 + f * 150
    top = HILL - LIFT * 264
    n = 34                                                        # do not let go when it pulls
    sag = [hand + (top - hand) * i / n - UP * 74 * math.sin(math.pi * i / n) for i in range(n + 1)]
    for i in range(n):
        v = sag[i + 1] - sag[i]
        w.part = "string"
        w.plate((sag[i] + sag[i + 1]) / 2, W.unit(np.cross(v, S)), W.unit(v), (9, 9, float(np.linalg.norm(v)) * 0.96), C if i % 2 else W.BLUE)
    for m in range(5):                                            # it took all of the uncles
        p = b + f * (150 - 52 * m) + s * (12 * (-1) ** m) + (s * 0 if m else 0)
        e1 = W.unit(p)
        if m == 0 or m == 1:
            w.part = "uncle"
            person(w, e1 * (R + 18), e1, f, (A, C)[m], (B, W.BLUE)[m], (2.0, 2.0), 1.05)
    for m in range(4):
        e1 = W.unit(b + f * (190 + 40 * m) + s * (60 + 26 * m) * (-1) ** m)
        w.part = "uncle"
        person(w, e1 * (R + 18), e1, turned(e1, HILL - e1 * R), (C, B, A, W.BLUE)[m], (B, A, C, B)[m], (0.6, 2.8) if m % 2 else (2.5, 2.5), 0.95)
    under = W.unit(HILL)                                          # you can see where it was
    for m, rr in enumerate((30, 78, 126)):
        k = round(math.tau * rr / 44)
        for i in range(k):
            a = math.tau * (i + 0.5 * (m % 2)) / k
            e1 = W.unit(under * R + (g * math.cos(a) + q * math.sin(a)) * rr)
            w.part = "bare"
            w.plate(e1 * (R + 29), e1, turned(e1, g * math.cos(a) + q * math.sin(a)), (math.tau * rr / k * 0.94, 8, 44), C if (i + m) % 4 else W.BLUE)
    for k in range(8):
        t = 0.9 + 0.62 * k
        puff(w, W.unit(UP * math.cos(t) + F * math.sin(t) + S * (0.55 if k % 2 else -0.6)) * (800 + 30 * (k % 3)), W.unit(UP + S), F, 40 + 9 * (k % 3), W.BLUE, "cloud", k, 0.72, 13, B)

    def clear(d, x, z):
        return d @ UP > 0.60 or d @ under > 0.93 or math.acos(min(1, float(d @ W.unit(b)))) < 0.62

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 5 == 0:
            for j in range(2):
                sheep(w, c + np.cross(d, f) * 46 * (j - 0.5), d, turned(d, f + S * (j - 0.5)), 1.35)
        elif k % 5 == 2:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 2], C, 1 + k % 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)
    ground(w, rise, 52, lambda d, i, h: None if d @ under > 0.955 else ("land", ((C, B, A, C)[(h // 3 + int(math.floor((d @ S) * 4))) % 4] if d @ UP < 0.5 else (B if (i + h) % 3 else A)) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if math.sin(6 * lat + math.sin(2 * q)) > 0 else B) if int(q * 5) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "kite", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="tree")
    land.first(w, "sheep", "uncle", "string", "root", "spar", "wood", "tail", "bare", "chimney", "cloud", "window", "door", "house", "roof", "hill", "earth", "tree", "land", "core", "core")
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
    "whole": look(P(-40, 960, 330), P(60, 0, 250), 106, UP),
    "under": look(P(20, -130, 90), P(270, 40, 390), 110, UP),
    "string": look(P(-420, 60, 170), P(200, 20, 330), 106, UP),
    "top": look(P(-20, 190, 620), P(300, 20, 520), 108, UP),
    "tail": look(P(-190, 130, 470), P(230, 40, 420), 108, UP),
    "sheep": look(P(470, -190, 560), P(240, 60, 520), 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Lethimoutabit", "cytoplasm": ("Meadow", "streams"), "sky": "Brisk"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hobby", "Time", 3), ("Rootvole", "Time", 3), ("Badger", "Mass", 4), ("Hedgehog", "Charge", 3), ("Kudu", "Space", 2))]
HIVES = []
