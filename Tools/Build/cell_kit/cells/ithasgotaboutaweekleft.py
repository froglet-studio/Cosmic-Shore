"""The world being wound up with an enormous key, by a team of horses walking round and round.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "ithasgotaboutaweekleft"
SEED = 4601
NAME = "It Has Got About a Week Left in It"
DESCRIPTION = "If you put your ear on the ground you can hear it going. It wants doing every hundred years, and somebody noticed that the afternoons were getting slow. There is a square hole in the side of it that everybody thought was a quarry. The key came on a ship. They have taken the plate off to have a look, and there are the wheels, with a spring as wide as a street, and a man with an oil can has gone in. Fly in through the open plate and between the wheels."
ORIGIN = {
    "maker": "whoever put it together, who left the key",
    "today": "eight horses, and a can of oil",
    "needs": "somebody to remember next time",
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


OUT = 142.0                                                       # how thick the outside of it is
Q = W.unit(F * 0.93 + UP * 0.36)                                  # they have had the plate off just here
QX = S
QY = np.cross(Q, S)
WIDE = 0.66


def rise(d):
    t = math.acos(max(-1.0, min(1.0, d @ Q)))
    top = max(0.0, d @ UP)
    hill = 11 * math.sin(6 * (d @ X) + 1) * math.cos(5 * (d @ Z)) * (1 - smooth(0.8, 0.93, top))
    return R + 6 + (OUT + hill) * smooth(WIDE - 0.05, WIDE + 0.03, t)


def IN(x, y, h):
    """inside, x to the side and y up, and h out from the bottom of it"""
    d = W.unit(Q * (R + 60) + QX * x + QY * y)
    return d * (R + 16 + h), d


def gear(w, x, y, h, r, teeth, hue, spokes=5, thick=17):
    c, d = IN(x, y, h)
    a = turned(d, QY)
    b = np.cross(d, a)
    w.part = "gear"
    m = max(8, int(math.tau * r / 40))
    hoop(w, c, d, a, r - 14, m, thick, 23, (hue, hue, W.BLUE))
    for k in range(teeth):
        q = math.tau * k / teeth
        o = a * math.cos(q) + b * math.sin(q)
        w.plate(c + o * (r + 7), d, o, (math.tau * r / teeth * 0.5, thick, 17), hue)
    for k in range(spokes):
        q = math.tau * k / spokes + 0.3
        o = a * math.cos(q) + b * math.sin(q)
        w.plate(c + o * (r - 14) * 0.55, d, o, (14, thick * 0.7, (r - 26) * 0.72), hue)
    hoop(w, c, d, a, 13, 6, thick + 12, 11, (W.BLUE,))


def works(w):
    gear(w, -150, 60, 8, 118, 30, C)
    gear(w, 34, 96, 22, 72, 18, A, 4)
    gear(w, 150, 26, 8, 78, 20, C)
    gear(w, 62, -52, 40, 66, 16, C, 4)
    gear(w, 205, 150, 30, 58, 15, A, 4)
    gear(w, -30, 226, 14, 74, 19, C)
    gear(w, 120, 232, 40, 46, 12, A, 3)
    gear(w, 224, -100, 22, 72, 18, A)
    w.part = "spring"                                             # as wide as a street
    c, d = IN(-120, -150, 30)
    a = turned(d, QY)
    b = np.cross(d, a)
    n = 74
    for i in range(n):
        t = i / n
        q = math.tau * 4.2 * t
        r = 24 + 96 * t
        o = a * math.cos(q) + b * math.sin(q)
        w.plate(c + o * r, o, np.cross(d, o), (50, 6, math.tau * r * 4.2 / n * 0.98), A if i % 6 else W.BLUE)
    hoop(w, c, d, a, 13, 6, 62, 10, (C,))
    w.part = "bridge"                                             # what holds it all in
    for x0, y0, x1, y1 in ((-250, 176, 110, 150), (92, -180, 262, 66)):
        for i in range(8):
            t = (i + 0.5) / 8
            p, d = IN(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 84)
            q = IN(x0 + (x1 - x0) * (t + 0.05), y0 + (y1 - y0) * (t + 0.05), 84)[0]
            v = W.unit(q - p)
            w.plate(p, W.unit(d - v * (d @ v)), v, (40, 14, math.hypot(x1 - x0, y1 - y0) / 8 * 1.02), B if i % 3 else W.BLUE)
        for x, y in ((x0, y0), (x1, y1)):
            p, d = IN(x, y, 98)
            hoop(w, p, d, S, 13, 6, 12, 9, (C,))
    w.part = "oilman"
    p, d = IN(-6, -4, 6)
    person(w, p, d, W.unit(QX + QY * 0.3), B, C, (1.5, 1.7), 0.92)
    c = p + d * 66 + QX * 48
    hoop(w, c, d, QX, 14, 7, 26, 6, (C, W.BLUE))
    stick(w, c + d * 10 + QX * 12, c + d * 34 + QX * 46, 5, 5, C)
    w.part = "rim"                                                # the edge that they took the plate off
    a, b = QX, QY
    for k in range(48):
        q = math.tau * k / 48
        o = a * math.cos(q) + b * math.sin(q)
        d = W.unit(Q * math.cos(WIDE - 0.01) + o * math.sin(WIDE - 0.01))
        for h in range(4):
            w.plate(d * (R + 26 + 35 * h), W.unit(Q * math.sin(WIDE) - o * math.cos(WIDE)), d, (math.tau * R * math.sin(WIDE) / 48 * 1.13, 12, 33), B if (h + k) % 2 else W.BLUE)


def plate_(w):
    """and here it is, leaning up"""
    t = -1.9
    p, d, f, s = at_(t, 0, 0)
    c = d * (R + OUT + 150)
    n = W.unit(f * 0.86 + d * 0.5)
    a = s
    b = np.cross(n, a)
    w.part = "cover"
    for r, m in ((22, 5), (62, 11), (102, 18), (142, 24), (178, 30)):
        for j in range(m):
            q = math.tau * (j + 0.5 * (r % 4 == 2)) / m
            o = a * math.cos(q) + b * math.sin(q)
            w.plate(c + o * r, n, o, (math.tau * r / m * 0.95, 13, 38), C if r in (62, 142) else W.BLUE if j % 3 else C)
    w.part = "screw"
    for j in range(6):
        q = math.tau * j / 6
        o = a * math.cos(q) + b * math.sin(q)
        g = W.unit(UP * 0.01 + f * math.cos(t))
        e, z = (j - 2.5) * 74, 0.42 + 0.05 * (j % 2)
        pp, dd, ff, ss = at_(t + z, e, 0)
        cc = dd * (R + OUT + 40)
        for h in range(3):
            hoop(w, cc + dd * (22 * h - 22), dd, ff, 11 if h < 2 else 21, 7, 21 if h < 2 else 13, 7, (A, W.BLUE) if h < 2 else (A,))


def key(w):
    base = R + OUT + 6
    U = lambda x, y, z: UP * (base + y) + F * x + S * z
    w.part = "stem"
    for h in range(7):
        hoop(w, U(0, 14 + 34 * h, 0), UP, F, 27 if h != 2 else 38, 10, 32, 11, (C, C, W.BLUE) if h != 2 else (A,), off=0.5 * (h % 2))
    w.part = "hole"                                               # the square one
    for k in range(4):
        o = F * math.cos(math.pi * k / 2) + S * math.sin(math.pi * k / 2)
        w.plate(U(0, 9, 0) + o * 58, W.unit(UP - o * 0.5), np.cross(UP, o), (30, 13, 112), W.BLUE)
    w.part = "bow"                                                # two big rings, to take hold of
    for e in (-1, 1):
        for i in range(30):
            q = math.tau * i / 30
            r = 1 + 0.13 * math.cos(2 * q)
            c = U(0, 338, e * 112)
            o = S * math.cos(q) * r + UP * math.sin(q) * r
            v = W.unit(-S * math.sin(q) + UP * math.cos(q))
            m = W.unit(np.cross(F, v))
            for x in (-17, 17):
                w.plate(c + o * 96 + F * x, W.unit(m + F * 0.4 * (1 if x > 0 else -1) * (1 if m @ o > 0 else -1)), v, (33, 30, 23), C if i % 5 else A)
    w.part = "stem"
    for h in range(3):
        w.plate(U(0, 254 + 42 * h, 0), F, UP, (42, 44, 40), C)
    w.part = "pole"
    for k in range(4):
        q = math.tau * k / 4 + 0.35
        o = F * math.cos(q) + S * math.sin(q)
        for i in range(5):
            w.plate(U(0, 82, 0) + o * (54 + 42 * i) - UP * 5 * i, UP, o, (15, 15, 41), W.BLUE if i % 2 else B)
        t = np.cross(UP, o)
        for g in range(2):                                        # two horses to a pole
            r = 172 + 62 * g
            d = W.unit(U(0, 0, 0) + o * r)
            horse(w, d * (rise(d) + 2), d, -t, 0.92, (A, B)[(k + g) % 2])
        w.part = "drover"
        d = W.unit(U(0, 0, 0) + o * 292 - t * 34)
        person(w, d * rise(d), d, -t, C, A, (0.7, 1.5), 0.86)
        w.part = "pole"


def horse(w, c, u, f, k, hue):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (f * x + u * y + s * z) * k
    w.part = "horse"
    for h in range(3):
        hoop(w, P(-24 + 24 * h, 64, 0), f, u, (19, 18, 21)[h] * k, 7, 23 * k, 8 * k, (hue, hue, W.BLUE) if h == 1 else (hue,))
    for x, g in ((-29, -0.25), (-24, 0.3), (25, 0.35), (30, -0.2)):
        z = 10 if abs(x) > 26 else -10
        w.plate(P(x + 18 * g, 24, z), s, W.unit(u - f * g), (10 * k, 9 * k, 50 * k), hue)
    w.plate(P(46, 90, 0), s, W.unit(u + f * 0.75), (21 * k, 13 * k, 46 * k), hue)
    w.plate(P(70, 104, 0), s, W.unit(f - u * 0.65), (17 * k, 13 * k, 38 * k), hue)
    w.plate(P(33, 100, 0), s, W.unit(u + f * 0.75), (9 * k, 6 * k, 44 * k), C)
    w.plate(P(-50, 58, 0), s, W.unit(u + f * 0.4), (10 * k, 8 * k, 44 * k), C)


def world(w):
    def clear(d, x, z):
        return d @ UP > 0.82 or d @ Q > math.cos(WIDE + 0.1) or d @ at_(-1.75)[1] > 0.86

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3:
            home(w, d, f, (B, W.BLUE, C)[k % 9 // 3], (C, C, A)[k % 9 // 3], 1.0, 1 + k % 2, C if k % 9 // 3 != 2 else A)
            return
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 24), (1, 32), (2, 20)):
            hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 190, clear, put)

    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ Q)))
        if WIDE - 0.07 < t < WIDE + 0.035:
            return None
        if t < WIDE:
            return ("floor", W.BLUE if (i + h) % 3 else B, False, 0)
        return ("land", (A, B, W.BLUE, B, A)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if int(q * 12 / math.pi) % 2 and abs(lat) < 0.5 else (W.BLUE if int((lat + 2) * 5) % 2 else B, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    works(w)
    plate_(w)
    key(w)
    world(w)
    core(w)
    air.fill(w, "key", "road", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="clock")
    land.first(w, "oilman", "drover", "horse", "screw", "spring", "gear", "hole", "stem", "bow", "pole", "bridge", "cover", "rim", "window", "house", "roof", "tree", "floor", "land", "core", "core")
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
    "whole": look(F * 900 - S * 480 + UP * 760, UP * 360 + F * 160, 104, UP),
    "works": look(Q * 980 + S * 140, Q * 520, 100, UP),
    "wheels": look(IN(-215, 120, 120)[0], IN(120, -20, 30)[0], 108, Q),
    "key": look(UP * (R + OUT + 120) + F * 330 + S * 190, UP * (R + OUT + 230), 104, UP),
    "bow": look(UP * (R + OUT + 330) - F * 250 - S * 60, UP * (R + OUT + 330) + S * 60, 104, UP),
    "far": look(-F * 940 + S * 420 + UP * 560, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Clockwork", "cytoplasm": ("Workbench", "even"), "sky": "Merrygorounds"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pineapple", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Meleagris", "Charge", 4), ("Badger", "Mass", 4), ("Helix", "Space", 4), ("Eunice", "Time", 4), ("Gallus", "Mass", 4))]
HIVES = []
