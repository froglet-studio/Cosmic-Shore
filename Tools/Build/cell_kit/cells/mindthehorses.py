"""Three white horses at a full gallop, pulling a steam pump with its chimney on fire, and a spotted dog in front.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mindthehorses"
SEED = 4430
NAME = "The Fire Is Behind You"
DESCRIPTION = "The bell went, and the harness dropped from the ceiling on to three horses, and they were through the doors in eleven seconds. The boiler has to be hot by the time they get there, so there is a man standing on the back shovelling as fast as he can. There are sparks coming out of the chimney. They have already set light to two hay carts and a hat. The dog is supposed to clear the road, and he thinks that it is a race."
ORIGIN = {
    "maker": "a bell in the middle of the night",
    "today": "three horses, a boiler and a dog",
    "needs": "a corner",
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


def horse(w, c, d, f, k, hue, trim, n, coat=None):
    # going as fast as it can
    s = np.cross(d, f)

    def at(x, z, y):
        return c + (f * x + s * z + d * y) * k
    w.part = "horse"
    for i in range(3):
        w.plate(at(-30 + 27 * i, 0, 60 + (2, 0, 3)[i]), d, f, ((24, 22, 25)[i] * k, (27, 25, 29)[i] * k, 26 * k), hue)
    w.plate(at(50, 0, 80), W.unit(f - d * 0.8), W.unit(d + f * 0.8), (16 * k, 19 * k, 40 * k), hue)
    w.plate(at(73, 0, 95), W.unit(d + f * 0.35), W.unit(f - d * 0.35), (14 * k, 15 * k, 34 * k), hue)
    w.part = "mane"
    w.plate(at(39, 0, 95), W.unit(d - f * 0.9), W.unit(d + f * 0.9), (6 * k, 10 * k, 38 * k), trim)
    w.plate(at(-58, 0, 63), W.unit(d + f * 0.4), W.unit(-f + d * 0.1), (8 * k, 8 * k, 36 * k), trim)
    w.part = "horse"
    a = (0.9, 0.5, -0.7, -1.0) if n % 2 else (-0.8, 1.0, 0.7, -0.5)
    for i, (x, z) in enumerate(((24, 8), (24, -8), (-32, 8), (-32, -8))):
        v = W.unit(-d * math.cos(a[i]) + f * math.sin(a[i]))
        p = at(x, z, 48)
        w.plate(p + v * 13 * k, np.cross(v, s), v, (9 * k, 10 * k, 25 * k), hue)
        g = W.unit(v - f * (0.9 if i < 2 else 0.2) * (1 if a[i] > 0 else 0.5))
        w.plate(p + (v * 26 + g * 12) * k, np.cross(g, s), g, (7 * k, 8 * k, 24 * k), trim)
    if coat is not None:                                          # it is wearing a tent
        w.part = "coat"
        for m in (-1, 1):
            for i in range(3):
                w.plate(at(-31 + 29 * i, m * 18, 49), W.unit(s * m + d * 0.15), f, (43 * k, 6 * k, 27.5 * k), coat if i % 2 == 0 else trim)


BEND = 34.0


def lane(t, z=0.0, h=0.0):
    u = UP * math.cos(t) + F * math.sin(t)
    b = BEND * math.sin(2 * t)
    f = W.unit(F * math.cos(t) - UP * math.sin(t) + S * 2 * BEND * math.cos(2 * t) / (R + 16))
    s = np.cross(u, f)
    return u * (R + 16 + h) + S * b + s * z, u, f, s


HALF_ = 168.0


def rise(d):
    return R + 4


def Q(x, y, z=0.0):
    """on the engine. x along the road from the middle of it"""
    c, u, f, s = lane(x / (R + 16), z, 0)
    c0, u0, f0, s0 = lane(0.0)
    return c0 + f0 * x + u0 * (y + 8) + s0 * z


def engine(w):
    c0, u, f, s = lane(0.0)
    w.part = "wheel"
    for x, r in ((-92, 62), (82, 44)):
        for g in (-1, 1):
            o = Q(x, r - 16 * (abs(x) / 92) ** 2 + 2, 74 * g)
            hoop(w, o, s, u, r, 16 if r > 50 else 13, 13, 10, (C, C, C, W.BLUE))
            for m in range(5):
                v = u * math.cos(m * math.pi / 5) + f * math.sin(m * math.pi / 5)
                w.plate(o, s, v, (7, 7, 2 * r - 14), C)
            w.plate(o + s * 9 * g, s, u, (17, 8, 17), W.BLUE)
    w.part = "boiler"
    for h in range(4):
        hoop(w, Q(-104, 66 + 38 * h), u, f, 43, 13, 37, 9, (B,) if h % 2 == 0 else (W.BLUE, B))
    hoop(w, Q(-104, 216), u, f, 30, 10, 34, 8, (C,), tilt=0.8)
    for h in range(2):
        hoop(w, Q(-104, 240 + 30 * h), u, f, 15, 8, 29, 6, (C,))
    hoop(w, Q(-104, 290), u, f, 21, 9, 12, 6, (C,), tilt=-0.4)
    w.part = "fire"                                               # they have already set light to a hat
    for k in range(34):
        a = k / 34
        o = Q(-110 - 330 * a - 10 * math.sin(3 * k), 306 + 190 * a ** 0.6 + 34 * math.sin(2.1 * k) * a, 70 * a * math.sin(1.7 * k))
        w.plate(o, W.unit(u + f * math.sin(k) + s * math.cos(2 * k)), W.unit(u * 0.7 - f), (19 + 8 * a, 8, 32 + 12 * a), C if k % 3 else W.BLUE)
    w.part = "frame"
    for g in (-1, 1):
        w.plate(Q(-6, 62, 38 * g), s, f, (15, 10, 260), A)
    w.plate(Q(30, 70), u, f, (72, 9, 150), A)
    w.plate(Q(96, 98), u, s, (44, 9, 92), A)
    w.plate(Q(-160, 34), u, s, (40, 8, 92), A)
    w.part = "pump"
    for g in (-1, 1):
        hoop(w, Q(4, 108, 22 * g), u, f, 17, 9, 52, 7, (W.BLUE, C))
        hoop(w, Q(4, 146, 22 * g), u, f, 11, 7, 20, 6, (C,))
        for h in range(3):                                        # the hose
            hoop(w, Q(52, 86 + 14 * h, 24 * g), u, f, 19, 9, 12, 6, (B, W.BLUE))
    person(w, Q(90, 104, -20), u, f, B, C, (1.6, 1.4), 0.95)      # one is driving and one is ringing the bell
    person(w, Q(90, 104, 24), u, f, B, C, (0.5, 2.7), 0.95)
    w.part = "bell"
    hoop(w, Q(110, 206, 60), u, f, 13, 8, 19, 6, (C,), tilt=0.5)
    person(w, Q(-162, 40, 0), u, f, B, C, (1.2, 0.9), 0.95)       # and one is shovelling
    w.part = "shovel"
    stick(w, Q(-150, 92, 32), Q(-128, 62, 48), 6, 6, W.BLUE)
    w.plate(Q(-122, 54, 52), u, f, (20, 5, 24), A)
    w.part = "pole"
    for g in (-1, 1):
        stick(w, Q(136, 76, 33 * g), Q(372, 96, 33 * g), 7, 7, A)
    w.plate(Q(150, 72), f, s, (9, 9, 160), A)


def team(w):
    c0, u, f, s = lane(0.0)
    for k, z in enumerate((-66, 0, 66)):                          # through the doors in eleven seconds
        horse(w, Q(268 + (10, 40, 0)[k], 16 + 6 * k, z), u, f, 1.62, W.BLUE, C, k)
        w.part = "collar"
        hoop(w, Q(268 + (10, 40, 0)[k] + 62, 16 + 6 * k + 112, z), W.unit(f + u * 0.8), u, 26, 10, 10, 6, (B,))
        stick(w, Q(120, 104, 0.4 * z), Q(330, 128, z), 4, 4, B)
    w.part = "dog"                                                # he thinks that it is a race
    c, uu, ff, ss = lane(0.98, 26, 8)
    o = c + uu * 40
    for i in range(3):
        w.plate(o + ff * (24 * (i - 1)) + uu * (5, 0, 4)[i], W.unit(uu + ff * 0.1), ff, (24, 23, 23), W.BLUE)
        w.plate(o + ff * (24 * (i - 1)) + uu * ((5, 0, 4)[i] + 13) + ss * (7, -6, 5)[i], uu, ff, (9, 4, 9), B)
    w.plate(o + ff * 50 + uu * 21, uu, ff, (19, 18, 26), W.BLUE)
    w.plate(o + ff * 68 + uu * 15, uu, ff, (11, 10, 15), B)
    w.plate(o + ff * 52 + uu * 5, W.unit(uu + ff * 0.2), ff, (6, 4, 17), C)
    for g in (-1, 1):
        w.plate(o + ff * 38 + uu * 31 + ss * 11 * g, W.unit(uu + ss * g), ff, (11, 4, 24), B)
        for x, a in ((30, 0.95), (-30, -0.95)):
            v = W.unit(-uu * math.cos(a) + ff * math.sin(a))
            stick(w, o + ff * x + ss * 8 * g, o + ff * x + ss * 8 * g + v * 42, 9, 7, W.BLUE)
    stick(w, o - ff * 36 + uu * 8, o - ff * 62 + uu * 34, 7, 5, W.BLUE)


def cleared(w):
    for k, (t, z) in enumerate(((-0.95, 104), (-1.55, -100))):    # two hay carts
        c, u, f, s = lane(t, z, 2)
        w.part = "hay"
        for h in range(3):
            for m in range(3):
                w.plate(c + u * (52 + 25 * h) + f * 40 * (m - 1), W.unit(u + f * 0.2 * (m - 1)), f, (76 - 14 * h, 23, 38), C if (h + m) % 3 else W.BLUE)
        w.part = "fire"
        for m in range(9):
            w.plate(c + u * (128 + 13 * (m % 4)) + f * 13 * (m - 4) + s * 12 * math.sin(3 * m), W.unit(s + f * math.sin(m)), W.unit(u + f * 0.4 * math.sin(2 * m)), (16, 7, 38), C)
        w.part = "wheel"
        for g in (-1, 1):
            hoop(w, c + u * 26 + s * 44 * g, s, u, 27, 11, 11, 8, (A,))
        person(w, c + f * 104, u, -f, A, B, (2.8, 2.8), 0.86)
    for k in range(30):                                           # out of the way
        t = 1.25 + 0.155 * k
        g = -1 if k % 2 else 1
        c, u, f, s = lane(t, (92 + 26 * (k % 3) * 0.6) * g, 2)
        person(w, c, W.unit(u + s * 0.2 * g), W.unit(-s * g + f * 0.4), (A, B, W.BLUE)[k % 3], (C, A, B)[k % 3], ((2.8, 2.6), (0.4, 2.5), (1.8, 1.8))[k % 3], 0.8)


def street(w):
    n = 26
    for k in range(n):
        for g in (-1, 1):
            t = math.tau * (k + 0.5 * (g > 0)) / n
            c, u, f, s = lane(t, HALF_ * g)
            v = -s * g
            j = k * 2 + (g > 0)
            fl = 4 + (j * 3) % 3
            hue = (A, B, A, W.BLUE)[j % 4]
            for h in range(fl):
                o = c + u * (27 + 54 * h)
                w.part = "wall"
                for m in (-1, 1):
                    w.plate(o + f * 27 * m, v, u, (52, 9, 52), hue if (h + m) % 5 else W.BLUE)
                    w.plate(o + f * 54 * m - v * 30, f * m, v, (52, 8, 52), hue)
                w.part = "pane"
                for m in (-1, 1):
                    w.plate(o + v * 7 + f * 25 * m + u * 2, v, u, (21, 5, 31), C if (j + h + m) % 3 else W.BLUE)
            w.part = "roof"
            w.plate(c + v * 6 + u * (54 * fl + 6), u, f, (26, 13, 112), C if hue != W.BLUE else B)
        c, u, f, s = lane(math.tau * k / n + 0.06, 126 * (-1) ** k, 0)
        w.part = "lamp"
        stick(w, c, c + u * 118, 7, 7, A)
        hoop(w, c + u * 132, u, f, 12, 6, 25, 5, (C,), tilt=-0.3)
    w.part = "road"
    m = 60
    for k in range(m):
        t = math.tau * k / m
        for j in range(7):
            c, u, f, s = lane(t, 44 * (j - 3), -5)
            w.plate(c, u, f, (41, 8, 49), B if (k + j) % 4 else W.BLUE)

    def paint(d, i, h):                                           # the roofs of the rest of the town
        a = abs(d @ S)
        if a < 0.42:
            return None
        return ("land", A if d @ S > 0 else C, (i + h) % 2 == 0, 14 * ((i * 7 + h * 3) % 4))
    ground(w, rise, 56, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    engine(w)
    team(w)
    cleared(w)
    street(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    engine(w)
    team(w)
    cleared(w)
    street(w)
    core(w)
    air.fill(w, "wheel", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bell")
    land.first(w, "dog", "bell", "shovel", "hat", "arm", "man", "mane", "horse", "collar", "pole", "pump", "fire", "boiler", "wheel", "frame", "hay", "lamp", "pane", "wall", "roof", "road", "land", "core", "core")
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
    "whole": look(-S * 660 + F * 640 + UP * 1010, UP * 440, 104, UP),
    "horses": look(lane(0.98, -40, 190)[0], lane(0.2, 0, 130)[0], 104, lane(0.7)[1]),
    "engine": look(lane(-0.86, 40, 250)[0], lane(0.05, 0, 170)[0], 104, lane(-0.4)[1]),
    "dog": look(lane(1.36, -20, 90)[0], lane(0.8, 10, 90)[0], 104, lane(1.2)[1]),
    "hay": look(lane(-1.95, 40, 180)[0], lane(-1.2, 0, 90)[0], 104, lane(-1.6)[1]),
    "far": look(S * 820 - F * 660 + UP * 480, UP * 180, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Flames", "cytoplasm": ("Cinders", "streams"), "sky": "Downabitleftabit"}
FLORA = [
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Zebra", "Space", 2), ("Elephant", "Charge", 2), ("Lion", "Mass", 2), ("Opisthocomus", "Time", 4), ("Corythosaurus", "Space", 2))]
HIVES = []
