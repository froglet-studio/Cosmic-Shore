"""A man at a black grand piano on a wooden raft, playing to a wall of ice.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "playtotheice"
SEED = 4535
NAME = "It Joined In Towards the End"
DESCRIPTION = "A grand piano on a white raft in the middle of a freezing bay, with one person playing it and the whole front of a glacier listening, blue and as long as a town, and now and then a piece of it comes down in time. Fly round the raft and in along the ice."
ORIGIN = {
    "maker": "a man who wanted it to know",
    "today": "a grand piano, a raft and a very warm coat",
    "needs": "somebody to turn the pages with gloves on",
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
    return table(d, 470, 0.9)


def raft(w):
    w.part = "raft"
    for i in range(6):
        for j in range(5):
            w.plate(G(130 + 36 * (i - 2.5), 26, 36 * (j - 2)), UP, F, (34, 14, 34), C)
    c = G(136, 40, -4)
    w.part = "piano"                                              # the lid is up, so that it can hear
    v = [(-58, 0), (-58, 62), (-20, 62), (4, 44), (24, 26), (56, 20), (62, 0)]
    for (x0, z0), (x1, z1) in zip(v, v[1:] + v[:1]):
        a, b = S * -x0 + F * -z0, S * -x1 + F * -z1
        t = W.unit(b - a)
        w.plate(c + (a + b) / 2 + UP * 48, W.unit(np.cross(t, UP)), t, (24, 7, np.linalg.norm(b - a) * 0.93), B)
    for x, z, a, b in ((-40, 30, 34, 54), (-6, 24, 32, 42), (28, 12, 30, 20)):
        w.plate(c - S * x - F * z + UP * 38, UP, F, (a, 6, b), W.BLUE)
        w.plate(c - S * x - F * (z - 4) + UP * (86 + 0.6 * z) + S * 0, W.unit(UP + F * 0.75), W.unit(F - UP * 0.75), (a, 6, b * 1.15), B)
    for x, z in ((-50, 52), (-50, 6), (48, 8)):
        w.plate(c - S * x - F * z + UP * 17, F, UP, (9, 9, 33), B)
    w.part = "key"
    for i in range(12):
        w.plate(c + F * 14 - S * (-55 + 10 * i) + UP * 50, UP, F, (8.5, 7, 22), W.BLUE if i % 3 else A)
    w.plate(c + F * 44 + UP * 14, UP, S, (22, 26, 46), W.BLUE)
    person(w, c + F * 52 - UP * 2, UP, -F, A, W.BLUE, (1.5, 1.5), 1.12)


def crack(z, h):
    return 26 * math.sin(0.021 * z + 1) + 17 * math.sin(0.057 * z + 0.9 * h) + 9 * math.sin(0.13 * z)


def ice(w):
    w.part = "ice"                                                # as long as a town, and it is listening
    for i in range(30):
        z = -493 + 34 * i
        high = 250 + 50 * math.sin(0.016 * z) + 34 * math.sin(0.05 * z + 2)
        n = int(high / 46)
        x0 = -190 - 0.00042 * z * z
        for h in range(n):
            if abs(z - 116) < 40 and h >= 3:
                continue                                          # that is where the last piece was
            x = x0 + crack(z, h) - 5 * h
            w.plate(G(x, 22 + 46 * h, z), W.unit(F + S * 0.3 * math.sin(0.09 * z + h) + UP * 0.12 * math.sin(2 * h + i)), UP, (31, 26, 43), A if (i + h) % 5 or h > 4 else W.BLUE)
        w.part = "top"
        for m in range(3):
            w.plate(G(x0 - 36 - 46 * m, 46 * n - 6 + 9 * math.sin(i + 2 * m), z), W.unit(UP + F * 0.2 * math.sin(i * 1.7 + m) + S * 0.2 * math.sin(i + m)), F, (31, 16, 42), W.BLUE if m % 2 else A)
        w.part = "ice"
    w.part = "falling"
    for k in range(20):                                           # and that was very nearly on the beat
        a = 2.4 * k
        c = G(-120 + 26 * math.sin(a) + 2 * k, 70 + 9 * (k % 8) + 30 * (k // 8), 116 + 30 * math.cos(a))
        w.plate(c, W.unit(F * math.sin(a) + UP * math.cos(2 * a) + S * 0.4), W.unit(S + UP * math.sin(a)), (27, 19, 31), A if k % 3 else W.BLUE)
    w.part = "splash"
    for k in range(34):
        a = math.tau * k / 34
        v = F * math.cos(a) + S * math.sin(a)
        w.plate(G(-104, 30 + 14 * (k % 3), 116) + v * (62 + 6 * (k % 3)), v, W.unit(UP + v * 0.4), (11, 6, 44), W.BLUE)


def floes(w):
    w.part = "floe"
    n = 0
    for i in range(46):
        a = 2.39996 * i
        r = 130 + 53 * math.sqrt(i)
        x, z = 60 + r * math.cos(a), r * math.sin(a)
        if x < -70 or (abs(x - 130) < 150 and abs(z) < 130) or x * x + z * z > 460 ** 2:
            continue
        n += 1
        m = 5
        for j in range(m):
            q = math.tau * j / m + i
            w.plate(G(x, 14, z) + (F * math.cos(q) + S * math.sin(q)) * 19, UP, F * math.cos(q) + S * math.sin(q), (24, 12, 25), W.BLUE)
        if n % 4 == 0:                                            # these came early, for the seats
            w.part = "seal"
            u = W.unit(F * math.cos(i) + S * math.sin(i))
            for j in range(4):
                w.plate(G(x, 31 + (12 if j == 3 else 0), z) + u * (19 * (j - 1.5)), UP, u, (22 - 4 * abs(j - 1), 17 - 2 * abs(j - 1), 20), B)
            w.part = "floe"
    w.part = "ripple"
    for k in range(4):
        for i in range(24 + 6 * k):
            a = math.tau * i / (24 + 6 * k)
            v = F * math.cos(a) + S * math.sin(a)
            p = G(130, 11, 0) + v * (150 + 34 * k)
            if p @ F < -60:
                continue
            w.plate(p, W.unit(UP + v * 0.3), np.cross(UP, v), (9, 6, 30), C if k % 2 else A)


def mountains(w):
    def clear(d, x, z):
        return d @ UP > 0.50

    def put(k, d, x, z):
        w.part = "peak"
        f = turned(d, UP)
        high = 66 + 46 * abs(math.sin(2.1 * k))
        for h in range(3):
            q = 1 - 0.3 * h
            hoop(w, d * (rise(d) + 14 + high * 0.42 * h), d, f, 44 * q, 5, high * 0.42, 14, (W.BLUE,) if h == 2 else ((B, C) if k % 2 else (C,)), tilt=0.55, off=0.3 * k)
    spread(w, 104, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.64:
            return ("sea", B if (i + 2 * h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
        return ("land", (C if d @ S > -0.1 else B) if (i + h) % 3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if abs(math.sin(2 * lat + q)) > 0.8 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    raft(w)
    ice(w)
    floes(w)
    mountains(w)
    core(w)
    air.fill(w, "snowman", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="note")
    land.first(w, "hat", "arm", "man", "key", "piano", "raft", "falling", "splash", "ice", "top", "seal", "floe", "ripple", "peak", "sea", "land", "core", "core")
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
    "whole": look(F * 740 + S * 400 + UP * 960, UP * 620, 104, UP),
    "play": look(G(290, 150, 120), G(-60, 110, -20), 100, UP),
    "wall": look(G(-20, 170, -330), G(-170, 130, 40), 104, UP),
    "over": look(G(-260, 420, 60), G(110, 40, 0), 104, UP),
    "falls": look(G(60, 60, 220), G(-130, 110, 100), 106, UP),
    "far": look(-F * 640 - S * 560 + UP * 940, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Mindbelow", "cytoplasm": ("Hauledout", "even"), "sky": "Settingthepace"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lyrebird", "Time", 4), ("Elasmotherium", "Charge", 2), ("Saiga", "Mass", 4), ("Smilodon", "Space", 2), ("Siskin", "Charge", 4))]
HIVES = []
