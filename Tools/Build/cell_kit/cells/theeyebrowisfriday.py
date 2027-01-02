"""A wall as high as six houses with four people on hanging planks, painting one enormous face on it for the cinema.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theeyebrowisfriday"
SEED = 4477
NAME = "He Has Been Doing the Left Eyebrow Since Friday"
DESCRIPTION = "It is for the cinema. It is six floors high, and it is a lady looking over her shoulder. From up there you can not see any of it. All that he has got in front of him is a lot of pink. He has a small picture in his hand with squares drawn on it, and he goes by the squares, and he has been doing the left eyebrow since Friday with a brush as wide as a door. The one on the next plank has nearly finished an ear. A long way down in the road the people on the bus can all see who it is, and they are waving. He thinks that they are waving at him."
ORIGIN = {
    "maker": "four painters who have never seen the film",
    "today": "a wall, a small picture with squares on it and a lot of pink",
    "needs": "somebody on a bus to say who it is",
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


def block(w, c, d, f, wide, deep, floors, hue, trim, glass=C):
    s = np.cross(d, f)
    nx, nz = max(2, round(wide / 46)), max(2, round(deep / 46))
    for h in range(floors):
        y = 28 + 56 * h
        for v, t, half, other, n in ((f, s, wide / 2, deep / 2, nx), (-f, s, wide / 2, deep / 2, nx), (s, f, deep / 2, wide / 2, nz), (-s, f, deep / 2, wide / 2, nz)):
            for k in range(n):
                x = 2 * half * ((k + 0.5) / n - 0.5)
                w.part = "wall"
                w.plate(c + v * other + t * x + d * y, v, d, (2 * half / n * 0.93, 9, 53), hue if (h + k) % 5 else W.BLUE)
                w.part = "pane"
                w.plate(c + v * (other + 7) + t * x + d * (y + 2), v, d, (20, 5, 32), glass if (h * 3 + k) % 4 else W.BLUE)
        if h == 0:
            w.part = "wall"
    w.part = "roof_"
    y = 56 * floors + 6
    for i in range(nx):
        for k in range(nz):
            w.plate(c + s * wide * ((i + 0.5) / nx - 0.5) + f * deep * ((k + 0.5) / nz - 0.5) + d * y, d, s, (deep / nz * 0.94, 9, wide / nx * 0.94), trim if (i + k) % 3 else W.BLUE)
    w.part = "edge"
    for v, t, half, other in ((f, s, wide / 2, deep / 2), (-f, s, wide / 2, deep / 2), (s, f, deep / 2, wide / 2), (-s, f, deep / 2, wide / 2)):
        w.plate(c + v * (other - 1) + d * (y + 14), v, t, (15, 7, 2 * half * 0.93), trim)
    return y


def rise(d):
    return table(d, 470, 1.0)


WX = -150.0                                                       # where the wall is
N = 26
PX = 18.6                                                         # one square on the small picture, up here


def colour(i, j):
    """a lady looking over her shoulder. returns None where nobody has got to yet"""
    x, y = (i + 0.5) / N * 2 - 1, (j + 0.5) / N * 2 - 1
    if x > 0.50 and y > 0.42 or x > 0.72 and y > 0.05:
        return None
    hx, hy = (x + 0.04) / 0.58, (y - 0.06) / 0.76
    face = hx * hx + hy * hy < 1
    if (x + 0.02) ** 2 / 0.72 + (y - 0.30) ** 2 / 0.52 < 1 and not (face and y < 0.52 - 0.5 * (x - 0.1) ** 2 and x > -0.52 + 0.2 * abs(y)):
        return B                                                  # hair
    if face:
        for ex in (-0.26, 0.24):
            dx, dy = (x - ex) / 0.17, (y - 0.16) / 0.085
            if dx * dx + dy * dy < 1:
                return A if dx * dx + dy * dy < 0.34 else W.BLUE
            if abs(x - ex) < 0.21 and abs(y - 0.355 + 0.5 * (x - ex) ** 2) < 0.045:
                return B                                          # the left one took since friday
        if abs(x + 0.02) < 0.05 and -0.14 < y < 0.06 or abs(x + 0.02) < 0.11 and abs(y + 0.17) < 0.04:
            return W.BLUE
        if ((x + 0.01) / 0.24) ** 2 + ((y + 0.38) / 0.095) ** 2 < 1:
            return B if abs(y + 0.38) > 0.03 else W.BLUE
        return C
    if abs(x + 0.02) < 0.20 and y < -0.5:
        return C
    if y < -0.70 + 0.10 * math.cos(3 * x):
        return A
    return W.BLUE


def wall_(w):
    w.part = "paint"
    for i in range(N):
        for j in range(N):
            k = colour(i, j)
            if k is None:
                if i % 4 == 0 and j % 4 == 0 and i < 23 and j < 23:       # only the squares, so far
                    w.part = "square_"
                    c = G(WX, 26 + PX * (j + 2), -PX * (i + 2 - N / 2))
                    for v, t in ((UP, S), (-UP, S), (S, UP), (-S, UP)):
                        w.plate(c + v * PX * 1.9, F, t, (4, 5, PX * 3.6), W.BLUE)
                    w.part = "paint"
                continue
            w.plate(G(WX, 26 + PX * (j + 0.5), -PX * (i + 0.5 - N / 2)), F, UP, (PX * 0.95, 8, PX * 0.95), k)
    w.part = "frame"
    H = PX * N
    for g in (-1, 1):
        for m in range(8):
            w.plate(G(WX - 3, 26 + H * (m + 0.5) / 8, (H / 2 + 11) * g), F, UP, (15, 15, H / 8 * 0.95), W.BLUE)
            w.plate(G(WX - 3, 26 + (H + 11 if g > 0 else -11), H * ((m + 0.5) / 8 - 0.5)), F, S, (15, 15, H / 8 * 0.95), W.BLUE)
    w.part = "brace"                                              # there is nothing behind it but sticks
    for m in range(5):
        z = 108 * (m - 2)
        for h in range(5):
            y = 40 + 96 * h
            stick(w, G(WX - 12, y + 40, z), G(WX - 92, y - 10, z), 8, 8, C if h % 2 else B)
            w.plate(G(WX - 98, y - 12, z), F, UP, (12, 12, 90), B)


def planks(w):
    H = 26 + PX * N
    for k, (y, z, wide) in enumerate(((26 + PX * 17.6, -PX * 3.4 + PX * 6.6, 120), (26 + PX * 13.0, -196, 110), (26 + PX * 6.4, 40, 130), (26 + PX * 20.0, 184, 100))):
        c = G(WX + 42, y - 74, z)
        w.part = "plank"
        for m in range(3):
            w.plate(c + S * wide / 3 * (m - 1), UP, S, (30, 7, wide / 3 * 0.95), W.BLUE)
        w.part = "rope"
        for g in (-1, 1):
            a, b = c + S * (wide / 2 - 5) * g, G(WX + 34, H + 34, z + (wide / 2 - 5) * g)
            n = max(1, int(float(np.linalg.norm(b - a)) / 80))
            for m in range(n):
                stick(w, a + (b - a) * (m + 0.05) / n, a + (b - a) * (m + 0.96) / n, 5, 5, C)
        person(w, c + UP * 5 - S * 10, UP, -F, (A, B, A, B)[k], C, (2.2, 0.6) if k % 2 else (0.6, 2.3), 0.92)
        w.part = "brush"
        p = c + UP * 86 - S * 10 + S * (24 if k % 2 == 0 else -24) * -1 - F * 12
        stick(w, p, p - F * 14 + UP * 5, 6, 6, W.BLUE)
        w.plate(p - F * 17 + UP * 6, F, UP, (22, 8, 17), (B, C, B, C)[k])
        w.part = "pot"
        for m, hue in enumerate((C, B)):
            hoop(w, c + UP * 14 + S * (22 + 20 * m), UP, F, 8, 6, 17, 4, (hue,))
        w.part = "outrigger"
        for g in (-1, 1):
            w.plate(G(WX + 12, H + 38, z + (wide / 2 - 5) * g), UP, F, (10, 10, 62), B)


def cinema(w):
    c = G(168, 0, -232)
    for h in range(4):
        for m in range(5):
            w.part = "front"
            w.plate(c + F * 48 * (m - 2) + UP * (40 + 58 * h) + S * 0, S, UP, (45, 10, 55), B if (m + h) % 2 else C)
    w.part = "sign"
    for m in range(6):
        w.plate(c + S * 40 + F * 43 * (m - 2.5) + UP * 104, UP, S, (40, 10, 74), C)
        w.plate(c + S * 80 + F * 43 * (m - 2.5) + UP * 122, S, F, (32, 6, 38), W.BLUE if m % 2 else A)
    for h in range(7):
        w.plate(c + S * 26 + UP * (164 + 27 * h), F, UP, (34, 13, 24), (A, W.BLUE)[h % 2])
    n = 0
    for k in range(16):                                           # the queue
        n += 1
        person(w, G(300 - 24 * k, 3, -118 + 8 * math.sin(2 * k)), UP, W.unit(-F + S * 0.5 * math.sin(3 * k)), (A, B, W.BLUE, C)[n % 4], (C, W.BLUE, B)[n % 3], (0.4, 0.4) if n % 4 else (0.4, 2.6), 0.76)


def street(w):
    for k, (z, x, hue, g) in enumerate(((-30, 66, C, 1), (210, 66, A, 1), (110, 150, B, -1), (-190, 40, B, 1))):
        if k == 3:
            continue
        c = G(x, 0, z)                                            # they all know who it is
        w.part = "bus"
        for h in range(2):
            for e in (-1, 1):
                for m in range(4):
                    w.plate(c + F * 29 * e + S * 38 * (m - 1.5) + UP * (30 + 46 * h), F, S, (17, 7, 36), hue)
                    w.part = "pane"
                    w.plate(c + F * 29 * e + S * 38 * (m - 1.5) + UP * (51 + 46 * h), F, S, (20, 5, 31), W.BLUE)
                    w.part = "bus"
                w.plate(c + S * 78 * e + UP * (40 + 46 * h), S, UP, (52, 7, 42), hue)
            w.plate(c + UP * (18 + 46 * h), UP, S, (50, 6, 150), W.BLUE)
        for m in range(5):
            person(w, c + UP * 68 + S * 30 * (m - 2) + F * 10 * (-1) ** m, UP, -F, (A, C, B)[(m + k) % 3], W.BLUE, (0.6, 2.6), 0.62)
        w.part = "wheel"
        for e in (-1, 1):
            for m in (-1, 1):
                hoop(w, c + F * 24 * e + S * 50 * m + UP * 13, F, UP, 13, 8, 10, 6, (W.BLUE,))
    n = 0
    for k in range(40):
        q = 2.39996 * k
        x, z = 230 + 190 * math.cos(q) * math.sqrt(k / 40), 20 + 400 * math.sin(q) * math.sqrt(k / 40)
        if math.hypot(x, z) > 445 or 26 < x < 185 or z < -100:
            continue
        n += 1
        person(w, G(x, 3, z), UP, W.unit(-F + S * 0.3 * math.sin(n)), (A, B, W.BLUE, C)[n % 4], (C, W.BLUE, B)[n % 3], ((0.4, 0.4), (0.4, 2.6), (2.6, 2.6))[n % 3], 0.8)


def city(w):
    k = 0
    for x, z in ((-300, -190), (-330, -50), (-330, 90), (-300, 230), (330, -160), (380, 20), (330, 170), (240, 320), (60, 380), (-130, 360), (-120, -370)):
        k += 1
        block(w, G(x, 0, z), UP, F, 92, 92, 2 + (k * 2) % 4, (B, A, W.BLUE, C)[k % 4], (C, B, C)[k % 3], A if k % 4 != 1 else C)

    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, B, W.BLUE)[k % 3], (C, C, B)[k % 3], 1.3, 1 + k % 3, A)
    spread(w, 126, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("road", A if (i + h) % 4 else W.BLUE, False, 0)
        return ("land", (A if d @ F > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(9 * lat) * math.sin(5 * q) > -0.2 else (C, 0))


def build(w):
    planks(w)
    wall_(w)
    cinema(w)
    street(w)
    city(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    planks(w)
    wall_(w)
    cinema(w)
    street(w)
    city(w)
    core(w)
    air.fill(w, "ladder", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "brush", "pot", "rope", "plank", "hat", "arm", "man", "square_", "paint", "outrigger", "frame", "brace", "sign", "front", "wheel", "bus", "edge", "pane", "wall", "roof_", "window", "house", "roof", "road", "land", "core", "core")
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
    "whole": look(F * 780 + S * 420 + UP * 1090, UP * 640, 104, UP),
    "face": look(G(330, 300, 60), G(WX, 270, 0), 104, UP),
    "plank": look(G(WX + 130, 420, 190), G(WX, 330, 0), 108, UP),
    "bus": look(G(214, 90, -40), G(WX, 300, 10), 108, UP),
    "behind": look(G(WX - 190, 330, -160), G(WX, 200, 60), 104, UP),
    "far": look(F * 700 - S * 760 + UP * 860, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Nothingtowear", "cytoplasm": ("Parade", "even"), "sky": "Afterglow"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Greyhound", "Space", 4), ("Silverfish", "Mass", 4), ("WeaverBird", "Charge", 4), ("Corgi", "Time", 4), ("Harvestman", "Time", 4))]
HIVES = []
