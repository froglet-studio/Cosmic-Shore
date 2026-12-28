"""A theatre cut into a cliff above the sea by one lady with a wheelbarrow, and tonight it is raining.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itisonlyinthethirdact"
SEED = 4564
NAME = "The Storm Is Not Usually This Good"
DESCRIPTION = "Rows of seats cut out of a cliff, with a stage at the bottom, some pillars, and then nothing until the sea, and seven hundred people sitting under plastic sheets watching a play that starts with a shipwreck. Fly down over the seats and out between the pillars."
ORIGIN = {
    "maker": "one lady, one wheelbarrow and a very patient gardener",
    "today": "fifty winters, and sand carried up from the beach",
    "needs": "the lightning, now, please",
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


FLOOR = 118.0


def rise(d):
    return R + 8


def bowl(r, a, up=0.0):
    """r out from the middle of the stage and a round it; the sea is where a is nought"""
    y = FLOOR + max(0.0, r - 88) * 1.02
    return G(70 + r * math.cos(a), y + up, r * math.sin(a))


def seats(w):
    w.part = "seat"
    n = 0
    for j in range(11):
        r = 96 + 21 * j
        m = int(2.7 * r / 25)
        for i in range(m):
            a = math.pi - 1.35 + 2.7 * (i + 0.5) / m
            if abs(abs(a - math.pi) - 0.62) < 14 / r:             # steps
                w.part = "step"
                for g in (-1, 1):
                    w.plate(bowl(r + 5 * g, a, 5 * g - 4), UP, W.unit(F * -math.sin(a) + S * math.cos(a)), (9, 7, 24), W.BLUE)
                w.part = "seat"
                continue
            o = F * math.cos(a) + S * math.sin(a)
            t = -F * math.sin(a) + S * math.cos(a)
            w.part = "seat"
            w.plate(bowl(r, a), UP, t, (20, 9, 2.7 * r / m * 0.97), B if j % 2 else W.BLUE)
            w.plate(bowl(r + 10, a, 1), o, t, (20, 7, 2.7 * r / m * 0.97), B)
            n += 1
            if n % 6 == 0:                                        # the interval was cancelled
                continue
            w.part = "man"
            person(w, bowl(r - 1, a, 2) - UP * 5, UP, -o, (C, A, W.BLUE)[n % 3], (A, C, B)[n % 3], (0.8, 0.8) if n % 11 else (1.6, 1.6), 0.45)
            if n % 3 == 0:
                w.part = "sheet"
                w.plate(bowl(r, a, 47), W.unit(UP + o * 0.3), t, (22, 4, 25), A)


def stage(w):
    w.part = "stage"
    for j in range(4):
        r = 11 + 21 * j
        m = max(5, int(math.tau * r / 24))
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m
            w.plate(G(70 + r * math.cos(a), FLOOR - 2, r * math.sin(a)), UP, F * math.cos(a) + S * math.sin(a), (math.tau * r / m * 0.93, 9, 20), A if (i + j) % 4 == 0 else W.BLUE)
    w.part = "pillar"
    for i in range(7):                                            # they are only concrete, she did them with a screwdriver
        a = -1.14 + 0.38 * i
        p = G(70 + 96 * math.cos(a), FLOOR, 96 * math.sin(a))
        for h in range(4):
            w.plate(p + UP * (14 + 25 * h), F * math.cos(a) + S * math.sin(a), UP, (15, 15, 24), C if h != 2 else W.BLUE)
        w.plate(p + UP * 108, UP, F * -math.sin(a) + S * math.cos(a), (21, 10, 34), C)
    w.part = "wreck"                                              # the mast goes in the first four minutes
    c = G(66, FLOOR + 4, 8)
    for i in range(5):
        for e in (-1, 1):
            w.plate(c + S * 17 * (i - 2) + F * (15 - 3 * abs(i - 2)) * e + UP * 11, W.unit(F * e - UP * 0.4), S, (24, 6, 16), C if i % 2 else B)
    stick(w, c + UP * 8, c + UP * 92 + S * 34, 7, 7, W.BLUE)
    w.plate(c + UP * 64 + S * 6, F, W.unit(UP + S * 0.4), (40, 4, 40), A)
    w.part = "man"
    for i, (x, z, arm) in enumerate(((36, -34, (2.6, 2.6)), (98, -40, (2.8, 0.4)), (110, 20, (1.5, 1.5)), (40, 48, (2.2, 2.9)))):
        person(w, G(x, FLOOR + 3, z), UP, W.unit(-F + S * 0.2 * i), (B, C, A, C)[i], (C, A, C, B)[i], arm, 0.62)


def cliff(w):
    w.part = "cliff"
    for i in range(34):
        a = math.tau * (i + 0.5) / 34
        sea_ = math.cos(a) > 0.1
        top = FLOOR - 8 if sea_ else FLOOR + 236 if math.cos(a) < -0.2 else FLOOR + 120
        m = int(top / 28)
        for h in range(m):
            q = (102 if sea_ else 352) + (m - h) * (5 if sea_ else 3) + 12 * math.sin(3 * a + h) + 9 * math.sin(9 * a + 2 * h)
            if not sea_ and math.cos(a) > -0.2:
                q = 250 + 70 * (0.1 - math.cos(a)) + 10 * math.sin(5 * a + h)
            o = F * math.cos(a) + S * math.sin(a)
            L = math.tau * q / 34 * 0.96
            for g in ((0,) if L < 40 else (-1, 1)):
                w.plate(G(70, 14 + 28 * h, 0) + o * q + np.cross(UP, o) * g * L / 4, W.unit(o + UP * 0.25 + S * 0.3 * math.sin(7 * i + h)), np.cross(UP, o), (29, 11, L if g == 0 else L / 2), C if (2 * i + 3 * h + g) % 5 else W.BLUE)
    w.part = "garden"
    for i in range(70):
        a = math.pi - 1.5 + 3.0 * ((i * 0.618) % 1)
        r = 326 + 26 * ((i * 0.381) % 1)
        p = bowl(0, 0) * 0 + G(70 + r * math.cos(a), FLOOR + 240, r * math.sin(a))
        hoop(w, p + UP * 9, UP, F, 11, 5, 17, 6, ((B, A)[i % 3 == 0],), tilt=0.7)
    p = G(-268, FLOOR + 240, -60)                                 # she is still up there, with the wheelbarrow
    w.part = "barrow"
    w.plate(p + UP * 22 + F * 34, UP, F, (28, 13, 40), A)
    hoop(w, p + UP * 10 + F * 62, S, UP, 9, 6, 7, 6, (W.BLUE,))
    w.part = "man"
    person(w, p, UP, F, C, W.BLUE, (1.0, 1.0), 0.9)


def weather(w):
    w.part = "rain"
    n = 0
    for i in range(420):
        x, z = -360 + 860 * ((43758.5 * math.sin(12.99 * i)) % 1), -380 + 760 * ((24634.6 * math.sin(78.2 * i)) % 1)
        y = 150 + 440 * ((13751.3 * math.sin(39.4 * i)) % 1)
        if y < FLOOR + max(0.0, math.hypot(x - 70, z) - 60) + 60:
            continue
        w.plate(G(x, y, z), S, W.unit(UP + F * 0.26), (4, 4, 34), W.BLUE if i % 4 else A)
    w.part = "bolt"                                               # that was not one of ours
    q = G(420, 540, -150)
    for i in range(9):
        p = q
        q = q + UP * -58 + F * (26 if i % 2 else -32) + S * (22 if i % 3 else -30)
        stick(w, p, q, 15 - i, 9, A)
        if i in (3, 5):
            stick(w, q, q - UP * 60 + S * 50, 7, 6, A)
    w.part = "cloud"
    for k in range(9):
        c = G(250 + 160 * math.cos(2.2 * k), 470 + 24 * math.sin(k), 330 * math.sin(2.2 * k + 0.4))
        hoop(w, c, UP, F, 44, 9, 30, 13, (B, W.BLUE), tilt=0.5)
        hoop(w, c + UP * 22, UP, F, 24, 6, 28, 13, (W.BLUE, B), tilt=1.0)


def sea(w):
    def paint(d, i, h):
        return ("sea", (A if rough(d) > R + 17 else B) if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)

    def rough(d):
        return R + 18 + 13 * math.sin(11 * (d @ X) + 3 * (d @ Z)) + 8 * math.sin(17 * (d @ Z) + 5 * (d @ Y))
    ground(w, rough, 60, paint, F)
    w.part = "foam"
    for i in range(60):
        a = math.tau * i / 60
        q = 142 + 13 * math.sin(5 * a) if math.cos(a) > 0.1 else 384
        o = F * math.cos(a) + S * math.sin(a)
        w.plate(G(70, 24 + 13 * math.sin(3 * i), 0) + o * q, W.unit(UP + o * 0.8), np.cross(UP, o), (19, 7, 24), W.BLUE)

    def clear(d, x, z):
        return d @ UP > 0.6

    def put(k, d, x, z):
        c = d * (R + 30)
        f = turned(d, F)
        s = np.cross(d, f)
        if k % 3:
            w.part = "rock"
            for i in range(4):
                v = f * math.cos(1.6 * i + k) + s * math.sin(1.6 * i + k)
                w.plate(c + v * 23 + d * (10 + 11 * (i == 0)), W.unit(d + v * 0.8), f, (42, 27, 46), C if i % 2 else B)
            return
        w.part = "boat"
        for i in range(5):
            for e in (-1, 1):
                w.plate(c + f * 24 * (i - 2) + s * (19 - 4 * abs(i - 2)) * e + d * 14, W.unit(s * e - d * 0.4), f, (23, 7, 23), B)
        w.plate(c + d * 34 - f * 16, d, f, (28, 24, 32), C)
        w.plate(c + d * 66 - f * 10, s, d, (6, 6, 50), W.BLUE)
    spread(w, 100, clear, put)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(math.sin(3 * lat + 2.2 * math.sin(2 * q))) < 0.2 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    stage(w)
    seats(w)
    cliff(w)
    weather(w)
    sea(w)
    core(w)
    air.fill(w, "shell", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "hat", "man", "bolt", "wreck", "sheet", "pillar", "stage", "step", "seat", "barrow", "garden", "rain", "cloud", "cliff", "foam", "rock", "boat", "sea", "core", "core")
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
    "whole": look(F * 760 + S * 460 + UP * 860, UP * 640, 104, UP),
    "top": look(G(-262, 470, 90), G(110, 130, 0), 102, UP),
    "stage": look(G(82, 240, -109), G(-70, 205, 10), 106, UP),
    "row": look(bowl(170, 2.1, 74), G(140, 130, 20), 106, UP),
    "sea": look(G(520, 110, 210), G(60, 190, 0), 100, UP),
    "far": look(-F * 640 + S * 640 + UP * 1000, UP * 620, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Rigging", "cytoplasm": ("Seafront", "streams"), "sky": "Notfinished"}
FLORA = [
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gurnard", "Mass", 4), ("Mola", "Charge", 2), ("Wobbegong", "Space", 4), ("Balistoides", "Time", 4), ("Physalia", "Space", 4))]
HIVES = []
