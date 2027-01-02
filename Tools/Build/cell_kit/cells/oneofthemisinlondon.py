"""Six stone ladies as tall as houses, holding up the roof of a porch on their heads, and one of them is not there.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "oneofthemisinlondon"
SEED = 4379
NAME = "There Were Six of Them"
DESCRIPTION = "They are sisters, and they have been standing here for two thousand four hundred years with a roof on their heads. A man came and took one away in a ship, and she is in London. In the town they say that you can hear the others at night. Somebody has put in a pole where she was. It is not the same."
ORIGIN = {
    "maker": "somebody who needed a roof held up",
    "today": "six sisters, and then five",
    "needs": "a ticket home",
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
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    if t > 2.0:
        return table(-d, 250, 0.80)
    return table(d, 300, 0.92)


def lady(w, c, u, f, K, k, hue):
    """no arms. They have been a long time out of doors"""
    s = np.cross(u, f)
    P = lambda a, y, b=0.0: c + (f * a + u * y + s * b) * K
    lean = 3.0 * (-1) ** k
    w.part = "face"
    for g in (-1, 1):
        w.plate(P(9.5, 178, 4.2 * g), f, s, (3.0 * K, 2 * K, 4.5 * K), A)
    w.plate(P(11, 173), f, u, (3 * K, 4 * K, 7 * K), hue)
    w.part = "head"
    w.plate(P(0, 174), f, u, (17 * K, 17 * K, 23 * K), hue)
    w.part = "hair"
    hoop(w, P(-1, 184), u, f, 11.5 * K, 9, 9 * K, 5 * K, (B,), tilt=0.5)
    for g in (-1, 1):
        for m in range(3):
            w.plate(P(5 - 2 * m, 164 - 11 * m, 12.5 * g), f, u, (6 * K, 6 * K, 10.5 * K), B)
    w.part = "head"
    w.plate(P(0, 158), f, u, (10 * K, 10 * K, 11 * K), hue)
    w.part = "cap"                                                # and this is where it rests
    hoop(w, P(0, 195), u, f, 12 * K, 9, 10 * K, 6 * K, (W.BLUE, hue), tilt=-0.7)
    w.part = "chest"
    w.plate(P(0, 145), f, s, (17 * K, 20 * K, 44 * K), hue)
    w.plate(P(1, 129), f, s, (15 * K, 21 * K, 35 * K), hue)
    for g in (-1, 1):
        w.plate(P(12, 136, 8.5 * g), W.unit(f + u * 0.2), s, (13 * K, 7 * K, 13 * K), hue)
        w.plate(P(0, 134, 24 * g), s, u, (13 * K, 9 * K, 17 * K), hue)
    w.part = "belt"
    hoop(w, P(0, 116), u, f, 16 * K, 10, 7 * K, 5 * K, (B,), tilt=0.0)
    w.part = "fold"
    for y, r, t in ((101, 18.5, 0.25), (76, 21, 0.06), (51, 22, 0.03), (26, 23.5, 0.08)):
        hoop(w, P(lean * 0.3 * (1 - y / 100), y), u, f, r * K, 14, 24 * K, (7 if y < 90 else 6) * K, (hue, W.BLUE), tilt=t)
    w.part = "knee"
    w.plate(P(23, 58, 9 * (-1) ** k), f, u, (12 * K, 8 * K, 60 * K), hue)
    w.part = "foot"
    for g in (-1, 1):
        w.plate(P(22, 9, 9 * g), u, f, (10 * K, 8 * K, 22 * K), hue)
    w.part = "stand"
    w.plate(P(0, 2), u, f, (54 * K, 5 * K, 54 * K), W.BLUE)


TALLER = 1.52
WHERE = ((-126, 96), (-42, 96), (42, 96), (126, 96), (-126, -6), (126, -6))


def sisters(w):
    for k, (x, z) in enumerate(WHERE):
        c = G(x, 62, z)
        if k == 2:                                                # here
            w.part = "stand"
            w.plate(c + UP * 3, UP, F, (82, 7, 82), W.BLUE)
            w.part = "pole"
            for m in range(7):
                w.plate(c + UP * (24 + 42 * m), F, UP, (11, 11, 40), A)
            for g in (-1, 1):
                stick(w, c + UP * 262 + F * 3 * g, c + UP * 300 + F * 27 * g, 7, 7, A)
            continue
        lady(w, c, UP, S, TALLER, k, C)


def porch(w):
    w.part = "block"
    for h in range(3):
        y = 11 + 20 * h
        for i in range(7):
            x = 48 * (i - 3)
            w.plate(G(x + (12 if h % 2 else -4), y, 142), S, F, (19, 10, 46), B if (i + h) % 4 else W.BLUE)
        for g in (-1, 1):
            for i in range(5):
                if g > 0 and i == 1 and h < 2:                    # there is a little door round the side
                    continue
                w.plate(G(172 * g, y, 116 - 46 * i), F, S, (19, 10, 44), B if (i + h) % 4 else W.BLUE)
    w.part = "floor"
    for i in range(7):
        for j in range(4):
            w.plate(G(47 * (i - 3), 57, 116 - 47 * j), UP, F, (45, 6, 45), W.BLUE if (i + j) % 2 else B)
    y = 62 + 200 * TALLER + 8
    w.part = "beam"
    for h, (out, tall) in enumerate(((0, 17), (6, 17), (15, 11))):
        yy = y + 9 + (0, 18, 33)[h]
        for g in (-1, 1):
            for m in range(4):
                w.plate(G(82 * (m - 1.5), yy, 96 + 26 + out) if g > 0 else G(82 * (m - 1.5), yy, -58 - out), S, F, (tall, 13, 80), C if h == 1 else B)
            for m in range(2):
                w.plate(G((152 + out) * g, yy, 76 - 88 * m), F, S, (tall, 13, 82), C if h == 1 else B)
    w.part = "disc"
    for m in range(11):
        w.plate(G(29 * (m - 5), y + 27, 131), S, UP, (13, 5, 13), W.BLUE)
    w.part = "roof"
    for i in range(7):
        for j in range(4):
            if (i, j) in ((3, 1), (3, 2), (4, 2)):                # it lets the weather in
                continue
            w.plate(G(46 * (i - 3), y + 44, 104 - 46 * j), UP, F, (44, 7, 44), B if (i + j) % 3 else W.BLUE)


def behind(w):
    # the big one, that nobody looks at
    w.part = "drum"
    for i in range(7):
        x = 64 * (i - 3)
        for h in range(6 if i % 3 else 3):
            hoop(w, G(x, 24 + 45 * h, -166), UP, F, 21, 8, 43, 7, (W.BLUE, C), off=0.5 * (h % 2))
    w.part = "lintel"
    for i in (0, 3):
        w.plate(G(64 * (i - 1.5) , 286, -166), S, F, (24, 34, 122), B)
    for k in range(20):
        q = math.tau * k / 20
        r = 250 + 24 * (k % 2)
        x, z = r * math.cos(q), r * math.sin(q)
        if z < -110:
            continue
        person(w, G(x, 6, z), UP, W.unit(-F * x - S * z), (A, B, W.BLUE)[k % 3], (C, A, B)[(k // 2) % 3], (2.5 if k % 3 == 0 else 0.5, 2.5 if k % 3 == 0 else 0.4), 0.56)


def away(w):
    # and this is where the other one is. It is very well lit
    u = -UP
    P = lambda x, y, z: u * (BASE + y) + F * x + S * z
    lady(w, P(0, 14, 0), u, S, 1.40, 2, C)
    w.part = "rope"
    for m in range(8):
        q0, q1 = math.tau * m / 8, math.tau * (m + 1) / 8
        a, b = P(92 * math.cos(q0), 34, 92 * math.sin(q0)), P(92 * math.cos(q1), 34, 92 * math.sin(q1))
        stick(w, a, b, 4, 4, B)
        w.plate(P(92 * math.cos(q0), 18, 92 * math.sin(q0)), F, UP, (6, 6, 34), W.BLUE)
    w.part = "pillar"
    for g in (-1, 1):
        for m in range(4):
            for h in range(5):
                w.plate(P(196 * g, 32 + 62 * h, 78 * (m - 1.5)), F, UP, (26, 26, 60), A if h % 2 else W.BLUE)
    w.part = "arch"
    for m in range(4):
        for j in range(7):
            q0, q1 = math.pi * j / 7, math.pi * (j + 0.95) / 7
            stick(w, P(196 * math.cos(q0), 330 + 96 * math.sin(q0), 78 * (m - 1.5)), P(196 * math.cos(q1), 330 + 96 * math.sin(q1), 78 * (m - 1.5)), 15, 15, A)
    for k in range(9):
        q = math.tau * k / 9 + 0.2
        r = 146
        person(w, P(r * math.cos(q), 6, r * math.sin(q)), u, -W.unit(F * math.cos(q) + S * math.sin(q)), (B, W.BLUE)[k % 2], (C, B)[k % 2], (0.4, 1.3), 0.56)


def town(w):
    def clear(d, x, z):
        return d @ UP > math.cos(0.90) or d @ UP < math.cos(2.24)

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.02)
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        if k % 3 == 1:                                            # olives
            w.part = "trunk"
            stick(w, c, c + d * 44 + f * 9, 13, 13, B)
            w.part = "leaf"
            for h in range(2):
                hoop(w, c + d * (54 + 24 * h) + f * 9, d, f, 34 - 10 * h, 8, 27, 9, (A,), off=0.5 * h, tilt=-0.2 + 0.8 * h)
            return
        home(w, d, f, W.BLUE if k % 2 else C, C if k % 2 else B, 0.95, 1 + k % 2, A)
    spread(w, 122, clear, put)


def hill(w):
    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if t < 0.58:
            return ("land", A if (i + h) % 3 else W.BLUE, False, 0)
        if t > 2.45:
            return ("land", B if (i + h) % 3 else W.BLUE, False, 0)
        if 1.95 < t < 2.2:
            return ("sea", W.BLUE, False, 4)
        return ("land", (A if d @ S > 0.15 else B if d @ F > 0 else C) if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    sisters(w)
    porch(w)
    behind(w)
    away(w)
    town(w)
    hill(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sisters(w)
    porch(w)
    behind(w)
    away(w)
    town(w)
    hill(w)
    core(w)
    air.fill(w, "leaf", "fence", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="letter")
    land.first(w, "hat", "head", "face", "hair", "cap", "arm", "man", "belt", "chest", "knee", "foot", "fold", "stand", "pole", "rope", "disc", "beam", "roof", "block", "floor", "lintel", "drum", "arch", "pillar", "leaf", "trunk", "window", "house", "sea", "land", "core", "core")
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
    "whole": look(F * 620 + S * 960 + UP * 900, UP * 600, 104, UP),
    "front": look(G(30, 200, 420), G(0, 220, 60), 104, UP),
    "face": look(G(-90, 350, 250), G(-46, 320, 96), 104, UP),
    "under": look(G(-60, 90, -20), G(70, 260, 110), 108, UP),
    "away": look(-UP * (R + 190) + S * 330 + F * 60, -UP * (R + 190), 104, -UP),
    "far": look(-F * 860 + S * 700 - UP * 420, -UP * 300, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Columns", "cytoplasm": ("Leaf", "streams"), "sky": "Soot"}
FLORA = [
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Monstera", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Wisteria", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gurnard", "Mass", 4), ("Eunice", "Time", 4), ("Dachshund", "Charge", 4), ("Remora", "Space", 4), ("Cucumaria", "Charge", 4))]
HIVES = []
