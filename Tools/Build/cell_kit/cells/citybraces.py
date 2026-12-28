"""A city held up by one enormous pair of braces, because of the big dinner.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "citybraces"
SEED = 4857
NAME = "It Would All Come Down Otherwise"
DESCRIPTION = "They have put braces on the city, because of the big dinner. It would all come down otherwise. There is a button on the town hall that is doing the work of four. Nobody is to laugh before Tuesday."
ORIGIN = {
    "maker": "a city that has had its dinner",
    "today": "one very good pair of braces",
    "needs": "everybody to breathe in",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)



def tube(w, pts, r, hue, part, tile=36):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        n = max(1, round(L / 42))
        for m in range(n):
            w.part = part
            hoop(w, a + v * L * (m + 0.5) / n, v, S if abs(v @ S) < 0.9 else F, r, max(6, round(math.tau * r / tile)), L / n * 0.96, 13, hue if m % 2 else hue[:1], tilt=0, off=m % 2)


def P(x, y, z):
    return UP * (R + 12 + z) + F * x + S * y


def low(x, y):
    return math.sqrt(max(1.0, R * R - x * x - y * y)) - R


def rise(d):
    return R + 14


def strap(t, e):
    """where a brace goes: up the front, over all of it, and down the back"""
    q = -1.45 + 2.9 * t
    y = 150 * e * (1 - 1.35 * smooth(0.55, 0.95, t))              # they cross over behind
    d, s = UP * math.cos(q) + F * -math.sin(q), S
    r = 1010 - 520 * abs(q / 1.45) ** 5
    return W.unit(d) * r + s * y


def button(w, c, n, u, r, hue, alt):
    s = np.cross(u, n)
    w.part = "button"
    hoop(w, c, n, u, r, round(math.tau * r / 32), 25, 21, (hue,), tilt=0)
    for i in range(12):
        a = math.tau * i / 12
        o = u * math.cos(a) + s * math.sin(a)
        w.part = "button"
        w.plate(c + o * r * 0.70, n, o, (math.tau * r * 0.7 / 12 * 0.95, 11, r * 0.46), alt if i % 3 else W.BLUE)
    for i in range(4):
        a = math.tau * (i + 0.5) / 4
        o = u * math.cos(a) + s * math.sin(a)
        w.part = "thread"
        w.plate(c + o * r * 0.2 + n * 9, n, o, (12, 12, r * 0.4), B)


def tower(w, d, f, wide, tall, hue, top):
    s = np.cross(d, f)
    n = max(2, round(tall / 52))
    for h in range(n):
        z = tall * (h + 0.5) / n
        k = wide * (1 + 0.14 * math.sin(math.pi * min(1, z / 330)))           # it has let its belt out
        for i in range(2):
            for e in (-1, 1):
                w.part = "tower"
                w.plate(d * (R + 16 + z) + s * k * (i - 0.5) * 0.5 + f * k / 2 * e, f, d, (k * 0.47, 13, tall / n * 0.95), hue if (i + h) % 3 else W.BLUE)
                w.plate(d * (R + 16 + z) + f * k * (i - 0.5) * 0.5 + s * k / 2 * e, s, d, (k * 0.40, 13, tall / n * 0.95), hue if (i + h) % 4 else W.BLUE)
                if h % 2 == 0:
                    w.part = "pane"
                    w.plate(d * (R + 16 + z) + s * k * (i - 0.5) * 0.5 + f * (k / 2 + 9) * e, f, d, (k * 0.17, 5, 25), C if hue != C else B)
    b = d * (R + 16 + tall)
    if top == 0:
        for h in range(3):
            w.part = "top"
            hoop(w, b + d * (17 + 31 * h), d, f, wide * (0.46 - 0.16 * h), 7 - h, 33, 11, (C, W.BLUE), tilt=0.45, off=h % 2)
    elif top == 1:
        for h in range(4):
            w.part = "top"
            w.plate(b + d * (18 + 30 * h), f, d, (wide * (0.6 - 0.14 * h), wide * (0.6 - 0.14 * h), 28), C if h % 2 else B)
    else:
        w.part = "top"
        w.plate(b + d * 6, d, f, (wide, 12, wide), B)


def rest(w):
    for e in (-1, 1):
        p = [strap(i / 58, e) for i in range(59)]
        for i in range(58):
            t = p[i + 1] - p[i]
            c = (p[i] + p[i + 1]) / 2
            u = W.unit(c - t * float(c @ t) / float(t @ t))
            s = W.unit(np.cross(u, t))
            for j in (-1, 0, 1):
                w.part = "brace"
                w.plate(c + s * 31 * j, u, t, (29, 15, float(np.linalg.norm(t)) * 0.97), C if j else (W.BLUE if i % 2 else B))
        for i in (13, 45):                                        # and the bit that slides
            t = W.unit(p[i + 1] - p[i])
            u = W.unit(p[i] - t * float(p[i] @ t))
            s = np.cross(u, t)
            for q in (-1, 1):
                w.part = "buckle"
                w.plate(p[i] + s * 56 * q + u * 14, u, t, (13, 21, 88), B)
                w.plate(p[i] + t * 44 * q + u * 14, u, s, (13, 21, 124), W.BLUE)
        for at in (0, 58):                                        # good strong buttons
            u = W.unit(p[at] - UP * float(p[at] @ UP) * 0.0)
            for q in (-1, 1):
                if at == 58 and q * e < 0:
                    continue
                c = u * (R + 56) + S * 52 * q
                v = W.unit(UP - u * float(u @ UP))
                button(w, c - v * 74, u, v, 40, B, C)
    for m in range(66):                                           # the top of the trousers
        a = math.tau * m / 66
        d = W.unit((F * math.cos(a) + S * math.sin(a)) * 1.0 + UP * 0.10)
        for h in range(2):
            w.part = "belt"
            w.plate(d * (R + 40) + UP * (50 * (h - 0.5)), d, UP, (math.tau * (R + 40) / 66 * 0.96, 21, 48), B if (m + h) % 6 else W.BLUE)
    b = P(0, 0, 0)                                                # the town hall, which is doing its best
    for h in range(5):
        r = (150, 168, 172, 160, 132)[h]
        w.part = "hall"
        hoop(w, P(0, 0, 32 + 56 * h), UP, F, r, 18, 54, 15, (A, A, W.BLUE) if h % 2 else (A,), tilt=0, off=h % 2)
    for h in range(4):
        w.part = "dome"
        hoop(w, P(0, 0, 308 + 38 * h - 3 * h * h), UP, F, (122, 98, 66, 28)[h], (15, 12, 9, 5)[h], 50, 13, (B, B, W.BLUE), tilt=(0.5, 0.7, 1.0, 1.25)[h], off=h % 2)
    for h in range(3):
        w.part = "dome"
        w.plate(P(0, 0, 438 + 31 * h), F, UP, (13, 13, 30), C)
    button(w, P(192, 0, 150), F, UP, 62, C, B)                    # that is doing the work of four
    for q in range(8):
        a = math.tau * (q + 0.5) / 8
        w.part = "thread"
        w.plate(P(188, 0, 150) + (UP * math.cos(a) + S * math.sin(a)) * 96, F, W.unit(UP * math.cos(a) + S * math.sin(a)), (7, 8, 38), W.BLUE)
    for k in range(9):                                            # nobody is to laugh
        d = W.unit(P(320 + 26 * (k % 2), -160 + 40 * k, low(320, -160 + 40 * k)))
        w.part = "folk"
        person(w, d * (R + 18), d, turned(d, -F), (B, C, W.BLUE)[k % 3], (C, B)[k % 2], (0.5, 0.5) if k % 3 else (0.5, 2.7), 0.92)

    def clear(d, x, z):
        q = abs(d @ S) * R
        return d @ UP > 0.72 or d @ UP > 0.4 and d @ F > 0 and q < 220 or abs(d @ UP) < 0.24 or d @ UP < 0 and abs(d @ UP) < 0.4

    def put(k, d, x, z):
        f = turned(d, UP)
        if d @ UP > 0:
            tall = 170 + 150 * (0.5 + 0.5 * math.sin(2.3 * k)) + 60 * float(d @ UP)
            tower(w, d, f, 74 + 10 * (k % 3), tall, (A, A, B)[k % 3], k % 3)
        else:
            hs(w, d * (rise(d) + 2), d, f, (B, W.BLUE)[k % 2], C, 1 + k % 2, 1.0, A)
    spread(w, 104, clear, put)
    ground(w, rise, 54, lambda d, i, h: ("floor", ((B if (h // 2) % 3 else C) if d @ UP < 0.05 else ((A if (i + h) % 3 else C) if d @ UP > 0.6 else B)) if (i + 2 * h) % 6 else W.BLUE, (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int(q * 5) % 2 else A) if int((lat + 1.6) * 5) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "scissors", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="button")
    land.first(w, "thread", "button", "buckle", "pane", "folk", "brace", "hall", "dome", "top", "belt", "tower", "window", "door", "house", "roof", "floor", "core", "core")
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
    "whole": look(P(1010, 560, 330), P(0, 0, 120), 104, UP),
    "button": look(P(400, 70, 230), P(130, -10, 170), 108, UP),
    "up": look(P(560, -150, 60), P(330, -150, 420), 110, UP),
    "under": look(P(300, 0, 520), P(-300, 0, 300), 114, UP),
    "behind": look(P(-1130, 60, 150), P(-300, 0, 120), 108, UP),
    "folk": look(P(260, -230, 90), P(330, 60, 60), 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Stitches", "cytoplasm": ("Pockets", "even"), "sky": "Verycarefulnow"}
FLORA = [
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Musca", "Mass", 4), ("Mouse", "Time", 3), ("Paradisaea", "Charge", 4), ("ViolinBeetle", "Space", 4), ("WeaverBird", "Time", 4))]
HIVES = []
