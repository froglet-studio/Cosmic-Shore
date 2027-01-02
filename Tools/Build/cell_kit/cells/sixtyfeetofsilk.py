"""A tall thin tower where the parachutes of the fire jumpers are hung up to dry, with people mending them at the bottom.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sixtyfeetofsilk"
SEED = 4485
NAME = "If There Is a Hole in It, Now Is the Time to Say"
DESCRIPTION = "They come back from the fire with pine needles in them, and they are wet. So each one is hooked on by its top and pulled up into the tower on a rope until the whole length of it hangs down straight, white and orange, sixty feet of it, turning a little. Down on the floor there are long tables and sewing machines, and big men with burnt eyebrows doing very small stitches. Every one of them mends their own. Nobody talks much. When the bell goes there is a slide, and a van, and an aeroplane already turning over."
ORIGIN = {
    "maker": "the people who have to jump out in them",
    "today": "sixty feet of silk, eight times, and a needle",
    "needs": "burnt eyebrows",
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


def plane(w, c, u, f, k, hue, wing):
    s = np.cross(u, f)

    def q(x, y, z=0.0):
        return c + (f * x + u * y + s * z) * k
    w.part = "body"
    for m, (x, r) in enumerate(((66, 20), (46, 24), (26, 25), (2, 25), (-22, 23), (-46, 20), (-70, 16), (-94, 12), (-118, 8))):
        hoop(w, q(x, 0), f, u, r * k, 9, 22.5 * k, 6 * k, (hue, hue, W.BLUE) if m % 3 == 0 else (hue,), tilt=0.16 if m > 3 else 0, off=0.5 * (m % 2))
    w.part = "engine"
    hoop(w, q(82, 0), f, u, 15 * k, 9, 10 * k, 9 * k, (W.BLUE,))
    w.part = "propeller"
    for g in (-1, 1):
        w.plate(q(93, 27 * g, 9 * g), W.unit(f + s * g * 0.4), W.unit(u * g + s * 0.33 * g), (10 * k, 4 * k, 52 * k), W.BLUE)
    w.plate(q(95, 0), f, u, (11 * k, 11 * k, 11 * k), C)
    N = 6
    for lev, (y, x, span) in enumerate(((-20, 22, 150), (62, 34, 172))):
        w.part = "wing"
        for g in (-1, 1):
            for m in range(N):
                z = (span - 12) * (m + 0.5) / N + 12
                for i in range(2):
                    w.plate(q(x + 17 * (0.5 - i) * 2 * 0.98, y + (3 if lev else 0) * z / 100 - 2.4 * i, z * g), W.unit(u - f * 0.10 * (1 if i else -0.6)), s, (33 * k, 6 * k, (span - 12) / N * 0.95 * k), wing if m % 3 != 1 else W.BLUE)
        if lev:
            for i in range(2):
                w.plate(q(x + 17 * (0.5 - i) * 2 * 0.98, y - 2.4 * i, 0), W.unit(u - f * 0.10 * (1 if i else -0.6)), s, (33 * k, 6 * k, 23 * k), W.BLUE)
    w.part = "strut"
    for g in (-1, 1):
        for z in (62, 126):
            for x in (14, 42):
                stick(w, q(x - 5, -15, z * g), q(x + 6, 58 + 0.03 * z, z * g), 5 * k, 4 * k, C)
            stick(w, q(28, -12, z * g - 3 * g), q(34, 56, z * g - 46 * g), 2.5 * k, 2.5 * k, W.BLUE)
        stick(w, q(26, 26, 9 * g), q(33, 56, 17 * g), 5 * k, 4 * k, C)
        w.part = "wheel"
        hoop(w, q(32, -54, 34 * g), s, u, 14 * k, 9, 8 * k, 6 * k, (W.BLUE,))
        w.part = "strut"
        stick(w, q(30, -24, 14 * g), q(32, -48, 28 * g), 5 * k, 4 * k, W.BLUE)
        w.part = "tail"
        for m in range(2):
            w.plate(q(-112, 4, (14 + 24 * m) * g), u, s, (30 * k, 5 * k, 22 * k), wing)
    w.part = "tail"
    for m in range(3):
        w.plate(q(-112 - 3 * m, 16 + 15 * m), s, u, ((34 - 4 * m) * k, 5 * k, 14 * k), hue if m % 2 else W.BLUE)
    return q


def rise(d):
    return table(d, 470, 1.0)


TW = 132.0                                                        # half of the tower
TT = 556.0                                                        # and as high as this


def silk(w, x, z, top, n, hue, k):
    """one of them, pulled up by its top"""
    c = G(x, 0, z)
    w.part = "silk"
    for m in range(n):
        y = top - 24 - 31 * m
        r = (8, 13, 17, 20, 22, 23, 24, 25, 25, 24, 23, 21)[min(m, 11)] * k
        o = c + (F * math.sin(0.7 * m + x) + S * math.cos(0.9 * m + z)) * 3
        hoop(w, o + UP * y, UP, F, r, 8, 29.5, 5, (hue, hue, hue, W.BLUE), tilt=0.12 if m < 4 else -0.03, off=0.14 * m)
    y0 = top - 24 - 31 * n
    w.part = "cord"
    for m in range(5):
        a = math.tau * m / 5
        v = F * math.cos(a) + S * math.sin(a)
        stick(w, c + UP * (y0 + 14) + v * 19 * k, c + UP * (y0 - 62) + v * 5, 3, 3, W.BLUE)
    w.part = "hook"
    stick(w, c + UP * (top - 2), c + UP * (TT - 6), 4, 4, C)


def tower(w):
    w.part = "leg"
    for gx in (-1, 1):
        for gz in (-1, 1):
            for m in range(8):
                w.plate(G(TW * gx, 6 + TT / 8 * (m + 0.5), TW * gz), F, UP, (20, 20, TT / 8 * 0.95), W.BLUE if m % 2 else B)
    for m in range(8):
        y = 6 + TT / 8 * (m + 0.5)
        for side in range(4):
            v = (F, S, -F, -S)[side]
            t = np.cross(UP, v)
            c = UP * (BASE + y) + v * TW
            for j in range(4):
                z = (j - 1.5) * 58
                if side == 0 and m < 2 and j in (1, 2):
                    continue                                      # the big doors
                if (m + j + side) % 5 == 2 or m == 7 and j in (1, 2):
                    w.part = "pane"
                    w.plate(c + t * z, v, UP, (40, 5, TT / 8 * 0.8), A if (m + j) % 2 else W.BLUE)
                else:
                    w.part = "board"
                    w.plate(c + t * z, v, UP, (54, 7, TT / 8 * 0.95), B if (m + side) % 4 else W.BLUE)
        w.part = "walk"
        if m in (3, 6):
            for side in range(4):
                v = (F, S, -F, -S)[side]
                w.plate(UP * (BASE + y + 40) + v * (TW - 18), UP, np.cross(UP, v), (24, 5, 190), C)
    w.part = "cap"
    for side in range(4):
        v = (F, S, -F, -S)[side]
        t = np.cross(UP, v)
        for m in range(4):
            r = TW + 22 - 38 * m
            for j in range(3):
                w.plate(UP * (BASE + TT + 12 + 27 * m) + v * r + t * r * 0.64 * (j - 1), W.unit(UP + v * 0.72), t, (43, 7, r * 0.60), C if (m + j) % 4 else W.BLUE)
    w.part = "beam"
    for m in range(3):
        w.plate(G(0, TT - 2, 74 * (m - 1)), UP, F, (11, 10, 2 * TW - 24), C)


def drying(w):
    k = 0
    for i in range(3):
        for j in range(3):
            x, z = 76 * (i - 1), 74 * (j - 1)
            k += 1
            if (i, j) == (2, 1):
                continue
            top = (512, 462, 526, 440, 500, 0, 474, 518, 448)[i * 3 + j] or 490
            silk(w, x, z, top, 9 if (i + j) % 2 else 11, C if (i + j) % 2 else W.BLUE, 0.98)
    silk(w, 76, 0, 350, 5, C, 0.9)                                # this one is still going up
    w.part = "winch"
    c = G(100, 0, 88)
    hoop(w, c + UP * 34, F, UP, 14, 8, 30, 6, (C,))
    person(w, G(88, 2, 62), UP, S, B, W.BLUE, (1.7, 1.7), 0.8)


def sewing(w):
    n = 0
    for z in (-62, 40):
        w.part = "table"
        for m in range(4):
            w.plate(G(-78 + 46 * m, 40, z), UP, F, (32, 6, 44), W.BLUE)
        for m in range(3):
            w.plate(G(-86 + 74 * m, 19, z), F, UP, (9, 20, 34), B)
        w.part = "machine"
        for m in range(3):
            x = -76 + 54 * m
            w.plate(G(x, 48, z), UP, F, (13, 9, 30), C)
            w.plate(G(x - 11, 60, z), F, UP, (11, 8, 15), C)
            w.plate(G(x, 70, z), UP, F, (11, 6, 30), C)
            w.plate(G(x + 11, 59, z), F, UP, (6, 6, 14), W.BLUE)
            n += 1
            person(w, G(x, 2, z - 34), UP, S, (B, A)[n % 2], C, (1.2, 1.3), 0.82)
    w.part = "lap"
    for m in range(6):                                            # and it goes off across the floor
        w.plate(G(-70 + 30 * m, 12 + 3 * (m % 2), 90), W.unit(UP + F * 0.2 * (-1) ** m), F, (42, 5, 29), C if m % 2 else W.BLUE)


def yard(w):
    w.part = "slide"
    a, b = G(TW + 14, 262, -96), G(TW + 210, 22, -150)
    v = W.unit(b - a)
    s = W.unit(np.cross(UP, v))
    u = np.cross(v, s)
    for m in range(8):
        c = a + (b - a) * (m + 0.5) / 8
        w.plate(c, u, v, (40, 6, 37), A)
        for g in (-1, 1):
            w.plate(c + s * 24 * g + u * 9, s, v, (20, 5, 37), W.BLUE)
    person(w, a + (b - a) * 0.45 + u * 6, W.unit(u - v * 0.5), W.unit(v + u * 0.5), B, C, (2.6, 2.6), 0.8)
    person(w, a + (b - a) * 0.86 + u * 6, W.unit(u - v * 0.5), W.unit(v + u * 0.5), B, C, (2.6, 2.6), 0.8)
    w.part = "van"
    c = G(330, 0, -70)
    for m in range(3):
        for g in (-1, 1):
            w.plate(c + F * 40 * (m - 1) + S * 30 * g + UP * 50, S, F, (62, 7, 38), C)
        w.plate(c + F * 40 * (m - 1) + UP * 84, UP, F, (58, 6, 38), W.BLUE)
    w.plate(c + F * 88 + UP * 40, UP, F, (56, 30, 36), C)
    for e in (-1, 1):
        for g in (-1, 1):
            hoop(w, c + F * 46 * e + S * 30 * g + UP * 15, S, UP, 14, 9, 11, 6, (B,))
    q = plane(w, G(290, 84, 190), UP, W.unit(F * 0.1 - S), 1.12, C, A)       # already turning over
    for m in range(6):
        person(w, G(236 + 26 * m * 0.4, 3, 40 - 34 * m * 0.5), UP, S, B, C, ((1.9, 0.5), (0.5, 1.9))[m % 2], 0.88)


def pines(w):
    def clear(d, x, z):
        return d @ UP > 0.60

    def put(k, d, x, z):
        c = d * (rise(d) + 4)
        f = turned(d, F)
        burnt = d @ F < -0.42
        w.part = "burnt" if burnt else "pine"
        big = 1.0 + 0.3 * (k % 3) / 2
        for m in range(2 if burnt else 1):
            w.plate(c + d * (32 + 58 * m) * big, f, d, (13 * big, 13 * big, 56 * big), C if not burnt else B)
        if burnt:
            for m in range(4):
                a = 2.4 * m
                v = f * math.cos(a) + np.cross(d, f) * math.sin(a)
                stick(w, c + d * (62 + 14 * m) * big + v * 9, c + d * (74 + 14 * m) * big + v * 38, 6, 6, B)
            if k % 2:
                w.part = "flame"
                for m in range(3):
                    hoop(w, c + d * (136 + 20 * m) * big, d, f, (17, 14, 7)[m], 6, 18, 6, (C,), tilt=(-0.2, 0.3, 0.6)[m])
        else:
            for m in range(5):
                hoop(w, c + d * (56 + 28 * m) * big, d, f, (44, 38, 30, 21, 11)[m] * big, (9, 8, 7, 6, 5)[m], 30 * big, 10, (A, A, A, W.BLUE), tilt=0.62, off=0.5 * (m % 2))
    spread(w, 96, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("yard", W.BLUE if (i + h) % 3 else A, False, 0)
        return ("land", (C if d @ F < -0.2 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(4 * q) > -0.2 else (C, 0))


def build(w):
    drying(w)
    sewing(w)
    tower(w)
    yard(w)
    pines(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    drying(w)
    sewing(w)
    tower(w)
    yard(w)
    pines(w)
    core(w)
    air.fill(w, "plane", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="balloon")
    land.first(w, "hook", "cord", "machine", "hat", "arm", "man", "winch", "silk", "lap", "table", "beam", "walk", "pane", "leg", "board", "cap", "propeller", "engine", "wheel", "strut", "tail", "slide", "van", "wing", "body", "flame", "burnt", "pine", "yard", "land", "core", "core")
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
    "whole": look(F * 780 - S * 420 + UP * 1130, UP * 700, 104, UP),
    "up": look(G(76, 60, 20), G(30, 540, 0), 118, F),
    "in": look(G(TW + 90, 70, 0), G(-20, 100, 0), 108, UP),
    "down": look(G(38, TT - 90, 37), G(20, 60, 0), 118, F),
    "yard": look(G(420, 170, -210), G(120, 130, 10), 106, UP),
    "far": look(-F * 800 + S * 460 + UP * 900, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Cloudrepairs", "cytoplasm": ("Cinders", "streams"), "sky": "Ladderup"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "BirdOfParadise", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Toucan", "Mass", 4), ("Lyrebird", "Charge", 4), ("Carnotaurus", "Time", 2), ("Cacatua", "Space", 4), ("Corythosaurus", "Space", 2))]
HIVES = []
