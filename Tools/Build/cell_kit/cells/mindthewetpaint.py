"""People on long ladders painting in the line where the sea stops and the sky starts.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mindthewetpaint"
SEED = 4598
NAME = "It Has to Be Level All the Way Round"
DESCRIPTION = "If they left it, you would not know which was which, and the ships would just go up. They do it from boats, with a very long ruler, and a string with a weight on the end, and one man who shuts one eye. It takes nine days to go right round and by then it wants doing again where they started. They have run out of the dark blue. Fly round the world along the line, behind the brush."
ORIGIN = {
    "maker": "nine painters, and one man who shuts one eye",
    "today": "a very long ruler, a string with a weight on it",
    "needs": "some more of the dark blue",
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
    return R + 8 + 12 * math.sin(4 * (d @ F) + 1) * math.cos(3 * (d @ S) + 2 * (d @ UP))


WALL, BOAT = 690, 850                                             # how far off the line is, and the boats in front of it
DONE = 4.9                                                        # they have got this far round


def ring(q, y, r):
    """q round the world, y up from the line"""
    o = F * math.cos(q) + S * math.sin(q)
    return o * r + UP * y, o, np.cross(UP, o)


def wave(q, r):
    return 9 * math.sin(9 * q + 0.02 * r) + 6 * math.sin(14 * q - 0.03 * r)


def canvas(w):
    M = 84
    for j in range(M):
        q = math.tau * (j + 0.5) / M
        wet = q > DONE
        for i in range(-3, 6):
            y = 27 + 49 * i
            c, o, t = ring(q, y, WALL + 5 * math.sin(6 * q + i))
            if wet and (i < -1 or i > 2 or (j + 2 * i) % 3 == 0):
                continue                                          # they have not got to it yet
            if y > 0:
                cloud = math.sin(7 * q + 0.8 * i) + math.sin(3 * q - 0.9 * i) > 0.95
                w.part = "cloud" if cloud else "sky"
                hue = W.BLUE if cloud else A if not wet else W.BLUE
            else:
                w.part = "sea"
                hue = B if not wet else W.BLUE
                if math.sin(20 * q + 2 * i) > 0.8:
                    hue = W.BLUE
            w.plate(c, o, UP, (math.tau * WALL / M * 0.97, 9, 47), hue)
        if not wet:
            w.part = "line"                                       # this is it
            c, o, t = ring(q, 2, WALL + 11)
            w.plate(c, o, t, (11, 9, math.tau * WALL / M * 0.99), C)


def water(w):
    """it comes up to the bottom of it"""
    w.part = "water"
    for k in range(4):
        r = 738 + 56 * k
        m = int(math.tau * r / 62)
        for j in range(m):
            q = math.tau * (j + 0.5 * (k % 2)) / m
            if (3 * j + 5 * k) % 7 == 0:
                continue
            y = -126 + wave(q, r) - 5 * k
            c, o, t = ring(q, y, r)
            g = (wave(q + 0.02, r) - wave(q - 0.02, r)) / (0.04 * r)
            w.plate(c, W.unit(UP - t * g), t, (52, 9, 57), W.BLUE if y > -122 else B)


def dinghy(w, q, r, hue, k=1.0, long=5):
    y = -126 + wave(q, r)
    c, o, t = ring(q, y + 14, r)
    w.part = "boat"
    n = long
    for i in range(n):
        x = (i - (n - 1) / 2) * 29 * k
        half = 29 * k * (1 - (abs(x) / (n * 17 * k)) ** 2.4)
        w.plate(c + t * x - UP * 9, UP, t, (half * 1.5, 8, 28 * k), W.BLUE)
        for e in (-1, 1):
            w.plate(c + t * x + o * e * half + UP * 7, W.unit(o * e - UP * 0.45), t, (28, 8, 28 * k), hue)
    return c, o, t


def painters(w):
    for k in range(9):
        q = 0.42 + 0.545 * k if k < 8 else DONE - 0.02
        c, o, t = dinghy(w, q, 772, (C, A, C)[k % 3], 1.05, 6)
        top = ring(q, 88 + 46 * (k % 3), WALL + 22)[0]
        foot = c - o * 2
        w.part = "ladder"
        for e in (-1, 1):
            for i in range(6):
                stick(w, foot + t * 13 * e + (top - foot) * i / 6, foot + t * 13 * e + (top - foot) * (i + 1) / 6, 7, 7, C)
        for i in range(10):
            w.plate(foot + (top - foot) * (i + 0.5) / 10, UP, t, (6, 6, 20), W.BLUE)
        w.part = "painter"
        p = foot + (top - foot) * (0.42 + 0.1 * (k % 3)) + o * 15
        person(w, p, UP, -o, (B, C, B)[k % 3], W.BLUE, (1.1, 2.2), 0.85)
        w.part = "brush"
        b = p + UP * 73 - o * 34 + t * 17
        w.plate(b, t, W.unit(UP - o), (8, 8, 42), C)
        w.plate(b + UP * 21 - o * 21, W.unit(UP - o), t, (14, 17, 29), B if k % 2 else A)
        w.part = "pot"
        for e, hue in ((-1, A), (1, B)):
            m = c + t * 62 * e + UP * 21
            for h in range(2):
                hoop(w, m + UP * 20 * h, UP, o, 19, 8, 19, 6, (hue, hue, W.BLUE) if h else (hue,))
        w.part = "drip"
        for i in range(5):
            w.plate(top + t * (11 * i - 22) + o * 3 - UP * (22 + 13 * ((i * 7 + k) % 5)), o, UP, (5, 5, 18 + 5 * (i % 3)), B if i % 2 else A)


def level(w):
    """a very long ruler, and a string"""
    w.part = "ruler"
    for i in range(12):
        q = DONE - 0.35 - 0.062 * i
        c, o, t = ring(q, 19, WALL + 27)
        w.plate(c, o, t, (24, 8, 42), W.BLUE if i % 2 else C)
        for g in range(3):
            w.plate(c + t * (g - 1) * 13 - UP * 5 + o * 7, o, UP, (3, 5, 12 if g == 1 else 7), B)
    q = 4.02
    c, o, t = dinghy(w, q, 960, C, 1.1, 5)
    w.part = "foreman"                                            # the one who shuts one eye
    person(w, c, UP, -o, A, C, (1.6, 0.3), 1.2)
    w.part = "plumb"
    a = c + UP * 86 - o * 52
    w.plate(a - UP * 26, o, UP, (3, 3, 52), W.BLUE)
    for h in range(2):
        hoop(w, a - UP * (60 + 13 * h), UP, o, 9 - 4 * h, 6, 13, 6, (C,), tilt=-0.4)


def ship(w, c, u, f, k, hue):
    s = np.cross(u, f)
    w.part = "ship"
    for i in range(6):
        x = (i - 2.5) * 30
        half = 25 * (1 - (abs(x) / 105) ** 2.6)
        for e in (-1, 1):
            w.plate(c + (f * x + s * e * half + u * 12) * k, W.unit(s * e - u * 0.4), f, (34 * k, 8, 29 * k), C)
        w.plate(c + (f * x + u * 24) * k, u, f, (half * 1.6 * k, 7, 28 * k), W.BLUE)
    w.part = "sail"
    for m, high in ((-46, 3), (18, 4)):
        for h in range(high):
            w.plate(c + (f * (m + 5) + u * (56 + 35 * h)) * k, W.unit(f + u * 0.2 * (h - 1)), s, (33 * k, 6, (74 - 13 * h) * k), hue)
        w.plate(c + (f * (m - 4) + u * (28 + 20 * high)) * k, f, u, (7 * k, 7 * k, 40 * high * k), C)


def shipping(w):
    for q, hue in ((1.1, W.BLUE), (2.35, A), (3.3, W.BLUE)):
        y = -126 + wave(q, 940)
        c, o, t = ring(q, y + 6, 925)
        ship(w, c, UP, t, 0.95, hue)
    for i, q in enumerate((5.12, 5.5, 5.92)):                     # nobody told these where to stop
        c, o, t = ring(q, -40 + 190 * i, 800 - 25 * i)
        f = W.unit(t + UP * (0.5 + 0.12 * i))
        ship(w, c, W.unit(UP - f * (UP @ f)), f, 0.95, (A, W.BLUE, A)[i])


def middle(w):
    def clear(d, x, z):
        return False

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:
            home(w, d, f, (B, C, W.BLUE)[k // 3 % 3], (C, A, C)[k // 3 % 3], 0.95, 1 + k % 2)
            return
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 22), (1, 28), (2, 17)):
            hoop(w, c + d * (36 + 21 * h), d, f, r, 7, 23, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        return ("land", (C, B, W.BLUE, C, A)[(i // 2 + 2 * h) % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 44, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(lat) < 0.09 else ((A if lat > 0 else B) if int(q * 3) % 2 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    painters(w)
    level(w)
    shipping(w)
    canvas(w)
    water(w)
    middle(w)
    core(w)
    air.fill(w, "ladder", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "brush", "painter", "foreman", "plumb", "drip", "pot", "ruler", "ladder", "line", "sail", "ship", "boat", "cloud", "sky", "sea", "water", "window", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(F * 1010 + S * 460 + UP * 560, UP * -40, 100, UP),
    "line": look(ring(0.1, 70, 850)[0], ring(0.75, 10, 730)[0], 104, UP),
    "inside": look(ring(1.4, 120, 610)[0], ring(2.5, 40, 640)[0], 106, UP),
    "away": look(ring(4.75, 40, 900)[0], ring(5.6, 170, 780)[0], 106, UP),
    "level": look(ring(4.12, 40, 1060)[0], ring(4.3, 20, 700)[0], 104, UP),
    "far": look(-F * 820 - S * 760 + UP * 640, UP * -40, 100, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Heiscomingdown", "cytoplasm": ("Seafront", "streams"), "sky": "Verylikeher"}
FLORA = [
    {"species": "PaperLantern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.3},
    {"species": "MorningGlory", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
    {"species": "GooseBarnacle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Mass", 4), ("Balistoides", "Time", 4), ("Whale", "Space", 2), ("Harlequin", "Charge", 4), ("SandDollar", "Time", 4))]
HIVES = []
