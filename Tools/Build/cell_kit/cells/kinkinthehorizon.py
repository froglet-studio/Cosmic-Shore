"""The horizon has got a kink in it, and forty men are pulling it straight.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "kinkinthehorizon"
SEED = 4668
NAME = "A Bit More at Your End"
DESCRIPTION = "It has been bad since the storm. A ship went over the bump and came back to have another go. They pull on ropes from both sides and there is a man with one eye shut. It hums. If they let go it will come back and have somebody's hat off. The gulls sit on it in a row and that does not help. One end is tied round a hotel. They think it was the whale. In the mornings you can hear it slacken. Fly along the line of it, under the gulls, and through the loop at the end."
ORIGIN = {
    "maker": "a storm, or it may have been the whale",
    "today": "one horizon, with a bump in it",
    "needs": "a bit more at your end",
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
    x = 0.0
    for a in (0.0, math.pi):                                      # an island at each side, to stand on
        t = math.acos(max(-1.0, min(1.0, d @ (S * math.cos(a) + F * math.sin(a)))))
        x = max(x, smooth(0.62, 0.42, t))
    return R + 6 + 30 * x + 9 * math.sin(7 * (d @ X) + 1) * math.cos(6 * (d @ Z)) * (1 - x)


OUT = 742.0


def O(a):
    return F * math.cos(a) + S * math.sin(a)


def kink(a):
    """how far up it has got to be there. It has been bad since the storm"""
    b = math.atan2(math.sin(a), math.cos(a))
    y = 250 * math.exp(-((b + 0.12) / 0.24) ** 2) - 150 * math.exp(-((b - 0.42) / 0.16) ** 2)
    return y + 16 * math.exp(-(b / 1.2) ** 2) * math.sin(19 * b)


def line_(w):
    """it hums"""
    n = 150
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        p = O(a) * OUT + UP * kink(a)
        v = O(a + 0.01) * OUT + UP * kink(a + 0.01) - O(a - 0.01) * OUT - UP * kink(a - 0.01)
        L = float(np.linalg.norm(v)) / 0.02 * math.tau / n
        v = W.unit(v)
        o = W.unit(O(a) - v * (O(a) @ v))
        u = np.cross(v, o)
        m = max(1, round(L / 40))
        for h in range(m):
            q = p + v * L * ((h + 0.5) / m - 0.5)
            w.part = "line_"
            w.plate(q + u * 11, u, v, (54, 9, L / m * 0.96), C if i % 9 else W.BLUE)
            w.plate(q - u * 11, u, v, (54, 9, L / m * 0.96), C if i % 3 else W.BLUE)
            w.plate(q + o * 31, o, v, (28, 8, L / m * 0.96), C)
    w.part = "loop"                                               # and they left a bit over
    b = 0.62
    p = O(b) * OUT + UP * (kink(b) + 96)
    hoop(w, p, O(b), UP, 86, 17, 31, 40, (C, C, W.BLUE))


def pull(w, a0, a1, y0, k):
    """a bit more at your end"""
    b = O(a0) * OUT + UP * kink(a0)
    d = W.unit(O(a1) * 1.0 + UP * y0)
    e = d * (rise(d) + 66)
    v = W.unit(b - e)
    L = float(np.linalg.norm(b - e))
    m = max(3, int(L / 42))
    w.part = "rope"
    for h in range(m):
        w.plate(e + (b - e) * (h + 0.5) / m, turned(v, UP), v, (9, 9, L / m * 0.95), A if h % 4 else W.BLUE)
    g = turned(d, b - e)
    for i in range(6):
        c = W.unit(d * 480 - g * (46 * i - 30) + np.cross(d, g) * 19 * (-1) ** i)
        u = W.unit(c - g * 0.42)
        n = turned(u, g)
        w.part = "man"
        person(w, c * (rise(c) + 5), u, n, (B, C, W.BLUE, A)[(i + k) % 4], (C, B, B, C)[(i + k) % 4], (1.4, 1.4), 0.95)


def crews(w):
    for k, (a0, a1, y0) in enumerate(((-0.55, -1.2, 0.35), (-0.35, -1.45, -0.05), (-0.75, -1.35, -0.42), (0.72, 1.25, 0.4), (0.55, 1.5, 0.0), (0.85, 1.4, -0.4))):
        pull(w, a0, a1, y0, k)
    w.part = "hotel"                                              # one end is tied round this
    d = W.unit(S + UP * 0.16 - F * 0.36)
    f = turned(d, UP)
    s = np.cross(d, f)
    c = d * (rise(d) + 3)
    for h in range(5):
        for a, v, half in ((f, s, 45), (-f, s, 45), (s, f, 62), (-s, f, 62)):
            for i in range(3 if half == 45 else 2):
                x = (i - 1) * 41 if half == 45 else (i - 0.5) * 43
                w.part = "pane" if i == h % 3 else "hotel"
                w.plate(c + a * half + v * x + d * (22 + 42 * h), a, d, (39, 9, 40), C if i == h % 3 else (B if h % 2 else W.BLUE))
    w.part = "rope"
    for h in range(3):
        hoop(w, c + d * (92 + 13 * h), d, f, 86, 14, 34, 11, (A, A, W.BLUE), off=0.2 * h)
    w.part = "roofs"
    for h in range(3):
        w.plate(c + d * (218 + 14 * h), d, f, (116 - 26 * h, 13, 84 - 24 * h), B if h % 2 else C)


def birds(w):
    """and that does not help"""
    for i in range(46):
        a = -1.7 + 3.4 * ((i + 0.5 * math.sin(5 * i)) / 46)
        if abs(a - 0.62) < 0.13:
            continue
        v = W.unit(O(a + 0.01) * OUT + UP * kink(a + 0.01) - O(a - 0.01) * OUT - UP * kink(a - 0.01))
        o = O(a)
        u = np.cross(v, W.unit(o - v * (o @ v)))
        u = u if u @ UP > 0 else -u
        c = o * OUT + UP * kink(a) + u * 27
        g = W.unit(o * (-1) ** i + v * 0.3)
        g = W.unit(g - u * (g @ u))
        w.part = "gull"
        w.plate(c + u * 10, u, g, (17, 17, 32), W.BLUE)
        w.plate(c + u * 24 + g * 13, u, g, (13, 14, 15), W.BLUE)
        w.plate(c + u * 23 + g * 25, u, g, (6, 5, 12), C)
        w.plate(c + u * 14 - g * 20, u, g, (14, 5, 17), B)
    w.part = "ship"                                               # she has come back for another go
    a = -0.62
    p, u0 = O(a) * OUT + UP * (kink(a) + 24), None
    v = W.unit(O(a + 0.05) * OUT + UP * kink(a + 0.05) - O(a) * OUT - UP * kink(a))
    o = W.unit(O(a) - v * (O(a) @ v))
    u = np.cross(v, o)
    u = u if u @ UP > 0 else -u
    for i in range(6):
        x = 34 * (i - 2.5)
        for e in (-1, 1):
            for h in range(2):
                w.plate(p + v * x + o * e * (24 + 7 * h - 5 * (i in (0, 5))) + u * (17 + 25 * h), W.unit(o * e - u * 0.3), v, (26, 8, 33), B if h else C)
        w.plate(p + v * x + u * 42, u, v, (44, 7, 33), W.BLUE)
    for i in range(3):
        for h in range(3):
            w.plate(p + v * (52 * i - 52) + u * (68 + 40 * h), v, u, (74 - 15 * h, 7, 37), W.BLUE if (i + h) % 3 else A)
    w.part = "whale"                                              # they think it was this
    d = W.unit(F * 0.9 - UP * 0.52)
    f = turned(d, S)
    for i in range(11):
        r = 58 * math.sqrt(max(0.05, 1 - ((i - 3.5) / 7.8) ** 2))
        q = d * (R + 26 - 1.3 * (i - 4) ** 2 + (16 if i > 8 else 0)) + f * (38 * (i - 5))
        hoop(w, q, f, d, r, max(6, int(r / 5)), math.tau * r / max(6, int(r / 5)), 36, (B, B, W.BLUE))
    for e in (-1, 1):
        w.plate(d * (R + 50) + f * 236 + np.cross(d, f) * 33 * e, d, W.unit(np.cross(d, f) * e + f * 0.5), (34, 9, 66), B)


def rest(w):
    d = W.unit(-S * 0.97 + UP * 0.32)                             # with one eye shut
    w.part = "man"
    person(w, d * (rise(d) + 5), d, turned(d, F), W.BLUE, C, (0.4, 2.0), 1.5)

    def clear(d, x, z):
        return abs(d @ S) > 0.78 or d @ F > 0.72 and d @ UP < 0

    def put(k, d, x, z):
        f = turned(d, UP * math.cos(k) + S * math.sin(k) + F * 0.3)
        c = d * rise(d)
        if k % 3 == 0:
            w.part = "boat"
            for e in (-1, 1):
                w.plate(c + d * 14 + np.cross(d, f) * 13 * e, W.unit(np.cross(d, f) * e - d * 0.5), f, (24, 7, 66), C if k % 2 else B)
            w.plate(c + d * 56, np.cross(d, f), d, (38, 5, 62), W.BLUE)
        else:
            w.part = "crest"
            for i in range(3):
                w.plate(c + np.cross(d, f) * (34 * i - 34) + d * 11, W.unit(d - f * 0.7), np.cross(d, f), (22, 8, 33), W.BLUE if i == 1 else A)
    spread(w, 150, clear, put)
    for k, v in enumerate(W.fibonacci(40)):
        d = W.unit(S * (1 if k % 2 else -1) + (X * v[0] + Y * v[1] + Z * v[2]) * 0.5)
        if d @ W.unit(S + UP * 0.16 - F * 0.36) > 0.96:
            continue
        w.part = "tree"
        f = turned(d, UP)
        w.plate(d * (rise(d) + 34), f, d, (9, 9, 66), C)
        for h in range(5):
            o = f * math.cos(1.257 * h) + np.cross(d, f) * math.sin(1.257 * h)
            w.plate(d * (rise(d) + 66) + o * 21, W.unit(d + o * 0.5), o, (13, 6, 36), A)

    def paint(d, i, h):
        if rise(d) > R + 27:
            return ("sand", (C, C, W.BLUE)[(i // 2 + h) % 3], (i + h) % 2 == 0, 0)
        return ("sea", (A if d @ UP > -0.1 else B) if (i + 3 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 50, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat - 0.7 * math.exp(-((q - 3) / 0.4) ** 2)) < 0.14 else ((W.BLUE if lat > 0 else A if int((lat + 2) * 5) % 2 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    birds(w)
    crews(w)
    line_(w)
    rest(w)
    core(w)
    air.fill(w, "boat", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "gull", "man", "ship", "whale", "rope", "pane", "hotel", "roofs", "loop", "line_", "boat", "tree", "crest", "sand", "sea", "core", "core")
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
    "whole": look(F * 1090 + S * 260 + UP * 170, F * 200 + UP * 60, 104, UP),
    "line": look(O(-1.5) * 860 + UP * 110, O(-0.5) * 730 + UP * 60, 104, UP),
    "bump": look(O(-0.3) * 560 + UP * 330, O(0.0) * 742 + UP * 190, 104, UP),
    "loop": look(O(0.95) * 790 + UP * 120, O(0.6) * 742 + UP * 60, 100, UP),
    "pullers": look(W.unit(O(1.45) + UP * 0.75) * 640, W.unit(O(1.1) + UP * 0.2) * 560, 104, UP),
    "hotel": look(S * 760 + UP * 330 - F * 560, W.unit(S + UP * 0.16 - F * 0.36) * 570, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Geese", "cytoplasm": ("Seafront", "streams"), "sky": "Twilight"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Albatross", "Space", 2), ("SandDollar", "Time", 4), ("Tridacna", "Charge", 4), ("Pagurus", "Mass", 4), ("Wobbegong", "Mass", 4))]
HIVES = []
