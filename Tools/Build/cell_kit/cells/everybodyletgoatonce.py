"""Ten thousand paper lanterns going up at the same moment, and nobody holding one.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everybodyletgoatonce"
SEED = 4558
NAME = "Yours Is the One Next to That One"
DESCRIPTION = "A field at night where ten thousand people have each lit a little fire under a paper bag, held it until it pulled, and all let go together, so that the sky has more in it than usual. Fly up through them."
ORIGIN = {
    "maker": "ten thousand people and one very good box of matches",
    "today": "paper, wire, and somebody saying now",
    "needs": "no wind at all",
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
    a = math.acos(max(-1.0, min(1.0, d @ UP)))
    step = 13.0 * math.floor((1 + math.sin(5 * (d @ X) + 1.3 * math.cos(4 * (d @ Z)))) * 2.2)
    return table(d, 420, 0.85) + step * smooth(0.95, 1.1, a)


def lantern(w, p, u, k, hue, n):
    f = W.unit(np.cross(u, F * math.cos(n) + S * math.sin(n)))
    w.part = "lantern"
    hoop(w, p + u * 11 * k, u, f, 15 * k, 6, 23 * k, 4, (hue, hue, hue, W.BLUE, hue, hue), tilt=0.12)
    hoop(w, p + u * 31 * k, u, f, 10 * k, 6, 15 * k, 4, (hue,), tilt=0.95)
    w.part = "flame"
    w.plate(p - u * 4 * k, f, u, (7 * k, 7 * k, 12 * k), A)


def sky(w):
    for i in range(330):
        a = math.tau * ((43758.5453 * math.sin(12.9898 * i + 1)) % 1)
        g = (i + 0.5) / 330
        h = 160 + 560 * g ** 1.2
        r = 26 + (120 + 0.55 * h) * math.sqrt((24634.6345 * math.sin(78.233 * i + 2)) % 1)
        p = G(r * math.cos(a) + 0.16 * h, h, r * math.sin(a) + 24 * math.sin(h / 90))
        u = W.unit(UP + F * 0.14 * math.sin(3 * i) + S * 0.14 * math.cos(2 * i))
        lantern(w, p, u, 1.15 - 0.35 * g + 0.25 * ((i * 0.27) % 1), C if i % 9 else B, i)


def crowd(w):
    n = 0
    for j in range(8):
        r = 128 + 37 * j
        m = int(math.tau * r / 47)
        for i in range(m):
            n += 1
            a = math.tau * (i + 0.5 * (j % 2)) / m
            if min(abs(math.sin(2 * a)) * r, 99) < 17:            # and four ways through
                continue
            o = F * math.cos(a) + S * math.sin(a)
            c = G(0, 5, 0) + o * r
            still = n % 13 == 0                                   # not yet, wait for it
            w.part = "man"
            person(w, c, UP, -o, (B, A, W.BLUE)[n % 3], (A, B, C)[n % 3], (2.7, 2.7) if n % 3 else (2.9, 0.3), 0.66 if n % 5 else 0.44)
            if still:
                lantern(w, c + UP * 74, UP, 0.95, C, n)


def tower(w):
    w.part = "pagoda"
    for h in range(6):
        r = 62 - 8 * h
        c = G(0, 12 + 40 * h, 0)
        hoop(w, c + UP * 8, UP, F, r * 0.72, 8, 29, 8, (B, W.BLUE))
        w.part = "eave"
        hoop(w, c + UP * 28, UP, F, r, 8, 30, 6, (C, C, B, C), tilt=1.5, off=0.5)
        w.part = "pagoda"
    for i in range(4):
        w.plate(G(0, 258 + 17 * i, 0), F, UP, (15 - 3 * i, 15 - 3 * i, 15), A if i % 2 else C)


def country(w):
    def clear(d, x, z):
        return d @ UP > 0.6

    def put(k, d, x, z):
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 3:
            w.part = "palm"
            for h in range(4):
                w.plate(c + d * (14 + 25 * h) + f * 2.4 * h * h, W.unit(f - d * 0.1 * h), W.unit(d + f * 0.12 * h), (8, 8, 24), W.BLUE)
            t = c + d * 110 + f * 38
            for i in range(7):
                a = math.tau * i / 7
                v = f * math.cos(a) + s * math.sin(a)
                w.plate(t + v * 23 - d * 3, W.unit(d + v * 0.4), W.unit(v - d * 0.4), (12, 4, 44), (B, A)[k % 2])
            return
        w.part = "leg"
        for g in (-1, 1):
            for e in (-1, 1):
                w.plate(c + f * 22 * g + s * 30 * e + d * 14, f, d, (7, 7, 32), W.BLUE)
        w.part = "house"
        for g in (-1, 1):
            w.plate(c + f * 27 * g + d * 48, f, s, (34, 7, 78), C)
            w.plate(c + s * 36 * g + d * 48, s, f, (34, 7, 44), B)
        w.part = "roof"
        for g in (-1, 1):
            w.plate(c + f * 19 * g + d * 82, W.unit(d + f * g * 1.1), s, (54, 7, 100), B if k % 2 else W.BLUE)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.66:
            return ("yard", W.BLUE if (i + h) % 3 else B, (i + h) % 5 == 0, 0)
        return ("paddy", (A if rise(d) > R + 34 else C if rise(d) > R + 20 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(9 * lat) * math.sin(6 * q) > 0.72 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    sky(w)
    tower(w)
    crowd(w)
    country(w)
    core(w)
    air.fill(w, "lantern", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, 18, 4, second="moon")
    land.first(w, "hat", "flame", "lantern", "man", "eave", "pagoda", "palm", "leg", "house", "roof", "yard", "paddy", "core", "core")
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
    "whole": look(F * 760 + S * 520 + UP * 960, UP * 680, 104, UP),
    "crowd": look(G(352, 104, 14), G(0, 200, 0), 106, UP),
    "up": look(G(90, 90, 70), G(70, 420, -10), 108, F),
    "among": look(G(-150, 420, 190), G(110, 400, -30), 104, UP),
    "down": look(G(60, 620, 40), G(0, 0, 0), 104, F),
    "far": look(-F * 760 + S * 460 + UP * 860, UP * 660, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Bazaar", "cytoplasm": ("Ash", "layers"), "sky": "Starfield"}
FLORA = [
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("VampireSquid", "Space", 4), ("Wisp", "Time", 4), ("Vipera", "Mass", 4), ("Acherontia", "Charge", 4), ("Orthocone", "Time", 4))]
HIVES = []
