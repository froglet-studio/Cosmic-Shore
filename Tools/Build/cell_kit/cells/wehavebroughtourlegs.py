"""A ship that has put its own legs down on the bottom of the sea and climbed up them, to build a windmill.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "wehavebroughtourlegs"
SEED = 4576
NAME = "It Has Brought Its Own Legs"
DESCRIPTION = "Twelve miles out, with nothing round it but grey water. The ship had six legs folded up in the air, and when it got here it put them down until they touched the bottom, and then it climbed up them right out of the waves, so that it would keep still. Now it has got a blade as long as a street on the hook, and four men up at the top of the tower are waiting to catch it with a spanner. Fly under the ship between the legs, and then up the tower to the hub."
ORIGIN = {
    "maker": "a shipyard, on a day when nobody said no",
    "today": "a crane, six legs and a very flat calm",
    "needs": "four people at the top with a spanner",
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
    return 474 + 7 * math.sin(15 * (d @ X) + 3 * (d @ Z)) + 6 * math.sin(13 * (d @ Z) + 5 * (d @ Y))


DECK = 176


def sg(x, y, z):
    """the ship lies along F, up out of the water"""
    return G(-90 + x, y, z)


def ship(w):
    w.part = "hull"
    for i in range(12):
        x = -186 + 34 * i
        for j in range(5):
            w.plate(sg(x, DECK, -68 + 34 * j), UP, F, (33, 9, 33), W.BLUE if (i + j) % 2 else C)
            if j < 4:
                w.plate(sg(x, DECK - 50, -51 + 34 * j), UP, F, (33, 9, 33), C)
        for e in (-1, 1):
            w.plate(sg(x, DECK - 24, 82 * e), W.unit(S * e - UP * 0.2), F, (44, 9, 33), C if i % 4 else B)
    for e in (-1, 1):
        for k in range(3):
            w.plate(sg(206 + 21 * k, DECK - 22, (66 - 24 * k) * e), W.unit(S * e + F * 0.8), W.unit(F - S * 0.8 * e), (46, 9, 34), C)
        w.plate(sg(-204, DECK - 24, 34 * e), F, S, (44, 9, 66), C)
    w.part = "house"
    for h in range(4):
        for i in range(4):
            for e in (-1, 1):
                w.plate(sg(144 + 2 * h, DECK + 20 + 28 * h, 0) + S * 48 * e + F * (-27 + 18 * i), S, F, (26, 7, 17), W.BLUE if i % 2 == h % 2 else C)
                w.plate(sg(144 + 2 * h + 38 * e, DECK + 20 + 28 * h, -36 + 24 * i), F, S, (26, 7, 23), W.BLUE if i % 2 == h % 2 else A)
        w.plate(sg(144 + 2 * h, DECK + 35 + 28 * h, 0), UP, F, (104, 6, 84), W.BLUE)
    for k, r in enumerate((44, 30, 16)):                          # where the helicopter goes
        hoop(w, sg(228, DECK + 128, 0), UP, F, r, 16 - 4 * k, 6, 13, (C, W.BLUE) if k != 1 else (A,), flat=1)
    stick(w, sg(228, DECK + 122, 0), sg(214, DECK + 6, 0), 18, 18, C)


def legs(w):
    w.part = "leg"
    for x in (-168, 0, 176):
        for z in (-104, 104):
            c = sg(x, 0, z)
            for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                for h in range(9):
                    w.plate(c + F * 15 * a + S * 15 * b + UP * (-18 + 52 * h), F, UP, (9, 9, 51), C)
            for h in range(17):
                y = -26 + 26 * h
                for a, b in ((F, S), (S, -F), (-F, -S), (-S, F)):
                    s = 1 if h % 2 else -1
                    if (a is F or a is S) or h % 3 == 0:
                        stick(w, c + a * 15 - b * 14 * s + UP * y, c + a * 15 + b * 14 * s + UP * (y + 25), 5, 5, W.BLUE)
            w.part = "jack"
            for h in range(2):
                hoop(w, c + UP * (DECK - 28 + 34 * h), UP, F, 33, 8, 30, 10, (A, W.BLUE) if h else (A,))
            w.part = "leg"


HUB = G(262, 436, 0)


def blade(w, c, v, n, L=196):
    """thin, and it twists"""
    s = np.cross(v, n)
    for i in range(9):
        t = (i + 0.5) / 9
        tw = 0.75 * (1 - t) ** 1.5
        x = W.unit(s * math.cos(tw) + n * math.sin(tw))
        wide = (14, 27, 30, 27, 23, 19, 15, 11, 7)[i]
        w.plate(c + v * (16 + L * t) + s * (30 - wide) * -0.25, np.cross(v, x), v, (wide, 8 - 0.4 * i, L / 9 * 0.98), W.BLUE if i in (6,) else (C if i == 7 else A))


def tower(w, c, up, f, high, spin, k=1.0, parts=3):
    w.part = "tower"
    n = max(4, int(high / 42 / k))
    for h in range(n):
        hoop(w, c + up * high * (h + 0.5) / n, up, f, (21 - 8 * h / n) * k, 8 if k > 0.8 else 6, high / n * 0.97, 7 * k, (C,) if h % 3 == 0 else (W.BLUE, C, B), off=0.5 * (h % 2))
    w.part = "hub"
    o = c + up * (high + 14 * k)
    w.plate(o + f * 6 * k, up, f, (30 * k, 30 * k, 74 * k), B)
    hoop(w, o + f * 52 * k, f, up, 11 * k, 7, 20 * k, 11 * k, (C,))
    w.plate(o + f * 66 * k, f, up, (15 * k, 11 * k, 15 * k), C)
    s = np.cross(up, f)
    return o + f * 52 * k, s


def job(w):
    base = G(214, 0, 0)
    o, s = tower(w, base, UP, F, 422, 0)
    w.part = "blade"
    for q in (math.pi, math.pi / 3):
        blade(w, o, UP * math.cos(q) + s * math.sin(q), F)
    w.part = "crane"                                              # it is hanging on this
    foot = sg(-60, DECK + 6, 0)
    for h in range(3):
        hoop(w, foot + UP * (14 + 24 * h), UP, F, 30, 9, 23, 9, (C, B))
    tip = G(196, 640, -150)
    a = foot + UP * 82
    v = W.unit(tip - a)
    L = np.linalg.norm(tip - a)
    x = W.unit(np.cross(v, UP))
    y = np.cross(x, v)
    n = 14
    for i in range(n):
        for p, q in ((-1, 0), (1, 0), (0, 1.6)):
            g = 15 * (1 - 0.6 * i / n)
            w.plate(a + v * L * (i + 0.5) / n + x * g * p + y * g * q, y, v, (8, 8, L / n * 0.99), C)
        g = 15 * (1 - 0.6 * i / n)
        for p in (-1, 1):
            stick(w, a + v * L * i / n + x * g * p, a + v * L * (i + 0.9) / n + y * g * 1.6, 4, 4, W.BLUE)
    w.plate(a - v * 34, v, x, (44, 32, 58), B)
    v3 = W.unit(UP * 0.5 - s * 0.87)
    c3 = o - s * 62 + UP * 26 + F * 6
    mid = c3 + v3 * 88
    w.part = "blade"
    blade(w, c3, v3, F)
    w.part = "wire"
    for i in range(6):
        stick(w, tip + (mid - tip) * i / 6, tip + (mid - tip) * (i + 0.96) / 6, 6, 6, W.BLUE)
    for e in (-1, 1):
        stick(w, mid + UP * 26 * 0 + (tip - mid) * 0.28, mid + v3 * 44 * e, 5, 5, W.BLUE)
        w.plate(mid + v3 * 44 * e, v3, F, (36, 11, 17), B)
    w.part = "crew"                                               # waiting to catch it
    for i in range(4):
        person(w, G(178 + 22 * i, 452, -7 + 14 * (i % 2)), UP, -S, (B, C)[i % 2], (C, A)[i % 2], (1.6, 2.4), 0.5)
    for i in range(16):
        person(w, sg(-170 + 17.5 * i, DECK + 5, 56 * math.sin(3.1 * i)) if abs(-170 + 17.5 * i + 60 - 0) > 36 else sg(-60, DECK + 5, 62), UP, F * math.cos(i) + S * math.sin(i), (A, C, B)[i % 3], C if i % 3 != 1 else A, (2.6, 0.4) if i % 3 == 0 else (0.4, 0.4), 0.62)
    w.part = "blade"                                              # and some spare ones on the deck
    for k in range(3):
        blade(w, sg(-196, DECK + 24 + 17 * k, 40 - 14 * k), F, W.unit(UP + S * 0.3), 168)


def sea(w):
    w.part = "boat"
    for x, z, f in ((-300, -230, W.unit(F + S * 0.4)), (120, 262, -F)):
        c = G(x, 6, z)
        s = np.cross(UP, f)
        for e in (-1, 1):
            w.plate(c + s * 21 * e + UP * 8, W.unit(s * e - UP * 0.4), f, (32, 8, 94), C)
            w.plate(c + f * 62 + s * 10 * e + UP * 10, W.unit(s * e + f * 0.6), W.unit(f - s * 0.5 * e), (32, 8, 40), C)
        w.plate(c + UP * 34 - f * 16, UP, f, (30, 28, 38), W.BLUE)
        w.plate(c + UP * 52 - f * 16, UP, f, (36, 7, 46), B)

    def clear(d, x, z):
        return d @ UP > 0.55

    def put(k, d, x, z):                                          # they have done these
        f = turned(d, W.unit(F + S * 0.3 + UP * 0.2))
        o, s = tower(w, d * (rise(d) - 6), d, f, 250 + 30 * (k % 3), k, 0.72)
        w.part = "blade"
        for j in range(3):
            q = 0.7 * k + math.tau * j / 3
            v = d * math.cos(q) + s * math.sin(q)
            for i in range(4):
                w.plate(o + v * (13 + 27 * (i + 0.5)), W.unit(f + np.cross(v, f) * 0.3), v, ((15, 17, 12, 7)[i], 7, 26.5), A if i < 3 else C)
    spread(w, 44, clear, put)

    def paint(d, i, h):
        k = math.sin(15 * (d @ X) + 3 * (d @ Z)) + math.sin(13 * (d @ Z) + 5 * (d @ Y))
        return ("sea", W.BLUE if k > 1.0 or (i + h) % 3 == 0 else (C if d @ F < -0.15 else A) if (i + 2 * h) % 5 < 3 else B, (i + h) % 2 == 0, 0)
    ground(w, rise, 62, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(math.sin(4 * lat + 0.8 * math.sin(4 * q))) < 0.2 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    job(w)
    ship(w)
    legs(w)
    sea(w)
    core(w)
    air.fill(w, "anchor", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "crew", "hub", "blade", "crane", "wire", "jack", "leg", "boat", "tower", "house", "hull", "sea", "core", "core")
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
    "whole": look(F * 620 + S * 560 + UP * 960, UP * 680, 104, UP),
    "hub": look(G(420, 500, 90), G(250, 430, -20), 104, UP),
    "legs": look(G(-330, 70, 30), G(120, 96, 0), 106, UP),
    "deck": look(sg(-150, 330, -190), sg(80, 180, 10), 104, UP),
    "up": look(G(290, 60, 40), G(214, 460, -30), 106, F),
    "far": look(-F * 700 + S * 600 + UP * 940, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Captainsbeard", "cytoplasm": ("Seafront", "streams"), "sky": "Edge"}
FLORA = [
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Megaptera", "Mass", 2), ("HorseshoeCrab", "Charge", 4), ("WhaleShark", "Time", 2), ("AngelShark", "Space", 4), ("Amphiprion", "Time", 4))]
HIVES = []
