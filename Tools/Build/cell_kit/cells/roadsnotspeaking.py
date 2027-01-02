"""Two roads that have fallen out and will not cross each other.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "roadsnotspeaking"
SEED = 4723
NAME = "Tell It I Am Not Speaking to It"
DESCRIPTION = "Two roads have fallen out, and they used to be a crossroads. One goes three times over the top of the other in a great knot so as not to touch it. The traffic lights are in the middle, passing on messages. The signpost points at each of them and says it started it."
ORIGIN = {
    "maker": "a signpost, that used to have an easy job",
    "today": "two roads that were a crossroads until Friday",
    "needs": "the traffic lights to pass it on",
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
    return R + 12 + 7 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z))


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


def track(w, at, n, hue, part, wide, folks):
    """a road, with a line down it and a kerb"""
    P = [at(i / n) for i in range(n + 1)]
    for i in range(n):
        a, b = P[i], P[i + 1]
        c = (a + b) / 2
        g = W.unit(b - a)
        d = turned(g, c)
        x = np.cross(g, d)
        L = float(np.linalg.norm(b - a)) * 1.05
        for j in (-1, 1):
            w.part = part
            w.plate(c + x * wide * 0.25 * j, d, g, (wide * 0.48, 13, L), hue if (i + (j > 0)) % 6 else W.BLUE)
            w.part = "kerb"
            w.plate(c + x * (wide * 0.5 + 5) * j + d * 9, d, g, (9, 20, L * 0.94), W.BLUE)
        if i % 3 == 0:
            w.part = "dash"
            w.plate(c + d * 11, d, g, (6, 7, L * 0.7), W.BLUE)
        if i % folks == 1:                                        # and it says it started it
            e = 1 if (i // folks) % 2 else -1
            g2 = g * e
            q = c + x * wide * 0.25 * e + d * 9
            w.part = "car"
            col = (A, W.BLUE, B if hue is not B else C)[(i // folks) % 3]
            w.plate(q + d * 21, d, g2, (27, 15, 50), col)
            w.plate(q + d * 36 - g2 * 4, d, g2, (23, 14, 27), W.BLUE if col is not W.BLUE else A)
            for u in (-1, 1):
                for v in (-1, 1):
                    w.plate(q + d * 4 + g2 * 15 * u + x * 11 * v, x, d, (9, 6, 9), W.BLUE if col is not W.BLUE else A)
    return P


def low(q):
    t = -math.pi + math.tau * q
    k = math.exp(-(t / 0.75) ** 2)
    return put_(t, 34 * math.sin(2 * t) * (1 - k), 12)[0]


def over(q):
    """three times over the top of the other in a great knot"""
    s0 = -1.0 + 2 * q
    a = 3 * math.pi * s0                                          # it goes across, back, and across
    k = smooth(1.0, 0.72, abs(s0))
    z = 520 * s0 * (1 - k) + k * 205 * math.sin(a * 0.5 * 1.0) * (1 if True else 1)
    t = 0.62 * k * s0 * 1.35
    y = 12 + 168 * smooth(1.0, 0.55, abs(s0)) + 56 * k * math.cos(a) * 0.6
    return put_(t, z, y)[0]


def roads(w):
    track(w, low, 84, C, "low", 72, 5)
    P = track(w, over, 58, B, "over", 72, 4)
    for i in range(3, len(P) - 3, 3):                             # on very long legs
        c = P[i]
        d = W.unit(c)
        z = math.asin(max(-1.0, min(1.0, d @ S))) * R
        y = float(np.linalg.norm(c)) - rise(d) - 14
        if y < 34 or abs(z) < 62:
            continue
        n = max(1, round(y / 36))
        for h in range(n):
            w.part = "leg"
            w.plate(d * (rise(d) + 4 + (y - 4) * (h + 0.5) / n), turned(d, F), d, (19, 19, (y - 4) / n * 0.92), W.BLUE if h % 2 else B)


def between(w):
    """the traffic lights, passing on messages"""
    c, d, f, s = put_(0.0, 98)
    for h in range(9):
        w.part = "mast"
        w.plate(c + d * (18 + 32 * h), f, d, (17, 17, 30), W.BLUE if h % 2 else A)
    m = c + d * 390
    for k, (hue, y) in enumerate(((B, 74), (C, 0), (A, -74))):
        w.part = "lamp"
        for e in (-1, 1):
            hoop(w, m + d * y + f * 31 * e, f * e, d, 28, 9, 13, 9, (hue,), tilt=0)
            w.plate(m + d * y + f * 34 * e, f, d, (38, 9, 38), hue)
            w.part = "hood"
            for i in range(5):
                a = math.pi * (i + 0.5) / 5
                o = s * math.cos(a) + d * math.sin(a)
                w.plate(m + d * y + f * 54 * e + o * 35, o, f, (21, 8, 34), W.BLUE)
            w.part = "lamp"
        w.part = "case"
        for e in (-1, 1):
            w.plate(m + d * y + s * 46 * e, s, d, (54, 13, 71), A if k != 1 else W.BLUE)
    w.part = "case"
    for y in (-116, 116):
        w.plate(m + d * y, d, f, (92, 13, 56), A)
    w.part = "arm"                                                # it is only doing its best
    for e in (-1, 1):
        for i in range(5):
            w.plate(m + s * e * (62 + 21 * i) - d * (22 - 16 * math.sin(0.9 * i)), W.unit(d + s * 0.3 * e), s, (13, 13, 22), A)
        w.part = "note"
        w.plate(m + s * e * 178 + d * 12, f, W.unit(d + s * 0.3 * e), (38, 7, 50), W.BLUE)
        for i in range(3):
            w.plate(m + s * e * 178 + d * (24 - 12 * i) - f * 8, f, s, (5, 5, 26), B if e > 0 else C)
        w.part = "arm"
    c, d, f, s = put_(0.2, -186)                                  # the signpost
    for h in range(7):
        w.part = "post"
        w.plate(c + d * (16 + 29 * h), f, d, (14, 14, 27), W.BLUE)
    for k, (g, hue) in enumerate(((W.unit(s + f * 0.3), C), (W.unit(-f + s * 0.4), B))):
        w.part = "pointer"
        p = c + d * (176 - 46 * k)
        n = np.cross(g, d)
        for i in range(4):
            w.plate(p + g * (18 + 29 * i), n, g, (32, 11, 27), hue)
        w.plate(p + g * 132, n, W.unit(g + d), (24, 10, 24), hue)
    for k in range(8):                                            # everybody has got out to listen
        c, d, f, s = put_(0.2 + 0.09 * (k % 2), -40 + 30 * (k - 3) - 80)
        w.part = "folk"
        person(w, c, d, W.unit(-f + s * 0.2), (A, B, W.BLUE)[k % 3], (W.BLUE, A, C)[k % 3], (0.5, 0.5) if k % 2 else (1.5, 1.5), 0.62)


def rest(w):
    Q = [low(i / 90) for i in range(90)] + [over(i / 70) for i in range(70)]
    Q = [W.unit(p) for p in Q]

    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return max(float(d @ q) for q in Q) > math.cos(84 / R) or abs(t) < 0.5 and abs(y) < 230

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        side = d @ S > 0                                          # each has its own half of the town
        if k % 3:
            hs(w, c + d * 3, d, f, (C, W.BLUE, C)[k % 3] if side else (B, W.BLUE, B)[k % 3], B if side else C, 1 + (k * 5 % 4) // 2, 0.97, A)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), W.BLUE)
    spread(w, 210, clear, put)

    def paint(d, i, h):
        return ("land", ((B if d @ S > 0 else A) if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if abs(lat) < 0.12 else ((C if lat > 0 else B), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    roads(w)
    between(w)
    rest(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="letter")
    land.first(w, "dash", "lamp", "hood", "note", "pointer", "car", "folk", "arm", "case", "mast", "post", "kerb", "low", "over", "leg", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(F * 700 + UP * 900 + S * 340, UP * 480, 104, UP),
    "knot": look(at_(-0.75, 60, 300)[0], at_(0.05, 0, 130)[0], 108, at_(-0.3)[1]),
    "lights": look(at_(0.5, -120, 330)[0], at_(0.0, 80, 350)[0], 106, at_(0.3)[1]),
    "under": look(at_(-0.75, -30, 90)[0], at_(0.0, 0, 130)[0], 108, at_(-0.3)[1]),
    "sign": look(at_(0.5, -330, 170)[0], at_(0.12, -130, 130)[0], 106, at_(0.35, -200)[1]),
    "along": look(at_(0.1, -400, 300)[0], at_(0.0, 0, 190)[0], 106, at_(0.0, -200)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "CityLights", "cytoplasm": ("Parade", "streams"), "sky": "Currents"}
FLORA = [
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bathypterois", "Charge", 4), ("Chauliodus", "Time", 4), ("Poodle", "Space", 4), ("Deinopis", "Mass", 4), ("BarnOwl", "Charge", 4))]
HIVES = []
