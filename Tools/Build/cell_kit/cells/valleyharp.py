"""Rain playing a valley like a harp, and a hill turning the pages.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "valleyharp"
SEED = 4871
NAME = "Do Not Clap Between the Showers"
DESCRIPTION = "It comes over at about three and it does the whole valley, top to bottom. The hill is turning over for it. Do not clap between the showers. There is a man at the back who thinks that it has finished."
ORIGIN = {
    "maker": "some rain, at about three",
    "today": "one valley, with a good shape to it",
    "needs": "nobody to clap yet",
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


def mountain(w, c, u, f, k, hue, snow):
    """sitting down: a slope for a back, two knees, and it is snowy on top"""
    s = np.cross(u, f)
    prof = ((0, 176), (42, 164), (84, 148), (126, 130), (168, 112), (210, 96), (252, 82), (294, 66), (336, 48), (374, 27))
    for h, (z, r) in enumerate(prof):
        w.part = "peak"
        lit = h > 6
        hoop(w, c + u * (z + 22) * k - f * 26 * k, u, f, r * k, max(7, round(math.tau * r * k / 42)), 43 * k, 15, ((W.BLUE, W.BLUE, snow) if lit else (hue, hue, hue, W.BLUE)), tilt=0.38, off=h % 2)
    z = c + u * 268 * k - f * 26 * k
    for e in (-1, 1):
        o = W.unit(f + s * 0.36 * e + u * 0.2)
        w.part = "face"
        w.plate(z + o * 84 * k, o, u, (27 * k, 13, 23 * k), W.BLUE)
        w.plate(z + o * 92 * k - u * 4 * k, o, u, (13 * k, 9, 14 * k), snow)
        w.plate(z + o * 86 * k + u * 22 * k, o, W.unit(s * e + u * 0.32), (9 * k, 13, 34 * k), snow)
        w.plate(z + W.unit(f + s * 0.16 * e) * 97 * k - u * 42 * k, f, W.unit(s * e + u * 0.12), (10 * k, 11, 28 * k), snow)
        for m in range(4):                                        # knees
            w.part = "peak"
            hoop(w, c + u * (66 + 3 * m) * k + s * 78 * e * k + f * (92 + 43 * m) * k, f, u, (62, 58, 54, 50)[m] * k, round(math.tau * 56 * k / 40), 42 * k, 14, (hue, hue, W.BLUE), tilt=0, off=m % 2)


def rise(d):
    return R + 14


def neck(t):
    """the top of the harp, which is a ridge of hills with a wave in it; t runs 0 to 1"""
    x = -330 + 640 * t
    return P(x, -60, 470 - 150 * t + 74 * math.sin(math.pi * 2 * t))


def foot(t):
    x = -270 + 560 * t
    return P(x, -60, low(x, 60) + 26)


def rest(w):
    n = 30
    p = [neck(i / n) for i in range(n + 1)]
    for i in range(n):                                            # it does the whole valley, top to bottom
        v = W.unit(p[i + 1] - p[i])
        long = float(np.linalg.norm(p[i + 1] - p[i])) * 0.98
        c = (p[i] + p[i + 1]) / 2
        o1 = np.cross(v, S)
        for j in range(8):
            a = math.tau * j / 8
            o = o1 * math.cos(a) + S * math.sin(a)
            w.part = "neck"
            w.plate(c + o * 36, o, v, (29, 14, long), C if (i + j) % 5 else W.BLUE)
        if i % 3 == 1:                                            # with trees on
            for h, rr in ((0, 21), (1, 13)):
                w.part = "wood"
                hoop(w, c + UP * (62 + 24 * h), UP, F, rr, 7 - h, 26, 9, (A, W.BLUE), tilt=0.6, off=h)
    a0, a1 = neck(0), foot(0) - UP * 30 - F * 30                  # the pillar is a waterfall
    m = 15
    for i in range(m):
        t = (i + 0.5) / m
        c = a0 + (a1 - a0) * t - F * 66 * math.sin(math.pi * t)
        for j in range(5):
            w.part = "fall"
            w.plate(c + S * 23 * (j - 2), -F, W.unit(a1 - a0 - F * 200 * math.cos(math.pi * t)), (21, 15, 38), A if (i + j) % 3 else W.BLUE)
    for i in range(14):                                           # and the box is a barn roof of a hill
        t = (i + 0.5) / 14
        c = foot(1) + (neck(1) - foot(1)) * t
        r = 74 - 40 * t
        w.part = "box"
        hoop(w, c + F * 24, W.unit(neck(1) - foot(1)), S, r, max(7, round(math.tau * r / 36)), 26, 14, (B, B, W.BLUE), tilt=0, off=i % 2)
    q = 24
    for k in range(q):                                            # the rain
        t = (k + 0.8) / (q + 0.6)
        p0, p1 = neck(t) - UP * 38, foot(t)
        long = float(np.linalg.norm(p1 - p0))
        s = max(3, round(long / 33))
        pull = 34 * math.exp(-((k - 13) / 1.6) ** 2)              # somebody has got hold of this one
        for i in range(s):
            u = (i + 0.5) / s
            w.part = "string"
            w.plate(p0 + (p1 - p0) * u + S * pull * math.sin(math.pi * u), S, W.unit(p1 - p0 + S * pull * math.pi * math.cos(math.pi * u)), (8, 8, long / s * 0.80), A if k % 7 == 0 else (C if k % 7 == 3 else W.BLUE))
        for i in range(2):
            d = W.unit(p1 + S * (18 + 18 * i))
            w.part = "splash"
            hoop(w, W.unit(p1) * (R + 34), W.unit(p1), F, 15 + 13 * i, 7 + 2 * i, 6, 8, (W.BLUE, A), tilt=0.4)
    c = P(60, 250, 470)                                           # the cloud that does it, with its sleeves back
    for m0, (x, y, z, r) in enumerate(((0, 0, 0, 84), (-76, 14, -10, 64), (76, 14, -10, 64), (-36, 6, 54, 62), (40, 6, 50, 60), (0, 40, 24, 66), (0, -30, -40, 58))):
        puff(w, c + F * x + S * y + UP * z, UP, -S, r, W.BLUE, "cloud", m0, 0.58, 18, B)
    for e in (-1, 1):
        w.part = "face"
        w.plate(c - S * 92 + F * 34 * e + UP * 24, -S, W.unit(F * e - UP * 0.3), (13, 13, 37), C)    # with its eyes shut
        w.plate(c - S * 94 + F * 12 * e - UP * 14, -S, W.unit(F * e + UP * 0.3), (11, 13, 22), C)
        h0 = P(60 + 150 * e, 62, 260 + 60 * e)
        tube(w, [c + F * 96 * e - UP * 30, P(60 + 196 * e, 200, 330 + 40 * e), h0], 23, (W.BLUE, B, W.BLUE), "cloud", 25)
        for i in range(4):
            w.part = "hand"
            w.plate(h0 - S * (34 + 8 * (i % 2)) + UP * (17 * (i - 1.5)), F, W.unit(-S - UP * 0.2 * (i - 1.5)), (12, 12, 44), B)
    mountain(w, P(-420, 330, -220), UP, W.unit(F * 0.8 - S * 0.5), 1.0, C, B)          # the hill is turning over for it
    st = P(-110, 330, 0)
    for h in range(5):
        w.part = "stand"
        w.plate(st + UP * (44 * h - 120), F, UP, (15, 15, 43), B)
    for i in range(4):
        for j in range(3):
            w.part = "page"
            w.plate(st + UP * (112 + 40 * j) + F * 42 * (i - 1.5) + S * (8 * j), W.unit(S + UP * 0.25), F, (39, 8, 41), W.BLUE if (i + j) % 4 else B)
    for j in range(3):
        for i in range(2):
            w.part = "page"
            a = 0.9 + 0.2 * i
            w.plate(st + UP * (112 + 40 * j) + S * (30 + 34 * i) + F * (4 - 8 * i), F, W.unit(S * math.sin(a) - F * math.cos(a)), (39, 7, 36), W.BLUE)
    for row in range(4):                                          # do not clap between the showers
        t = 0.92 + 0.20 * row
        for i in range(9 + row):
            a = math.pi * 1.5 + 0.17 * (i - 4 - row / 2)
            o = F * math.cos(a) + S * math.sin(a)
            d = UP * math.cos(t) + o * math.sin(t)
            f = turned(d, UP)
            last = row == 3 and i == 8
            w.part = "folk"
            person(w, d * (R + 18), d, f, (B, C, A)[(i + row) % 3], (C, A, B)[(i + 2 * row) % 3], (1.7, 1.7) if last else (0.5, 0.5), 0.90)
    for k in range(15):
        a = 0.45 * k
        w.part = "note"
        z = P(-240 + 37 * k, -190 - 26 * math.sin(a), 300 + 90 * math.sin(a))
        w.plate(z, S, W.unit(F + UP * 0.3), (17, 10, 24), (C, B)[k % 2])
        w.plate(z + UP * 28 + F * 10, S, UP, (6, 7, 42), (C, B)[k % 2])

    def clear(d, x, z):
        return d @ UP > 0.44 or d @ UP > 0.02 and d @ S < -0.4 or math.acos(min(1, max(-1, float(d @ W.unit(P(-420, 330, -220)))))) < 0.5

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        c = d * rise(d)
        if k % 3 == 0:
            hs(w, c + d * 2, d, f, (B, W.BLUE)[k % 2], C, 1 + k % 2, 1.0, A)
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)
    ground(w, rise, 52, lambda d, i, h: ("land", ((A if (i + h) % 3 else B) if d @ UP > 0.55 else (B if (h // 3) % 2 else C)) if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int(q * 7) % 2 else B) if int((lat + 1.6) * 6) % 3 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "note", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="drop")
    land.first(w, "face", "hand", "string", "splash", "note", "page", "stand", "wood", "neck", "fall", "box", "cloud", "peak", "folk", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(P(30, -1000, 330), P(0, 60, 210), 104, UP),
    "strings": look(P(-208, -110, 150), P(250, -50, 200), 112, UP),
    "through": look(P(90, -230, 200), P(40, 260, 330), 112, UP),
    "cloud": look(P(-150, -170, 330), P(80, 240, 450), 106, UP),
    "up": look(P(200, -190, 40), P(-60, -50, 400), 112, UP),
    "crowd": look(P(-300, -560, 60), P(60, -30, 260), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Whosturnisit", "cytoplasm": ("Puddle", "streams"), "sky": "Gauze"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TorchLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Stegosaur", "Mass", 2), ("Kudu", "Charge", 2), ("Tyrannosaurus", "Space", 2), ("Manis", "Time", 4), ("Rupicola", "Charge", 4))]
HIVES = []
