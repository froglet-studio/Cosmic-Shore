"""A mountain that has sat down on a cloud without looking
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "cloudsaton"
SEED = 4923
NAME = "You Said That You Would Look"
DESCRIPTION = "There was a cloud on that chair. The mountain did not look. You said that you would look, says the rest of the cloud, which is coming out at both sides."
ORIGIN = {
    "maker": "a mountain, on its feet all day",
    "today": "a chair, with somebody in it",
    "needs": "a cushion, or so it thought",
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
    return R + 12


def rest(w):
    k = 1.12                                                      # the chair
    for i in range(9):
        for j in range(5):
            w.part = "chair"
            w.plate(P(-130 + 54 * j, 54 * (i - 4), 118), UP, F, (52, 26, 52), B if (i + j) % 5 else W.BLUE)
    for i in range(9):
        for h in range(3):
            y = 54 * (i - 4)
            w.part = "chair"
            w.plate(P(112, y, low(112, y) + 30 + 44 * h), F, UP, (52, 18, 43), B if (i + h) % 4 else W.BLUE)
    for i in range(10):
        for h in range(9):
            y = 52 * (i - 4.5)
            z = 150 + 46 * h
            if h > 6 and abs(i - 4.5) > 3.6 - (h - 7):
                continue
            w.part = "chair"
            w.plate(P(-178 - 9 * h, y, z), W.unit(F + UP * 0.2), W.unit(UP - F * 0.2), (50, 22, 45), B if (i + 2 * h) % 5 else C)
    for e in (-1, 1):
        for j in range(6):
            for h in range(4):
                x = -140 + 50 * j
                z0 = low(x, 268)
                w.part = "chair"
                w.plate(P(x, 268 * e, z0 + 20 + (226 - z0) * (h + 0.5) / 4), S, UP, (48, 18, (226 - z0) / 4 * 0.95), B if (j + h) % 4 else W.BLUE)
        for j in range(6):
            w.part = "chair"
            hoop(w, P(-140 + 50 * j, 268 * e, 262), F, UP, 34, 6, 47, 14, (B, B, C), tilt=0, off=j % 2)
    for i, (x, y, z, r) in enumerate(((30, 178, 178, 72), (40, -178, 176, 74), (112, 92, 164, 62), (116, -88, 166, 60), (150, 6, 152, 54), (-70, 190, 184, 58), (-70, -190, 186, 60), (60, 262, 212, 56), (56, -262, 214, 58), (10, 330, 168, 50), (6, -330, 172, 52), (150, 180, 122, 46), (150, -176, 124, 44))):
        orb(w, P(x, y, z), UP, F, r, ((W.BLUE,), (W.BLUE, W.BLUE, A)), "cloud", 0, 32)
    cf = P(70, -330, 196)                                         # this is the end with the face
    orb(w, cf, UP, F, 66, ((W.BLUE,), (W.BLUE, A)), "cloud", 6, 31)
    g = W.unit(F * 0.6 - S * 0.5 + UP * 0.5)
    q = W.unit(np.cross(UP, g))
    uu = np.cross(g, q)
    for e in (-1, 1):
        w.part = "face"
        w.plate(cf + W.unit(g + q * 0.38 * e + uu * 0.12) * 80, g, uu, (17, 12, 20), C)
        w.plate(cf + W.unit(g + q * 0.38 * e + uu * 0.20) * 88, g, uu, (9, 8, 10), B)
        w.plate(cf + W.unit(g + q * 0.42 * e + uu * 0.52) * 80, g, W.unit(q * e - uu * 0.4), (8, 12, 28), C)
    w.part = "face"
    w.plate(cf + W.unit(g - uu * 0.4) * 80, g, q, (12, 12, 32), C)
    mountain(w, P(-46, 0, 190), UP, F, 1.0, A, C)                 # it is a very heavy one
    for i in range(12):                                           # it has been a long day, there are people on it
        a = -1.2 + 0.22 * i
        z = 250 + 22 * (i % 4)
        o = F * math.cos(a) + S * math.sin(a)
        if abs(a) < 0.5:
            continue
        r = 176 - 0.36 * (z - 190)
        n = W.unit(o + UP * 0.4)
        w.part = "tree"
        hoop(w, P(-72, 0, z) + o * (r + 14), W.unit(o * 0.3 + UP), o, 17, 5, 24, 8, (C, W.BLUE), tilt=0.5)
        hoop(w, P(-72, 0, z + 24) + o * (r + 12), W.unit(o * 0.3 + UP), o, 10, 4, 20, 8, (C,), tilt=0.6)
    for e in (-1, 1):                                             # its boots do not reach
        for m in range(3):
            w.part = "boot"
            hoop(w, P(196, 78 * e, 206 - 46 * m), UP, F, 40 - 3 * m, 7, 45, 13, (A, A, W.BLUE), tilt=0, off=m % 2)
        orb(w, P(214, 78 * e, 74), F, UP, 46, ((C,), (C, W.BLUE)), "boot", 5, 28)
    for i in range(40):                                           # a bit of it has come out as rain
        x, y = ((60 + 30 * math.sin(3 * i)), (330 + 34 * math.cos(2.4 * i)) * (-1) ** i)
        z = low(x, y) + 24 + 5.0 * (i * 7 % 30)
        w.part = "drip"
        w.plate(P(x, y, z), F, UP, (7, 7, 22), A)
    for e in (-1, 1):
        d = W.unit(P(60, 345 * e, low(60, 345)))
        for m in range(3):
            r = 22 + 30 * m
            w.part = "drip"
            hoop(w, d * (R + 28), d, turned(d, F), r, max(5, round(math.tau * r / 29)), 26, 7, (A, W.BLUE) if m % 2 else (A,), tilt=1.56, off=m % 2)
    lp = (-120, 470)                                              # the lamp, which saw the whole thing
    zl = low(*lp)
    for m in range(round((330 - zl) / 40)):
        w.part = "lamp"
        w.plate(P(lp[0], lp[1], zl + 20 + 40 * m), F, UP, (13, 13, 39), W.BLUE if m % 3 else C)
    for h in range(4):
        r = 104 - 20 * h
        w.part = "lamp"
        hoop(w, P(lp[0], lp[1], 340 + 38 * h), UP, F, r, max(7, round(math.tau * r / 36)), 40, 11, (C, C, W.BLUE), tilt=0.45, off=h % 2)
    tb = (150, -500)                                              # tea for two, there were three of them
    zt = low(*tb)
    d = W.unit(P(tb[0], tb[1], zt))
    f = turned(d, F)
    for r in (24, 66, 104):
        w.part = "table"
        hoop(w, d * (R + 130), d, f, r, max(5, round(math.tau * r / 38)), 40, 13, (C, C, W.BLUE), tilt=1.56)
    for m in range(3):
        w.plate(d * (R + 34 + 38 * m), f, d, (26, 26, 37), C if m % 2 else W.BLUE)
    s = np.cross(d, f)
    for e in (-1, 1):
        for m in range(2):
            w.part = "tea"
            hoop(w, d * (R + 152 + 19 * m) + s * 52 * e, d, f, 17 + 5 * m, 6, 19, 7, (B, W.BLUE), tilt=-0.2, off=m)
    orb(w, d * (R + 176) + f * 34, d, f, 28, ((A,), (A, W.BLUE)), "tea", 5, 18)
    c2 = W.unit(UP * 0.50 - F * 0.1 - S * 1.0)                    # its friend has seen it, and cannot look
    f = turned(c2, UP + F * 0.5)
    s = np.cross(c2, f)
    for i, (x, y, z, r) in enumerate(((0, 0, 0, 78), (0, 78, -16, 52), (0, -78, -16, 52), (-10, 38, 56, 46), (-10, -38, 56, 46))):
        orb(w, c2 * (R + 122 + z) + f * x + s * y, c2, f, r, ((W.BLUE,), (W.BLUE, B)), "friend", 0, 32)
    fc = c2 * (R + 128) + f * 92
    w.part = "face"
    w.plate(fc + s * 26 + c2 * 14, f, c2, (17, 12, 22), C)
    w.plate(fc - s * 26 + c2 * 14, f, s, (8, 14, 40), A)
    w.plate(fc - s * 36 + c2 * 2, f, s, (8, 14, 36), A)
    w.plate(fc - c2 * 26, f, s, (17, 12, 22), C)
    for i in range(13):                                           # the rug
        for j in range(17):
            x, y = 46 * (i - 6) + 60, 46 * (j - 8)
            if (x - 60) ** 2 / 290 ** 2 + y * y / 380 ** 2 > 1:
                continue
            d = W.unit(P(x, y, low(x, y)))
            e = math.sqrt((x - 60) ** 2 / 290 ** 2 + y * y / 380 ** 2)
            w.part = "rug"
            w.plate(d * (R + 25), d, turned(d, F), (44, 10, 44), (B, A, B, A)[int(e * 3.99)] if (i + j) % 5 else W.BLUE)

    def clear(d1, x, z):
        return d1 @ UP > 0.52 or d1 @ c2 > 0.90 or d1 @ W.unit(P(150, -500, low(150, 500))) > 0.95 or d1 @ W.unit(P(-120, 470, low(120, 470))) > 0.97

    def put(k, d1, x, z):
        f1 = turned(d1, UP + S * 0.4 * (-1) ** k)
        c1 = d1 * rise(d1)
        d, f, c = d1, f1, c1
        if k % 5 == 0:
            mountain(w, c1 + d1 * 4, d1, f1, 0.52, (A, C, B)[k // 5 % 3], W.BLUE)
        elif k % 3 == 0:
            hs(w, c1 + d1 * 2, d1, f1, (B, W.BLUE, A)[k % 4 % 3], C, 1 + k % 2, 1.0, (A, B)[k % 2])
        else:
            for h, r in ((0, 38), (1, 31), (2, 19)):
                w.part = "tree"
                hoop(w, c + d * (42 + 33 * h), d, f, r, 9 - h, 35, 11, ((A, A, W.BLUE), (B, B, W.BLUE))[k % 2], tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (13, 13, 28), W.BLUE)
    spread(w, 122, clear, put)
    ground(w, rise, 52, lambda d1, i, h: ("land", C if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 1.6) * 6) % 2 else A) if int(q * 5) % 5 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "cloud", "steps", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, 26, 6, second="gulls")
    land.first(w, "face", "tea", "boot", "cloud", "friend", "peak", "chair", "lamp", "table", "drip", "rug", "tree", "window", "door", "house", "roof", "land", "core", "core")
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
    "whole": look(P(620, -640, 420), P(0, 0, 230), 106, UP),
    "sat": look(P(460, 60, 330), P(-20, 0, 270), 108, UP),
    "said": look(P(330, -540, 330), P(60, -290, 210), 100, UP),
    "behind": look(P(-560, 330, 470), P(-60, 0, 260), 106, UP),
    "friend": look(P(210, -650, -50), P(-45, -515, -170), 106, UP),
    "tall": look(P(230, 330, 620), P(-60, 0, 300), 106, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Blowintothisend", "cytoplasm": ("Puddle", "even"), "sky": "Trench"}
FLORA = [
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "RockTripe", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hobby", "Time", 3), ("Merops", "Space", 4), ("Microraptor", "Mass", 4), ("Spoonwing", "Charge", 4), ("Snakefly", "Space", 4))]
HIVES = []
