"""a goods lift that brings the night up from the basement
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nightlift"
SEED = 4800
NAME = "Going Up, One Night, Mind the Edges"
DESCRIPTION = "The night is kept in the basement. At six it comes up in the goods lift. It is folded, and there is a man on each corner. Going up, one night, mind the edges. It has caught on the third floor, on somebody's window box. That is why it is still light in the kitchen and dark in the hall."
ORIGIN = {
    "maker": "a basement, and four men",
    "today": "a goods lift",
    "needs": "somebody to let go of the window box",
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


def rise(d):
    return R + 12


def P(x, y, z):
    return UP * (R + 30 + z) + F * x + S * y


FL = 112                                                          # from one floor to the next
WX, WY = 176, 264
SH = 66


def cloth(w, pt, nu, nv, hues, stars=True, thick=11):
    for i in range(nu):
        for j in range(nv):
            u, v = (i + 0.5) / nu, (j + 0.5) / nv
            p = pt(u, v)
            a = pt(u + 0.4 / nu, v) - pt(u - 0.4 / nu, v)
            b = pt(u, v + 0.4 / nv) - pt(u, v - 0.4 / nv)
            n = W.unit(np.cross(a, b))
            w.part = "night"
            w.plate(p, n, W.unit(a), (float(np.linalg.norm(b)) * 1.19, thick, float(np.linalg.norm(a)) * 1.19), hues[(i * 2 + j) % len(hues)])
            if stars and (i * 7 + j * 5) % 9 == 0:
                for e in (-1, 1):
                    for k in range(4):
                        w.part = "star"
                        o = W.unit(a) * math.cos(1.571 * k + 0.4) + W.unit(np.cross(n, a)) * math.sin(1.571 * k + 0.4)
                        w.plate(p + n * 12 * e + o * 10, n * e, o, (6, 6, 11), C)


def house(w):
    for k in range(5):                                            # floors
        z = FL * k
        for i in range(-3, 4):
            for j in range(-5, 6):
                x, y = 50 * i, 48 * j
                if abs(x) < SH + 4 and abs(y) < SH + 4:
                    continue
                w.part = "floor"
                w.plate(P(x, y, z - 6), UP, F, (46, 12, 48), W.BLUE if (i + j) % 2 else (C if k < 4 else A))
        if k == 4:
            break
        for h in range(2):
            for i in range(-3, 4):
                for e in (-1, 1):
                    if h == 1 and i % 2 == 0 and k:
                        w.part = "pane"
                        w.plate(P(50 * i, WY * e, z + 28 + 52 * h), S, UP, (34, 8, 40), W.BLUE)
                        continue
                    w.part = "wall"
                    w.plate(P(50 * i, WY * e, z + 28 + 52 * h), S, UP, (48, 14, 50), C)
            for j in range(-5, 6):
                if h == 1 and j % 2 and k:
                    w.part = "pane"
                    w.plate(P(-WX, 48 * j, z + 28 + 52 * h), F, UP, (34, 8, 40), W.BLUE)
                    continue
                w.part = "wall"
                w.plate(P(-WX, 48 * j, z + 28 + 52 * h), F, UP, (46, 14, 50), C)
    for j in (-5, -3, 3, 5):                                      # window boxes, on the third floor
        for k in (1, 2, 3):
            w.part = "box"
            w.plate(P(WX + 10, 48 * j, FL * k + 9), F, S, (17, 22, 42), B if k != 2 else C)
            for m in range(3):
                w.plate(P(WX + 10, 48 * j + 12 * (m - 1), FL * k + 27), F, UP, (7, 7, 19), A)
    for x in (-1, 1):                                             # the shaft
        for y in (-1, 1):
            for h in range(11):
                w.part = "shaft"
                w.plate(P(SH * x, SH * y, 24 + 45 * h), F, UP, (11, 11, 43), B)
    for h in range(6):
        for e in (-1, 1):
            w.part = "shaft"
            w.plate(P(SH * e, 0, 44 + 90 * h), F, S, (11, 11, 118), B if h % 2 else W.BLUE)
            w.plate(P(0, SH * e, 44 + 90 * h), S, F, (11, 11, 118), B if h % 2 else W.BLUE)
    for e in (-1, 1):                                             # and what pulls it up
        w.part = "wheel"
        hoop(w, P(0, 34 * e, 548), S, UP, 42, 9, 14, 13, (A, W.BLUE), tilt=0)
        for h in range(4):
            w.part = "rope"
            w.plate(P(40, 34 * e, 346 + 44 * h), F, UP, (6, 6, 42), W.BLUE)
    hoop(w, P(0, 0, 548), S, UP, 16, 6, 46, 10, (B,), tilt=0)


def lift(w):
    z0 = 2 * FL + 26                                              # stuck
    w.part = "cage"
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            w.plate(P(38 * i, 38 * j, z0 - 12), UP, F, (36, 11, 36), W.BLUE if (i + j) % 2 else A)
    for m in range(5):                                            # folded
        cloth(w, lambda u, v: P(-46 + 92 * u, -46 + 92 * v, z0 + 6 + 15 * m + 5 * math.sin(3 * u + m)), 2, 2, (B, B, W.BLUE) if m % 2 else (B,), False, 12)
    for e in (-1, 1):                                             # a man on each corner
        for x in (-1, 1):
            w.part = "folk"
            person(w, P(100 * x, 100 * e, FL * 2 + 2), UP, W.unit(-F * x - S * e), A if x * e > 0 else W.BLUE, C if x * e < 0 else B, (1.5, 1.5), 0.78)

    def out(u, v):                                                # and it has caught
        x = 40 + 200 * u
        y = -20 + (v - 0.5) * (76 + 120 * u) - 60 * u
        z = z0 + 84 - 40 * u + 26 * math.sin(3.1 * u) - 250 * max(0, u - 0.68) ** 1.2 + 9 * math.sin(9 * v + 3 * u)
        return P(x, y, z)
    cloth(w, out, 7, 5, (B, B, B, W.BLUE, B))


def dark(w):
    """what has been got out so far"""
    def sheet(u, v):
        a = -1.62 + 2.35 * v
        r = 70 + 470 * u
        o = -S * math.cos(a) + F * math.sin(a)
        z = 610 - 40 * u - 175 * u ** 2.2 + 26 * math.sin(6 * v + 2) * u + 16 * math.sin(8 * u + 5 * v)
        return P(0, 0, z) + o * r
    n = 11
    for i in range(n):
        u = (i + 0.5) / n
        r = 70 + 470 * u
        k = max(3, round(2.35 * r / 47))

        for j in range(k):
            v = (j + 0.5) / k
            p = sheet(u, v)
            a = sheet(u + 0.4 / n, v) - sheet(u - 0.4 / n, v)
            b = sheet(u, v + 0.4 / k) - sheet(u, v - 0.4 / k)
            m = W.unit(np.cross(a, b))
            w.part = "night"
            w.plate(p, m, W.unit(a), (float(np.linalg.norm(b)) * 1.19, 12, float(np.linalg.norm(a)) * 1.19), B if (i * 3 + j) % 8 else W.BLUE)
            if (i * 5 + j * 7) % 6 == 0 and i:
                for q in range(5):
                    o = W.unit(a) * math.cos(1.2566 * q) + W.unit(np.cross(m, a)) * math.sin(1.2566 * q)
                    w.part = "star"
                    w.plate(p + m * (13 if m @ UP < 0 else -13) + o * 13, m, o, (8, 6, 15), C)
    for e in (-1, 1):                                             # holding it up at the edge
        for k in range(3):
            v = (0.06, 0.5, 0.94)[k]
            if e > 0:
                continue
            q = sheet(0.985, v)
            d = W.unit(q)
            L = float(np.linalg.norm(q)) - rise(d) - 8
            for h in range(round(L / 45)):
                w.part = "pole"
                w.plate(d * (rise(d) + (h + 0.5) * L / round(L / 45)), F, d, (11, 11, L / round(L / 45) * 0.95), W.BLUE if h % 2 else C)
            w.part = "folk"
            person(w, d * rise(d) + np.cross(d, F) * 24, d, W.unit(turned(d, UP)), A, W.BLUE, (2.9, 2.9), 1.1)


def rooms(w):
    for k in range(4):
        for e in (-1, 1):
            c = P(-20 + 90 * (k % 2), 172 * e, FL * k)
            w.part = "stuff"
            if (k + (e > 0)) % 3 == 0:                            # a kitchen
                w.plate(c + UP * 42, UP, S, (56, 9, 100), A)
                for x in (-1, 1):
                    w.plate(c + UP * 18 + S * 38 * x, S, UP, (40, 9, 36), W.BLUE)
                for x in (-1, 1):
                    hoop(w, c + UP * 53 + S * 22 * x, UP, F, 9, 6, 11, 6, (B,), tilt=0.3)
            elif (k + (e > 0)) % 3 == 1:                          # a bed
                w.plate(c + UP * 20, UP, S, (62, 18, 116), A)
                w.plate(c + UP * 34 + S * 40 * e, UP, S, (44, 10, 26), W.BLUE)
                w.plate(c + UP * 42 + S * 62 * e, S, UP, (64, 9, 62), B)
            else:                                                 # and a person in the hall
                for h in range(4):
                    w.plate(c - F * 60 + UP * (12 + 21 * h) + S * 20 * h, UP, F, (20, 9, 60), A)
            w.part = "lamp"
            hoop(w, c + UP * 88 + F * 24, UP, F, 13, 6, 16, 8, (C, W.BLUE) if e > 0 else (B,), tilt=0.5)
            w.part = "folk"
            person(w, c + F * 66 - S * 52 * e, UP, W.unit(-F * 0.3 - S * e), (W.BLUE, B, A)[k % 3], (B, A, B)[k % 3], (0.5, 2.5) if k % 2 else (1.2, 0.4), 0.72)


def rest(w):
    rooms(w)

    def clear(d, x, z):
        return 0.34 < math.acos(max(-1.0, min(1.0, float(d @ UP)))) < 1.05 and not (abs(d @ F) < 0.38 and abs(d @ S) < 0.60)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 4 == 0:
            for h in range(4):
                w.part = "pole"
                w.plate(c + d * (22 + 42 * h), f, d, (9, 9, 40), W.BLUE)
            w.part = "lamp"
            hoop(w, c + d * 192, d, f, 17, 6, 27, 9, (C, W.BLUE), tilt=0.25)
        else:
            hs(w, c + d * 3, d, f, (A, W.BLUE, A)[k % 3], (C, C, B)[k % 3], 1 + k % 3, 1.0, C)
    spread(w, 166, clear, put)

    def paint(d, i, h):
        dark = float(d @ S) < -0.05
        return ("land", ((B if dark else A)) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((B, 0) if math.sin(q) < 0 else ((A if abs(lat) > 0.3 else C), 0)))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lift(w)
    dark(w)
    house(w)
    rest(w)
    core(w)
    air.fill(w, "star", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="case")
    land.first(w, "star", "lamp", "folk", "stuff", "box", "rope", "cage", "wheel", "shaft", "pole", "night", "pane", "wall", "floor", "window", "door", "house", "roof", "land", "core", "core")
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
    "whole": look(P(820, 340, 460), P(0, -60, 260), 106, UP),
    "caught": look(P(420, 60, 300), P(60, -20, 270), 104, UP),
    "shaft": look(P(-35, 21, 120), P(0, 0, 420), 114, F),
    "under": look(P(330, -330, 250), P(-60, -160, 470), 112, UP),
    "hall": look(P(150, -40, 170), P(-60, 130, 160), 112, UP),
    "light": look(P(120, 640, 520), P(0, 0, 330), 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "CityLights", "cytoplasm": ("Pockets", "even"), "sky": "Onthree"}
FLORA = [
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "BleedingHeart", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Mass", 2), ("VampireSquid", "Space", 4), ("Duskbat", "Time", 4), ("MoonMoth", "Charge", 4), ("Chauliodus", "Time", 4))]
HIVES = []
