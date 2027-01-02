"""A street where the windows have all been swapped for other views.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "windowstreet"
SEED = 4728
NAME = "That One Is Not Ours"
DESCRIPTION = "The windows in this street have been put back in the wrong houses. One has the sea in it, right up to the sill, and one has a night, and there is a mountain in the bathroom. A man is on a ladder with a railway station under one arm, saying it will have to be next Tuesday."
ORIGIN = {
    "maker": "a glazier, who had it written down somewhere",
    "today": "a street, with everybody in the wrong view",
    "needs": "a railway station, carried up a ladder",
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


def hs(w, c, u, f, hue, tile, fl=1, k=1.0, glass=None):
    """a house that can stand on anything"""
    s = np.cross(u, f)
    glass = glass if glass is not None else (C if hue != C else A)
    w.part = "roof"
    for e in (-1, 1):
        w.plate(c + (u * (48 * fl + 22) + s * 21 * e) * k, W.unit(u + s * 0.75 * e), f, (54 * k, 8 * k, 92 * k), tile)
    w.part = "door"
    w.plate(c + (f * 45 + u * 20) * k, f, u, (19 * k, 6 * k, 38 * k), tile)
    w.part = "window"
    for h in range(fl):
        for e in (-1, 1):
            for x in (-22, 22):
                w.plate(c + (s * 38 * e + f * x + u * (27 + 48 * h)) * k, s, u, (17 * k, 6 * k, 22 * k), glass)
            if h or e:
                w.plate(c + (f * 45 + s * 21 * e + u * (28 + 48 * h)) * k, f, u, (12 * k, 6 * k, 20 * k), glass)
    w.part = "house"
    for h in range(fl):
        for e in (-1, 1):
            w.plate(c + (s * 30 * e + u * (24 + 48 * h)) * k, s, f, (45 * k, 8 * k, 78 * k), hue)
            w.plate(c + (f * 37 * e + u * (24 + 48 * h)) * k, f, s, (45 * k, 8 * k, 50 * k), hue)


def rise(d):
    return R + 12 + 5 * math.sin(5 * (d @ X)) * math.cos(4 * (d @ Z)) * smooth(130, 260, abs(d @ S) * R)


def put_(t, z, y=0.0):
    p, d, f, s = at_(t, z, 0)
    return d * (rise(d) + y), d, f, s


# a for the first team, b, c, and . for pale
VIEWS = {
"sea": ("........", "..c.....", "..cc....", "..ccc...", ".bbbb...", "aabbaaaa", "a.aaa.aa", "aaaaaaaa"),
"night": ("aaaaaaaa", "a.aaacca", "aaaaacaa", "aaa.acaa", "a.aaacca", "aaaaaaaa", "aabaa.aa", "abbbabba"),
"hill": ("........", "...c....", "..ccc...", "..cbc...", ".cbbbc..", ".bbbbbc.", "bbbbbbbc", "bbabbbbb"),
"sun": ("c..c..c.", ".cc.cc..", ".cccccc.", "cccccccc", ".cccccc.", "aaacaaaa", "aaaccaaa", "bbbbbbbb"),
"wood": ("..b...b.", ".bbb.bbb", ".bbbbbbb", "bbbbbbbb", ".bbb.bbb", "..c...c.", "..c...c.", "aaaaaaaa"),
"whale": ("aaaaaaaa", "aa..aaaa", "a....aa.", "ab....a.", "a.......", "aa.....a", "aaaaaaaa", "abaabaab"),
"train": ("........", ".bbbbbb.", ".b.b.bcc", ".bbbbbcc", ".bbbbbcc", "a.a..a.a", "cccccccc", "b.b.b.b."),
"rain": ("aaaaaaaa", "aaa.aaaa", ".a..a.a.", ".....a..", "a..a....", "..bbb..a", ".bbbbb..", "...c...."),
"fire": ("aaaaaaaa", "aaacaaaa", "aaccaaca", "acccaacc", "accbccca", "acbbbcca", "ccbbbbcc", "bbbbbbbb"),
"moon": ("aaaaaaaa", "aa.....a", "a...b...", "a.b.....", "a.....b.", "a..bb...", "aa.....a", "aaaaaaaa")}


def house(w, t, side, view, hue, roof, tall=7):
    """there is one very big window"""
    c, d, f, s = put_(t, 148 * side)
    n = -s * side
    g = np.cross(d, n)
    P = 19.5
    team = {"a": A, "b": B, "c": C, ".": W.BLUE}
    for i in range(8):
        for j in range(8):
            w.part = "view"
            u, y = P * (i - 3.5), 96 + P * (7 - j)
            w.plate(c + g * u + d * y - n * 14, n, d, (P * 0.95, 11 + 5 * (VIEWS[view][j][i] != "."), P * 0.95), team[VIEWS[view][j][i]])
    w.part = "frame"
    for e in (-1, 1):
        for h in range(4):
            w.plate(c + g * 87 * e + d * (105 + 40 * h), n, d, (15, 27, 39), W.BLUE)
        for k in range(4):
            w.plate(c + g * 41 * (k - 1.5) + d * (164 + 87 * e), n, g, (15, 27 + 14 * (e < 0), 40), W.BLUE)
    for i in range(-3, 4):                                        # and a wall round it
        for h in range(tall):
            y = 22 + 42 * h
            if abs(i) < 3 and 1 <= h <= 5 or i == -2 and h < 2:
                continue
            w.part = "wall"
            w.plate(c + g * 37 * i + d * y - n * 8, n, d, (36, 17, 41), hue if (i * 2 + h) % 7 else W.BLUE)
    w.part = "door"
    w.plate(c - g * 74 + d * 32, n, d, (32, 13, 60), roof)
    for i in range(6):
        w.part = "roof"
        w.plate(c + g * 45 * (i - 2.5) + d * (42 * tall + 26) - n * 26, W.unit(d + n * 0.8), W.unit(n - d * 0.8), (44, 13, 78), roof)
    for i in range(-3, 4, 2):
        w.part = "back"
        for h in range(0, tall, 2):
            w.plate(c + g * 37 * i + d * (42 + 42 * h) - n * 74, n, d, (72, 13, 82), hue)


def street(w):
    names = list(VIEWS)
    k = 0
    for i in range(5):
        for side in (-1, 1):
            t = -1.04 + 0.52 * i
            house(w, t, side, names[(k * 7 + 3) % 10], (C, B, B, C, C, B, B, C, C, B)[k], (B, C, A, B, A, C, C, A, B, A)[k], 7)
            k += 1
    for i in range(40):                                           # it is on the ground as well
        c, d, f, s = put_(-1.32 + 0.068 * i, 0, 4)
        for j in (-1, 1):
            w.part = "road"
            w.plate(c + s * 26 * j, d, f, (50, 8, 0.068 * R * 1.05), A if (i + j) % 5 else W.BLUE)
        if i % 2:
            w.part = "dash"
            w.plate(c + d * 8, d, f, (6, 7, 26), C)


def glazier(w):
    """with a railway station under one arm"""
    c, d, f, s = put_(0.26, 66)
    v = W.unit(d * 1.0 + s * 0.16)
    for h in range(11):
        w.part = "ladder"
        for e in (-1, 1):
            w.plate(c + f * 17 * e + v * (16 + 27 * h), s, v, (8, 8, 26), C)
        w.plate(c + v * (26 + 27 * h), v, f, (8, 8, 28), W.BLUE)
    p = c + v * 176 - s * 24
    w.part = "man"
    person(w, p, d, s, B, C, (0.2, 1.3), 1.15)
    q = p + d * 62 - f * 96 - s * 10                              # and it is on time
    P = 15
    for i in range(8):
        for j in range(8):
            w.part = "pane"
            ch = VIEWS["train"][j][i]
            w.plate(q + f * P * (i - 3.5) + d * P * (3.5 - j), -s, d, (P * 0.95, 9, P * 0.95), {"a": A, "b": B, "c": C, ".": W.BLUE}[ch])
    for k in range(9):                                            # it will have to be next Tuesday
        c, d, f, s = put_(-0.9 + 0.24 * k, 88 * (-1) ** k * 0.8)
        if k == 5:
            continue
        w.part = "folk"
        person(w, c, d, -s * (-1) ** k, (A, C, B)[k % 3], (W.BLUE, B, C)[k % 3], ((2.5, 0.4), (0.5, 0.5), (1.6, 0.5))[k % 3], 0.72)
        if k % 3 == 0:
            w.part = "pane"
            g = np.cross(d, s)
            for i in range(9):
                u, y = i % 3 - 1, i // 3
                w.plate(c + g * 62 + s * 22 * u + d * (26 + 22 * y), g, d, (21, 8, 21), (W.BLUE, A, C, B)[(i * 5 + k) % 4])


def rest(w):
    def clear(d, x, z):
        t, y = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        return -1.45 < t < 1.5 and abs(y) < 290

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 3 == 0:                                            # some are still leaning about
            P = 15
            v = W.unit(d + f * 0.4)
            view = VIEWS[list(VIEWS)[k // 3 % 10]]
            s = np.cross(d, f)
            for i in range(6):
                for j in range(6):
                    w.part = "pane"
                    w.plate(c + s * P * (i - 2.5) + v * P * (6 - j), W.unit(np.cross(s, v)), v, (P * 0.95, 9, P * 0.95), {"a": A, "b": B, "c": C, ".": W.BLUE}[view[j + 1][i + 1]])
        elif k % 3 == 1:
            hs(w, c + d * 3, d, f, (C, W.BLUE, B)[k // 3 % 3], (B, C, C)[k // 3 % 3], 1 + k % 2, 0.97, A)
        else:
            w.part = "tree"
            for h, r in ((0, 20), (1, 25), (2, 15)):
                hoop(w, c + d * (32 + 19 * h), d, f, r, 7, 21, 8, (A, A, W.BLUE), tilt=(h - 1) * 0.6)
            w.plate(c + d * 12, f, d, (9, 9, 22), C)
    spread(w, 180, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        if abs(z) < 54 and -1.36 < t < 1.42:
            return None
        return ("land", (A if (i + 2 * h) % 4 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A, W.BLUE, C, B)[(int((lat + 2) * 3) + int((q + 4) * 2)) % 4], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    street(w)
    glazier(w)
    rest(w)
    core(w)
    air.fill(w, "house", "washing", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="cloud")
    land.first(w, "dash", "pane", "man", "ladder", "view", "frame", "door", "folk", "wall", "roof", "back", "window", "house", "tree", "road", "land", "core", "core")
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
    "whole": look(F * 620 + UP * 880 + S * 420, UP * 480, 104, UP),
    "down": look(at_(-1.1, 0, 120)[0], at_(-0.2, 0, 130)[0], 108, at_(-0.7)[1]),
    "ladder": look(at_(0.05, -70, 210)[0], at_(0.3, 90, 180)[0], 108, at_(0.2)[1]),
    "side": look(at_(0.0, 60, 150)[0], at_(-0.1, -150, 150)[0], 112, at_(0.0)[1]),
    "back": look(at_(1.2, 10, 190)[0], at_(0.3, 0, 120)[0], 108, at_(0.8)[1]),
    "over": look(at_(0.7, -330, 400)[0], at_(0.1, 60, 130)[0], 106, at_(0.4)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Bunting", "cytoplasm": ("Workbench", "clumps"), "sky": "Window"}
FLORA = [
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Earwig", "Time", 4), ("Dachshund", "Space", 4), ("Greyhound", "Charge", 4), ("Corgi", "Mass", 4), ("Fregata", "Charge", 4))]
HIVES = []
