"""Four hundred wooden horses, and none of them have any eyes yet.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodyhasriddenthemyet"
SEED = 4550
NAME = "They Get Their Eyes on Friday"
DESCRIPTION = "A workshop where rocking horses are made, with heads on shelves, legs in bundles, tails of real hair on a rail, a row being painted in dapples, and one at the end that somebody has just let go of. Fly along the row from plank to horse."
ORIGIN = {
    "maker": "eleven people and a very old lathe",
    "today": "wood that has been drying since before they were born",
    "needs": "eyes, on Friday",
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
    return table(d, 500, 0.95) + (0 if d @ UP > 0.6 else 16 * math.sin(6 * (d @ X)) * math.cos(5 * (d @ Z) + 1))


def horse(w, c, f, k, hue, stage, tilt=0.0):
    """stage 1 is a plank and stage 9 is a horse"""
    s = np.cross(UP, f)
    f, u = f * math.cos(tilt) + UP * math.sin(tilt), UP * math.cos(tilt) - f * math.sin(tilt)

    def L(x, y, z=0.0):
        return c + (f * x + u * y + s * z) * k
    wood = W.BLUE
    skin = hue if stage >= 5 else wood
    w.part = "body"
    if stage == 1:
        for h in range(3):
            w.plate(L(0, 52 + 11 * h), u, f, (30 * k, 8 * k, 84 * k), hue if h == 1 else wood)
        return
    for i in range(4):
        x = -30 + 20 * i
        r = (17, 18, 17, 19)[i]
        for j in range(8):
            a = math.tau * (j + 0.5) / 8
            v = u * math.cos(a) + s * math.sin(a)
            spot_ = stage >= 7 and (3 * i + 2 * j) % 5 == 0
            w.plate(L(x, 62) + v * r * k, v, f, (r * 0.74 * k, 6 * k, 19 * k), wood if spot_ else skin)
    if stage >= 3:
        w.part = "legs"
        for x, dx in ((26, 30), (-28, -30)):
            for z in (-1, 1):
                a, b, e = L(x, 50, 11 * z), L(x + dx * 0.55, 32, 13 * z), L(x + dx * 1.15, 12, 14 * z)
                stick(w, a, b, 12 * k, 10 * k, skin)
                stick(w, b, e, 9 * k, 8 * k, wood if stage < 8 else skin)
    if stage >= 4:
        w.part = "neck"
        for i in range(3):
            q = L(38 + 8 * i, 78 + 13 * i)
            w.plate(q, W.unit(f - u * 0.5), W.unit(u + f * 0.5), (17 * k, (25 - 4 * i) * k, 15 * k), skin)
        w.part = "head"
        w.plate(L(65, 113), u, W.unit(f - u * 0.45), (16 * k, 19 * k, 30 * k), skin)
        w.plate(L(84, 103), u, W.unit(f - u * 0.45), (12 * k, 13 * k, 17 * k), wood if stage < 8 else skin)
        for z in (-1, 1):
            w.plate(L(53, 128, 6 * z), f, u, (6 * k, 5 * k, 13 * k), skin)
    if stage >= 6:
        w.part = "rocker"
        for z in (-1, 1):
            for i in range(7):
                x = -78 + 26 * i
                y = 5 + 0.0026 * x * x
                w.plate(L(x, y, 19 * z), W.unit(u - f * 0.0052 * x), f, (9 * k, 8 * k, 25 * k), (B, C, A)[(stage + 1) % 3])
        for x in (-52, 52):
            w.plate(L(x, 14), u, s, (9 * k, 7 * k, 30 * k), wood)
    if stage >= 8:
        w.part = "hair"
        for i in range(5):
            w.plate(L(32 + 6 * i, 88 + 11 * i, 0), s, W.unit(u - f), (13 * k, 6 * k, 19 * k), (A, C, B)[stage % 3])
        for i in range(3):
            w.plate(L(-46 - 8 * i, 64 - 14 * i), f, W.unit(u + f * 0.4), (10 * k, 9 * k, 16 * k), (A, C, B)[stage % 3])
    if stage >= 9:
        w.part = "saddle"
        w.plate(L(0, 84), u, f, (36 * k, 8 * k, 34 * k), B)
        w.plate(L(-15, 92), f, s, (10 * k, 7 * k, 28 * k), A)
        w.part = "eye"
        for z in (-1, 1):
            w.plate(L(64, 116, 10 * z), s, f, (7 * k, 4 * k, 7 * k), A)


def row(w):
    for i in range(9):                                            # along the middle, from a plank to a horse
        horse(w, G(-372 + 88 * i, 34 if i < 8 else 6, 0), S if i < 8 else F, 0.78 if i < 8 else 0.9, C, i + 1)
        if i < 8:
            w.part = "bench"
            w.plate(G(-372 + 88 * i, 32, 0), UP, S, (58, 7, 150), W.BLUE)
            for e in (-1, 1):
                w.plate(G(-372 + 88 * i, 14, 62 * e), S, F, (27, 8, 50), B)
        w.part = "man"
        e = 1 if i % 2 else -1
        person(w, G(-330 + 88 * i, 6, 30 * e), UP, -F, (A, B)[i % 2], (C, A)[i % 2], (1.5, 1.7), 0.7)
    horse(w, G(478, 14, 0), W.unit(F + S * 0.5), 2.0, C, 10, 0.24)   # and somebody has just let go of this one


def hall(w):
    w.part = "frame"
    for i in range(9):
        x = -420 + 97.5 * i
        for e in (-1, 1):
            w.plate(G(x, 76, 150 * e), F, UP, (13, 13, 146), W.BLUE)
            stick(w, G(x, 152, 150 * e), G(x, 232, 0), 12, 12, C)
            stick(w, G(x, 156, 60 * e), G(x, 196, 8 * e), 7, 7, W.BLUE)
        w.plate(G(x, 153, 0), UP, S, (10, 10, 292), W.BLUE)
    w.part = "roof"
    for i in range(16):
        x = -396 + 48.7 * i
        for e in (-1, 1):
            for h in range(4):
                if h == 2 and i % 2:                              # rooflights
                    continue
                z = 134 - 37 * h
                w.plate(G(x, 176 + 20 * h, z * e), W.unit(UP + S * 0.53 * e), F, (38, 6, 45), B if (i + h) % 4 else W.BLUE)
    w.part = "headshelf"
    n = 0
    for h in range(3):                                            # heads, in case
        for i in range(8):
            x = -371 + 97.5 * i
            w.part = "shelf"
            w.plate(G(x, 40 + 38 * h, -143), UP, F, (26, 5, 82), W.BLUE)
            w.part = "headshelf"
            for j in range(3):
                n += 1
                q = G(x - 27 + 27 * j, 45 + 38 * h, -138)
                hue = C if n % 7 else A
                w.plate(q + UP * 9, F, W.unit(UP + S * 0.4), (11, 11, 17), hue)
                w.plate(q + UP * 21 + S * 11, UP, W.unit(S - UP * 0.35), (10, 11, 19), hue)
    w.part = "tails"
    w.plate(G(-20, 128, 138), UP, F, (5, 5, 700), W.BLUE)
    for i in range(46):                                           # tails, all real, on a rail
        x = -360 + 15 * i
        for h in range(2):
            w.plate(G(x, 112 - 27 * h, 137), S, W.unit(UP + F * 0.14 * math.sin(i + h)), (9, 6, 25), (A, B, W.BLUE, A, C)[i % 5])
    w.part = "bundle"
    for i in range(7):                                            # and legs, forty to a bundle
        x = -323 + 97.5 * i
        for j in range(9):
            a = 2.4 * j
            r = 5.6 * math.sqrt(j)
            w.plate(G(x + r * math.cos(a), 34, 116 + r * math.sin(a)), F, W.unit(UP + F * 0.05 * j), (8, 8, 54), C if j % 3 else W.BLUE)
        w.part = "hoops"
        for y in (20, 46):
            hoop(w, G(x, y, 116), UP, F, 23, 8, 6, 5, (A,))
        w.part = "bundle"
    w.part = "lamp"
    for i in range(8):
        q = G(-371 + 97.5 * i, 128, 0)
        hoop(w, q, UP, F, 15, 7, 15, 6, (A,), tilt=0.7)


def yard(w):
    w.part = "stack"
    for g, (x, z) in enumerate(((-300, 260), (-150, 270), (10, 262), (170, 268), (-250, -262), (-90, -270), (80, -264), (240, -258))):
        for h in range(6):                                        # with little sticks in between, to let the air through
            for j in range(3):
                w.plate(G(x, 12 + 14 * h, z + 25 * (j - 1)), UP, F, (22, 9, 112), (B, W.BLUE, C)[(h + g) % 3])
    w.part = "man"
    for i, (x, z) in enumerate(((410, 90), (432, 150), (380, -120), (420, -160), (540, 130))):
        person(w, G(x, 6, z), UP, W.unit(G(478, 0, 0) - G(x, 0, z)), (A, B, C)[i % 3], W.BLUE, (2.6, 2.6) if i == 0 else (0.4, 0.4), 0.8 if i % 2 else 0.5)


def country(w):
    def clear(d, x, z):
        return d @ UP > 0.56

    def put(k, d, x, z):
        f = turned(d, UP)
        c = d * rise(d)
        if k % 7 == 0:
            home(w, d, f, (B, W.BLUE)[k % 2], C, 1.2, 1 + k % 2, A)
            return
        w.part = "tree"
        w.plate(c + d * 24, f, d, (12, 12, 44), W.BLUE)
        for h in range(3):
            hoop(w, c + d * (58 + 24 * h), d, f, (27, 35, 20)[h], (6, 7, 5)[h], 26, 8, ((B, A, B, C)[k % 4], (B, A, B, C)[k % 4], W.BLUE), tilt=(-0.4, 0.2, 0.9)[h])
    spread(w, 170, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.66:
            return ("yard", W.BLUE if (i + h) % 3 else B, (i + h) % 4 == 0, 0)
        return ("grass", (A if d @ S > 0 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(4 * q + 2 * lat) * math.cos(5 * lat) > 0.6 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    row(w)
    hall(w)
    yard(w)
    country(w)
    core(w)
    air.fill(w, "wheel", "flags", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="crown")
    land.first(w, "hat", "eye", "head", "neck", "saddle", "hair", "legs", "body", "rocker", "man", "hoops", "bundle", "headshelf", "shelf", "tails", "lamp", "bench", "frame", "stack", "tree", "window", "house", "roof", "yard", "grass", "core", "core")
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
    "whole": look(F * 720 + S * 480 + UP * 980, UP * 540, 104, UP),
    "row": look(G(-432, 112, 26), G(0, 66, -6), 106, UP),
    "back": look(G(300, 128, -70), G(-100, 70, 20), 106, UP),
    "last": look(G(700, 120, 90), G(470, 150, 0), 100, UP),
    "heads": look(G(60, 96, 60), G(-60, 80, -140), 108, UP),
    "far": look(-F * 640 + S * 640 + UP * 860, UP * 500, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Woodgrain", "cytoplasm": ("Workbench", "even"), "sky": "Pulledrightback"}
FLORA = [
    {"species": "Gentian", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.9},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Buceros", "Time", 4), ("LaceBug", "Space", 4), ("Ailurus", "Charge", 4), ("Caprella", "Mass", 4), ("Quetzal", "Time", 4))]
HIVES = []
