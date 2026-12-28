"""Nine mountains asleep in a row under one enormous blanket, with people tucking them in.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "tuckedinuntilmarch"
SEED = 4586
NAME = "Do Not Tread on Their Feet"
DESCRIPTION = "They have had a long year with all that standing up. The blanket is made of fields and it has got rivers sewn along it, and it takes three hundred people to pull it up as far as their necks. The big one in the middle snores, and that is what the wind is. The small one on the end has kicked it off twice already. Somebody has to go along at the end with a lamp and count them. Fly up the valley between two of them and over the pillows."
ORIGIN = {
    "maker": "three hundred people with a corner each",
    "today": "a blanket made out of fields",
    "needs": "somebody who can sing low enough",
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
    return R + 8 + 7 * math.sin(6 * (d @ X)) * math.cos(5 * (d @ Z))


# nine of them, in a row, lying with their heads to one side: (along the row, how long, how fat)
ROW = [(-1.36, 300, 74), (-1.02, 380, 88), (-0.66, 330, 78), (-0.32, 420, 92), (0.08, 470, 112), (0.47, 400, 90), (0.82, 350, 80), (1.14, 300, 72), (1.4, 200, 50)]


def frame(t):
    p, d, f, s = at_(t, 0, 0)
    return d, f, s


def body(i, u, v):
    """over mountain i: u from the neck to the feet, v across from side to side, minus one to one"""
    t, long, fat = ROW[i]
    d, f, s = frame(t)
    breath = 1.0
    high = fat * (1.55 - 0.75 * u + 0.62 * math.exp(-((u - 0.96) / 0.09) ** 2) + 0.35 * math.exp(-((u - 0.3) / 0.16) ** 2))
    y = high * math.sqrt(max(0.0, 1 - v * v)) ** 1.3
    z = -long * 0.24 + long * 1.0 * u
    q = W.unit(d * math.cos(z / R) + s * math.sin(z / R))
    return W.unit(q * R + f * fat * 1.12 * v) * (R + 14 + y)


def sheet(w):
    """one blanket over all of them"""
    for i in range(9):
        n = max(6, int(ROW[i][1] / 40))
        for a in range(n):
            for b in range(7):
                if i == 8 and a < 3:                              # the small one has kicked it off
                    continue
                u, v = (a + 0.5) / n, 2 * (b + 0.5) / 7 - 1
                e = 0.02
                p = body(i, u, v)
                g = W.unit(body(i, u + e, v) - body(i, u - e, v))
                h = body(i, u, min(1, v + 1 / 7)) - body(i, u, max(-1, v - 1 / 7))
                wide = np.linalg.norm(h)
                m = np.cross(g, W.unit(h))
                m = m if m @ p > 0 else -m
                w.part = "blanket"
                hem = a == 0
                hue = W.BLUE if hem else ((A, C, B)[(i + a // 2 + (b // 2)) % 3] if i != 4 else (A, A, W.BLUE)[(a + b) % 3])
                w.plate(p, W.unit(m), g, (wide * 0.94, 9, np.linalg.norm(body(i, (a + 1) / n, v) - body(i, a / n, v)) * 0.95), hue)
        if i < 8:                                                 # the valley in between, with a river sewn in it
            t = (ROW[i][0] + ROW[i + 1][0]) / 2
            for k in range(9):
                z = -70 + 40 * k
                p, d, f, s = at_(t, z, 13)
                w.part = "river"
                w.plate(p, d, s, (24, 7, 39), W.BLUE if k % 3 else A)
                w.part = "stitch"
                for e in (-1, 1):
                    if k % 2 == 0:
                        w.plate(p + f * 17 * e + d * 5, d, f, (6, 6, 15), C)


def heads(w):
    """the tops of them, with the snow on, on the pillows"""
    for i, (t, long, fat) in enumerate(ROW):
        d0, f0, s0 = frame(t)
        z = -long * 0.24 - fat * 0.95
        d = W.unit(d0 * math.cos(z / R) + s0 * math.sin(z / R))
        s = W.unit(s0 * math.cos(z / R) - d0 * math.sin(z / R))
        c = d * (R + 24 + fat * 0.95)
        ax = W.unit(-s + d * 0.5)                                 # the top points up the pillow
        w.part = "peak"
        for h in range(7):
            r = fat * (1.0 - 0.143 * h) * (1.03 if h % 2 else 0.97)
            m = 6 if r < 26 else 9 if r < 60 else 12
            hoop(w, c + ax * (fat * 0.25 * h - fat * 0.3), ax, d, r, m, fat * 0.27, 10, (W.BLUE,) if h > 4 else (B, B, W.BLUE) if h > 3 else (B,), tilt=0.5, off=0.5 * (h % 2))
        front = W.unit(d + s * 0.45)
        w.part = "eyelid"
        for e in (-1, 1):
            q = c + front * fat * 0.98 + f0 * fat * 0.36 * e + ax * fat * 0.25
            for k in range(3):
                a = (k - 1) * 0.7
                w.plate(q + f0 * fat * 0.17 * math.sin(a) - ax * fat * 0.16 * math.cos(a) + front * 6, front, W.unit(f0 * math.cos(a) + ax * math.sin(a)), (7, 8, fat * 0.14), C)
        w.part = "nose"
        w.plate(c + front * (fat * 1.08), front, ax, (fat * 0.2, 17, fat * 0.36), C if i % 2 else W.BLUE)
        w.part = "mouth"                                          # it goes in, and it goes out
        hoop(w, c + front * (fat * 1.09) - ax * fat * 0.36, front, ax, fat * 0.14, 7, 9, 6, (C,))
        w.part = "pillow"
        low = d * (R + 24) - s * fat * 0.5
        for a in range(-2, 3):
            for b in range(3):
                w.plate(low + f0 * a * fat * 0.5 - s * (b - 0.6) * fat * 0.46, W.unit(d + f0 * a * 0.16 + s * 0.3), f0, (fat * 0.44, 22, fat * 0.47), A if (a + b) % 2 else W.BLUE)
        w.part = "snore"
        if i in (1, 4, 6):
            for k in range(6):
                hoop(w, c + front * (fat * 1.25 + 31 * k) + d * 11 * k + f0 * 14 * math.sin(1.4 * k), W.unit(front + d * 0.3), f0, 9 + 7 * k, 7 + k, 8, 5, (W.BLUE, A))


def nightcap(w):
    """the big one has one"""
    t, long, fat = ROW[4]
    d0, f0, s0 = frame(t)
    z = -long * 0.24 - fat * 0.95
    d = W.unit(d0 * math.cos(z / R) + s0 * math.sin(z / R))
    s = W.unit(s0 * math.cos(z / R) - d0 * math.sin(z / R))
    ax = W.unit(-s + d * 0.5)
    c = d * (R + 24 + fat * 0.95) + ax * fat * 0.98
    w.part = "cap"
    p, v = c, ax
    for h in range(9):
        r = 62 - 6 * h
        hoop(w, p, v, f0, r, 10, 26, 8, (C, C, W.BLUE) if h % 2 else (C,), tilt=0.1)
        v = W.unit(v + f0 * 0.17 - d * 0.1)
        p = p + v * 26
    for h in (-1, 0, 1):
        hoop(w, p + v * (10 + 11 * h), v, f0, 17 - 7 * abs(h), 7, 12, 8, (W.BLUE, A), tilt=0.8 * h)


def helpers(w):
    """as far as their necks"""
    w.part = "helper"
    n = 0
    for i in range(9):
        t, long, fat = ROW[i]
        for b in range(5):
            if i == 8:
                break
            u, v = -0.1, (b - 2) / 2.6
            p = body(i, 0.0, v)
            d = W.unit(p)
            g = turned(d, W.unit(body(i, 0.1, v) - body(i, 0.0, v)))
            n += 1
            person(w, p - g * 30 - d * 6, d, g, (A, B, C)[n % 3], (C, A, B)[n % 3], (1.5, 1.5), 0.62)
    for k in range(26):                                           # and along at the feet
        t = -1.42 + 0.108 * k
        i = min(range(9), key=lambda j: abs(ROW[j][0] - t))
        p, d, f, s = at_(t, ROW[i][1] * 0.79 + 34, 0)
        person(w, p, d, -s, (B, C, A)[k % 3], (A, B, C)[k % 3], (1.3, 1.3), 0.7)
    w.part = "counter"                                            # with a lamp
    p, d, f, s = at_(1.68, 40, 0)
    person(w, p, d, -f, C, B, (1.8, 0.3), 1.25)
    hoop(w, p - f * 42 - s * 24 + d * 78, d, f, 13, 6, 25, 6, (C, A))
    w.plate(p - f * 42 - s * 24 + d * 97, d, f, (30, 7, 30), C)
    w.part = "foot"                                               # who has got a foot out?
    t, long, fat = ROW[8]
    for e in (-1, 1):
        for h in range(4):
            q, d, f, s = at_(t + 0.07 * e, long * 0.62 + 20 * h, 0)
            hoop(w, q + d * (30 + 11 * h), W.unit(s + d * 0.5), d, 23 - 2 * h, 8, 22, 9, (B, W.BLUE))


def rest(w):
    def clear(d, x, z):
        return -1.75 < math.atan2(d @ F, d @ UP) < 1.85 and -330 < z < 470

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.1)
        if k % 3 == 0:
            home(w, d, f, (B, C)[k % 2], (A, C)[k % 2], 1.1, 1 + k % 2, C)
            return
        c = d * rise(d)
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h in range(3):
            hoop(w, c + d * (36 + 23 * h), d, f, (25, 17, 8)[h], (7, 6, 4)[h], 25, 7, (B, B, W.BLUE), tilt=0.75)
    spread(w, 210, clear, put)

    def paint(d, i, h):
        return ("land", W.BLUE if (i + h) % 4 == 0 else (C if (2 * i + h) % 9 == 0 else B), (i + h) % 2 == 0, 0)
    ground(w, rise, 48, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A if int(q * 3) % 2 else C, 0) if abs(math.sin(4 * lat)) > 0.8 else (W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    heads(w)
    nightcap(w)
    helpers(w)
    sheet(w)
    rest(w)
    core(w)
    air.fill(w, "pillow", "washing", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="flake")
    land.first(w, "eyelid", "mouth", "nose", "cap", "peak", "counter", "helper", "foot", "stitch", "river", "blanket", "pillow", "snore", "window", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(at_(0.1)[0] * 2.05 - S * 420, at_(0.1)[0] * 0.95, 104, S),
    "row": look(at_(-0.9, -330, 330)[0], at_(0.15, -60, 90)[0], 106, at_(-0.4)[1]),
    "valley": look(at_(0.33, 273, 169)[0], at_(0.33, -200, 90)[0], 108, at_(0.33)[1]),
    "face": look(at_(0.1, -60, 420)[0], at_(0.08, -210, 90)[0], 100, -S),
    "feet": look(at_(1.72, 330, 150)[0], at_(0.9, 60, 60)[0], 106, at_(1.4)[1]),
    "far": look(at_(-0.2)[0] * 1.9 + S * 760, at_(0.1)[0] * 0.9, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Hydrodam", "cytoplasm": ("Onthestoop", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Actias", "Time", 4), ("Ankylosaur", "Charge", 2), ("Merops", "Mass", 4), ("Sagittarius", "Space", 4), ("Yi", "Space", 4))]
HIVES = []
