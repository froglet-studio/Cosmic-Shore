"""A town where everybody makes violins, with all of them hung up on the roofs to dry.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hangthemoutonthewash"
SEED = 4401
NAME = "You Have to Wait for the Varnish"
DESCRIPTION = "There are two hundred and eighty of them out today. Every roof has got a line, and the ones that are finished are orange and the ones that are not are white, and if the wind gets up they all hum. Nobody will tell you what is in the varnish. They will tell you that it is not what the people next door say it is. In the square they are doing a big one, for the festival, and there are two men inside it with a lamp."
ORIGIN = {
    "maker": "one man, who would not say what he put in it",
    "today": "a warm dry wind and a lot of string",
    "needs": "about two hundred years of everybody asking",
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


def rise(d):
    return table(d, 262, 0.92)


def waist(t):
    """how wide it is, from the bottom (0) to the shoulders (1)"""
    pts = ((0.0, 38), (0.06, 70), (0.14, 86), (0.24, 90), (0.34, 80), (0.42, 58), (0.52, 50), (0.62, 57), (0.70, 68), (0.80, 72), (0.90, 62), (0.97, 40), (1.0, 20))
    for (p, x), (q, y) in zip(pts, pts[1:]):
        if t <= q:
            return x + (y - x) * (t - p) / (q - p)
    return 20


def big(w):
    """there are two men inside it with a lamp"""
    low, tall, deep = 34.0, 300.0, 46.0
    n = 14
    for h in range(n):
        t = (h + 0.5) / n
        y = low + tall * t
        r = waist(t)
        m = 4 if r < 60 else 6
        for j in range(m):
            b = 2 * r * ((j + 0.5) / m - 0.5)
            hole = 0.36 < t < 0.60 and abs(abs(b) - (0.62 if t < 0.42 or t > 0.54 else 0.52) * r) < r / m
            arch = 17 * math.cos(1.45 * b / r)
            w.part = "belly"
            if hole:
                w.part = "effhole"
                w.plate(G(b, y, deep + arch - 5), S, UP, (6, 4, 21), B)
            else:
                w.plate(G(b, y, deep + arch), W.unit(S + F * 0.45 * b / r), UP, (2 * r / m * 0.94, 7, tall / n * 0.94), C if (j + h) % 5 else W.BLUE)
            if not (1 <= h <= 4 and abs(b) < 32):                 # that is how they got in
                w.part = "back"
                w.plate(G(b, y, -deep - arch), W.unit(-S + F * 0.45 * b / r), UP, (2 * r / m * 0.94, 7, tall / n * 0.94), B if (j + h) % 4 else C)
        w.part = "rib"
        r2 = waist(min(1.0, t + 0.5 / n)) - waist(max(0.0, t - 0.5 / n))
        for g in (-1, 1):
            v = W.unit(UP * tall / n + F * g * r2)
            w.plate(G((r + 4) * g, y, 0), W.unit(np.cross(v, S)) * g, v, (2 * deep - 6, 7, min(60, math.hypot(tall / n, r2)) * 0.96), C)
    w.part = "neck"
    for h in range(6):
        w.plate(G(0, 340 + 27 * h, 26), S, UP, (27 - 1.6 * h, 24, 26), C if h % 2 else W.BLUE)
    w.part = "board"
    for h in range(8):
        w.plate(G(0, 246 + 32 * h, 62 - 2.2 * h), S, UP, (27 - 1.5 * h, 7, 31), B)
    w.part = "scroll"
    for k in range(17):
        q = 0.55 * k - 0.4
        r = 38 - 1.9 * k
        for g in (-1, 1):
            w.plate(G((13 if k > 7 else 10) * g, 528 + r * math.sin(q), 6 + r * math.cos(q)), W.unit(S * math.cos(q) + UP * math.sin(q)), F, (max(7, 18 - 0.8 * k), 9, 15), C)
    w.part = "peg"
    for h in range(4):
        g = 1 if h % 2 else -1
        w.plate(G(35 * g, 480 + 9 * h - 4, 20), UP, F, (7, 7, 36), B)
        w.plate(G(60 * g, 480 + 9 * h - 4, 20), S, F, (15, 6, 14), B)
    w.part = "bridge"
    w.plate(G(0, 176, 79), UP, F, (30, 6, 58), W.BLUE)
    w.part = "tail"
    for h in range(3):
        w.plate(G(0, 62 + 27 * h, 72 + 3 * h), S, UP, (27 + 5 * h, 7, 26), B)
    w.part = "string"
    for m in range(4):
        x = 7.5 * (m - 1.5)
        for a, b in ((G(x * 1.4, 142, 82), G(x * 1.5, 178, 97)), (G(x * 1.5, 180, 97), G(x * 0.7, 492, 53))):
            j = 1 if (b - a) @ UP < 50 else 7
            for i in range(j):
                stick(w, a + (b - a) * i / j, a + (b - a) * (i + 0.97) / j, 2.6, 2.6, A)
    w.part = "lamp"
    hoop(w, G(4, 126, 0), UP, F, 10, 6, 21, 4, (A,))
    for g in (-1, 1):
        person(w, G(25 * g, 48, 0), UP, -F * g, A, W.BLUE, (1.8, 0.5), 0.72)
    w.part = "trestle"
    for g in (-1, 1):
        w.plate(G(46 * g, 17, 0), UP, S, (24, 24, 146), B)


def scaffold(w):
    # and they are on the third coat
    for gz in (-1, 1):
        for gx in (-1, 1):
            w.part = "pole"
            for h in range(4):
                stick(w, G(122 * gx, 4 + 92 * h, 118 * gz), G(122 * gx, 93 + 92 * h, 118 * gz), 6, 6, A)
        for h in range(3):
            w.part = "plank"
            for m in range(5):
                w.plate(G(49 * (m - 2), 92 + 92 * h, 112 * gz), UP, F, (27, 5, 47), A if (m + h) % 2 else W.BLUE)
            x = -66 + 66 * ((h + (gz > 0)) % 3)
            person(w, G(x, 95 + 92 * h, 113 * gz), UP, -S * gz, (W.BLUE, A)[h % 2], B, (1.9, 0.6), 0.82)
            w.part = "brush"
            w.plate(G(x - 14 * gz, 160 + 92 * h, 80 * gz), S, UP, (13, 7, 19), C)
            w.part = "pot"
            hoop(w, G(x + 34, 103 + 92 * h, 113 * gz), UP, F, 9, 7, 15, 4, (C, W.BLUE))


def violin(w, p, u, n, k, done):
    """hung up by its neck. u is up"""
    s = np.cross(u, n)
    hue = C if done else W.BLUE
    w.part = "violin"
    for y, a, b in ((-52, 27, 24), (-33, 17, 14), (-15, 22, 21)):
        w.plate(p + u * y * k, n, u, (a * k, 8 * k, b * k), hue)
    w.plate(p + u * 6 * k, n, u, (6 * k, 6 * k, 22 * k), B if done else W.BLUE)
    w.plate(p + u * 20 * k, s, u, (8 * k, 6 * k, 8 * k), hue)


def lines(w):
    # over every street
    n = 0
    for ring, (t, m) in enumerate(((0.70, 9), (1.02, 12), (1.42, 14), (1.86, 13))):
        for j in range(m):
            q = math.tau * (j + 0.5 * (ring % 2)) / m
            e = 0.30 / math.sin(t)
            pts = []
            for i in range(6):
                a = q + e * ((i / 5) - 0.5)
                d = W.unit(UP * math.cos(t) + (F * math.cos(a) + S * math.sin(a)) * math.sin(t))
                pts.append((d, d * (rise(d) + 208 - 22 * math.sin(math.pi * i / 5))))
            for i in range(5):
                w.part = "line"
                stick(w, pts[i][1], pts[i][1] + (pts[i + 1][1] - pts[i][1]) * 0.95, 3, 3, W.BLUE)
                if i:
                    n += 1
                    d, p = pts[i]
                    v = W.unit(pts[i + 1][1] - pts[i - 1][1])
                    out = W.unit(np.cross(v, d))
                    lean = W.unit(d + out * 0.16 * math.sin(n))
                    violin(w, p - d * 26, lean, W.unit(np.cross(v, lean)), 0.92, n % 3 != 1)
            for i in (0, 5):
                d, p = pts[i]
                w.part = "post"
                stick(w, d * (rise(d) + 90), p + d * 7, 7, 7, B)


def town(w):
    def clear(d, x, z):
        return d @ UP > 0.80

    def put(k, d, x, z):
        f = turned(d, UP)
        home(w, d, f, (W.BLUE, B, A)[k % 3], (B, C, B)[k % 3], 1.0, 1 + (k % 4 == 1), C if k % 2 else A)
        if k % 6 == 2:
            person(w, d * (rise(d) + 5) + f * 66, d, f, C, B, (1.5, 1.8), 0.72)
    spread(w, 196, clear, put)


def square(w):
    for k in range(18):
        q = math.tau * k / 18 + 0.2 * math.sin(2 * k)
        r = 196 + 26 * math.sin(3 * k)
        v = F * math.cos(q) + S * math.sin(q)
        person(w, G(0, 4, 0) + v * r, UP, -v, (A, B, C)[k % 3], (C, W.BLUE)[k % 2], ((0.4, 0.4), (0.4, 2.3), (1.6, 1.6))[k % 3], 0.7)

    def paint(d, i, h):
        if d @ UP > 0.80:
            return ("land", A if (i + h) % 4 else W.BLUE, False, 0)
        if d @ F > 0:
            return ("land", A if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", B if d @ S > 0 else C, (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    big(w)
    scaffold(w)
    lines(w)
    town(w)
    square(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    big(w)
    scaffold(w)
    lines(w)
    town(w)
    square(w)
    core(w)
    air.fill(w, "note", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "hat", "arm", "man", "string", "bridge", "board", "tail", "peg", "scroll", "neck", "effhole", "belly", "back", "rib", "lamp", "trestle", "brush", "pot", "violin", "line", "pole", "plank", "post", "window", "roof", "house", "land", "core", "core")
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
    "whole": look(F * 420 + S * 1000 + UP * 960, UP * 600, 104, UP),
    "big": look(G(150, 250, 330), G(0, 270, 0), 104, UP),
    "inside": look(G(0, 82, 26), G(0, 300, 6), 104, S),
    "back": look(G(-60, 110, -260), G(0, 210, 0), 104, UP),
    "lines": look(W.unit(UP * 0.18 + F * 0.98) * (R + 190), W.unit(UP * 0.62 + F * 0.76 + S * 0.2) * (R + 190), 104, W.unit(UP * 0.4 + F * 0.9)),
    "far": look(-F * 860 - S * 700 + UP * 700, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Chimneytops", "cytoplasm": ("Concerto", "layers"), "sky": "Upwelling"}
FLORA = [
    {"species": "Muguet", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Time", 2), ("Fox", "Time", 2), ("Chlamydoselachus", "Space", 4), ("Silverfish", "Mass", 4), ("Tarsier", "Charge", 4))]
HIVES = []
