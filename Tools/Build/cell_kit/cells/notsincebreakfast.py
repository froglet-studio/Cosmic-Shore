"""Palm trees as tall as towers with ropes tied from the top of one to the top of the next, and men walking along them with a pot.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "notsincebreakfast"
SEED = 4503
NAME = "He Has Not Been Down Since Breakfast"
DESCRIPTION = "There are a hundred and twelve palms in the garden, and it takes far too long to climb up and down every one. So they tied the tops together. There are two ropes, one for the feet and one for the hands, and he goes from tree to tree like somebody going along a street. In every top there is a clay pot, catching what drips, and he tips it into the pot on his belt. The wind is blowing, and the trees are all nodding at different times. His dinner has come up on a string. Down at the bottom his wife is shouting something, and he says that he cannot hear."
ORIGIN = {
    "maker": "a hundred and twelve palm trees",
    "today": "two ropes, one for the feet and one for the hands",
    "needs": "his dinner, on a string",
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
    return table(d, 470, 1.0)


PALMS = [(0, 0)] + [(168 * math.cos(math.tau * k / 6 + 0.2), 168 * math.sin(math.tau * k / 6 + 0.2)) for k in range(6)] + [(336 * math.cos(math.tau * k / 11), 336 * math.sin(math.tau * k / 11)) for k in range(11)]


def high(k):
    return 322 + 34 * math.sin(2.1 * k + 0.5)


def top(k):
    x, z = PALMS[k]
    # they are all nodding at different times
    return G(x + 22 * math.sin(1.7 * k), high(k), z + 22 * math.cos(2.9 * k))


def palms(w):
    for k, (x, z) in enumerate(PALMS):
        a, b = G(x, 0, z), top(k)
        w.part = "trunk"
        n = 8
        P0 = lambda t: a + (b - a) * t + W.unit(b - a - UP * ((b - a) @ UP) + F * 1e-6) * -18 * math.sin(math.pi * t)
        for m in range(n):
            p, q = P0(m / n), P0((m + 1) / n)
            v = W.unit(q - p)
            hoop(w, (p + q) / 2, v, F, 11.5 - 0.5 * m, 6, float(np.linalg.norm(q - p)) * 0.95, 8, (C, C, W.BLUE) if m % 2 else (C,), tilt=-0.10)
        w.part = "frond"
        hue = A if k % 3 else B
        for m in range(9):
            q = math.tau * m / 9 + k
            o = F * math.cos(q) + S * math.sin(q)
            s = np.cross(UP, o)
            prev = b + UP * 26
            for i in range(4):
                e = 0.62 - 0.52 * i
                v = W.unit(o * math.cos(e) + UP * math.sin(e))
                c = prev + v * 17
                prev = prev + v * 34
                nn = np.cross(s, v)
                for g in (-1, 1):
                    w.plate(c + s * 10 * g, W.unit(nn + s * 0.45 * g), v, (19 - 3 * abs(i - 1.2), 4, 32), hue if i != 1 or g > 0 else W.BLUE)
        w.part = "pot"                                            # in every top there is a clay pot
        o = F * math.cos(k) + S * math.sin(k)
        hoop(w, b + o * 26 - UP * 2, UP, F, 10, 7, 19, 6, (B if hue == A else C,), tilt=0.1)
        w.part = "nut"
        for m in range(4):
            q = math.tau * m / 4 + 0.6 * k
            w.plate(b + (F * math.cos(q) + S * math.sin(q)) * 17 + UP * 17, UP, F, (13, 14, 13), C)


LINKS = [(0, k) for k in range(1, 7)] + [(k, k % 6 + 1) for k in range(1, 7)] + [(1 + (k * 6) // 11, 7 + k) for k in range(11)] + [(7 + k, 7 + (k + 1) % 11) for k in range(11)]


def ropes(w):
    n = 0
    for j, (p, q) in enumerate(LINKS):
        a, b = top(p) - UP * 40, top(q) - UP * 40
        v = W.unit(b - a)
        a, b = a + v * 16, b - v * 16
        L = float(np.linalg.norm(b - a))
        k = max(3, int(L / 32))
        sag = 11
        y = lambda t: -sag * 4 * t * (1 - t)
        w.part = "rope"
        for h in (0, 62):
            for m in range(k):
                t0, t1 = m / k, (m + 1) / k
                stick(w, a + (b - a) * t0 + UP * (h + y(t0)), a + (b - a) * t1 + UP * (h + y(t1)), 6, 6, W.BLUE)
        if j % 3 != 1:                                            # like somebody going along a street
            n += 1
            t = 0.35 + 0.3 * ((j * 7) % 3) / 2
            c = a + (b - a) * t + UP * (y(t) + 4)
            f = W.unit(v - UP * (v @ UP)) * (1 if j % 2 else -1)
            person(w, c, UP, f, (C, B, C)[n % 3], W.BLUE if n % 2 else A, (1.5, 1.8), 0.74)
            w.part = "pot"
            s = np.cross(UP, f)
            hoop(w, c + UP * 32 - s * 21, UP, F, 8, 6, 15, 5, (B if n % 3 != 1 else C,))
    w.part = "string"                                             # his dinner has come up on a string
    x, z = PALMS[3]
    c = top(3) + (F * 40 + S * 30)
    for m in range(8):
        w.plate(c - UP * (30 + 34 * m), F, UP, (5, 5, 33), W.BLUE)
    hoop(w, c - UP * 306, UP, F, 16, 8, 16, 6, (C, B))


def below(w):
    for k, (x, z) in enumerate(((90, 60), (-100, 70), (40, -90), (-60, -230), (230, 60), (-240, 130))):
        d = W.unit(G(x, 0, z))
        w.part = "hut"
        c = G(x, 0, z)
        hoop(w, c + UP * 18, UP, F, 32, 9, 34, 7, (B, B, W.BLUE), tilt=0.0)
        for m in range(2):
            hoop(w, c + UP * (48 + 22 * m), UP, F, 34 - 19 * m, 9 - 3 * m, 30, 8, (C,), tilt=0.7, off=0.5 * m)
    person(w, G(-30, 3, 96), UP, F, B, C, (2.4, 2.4), 1.0)        # and he says that he cannot hear
    for m in range(9):
        a = 0.7 * m + 0.35
        r = 250 + 22 * (m % 3)
        person(w, G(r * math.cos(a), 3, r * math.sin(a)), UP, W.unit(F * math.cos(3 * m) + S * math.sin(3 * m)), (A, B, W.BLUE)[m % 3], C, (0.5, 2.6 if m % 3 == 0 else 0.5), 0.8)

    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        f = turned(d, F)
        c = d * (rise(d) + 4)
        hh = 96 + 30 * (k % 3)
        w.part = "trunk"
        for m in range(3):
            w.plate(c + d * hh * (m + 0.5) / 3, f, d, (15, 15, hh / 3 * 0.95), C)
        w.part = "frond"
        s = np.cross(d, f)
        for m in range(7):
            q = math.tau * m / 7 + k
            o = f * math.cos(q) + s * math.sin(q)
            for i in range(3):
                e = 0.5 - 0.65 * i
                v = W.unit(o * math.cos(e) + d * math.sin(e))
                w.plate(c + d * (hh + 14 + (0, 12, 6)[i]) + o * (22 + 28 * i), W.unit(np.cross(np.cross(d, o), v)), v, (24 - 5 * i, 5, 29), A if k % 3 else B)
    spread(w, 122, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.68:
            return ("garden", B if (i + h) % 4 else W.BLUE, (i + h) % 3 == 0, 0)
        if d @ UP < -0.35:
            return ("lagoon", W.BLUE if (i + h) % 3 else B, False, 0)
        return ("land", C if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(8 * q) > 0.3 else (W.BLUE, 0))


def build(w):
    ropes(w)
    palms(w)
    below(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ropes(w)
    palms(w)
    below(w)
    core(w)
    air.fill(w, "palm", "rope", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="ladder")
    land.first(w, "pot", "nut", "hat", "arm", "man", "string", "rope", "trunk", "frond", "hut", "garden", "lagoon", "land", "core", "core")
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
    "whole": look(F * 820 + S * 420 + UP * 1080, UP * 720, 104, UP),
    "walk": look(top(1) + UP * 70 + F * 50, top(4) + UP * 20, 106, UP),
    "up": look(G(80, 40, -20), G(40, 400, 0), 110, F),
    "down": look(G(60, 470, 40), G(20, 60, -20), 110, F),
    "street": look(G(420, 300, 120), G(-100, 300, 0), 104, UP),
    "far": look(-F * 820 - S * 420 + UP * 980, UP * 700, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Ithasbeenfed", "cytoplasm": ("Upstairswindows", "layers"), "sky": "Nothingtoday"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Helix", "Time", 4), ("Wasp", "Charge", 4), ("OrchidMantis", "Space", 4), ("LeafInsect", "Mass", 4), ("Badger", "Charge", 4))]
HIVES = []
