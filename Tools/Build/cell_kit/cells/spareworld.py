"""There is a spare one behind it, still in its box.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "spareworld"
SEED = 4650
NAME = "Keep the Receipt"
DESCRIPTION = "It is exactly the same, but the sea has a plastic cover on, and the mountains have not been stuck up. There is a bag of small pieces, and you should not swallow them. The trees are all one way up in a tray. It has a card on it with somebody's best wishes. Two men have taken the lid off to look, and one of them has already lost Belgium. It says it goes back if it is not opened. The moon is taped to the side. Fly out of the old one, over the edge of the cardboard, and down among the bags."
ORIGIN = {
    "maker": "whoever sent it",
    "today": "one world, not opened yet",
    "needs": "the receipt",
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
    return R + 8 + 24 * smooth(-0.05, 0.12, land_(d))


def land_(d):
    return 0.5 * math.sin(3.1 * (d @ X) + 1) * math.cos(2.7 * (d @ Z)) + 0.35 * math.sin(4.3 * (d @ Y) + 2 * (d @ X))


BOX = 632


def box(w):
    """it says this side up, and it is not"""
    n = 21
    L = 2 * BOX / n
    for ax, (a, u, v) in enumerate(((F, UP, S), (S, UP, F), (UP, F, S))):
        for e in (-1, 1):
            if ax == 2 and e == 1:
                continue
            for i in range(n):
                for j in range(n):
                    x, y = -BOX + L * (i + 0.5), -BOX + L * (j + 0.5)
                    if ax < 2 and math.hypot(x - 90 * e, y + 60) < 118:
                        continue                                  # it has a hole to carry it by
                    w.part = "card"
                    tape = abs(y) < 34 and ax == 2 or ax < 2 and abs(y) < 34 and x < -BOX + 170
                    w.plate((a * BOX + u * x + v * y) if e > 0 else (-a * BOX + u * x + v * y), a, u, (L * 0.96, 10, L * 0.96), W.BLUE if tape else ((C if (i + 2 * j) % 9 else B) if j % 2 else W.BLUE))
    w.part = "flap"
    for a, v in ((F, S), (S, F), (-F, S), (-S, F)):
        t = W.unit(a * 0.75 + UP * 0.66)
        for i in range(15):
            y = -BOX * 0.8 + 1.6 * BOX * (i + 0.5) / 15
            for j in range(4):
                w.plate(a * BOX + UP * BOX + t * (28 + 46 * j) + v * y, np.cross(t, v), t, (1.6 * BOX / 15 * 0.95, 9, 44), C if (i + j) % 6 else W.BLUE)
    w.part = "arrow"
    for a, v in ((F, S), (S, F), (-F, S), (-S, F)):
        for z in (-290, 300):
            c = a * (BOX + 13) + v * z + UP * 260
            for h in range(4):
                w.plate(c - UP * 40 * h, a, UP, (22, 7, 38), B)
            for e in (-1, 1):
                w.plate(c + UP * 26 + v * 24 * e, a, W.unit(UP - v * e), (20, 7, 62), B)


def peep(w):
    """and one of them has lost Belgium already"""
    for k, (a, v, hue) in enumerate(((W.unit(F * 0.8 + S * 0.45), 0, B), (W.unit(-F * 0.35 + S * 0.8), 0, A))):
        c = a * 560 + UP * 846
        g = W.unit(-a - UP * 0.75)
        u = W.unit(UP - g * (UP @ g))
        s = np.cross(u, g)
        w.part = "face"
        for h in range(-2, 3):
            r = 88 * math.cos(0.5 * h)
            hoop(w, c + u * 84 * math.sin(0.55 * h), u, g, r, 12, 42, 13, (W.BLUE,), tilt=0.5 * h)
        for e in (-1, 1):
            w.plate(c + g * 98 + s * 31 * e + u * 16, g, u, (19, 12, 24), hue)
            w.plate(c + g * 96 + s * 32 * e + u * 44, g, s, (9, 11, 36), C)
        w.plate(c + g * 105 - u * 8, g, u, (17, 20, 32), W.BLUE)
        w.plate(c + g * 92 - u * 38, W.unit(g - u * 0.4), s, (14, 11, 44 if k else 25), hue)
        w.part = "hat"
        hoop(w, c + u * 82, u, g, 98, 14, 40, 10, (hue,), tilt=9)
        for h in range(2):
            hoop(w, c + u * (104 + 38 * h), u, g, 76, 12, 37, 10, (hue, hue, W.BLUE) if h else (C,))
        w.part = "hand"
        b = W.unit(a - UP * (a @ UP))
        q = b * (BOX + 6) / max(abs(b @ F), abs(b @ S)) + UP * (BOX + 12) + np.cross(UP, b) * 150
        for i in range(4):
            w.plate(q + np.cross(UP, b) * 24 * i - b * 24 + UP * 10, UP, b, (20, 18, 56), W.BLUE)
            w.plate(q + np.cross(UP, b) * 24 * i - b * 56 - UP * 14, b, UP, (20, 16, 40), W.BLUE)


def bags(w):
    """you should not swallow them"""
    corners = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    for k, (x, y, z) in enumerate(corners):
        c = (F * x + UP * y + S * z) * 505
        u = -W.unit(c)
        f = turned(u, UP)
        s = np.cross(u, f)
        w.part = "bag"
        for h, r in ((0, 62), (1, 78), (2, 66), (3, 34)):
            for j in range(11):
                if (j + h) % 3 == 0:
                    continue                                      # you can see in
                a = math.tau * (j + 0.5 * (h % 2)) / 11
                o = f * math.cos(a) + s * math.sin(a)
                w.plate(c + u * (34 * h - 60) + o * r, o, u, (math.tau * r / 11 * 0.5, 6, 32), W.BLUE)
        hoop(w, c + u * 66, u, f, 17, 6, 17, 8, (C,))
        for i in range(9):                                        # houses, mostly
            a = 2.4 * i
            o = f * math.cos(a) + s * math.sin(a)
            q = c + u * (14 * i - 58) + o * 27 * math.sqrt((i % 4) + 0.4)
            w.part = "bits"
            g = turned(W.unit(u + o * math.sin(3 * i)), s)
            if k % 4 == 0:                                        # mountains
                for e in range(4):
                    b = math.tau * e / 4
                    t = g * math.cos(b) + np.cross(W.unit(u + o * math.sin(3 * i)), g) * math.sin(b)
                    w.plate(q + t * 9, W.unit(t + u * 0.6), W.unit(u - t * 0.6), (17, 5, 25), B if e % 2 else W.BLUE)
            elif k % 4 == 1:                                      # sheep, a hundred
                w.plate(q, g, o, (17, 17, 24), W.BLUE)
                w.plate(q + o * 18, g, o, (11, 11, 12), B)
            elif k % 4 == 2:                                      # churches
                w.plate(q, g, u, (17, 17, 24), A)
                w.plate(q + u * 23, g, u, (10, 10, 20), C)
            else:
                w.plate(q, g, o, (21, 17, 21), C if i % 2 else B)
                w.plate(q + g * 14, W.unit(g + o), o, (21, 6, 23), W.BLUE)


def trays(w):
    """they are all one way up in it"""
    for e in (-1, 1):
        for i in range(7):
            for j in range(7):
                x, z = 150 * i - 450, 150 * j - 450
                if math.hypot(x, z) > 640 or abs(x) > 400 and abs(z) > 400 or (i + j) % 2:
                    continue
                y = -BOX + 13
                if e > 0:
                    continue
                c = F * x + S * z + UP * y
                w.part = "tree"
                w.plate(c + UP * 13, F, UP, (9, 9, 22), C)
                for h, r in ((0, 22), (1, 17), (2, 10)):
                    hoop(w, c + UP * (32 + 19 * h), UP, F, r, 6, 21, 7, (A,), tilt=0.6)
    w.part = "moon"                                               # it is taped to the side
    c = -F * (BOX - 40) + UP * 250 + S * 210
    for h in range(-2, 3):
        r = 62 * math.cos(0.62 * h)
        hoop(w, c + F * 62 * math.sin(0.62 * h) * 0.5, F, UP, r, max(6, int(math.tau * r / 38)), 34, 10, (W.BLUE, W.BLUE, A), tilt=0.62 * h)
    for a in (0.6, -0.8):
        t = UP * math.cos(a) + S * math.sin(a)
        for k in range(-3, 4):
            w.plate(c + F * 48 + t * 34 * k - F * 5 * k * k, W.unit(F + t * 0.2 * k), t, (22, 5, 33), C)
    w.part = "card_"                                              # with somebody's best wishes
    c = S * (BOX - 70) - UP * 180 - F * 230
    for e in (-1, 1):
        n = W.unit(-S + F * 0.45 * e)
        t = np.cross(UP, n)
        for i in range(3):
            for j in range(4):
                w.plate(c + F * 52 * e * -1 + t * (32 * i - 32) + UP * (32 * j - 48), n, UP, (30, 7, 30), B if i == 1 and j in (1, 2) or j == 2 else W.BLUE)
    w.part = "peanut"                                             # and a good many of these
    for i in range(190):
        y = 1 - 2 * (i + 0.5) / 190
        q = 2.39996 * i
        d = UP * y + (F * math.cos(q) + S * math.sin(q)) * math.sqrt(1 - y * y)
        lim = (BOX - 34) / max(abs(d @ F), abs(d @ S), abs(d @ UP))
        r = 565 + (min(lim, 860) - 565) * ((i * 0.618) % 1)
        if d @ UP > 0.72 or r > lim:
            continue
        f = turned(d, F * math.cos(i) + S * math.sin(i) + UP * 0.3)
        w.plate(d * r, d, f, (14, 14, 23), W.BLUE if i % 4 else A)
        w.plate(d * (r + 10) + f * 17, W.unit(d - f), W.unit(f + d), (14, 13, 19), W.BLUE if i % 4 else A)


def world(w):
    """it is exactly the same"""
    w.part = "wrap"                                               # the sea has a cover on it
    for k in range(9):
        a = math.pi * k / 9
        v = UP * math.cos(a) * 0.4 + F * math.sin(a) + S * math.cos(2 * a) * 0.6
        v = W.unit(v)
        e = turned(v, UP)
        g = np.cross(v, e)
        for j in range(44):
            q = math.tau * j / 44
            o = e * math.cos(q) + g * math.sin(q)
            if land_(o) < -0.04:
                w.plate(o * (R + 37 + 3 * (k % 3)), o, np.cross(v, o), (7, 6, 62), W.BLUE)

    w.part = "slot"                                               # a mountain goes in there
    for i in range(60):
        y = 1 - 2 * (i + 0.5) / 60
        q = 2.39996 * i
        d = UP * y + (F * math.cos(q) + S * math.sin(q)) * math.sqrt(1 - y * y)
        if land_(d) > 0.18:
            f = turned(d, UP)
            hoop(w, d * (rise(d) + 10), d, f, 25, 7, 13, 8, (B, C) if i % 2 else (B,))

    def paint(d, i, h):
        if land_(d) > 0.02:
            return ("land", (A, B, W.BLUE, A)[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
        return ("sea", B if (i + 2 * h) % 5 else W.BLUE, (i + h) % 4 == 0, 0)
    ground(w, rise, 46, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (A if int(q * 6) % 2 else W.BLUE, 0) if abs(lat) > 0.16 else (C, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    peep(w)
    world(w)
    bags(w)
    trays(w)
    box(w)
    core(w)
    land.first(w, "face", "hand", "bits", "wrap", "slot", "peanut", "hat", "tree", "bag", "moon", "card_", "arrow", "land", "sea", "flap", "card", "core", "core")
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
    "whole": look(UP * 1130 - F * 300 - S * 250, UP * 100 + F * 120, 106, F),
    "in": look(F * 430 + UP * 440 - S * 400, -F * 200 + S * 330 + UP * 60, 108, UP),
    "corner": look(-F * 330 - S * 560 + UP * 120, F * 505 - S * 505 - UP * 505, 108, UP),
    "faces": look(-F * 480 - S * 420 + UP * 330, F * 400 + S * 420 + UP * 800, 106, UP),
    "moon": look(-F * 380 - S * 470 + UP * 300, -F * 600 + S * 210 + UP * 240, 106, UP),
    "under": look(F * 520 + S * 480 - UP * 430, -F * 300 - S * 300 - UP * 560, 108, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Netting", "cytoplasm": ("Splinter", "even"), "sky": "Gauze"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PixieCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.4},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Time", 4), ("Firefish", "Mass", 4), ("Hedgehog", "Charge", 2), ("Echidna", "Mass", 3), ("Owl", "Space", 2))]
HIVES = []
