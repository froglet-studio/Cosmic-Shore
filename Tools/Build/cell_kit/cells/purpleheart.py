"""A mountain that has been taken away one roof at a time.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "purpleheart"
SEED = 4538
NAME = "It Is on Everybody's House Now"
DESCRIPTION = "A slate quarry that goes up a mountain in nine giant steps, with sheds, tips of broken purple slate, and tiny railways that let full wagons down the slopes to pull the empty ones up. Climb it from the lake, one step at a time."
ORIGIN = {
    "maker": "four thousand men and a lot of powder",
    "today": "a mountain, until about 1969",
    "needs": "a roof in every town in the world",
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


STEPS = 9


def bench(d):
    """which step it is on, from the lake"""
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    if d @ F < -0.12 and t > 0.9:
        return 0
    return max(0, min(STEPS, int((1.42 - t) / 0.145)))


def rise(d):
    return R + 4 + 32 * bench(d)


def ring(t, a):
    return W.unit(UP * math.cos(t) + (F * math.cos(a) + S * math.sin(a)) * math.sin(t))


def cliffs(w):
    for k in range(1, STEPS + 1):                                 # nobody ever put any of it back
        t = 1.42 - 0.145 * k
        r0 = R + 4 + 32 * (k - 1)
        n = int(math.tau * r0 * math.sin(t) / 45)
        w.part = "face"
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            d = ring(t + 0.006, a)
            if t > 0.9 and d @ F < -0.12:
                continue
            o = W.unit(d - UP * (d @ UP) * 1.0)
            o = W.unit(o - d * (o @ d))
            s = np.cross(d, o)
            w.plate(d * (r0 + 17), W.unit(o + s * 0.18 * math.sin(5 * i)), s, (31, 16, 43), B)
        w.part = "tip"
        for i in range(k % 2, n, 7):                              # nine tons in ten were not good enough
            a = math.tau * (i + 0.5) / n
            d = ring(t + 0.052, a)
            if t > 0.8 and d @ F < 0.1:
                continue
            for j in range(7):
                v = turned(d, F * math.cos(2.4 * j) + S * math.sin(2.4 * j))
                w.plate(d * (rise(d) + 9 + 5 * (j % 3)) + v * (7 + 2.4 * j), W.unit(d + v * 0.6), v, (18, 7, 22), B)


def inclines(w):
    for m, a in enumerate((0.25, 1.35, -0.9, 2.2, -2.0)):         # the full ones pull the empty ones up
        for k in range(1, STEPS):
            t1, t0 = 1.42 - 0.145 * k - 0.075, 1.42 - 0.145 * k + 0.075
            hi, lo = ring(t1, a) * (R + 14 + 32 * k), ring(t0, a) * (R + 14 + 32 * (k - 1))
            if t0 > 0.9 and lo @ F < -30:
                continue
            v = W.unit(lo - hi)
            u = W.unit(ring(t0, a) - v * (ring(t0, a) @ v))
            s = np.cross(u, v)
            g = np.linalg.norm(lo - hi)
            w.part = "ramp"
            for i in range(2):
                w.plate(hi + v * g * (0.25 + 0.5 * i), u, v, (56, 9, g * 0.46), A)
            w.part = "track"
            for z in (-20, -8, 8, 20):
                w.plate(hi + v * g * 0.5 + s * z + u * 10, u, v, (4.5, 7, g * 0.9), W.BLUE)
            w.part = "wagon"
            for z, q in ((-14, (0.2 + 0.1 * k) % 0.8 + 0.1), (14, 0.9 - (0.2 + 0.1 * k) % 0.8)):
                w.plate(hi + v * g * q + s * z + u * 25, u, v, (19, 19, 27), A if z < 0 else B)
        w.part = "drum"                                           # and a hut with a wheel in it, to let them down
        d = ring(1.42 - 0.145 * STEPS - 0.10, a)
        if m < 3:
            home(w, d, turned(d, F * math.cos(a) + S * math.sin(a)), C, W.BLUE, 0.9, 1, A)


def works(w):
    for k in range(1, STEPS):
        t = 1.42 - 0.145 * k - 0.072
        for i in range(max(5, 15 - k)):
            a = math.tau * i / max(5, 15 - k) + 0.7 * k
            d = ring(t, a)
            if min(abs(math.atan2(math.sin(a - q), math.cos(a - q))) for q in (0.25, 1.35, -0.9, 2.2, -2.0)) < 0.13:
                continue
            if t > 0.8 and d @ F < 0.1:
                continue
            f = turned(d, UP)
            if i % 3 == 0:
                if k % 2:
                    home(w, d, np.cross(d, f), W.BLUE, B, 0.72, 1, A)
            elif i % 3 == 1:
                person(w, d * (rise(d) + 5), d, f, (A, C)[k % 2], W.BLUE, (1.7, 0.8), 0.72)
            else:
                w.part = "stack"                                  # roofs, waiting to be sent for
                s = np.cross(d, f)
                for j in range(7):
                    w.plate(d * (rise(d) + 17) + s * 8.6 * (j - 3), s, d, (24, 5.5, 26), C if j % 2 else B)


def lake(w):
    for i in range(16):
        d = W.unit(-F * 0.9 + UP * (0.55 - 0.07 * (i // 4)) + S * 0.26 * (i % 4 - 1.5))
        home(w, d, turned(d, UP), (C, W.BLUE, C)[i % 3], B, 1.0, 1 + i % 2, A)
    w.part = "boat"
    for i in range(7):
        d = W.unit(-F * math.cos(0.4 * i - 1.2) - UP * (0.35 + 0.1 * (i % 3)) + S * math.sin(0.4 * i - 1.2))
        f = turned(d, S)
        s = np.cross(d, f)
        c = d * (rise(d) + 14)
        for j in range(4):
            for e in (-1, 1):
                w.plate(c + f * 26 * (j - 1.5) + s * e * (15 - 4 * abs(j - 1.5)), W.unit(s * e + d * 0.6), f, (24, 7, 25), C)
        stick(w, c + d * 6, c + d * 96, 7, 7, W.BLUE)
        w.plate(c + d * 60 + f * 19, s, d, (32, 5, 58), W.BLUE)

    def paint(d, i, h):
        k = bench(d)
        if k == 0:
            return ("water", A if (i + 2 * h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("ledge", C if (i + h) % 5 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 74, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs((3 * lat) % 1 - 0.5) < 0.16 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    inclines(w)
    works(w)
    cliffs(w)
    lake(w)
    core(w)
    air.fill(w, "house", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="parcel")
    land.first(w, "hat", "arm", "man", "wagon", "track", "ramp", "window", "house", "roof", "stack", "boat", "tip", "face", "water", "ledge", "core", "core")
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
    "whole": look(F * 860 + S * 260 + UP * 900, UP * 420, 104, UP),
    "incline": look(ring(0.98, 0.33) * 800, ring(0.3, 0.2) * 740, 104, UP),
    "down": look(ring(0.12, 0.3) * 930, ring(1.1, 0.25) * 560, 106, UP),
    "bench": look(ring(0.70, 0.75) * 690, ring(0.62, 1.4) * 700, 106, ring(0.66, 1.0)),
    "lake": look(-F * 760 + UP * 420 + S * 200, UP * 420 - F * 120, 104, UP),
    "far": look(S * 900 + UP * 560 - F * 300, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Cliffmonastery", "cytoplasm": ("Nofootholds", "streams"), "sky": "Pencil"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 1},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Protoceratops", "Mass", 2), ("Kentrosaurus", "Time", 2), ("Badger", "Charge", 4), ("Tyrannosaurus", "Space", 2), ("TreeFrog", "Charge", 4))]
HIVES = []
