"""A mountain that has been raked into stripes, and it all smells of coffee.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "turnitoveragain"
SEED = 4540
NAME = "Every Half an Hour, All Day"
DESCRIPTION = "The drying yards of a coffee farm that go up a mountain in steps, spread with beans in yellow, red and black, and people with wooden rakes turning them over in long lines before it rains. Skim up the steps over the stripes."
ORIGIN = {
    "maker": "a goat who could not get to sleep",
    "today": "ten dry days in a row",
    "needs": "somebody to say when it is done",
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


def step(d):
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    return max(0, min(5, int((1.75 - t) / 0.27)))


def rise(d):
    return R + 6 + 30 * step(d)


def ring(t, a):
    return W.unit(UP * math.cos(t) + (F * math.cos(a) + S * math.sin(a)) * math.sin(t))


HUES = ((C, W.BLUE), (B, W.BLUE), (A, W.BLUE), (C, B))


def beans(w):
    w.part = "bean"                                               # red, then brown, then nearly the colour of paper
    for k in range(1, 6):
        for lay in range(5):
            t = 1.75 - 0.27 * k - 0.048 - 0.044 * lay
            if t < 0.10:
                continue
            r = R + 6 + 30 * k + 13
            n = int(math.tau * r * math.sin(t) / 36)
            for i in range(n):
                a = math.tau * (i + 0.5) / n
                yard = int((a / math.tau * (4 + k)) % (4 + k))
                if abs((a / math.tau * (4 + k)) % 1 - 0.5) > 0.44:
                    continue
                d = ring(t, a)
                f = W.unit(-F * math.sin(a) + S * math.cos(a))
                hue = HUES[(yard + 2 * k) % 4][lay % 2]
                w.plate(d * (r + 3 * (lay % 2)), W.unit(d + np.cross(f, d) * 0.25 * (1 if lay % 2 else -1)), f, (19, 9, 33), hue)


def walls(w):
    w.part = "wall"
    for k in range(1, 6):
        t = 1.75 - 0.27 * k
        r0 = R + 6 + 30 * (k - 1)
        n = int(math.tau * r0 * math.sin(t) / 45)
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            d = ring(t + 0.008, a)
            o = F * math.cos(a) + S * math.sin(a)
            o = W.unit(o - d * (o @ d))
            w.plate(d * (r0 + 16), o, np.cross(d, o), (28, 11, 42), W.BLUE if i % 3 else B)


def rakers(w):
    n = 0
    for k in range(1, 6):
        m = 4 + k if k < 5 else 4
        for i in range(m * 2):
            a = math.tau * (i / 2 + 0.27) / (4 + k)
            t = 1.75 - 0.27 * k - (0.10 if i % 2 else 0.17)
            if t < 0.1:
                continue
            d = ring(t, a)
            f = W.unit(-F * math.sin(a) + S * math.cos(a)) * (1 if i % 2 else -1)
            n += 1
            c = d * (rise(d) + 18)
            person(w, c, W.unit(d + f * 0.15), f, (A, B, C)[n % 3], W.BLUE if n % 2 else C, (1.2, 0.9), 1.0)
            w.part = "rake"
            p, q = c + d * 60 + f * 24, c + f * 104 + d * 2
            for j in range(3):
                w.plate(p + (q - p) * (j + 0.5) / 3, W.unit(np.cross(q - p, d)), W.unit(q - p), (6, 6, np.linalg.norm(q - p) / 3 * 0.94), W.BLUE)
            w.plate(q + f * 6, f, np.cross(d, f), (19, 7, 48), C)


def farm(w):
    home(w, UP, F, C, B, 1.9, 2, A)                               # from up here you can see who is sitting down
    w.part = "sack"
    for i in range(26):
        a = math.tau * i / 26
        d = ring(0.262, a)
        if i % 5 == 0:
            continue
        for h in range(1 + i % 3):
            w.plate(d * (rise(d) + 15 + 19 * h), d, W.unit(-F * math.sin(a) + S * math.cos(a)), (21, 17, 27), C if (i + h) % 3 else W.BLUE)
    w.part = "cloud"                                              # and that is why they are hurrying
    for m in range(4):
        c = W.unit(-F * 0.8 + UP * 0.75 + S * (0.55 * m - 0.8)) * 880
        d = W.unit(c)
        f = turned(d, S)
        for j, (x, r) in enumerate(((0, 52), (66, 38), (-64, 40))):
            for y, q, t in ((-0.55, 0.75, -0.7), (0.0, 1.0, 0.0), (0.55, 0.75, 0.7)):
                hoop(w, c + f * x + d * r * y, d, f, r * q, 10, r * 0.55, 9, (W.BLUE, A, W.BLUE), tilt=t, off=0.2 * j)

    def clear(d, x, z):
        return math.acos(max(-1.0, min(1.0, d @ UP))) < 1.58

    def put(k, d, x, z):                                          # the bushes that it all came off
        f = turned(d, UP)
        c = d * (rise(d) + 8)
        w.part = "bush"
        for h in range(3):
            hoop(w, c + d * (12 + 19 * h), d, f, 26 - 6 * h, 7, 20, 10, (A, A, C if h == 1 else A), tilt=0.45, off=0.4 * h)
    spread(w, 220, clear, put)

    def paint(d, i, h):
        k = step(d)
        return ("yard", (B if k % 2 else A if k == 0 else C) if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 64, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(q) * math.cos(lat)) < 0.2 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rakers(w)
    farm(w)
    beans(w)
    walls(w)
    core(w)
    air.fill(w, "broom", "trail", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="leaf")
    land.first(w, "rake", "hat", "arm", "man", "sack", "window", "house", "roof", "wall", "bean", "cloud", "bush", "yard", "core", "core")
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
    "whole": look(F * 820 + S * 300 + UP * 900, UP * 380, 104, UP),
    "yard": look(ring(0.66, 0.15) * 760, ring(0.62, 1.0) * 640, 104, ring(0.6, 0.6)),
    "up": look(ring(1.35, 0.1) * 660, ring(0.4, 0.05) * 680, 106, UP),
    "top": look(ring(0.42, 0.45) * 900, ring(0.1, 2.0) * 640, 104, UP),
    "bushes": look(ring(1.95, 0.6) * 640, ring(1.2, 0.5) * 540, 104, ring(1.5, 0.6)),
    "far": look(-F * 760 + S * 460 + UP * 760, UP * 340, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Cliffmonastery", "cytoplasm": ("Kitchen", "layers"), "sky": "Longwaydown"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Protoceratops", "Mass", 2), ("Llama", "Space", 2), ("Weta", "Charge", 4), ("Stegosaur", "Time", 2), ("Tyrannosaurus", "Time", 2))]
HIVES = []
