"""A hospital for dolls, where a teddy bear is having his arm put back.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "visitinghoursaretwotofour"
SEED = 4515
NAME = "He Will Be as Good as Old"
DESCRIPTION = "A hospital for dolls and bears, with rows of little beds, a surgeon under a lamp sewing an arm back on a teddy bear much bigger than she is, and shelves to the ceiling with drawers of eyes, spare legs and wigs."
ORIGIN = {
    "maker": "an accident on the stairs",
    "today": "a lamp, a needle and forty drawers of eyes",
    "needs": "somebody to take him home",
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


def rise(d):
    return table(d, 470, 1.0)


def bear(w, c, u, f, k, hue, pale, arms=(1, 1), part="bear"):
    """a bear, sitting or lying: u is towards the top of his head, and f is where his nose points"""
    s = np.cross(u, f)
    w.part = part
    for y, r, n, t in ((8, 34, 9, -0.5), (32, 44, 11, -0.15), (57, 43, 11, 0.2), (80, 31, 9, 0.6)):
        hoop(w, c + u * y * k, u, f, r * k, n, 25 * k, 9 * k, (hue,), tilt=t)
    h = c + (u * 122 + f * 4) * k
    for y, r, n, t in ((-25, 27, 8, -0.7), (-3, 37, 10, 0.0), (20, 27, 8, 0.7)):
        hoop(w, h + u * y * k, u, f, r * k, n, 25 * k, 9 * k, (hue,), tilt=t)
    w.plate(h + u * 34 * k, u, f, (28 * k, 9 * k, 28 * k), hue)
    for g in (-1, 1):
        w.plate(h + (s * 32 * g + u * 33) * k, f, u, (27 * k, 12 * k, 27 * k), hue)
        w.plate(h + (s * 32 * g + u * 33 + f * 9) * k, f, u, (14 * k, 5 * k, 14 * k), pale)
        w.plate(h + (s * 14 * g + u * 7 + f * 43) * k, f, u, (9 * k, 5 * k, 9 * k), B if hue != B else W.BLUE)
        w.plate(c + (s * 28 * g + u * 10 + f * 52) * k, u, f, (30 * k, 29 * k, 62 * k), hue)
        w.plate(c + (s * 28 * g + u * 14 + f * 88) * k, f, u, (34 * k, 9 * k, 40 * k), pale)
        if arms[(g + 1) // 2]:
            v = W.unit(s * g * 0.8 - u * 0.7 + f * 0.5)
            w.plate(c + (s * 40 * g + u * 74 + f * 6) * k + v * 24 * k, np.cross(v, f), v, (24 * k, 24 * k, 62 * k), hue)
    w.plate(h + (u * -10 + f * 45) * k, f, u, (28 * k, 14 * k, 22 * k), pale)
    w.plate(h + (u * -4 + f * 55) * k, f, u, (11 * k, 6 * k, 8 * k), B if hue != B else W.BLUE)
    w.plate(c + (u * 44 + f * 49) * k, f, u, (38 * k, 5 * k, 44 * k), pale)


def theatre(w):
    # he is on the table, and he has been very brave
    w.part = "slab"
    for i in range(6):
        for e in (-1, 1):
            w.plate(G(-150 + 60 * i, 62, 40 * e), UP, F, (76, 14, 57), W.BLUE)
    for i in (-1, 1):
        for e in (-1, 1):
            w.plate(G(130 * i, 28, 56 * e), F, UP, (18, 18, 52), C)
    c = G(-104, 112, 0)
    bear(w, c, W.unit(-F * 0.96 + UP * 0.28) * -1 if False else W.unit(F * 0.30 + UP * 0.95), F, 1.75, C, W.BLUE, (0, 1))
    w.part = "arm_"                                               # and that is his other arm
    p = G(-92, 236, -168)
    v = W.unit(-S * 0.75 - UP * 0.5 + F * 0.3)
    w.plate(p, np.cross(v, F), v, (42, 42, 104), C)
    w.plate(p + v * 57, v, UP, (34, 9, 34), W.BLUE)
    w.part = "thread"
    a, b = G(-60, 262, -112), G(24, 372, -150)
    for m in range(5):
        q = a + (b - a) * (m + 0.5) / 5 + UP * -12 * math.sin(math.pi * (m + 0.5) / 5)
        w.plate(q, S, W.unit(b - a), (5, 5, 28), A)
    w.plate(b + W.unit(b - a) * 30, S, W.unit(b - a), (6, 6, 58), W.BLUE)
    w.part = "steps"                                              # she needs the steps
    for m in range(7):
        w.plate(G(40 - 9 * m, 16 + 31 * m, -214), UP, F, (58, 7, 26), B)
    for e in (-1, 1):
        for m in range(4):
            w.plate(G(36 - 17 * m, 30 + 58 * m, -214 + 33 * e), S, W.unit(UP - F * 0.29), (9, 7, 59), B)
    o = G(-22, 226, -214)
    person(w, o, UP, W.unit(S * 0.9 - F * 0.2), W.BLUE, A, (2.0, 1.7), 1.05)
    w.part = "lamp"
    for r, y, t in ((70, 0, 0.55), (45, 20, 0.7)):
        hoop(w, G(-60, 470 + y, 0), UP, F, r, 14 if r > 50 else 9, 34, 7, (A,), tilt=t)
    w.plate(G(-60, 462, 0), UP, F, (62, 6, 62), W.BLUE)
    for m in range(4):
        w.plate(G(-60, 520 + 42 * m, 0), F, UP, (9, 9, 38), W.BLUE)
    for m in range(3):                                            # the ones who hold things
        person(w, G(100 + 44 * m, 0, 128 - 18 * m), UP, W.unit(-S - F * 0.8), W.BLUE, (B, A, C)[m], (0.9, 1.3), 1.0)
    w.part = "steps"
    w.plate(G(60, 74, 118), UP, F, (50, 7, 66), B)
    for m in range(4):
        w.plate(G(36 + 16 * m, 82, 118), UP, S, (6, 6, 34), W.BLUE)


def shelves(w):
    n = 0
    for g in (-1, 1):                                             # eyes on the left, legs on the right
        for i in range(13):
            for h in range(8):
                n += 1
                c = G(-372 + 62 * i, 36 + 54 * h, 330 * g)
                v = -S * g
                w.part = "drawer"
                if (n * 5 + h) % 11 == 0:                         # that one is open
                    w.plate(c + v * 36, v, F, (46, 7, 54), C)
                    w.plate(c + v * 16 - UP * 18, UP, v, (52, 5, 36), W.BLUE)
                    for e in (-1, 1):
                        w.plate(c + v * 17 + F * 13 * e - UP * 4, v, UP, (13, 13, 15), A)
                else:
                    w.plate(c, v, F, (47, 9, 55), (B if g < 0 else A) if (i + h) % 5 else W.BLUE)
                    w.plate(c + v * 9, v, F, (8, 7, 8), C)
    w.part = "ladder"
    for m in range(12):
        w.plate(G(190, 20 + 34 * m, 286 + 2.4 * m), UP, F, (12, 6, 44), C)
    for e in (-1, 1):
        for m in range(6):
            w.plate(G(190 + 25 * e, 34 + 70 * m, 287 + 5 * m), F, W.unit(UP + S * 0.07), (9, 7, 70), C)


def ward(w):
    n = 0
    for g in (-1, 1):                                             # little beds
        for i in range(8):
            x = -330 + 94 * i
            n += 1
            c = G(x, 0, 226 * g)
            v = -S * g
            if g < 0 and -120 < x < 120:
                continue
            w.part = "bed"
            w.plate(c + UP * 26, UP, v, (48, 10, 92), W.BLUE)
            w.plate(c + UP * 44 - v * 50, v, F, (50, 6, 52), C)
            w.plate(c + UP * 30 + v * 50, v, F, (30, 6, 52), C)
            w.part = "patient"
            if n % 3 == 0:
                bear(w, c + UP * 34 - v * 16, W.unit(UP - v * 0.4), W.unit(v + UP * 0.4), 0.40, (C, B)[n % 2], W.BLUE, (1, n % 2), "patient")
            else:
                w.plate(c + UP * 42 - v * 26, UP, v, (24, 22, 24), W.BLUE)
                w.plate(c + UP * 55 - v * 33, UP, v, (28, 9, 18), (B, C, A)[n % 3])
                w.plate(c + UP * 37 + v * 16, UP, v, (44, 13, 58), (A, B, C)[n % 3])


def queue(w):
    # and there is a queue, and it goes all the way round
    n = 0
    lo = math.atan2(505, R + 10)
    for m in range(44):
        t = lo + 0.06 + (math.tau - 2 * lo - 0.12) * m / 43
        d = W.unit(UP * math.cos(t) + F * math.sin(t))
        f = W.unit(UP * math.sin(t) - F * math.cos(t))
        if t > math.pi:
            f = -f
        c = d * (rise(d) + 5)
        n += 1
        if m % 3 == 0:
            bear(w, c, d, f, 0.78, (B, C, A)[m // 3 % 3], W.BLUE, (m % 2, 1), "patient")
        else:
            person(w, c, d, f, (C, W.BLUE, B, A)[m % 4], (B, C, A)[m % 3], (0.5, 1.5 if m % 2 else 0.5), 1.0)
            if m % 3 == 1:                                        # carrying somebody
                w.part = "patient"
                w.plate(c + d * 58 + f * 27, f, d, (24, 18, 38), (A, C)[m % 2])
                w.plate(c + d * 86 + f * 27, f, d, (20, 17, 20), W.BLUE)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.36 or abs(d @ S) < 0.26

    def put(k, d, x, z):
        home(w, d, turned(d, S * (-1 if d @ S > 0 else 1)), (B, W.BLUE, A)[k % 3], C, 1.4, 1 + k % 2, W.BLUE if k % 3 != 1 else A)
    spread(w, 92, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("floor", W.BLUE if (i + h) % 2 else A, False, 0)
        if abs(d @ S) < 0.2:
            return ("road", W.BLUE if (i + h) % 4 else C, (i + h) % 4 == 0, 0)
        return ("lawn", (B if d @ S > 0 else A) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(4 * q) * math.cos(3 * lat) > 0.35 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    theatre(w)
    shelves(w)
    ward(w)
    queue(w)
    town(w)
    core(w)
    air.fill(w, "bed", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="scissors")
    land.first(w, "thread", "arm_", "lamp", "steps", "hat", "arm", "man", "patient", "bear", "slab", "ladder", "drawer", "bed", "window", "house", "roof", "wall", "floor", "road", "lawn", "core", "core")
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
    "whole": look(F * 700 + S * 500 + UP * 1180, UP * 660, 104, UP),
    "table": look(G(330, 210, 90), G(-80, 190, 0), 106, UP),
    "down": look(G(372, 130, 0), G(-200, 170, 0), 110, UP),
    "needle": look(G(120, 350, -40), G(-60, 270, -150), 104, UP),
    "queue": look(at_(1.34, 110, 130)[0], at_(1.9, 0, 40)[0], 106, at_(1.5)[1]),
    "far": look(-F * 820 - S * 440 + UP * 960, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Nestingdolls", "cytoplasm": ("Pockets", "clumps"), "sky": "Nurserywindow"}
FLORA = [
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "PaperLantern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Actias", "Charge", 4), ("BarnOwl", "Space", 4), ("MoonMoth", "Mass", 4), ("Orthocone", "Time", 4), ("Nightjar", "Space", 3))]
HIVES = []
