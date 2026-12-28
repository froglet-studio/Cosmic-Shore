"""The scenery being changed between the day and the night, by stage hands in soft shoes.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "changedtwiceaday"
SEED = 4624
NAME = "Mind Your Heads, Evening Coming In"
DESCRIPTION = "It is all on ropes. The hills go up, and the other hills come down, and those are just the same but in blue. You have got four minutes. There are two men on the sun, and it squeaks, so they do it behind a cloud. The birds are taken off in a basket and they put on the owl. Somebody always leaves one sheep. The people who live there have seen it so many times that they do not look up, and they say it gets dark early. Fly up between the flat hills, over the beams, and along to the men on the ropes."
ORIGIN = {
    "maker": "stage hands in soft shoes",
    "today": "two lots of hills, and four minutes",
    "needs": "some oil for the sun",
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
    return table(d, 470, 1.1)


def profile(k, z):
    """what the top of the hills is like on flat number k"""
    return 66 + 40 * math.sin(0.011 * z * (1 + 0.13 * k) + 1.9 * k) + 24 * math.sin(0.027 * z + 2.6 * k)


#   where each of them hangs, how high up it has got, and whether it is a day one
FLATS = [(-290, 236, True), (-216, 20, False), (-128, 292, True), (-40, 84, False), (52, 250, True), (140, 6, False), (232, 306, True), (310, 130, False)]
BEAM = 470


def flats(w):
    for k, (x, up, day) in enumerate(FLATS):
        w.part = "dayhill" if day else "nighthill"
        for i in range(14):
            z = -273 + 42 * i
            top = profile(k // 2, z)                              # and those are just the same, but in blue
            m = max(1, int(top / 40))
            for h in range(m):
                hue = ((C, A, A, W.BLUE)[min(3, h + (i + k) % 2)] if day else (B, B, W.BLUE, B)[(h + i) % 4])
                a = W.unit(UP + S * 0.4 * (profile(k // 2, z + 8) - profile(k // 2, z - 8)) / 16 * 0) if h < m - 1 else UP
                w.plate(G(x, up + top * (h + 0.5) / m, z), F, a, (40, 8, top / m * 0.95), hue)
        w.part = "batten"
        for i in range(7):
            w.plate(G(x + 9, up + 13, -252 + 84 * i), F, S, (9, 7, 80), C)
        w.part = "rope"
        for z in (-231, 0 + 21, 231):
            t = up + profile(k // 2, z)
            n = max(1, int((BEAM - t) / 48))
            for h in range(n):
                w.plate(G(x, t + (BEAM - t) * (h + 0.5) / n, z), F, UP, (5, 5, (BEAM - t) / n * 0.92), W.BLUE)


def loft(w):
    w.part = "beam"
    for x, up, day in FLATS:
        for i in range(16):
            w.plate(G(x, BEAM + 12, -375 + 50 * i), UP, S, (17, 15, 48), B if i % 4 else C)
    for e in (-1, 1):
        for i in range(15):
            w.plate(G(-350 + 50 * i, BEAM + 30, 340 * e), UP, F, (19, 15, 48), B if i % 4 else W.BLUE)
    w.part = "post"
    for e in (-1, 1):
        for x in (-350, -115, 115, 350):
            for h in range(11):
                w.plate(G(x, 22 + 42 * h, 340 * e), F, UP, (17, 17, 41), C if h % 3 else W.BLUE)
    w.part = "walk"                                               # they go up there in their socks
    for e in (-1, 1):
        for i in range(14):
            w.plate(G(-325 + 50 * i, 232, 366 * e), UP, F, (38, 7, 47), W.BLUE if i % 2 else C)
            w.plate(G(-325 + 50 * i, 262, 386 * e), S, F, (6, 6, 47), C)


def hands(w):
    n = 0
    for k, (x, up, day) in enumerate(FLATS):                      # it is all on ropes
        e = 1 if k % 2 else -1
        w.part = "hand"
        for j in range(2):
            n += 1
            person(w, G(x + 30 * j - 15, 5, (336 + 46 * j) * e), W.unit(UP + S * e * 0.25), -S * e, B if n % 3 else W.BLUE, C if n % 2 else A, (2.7, 2.2), 0.95)
        w.part = "rope"
        for h in range(9):
            w.plate(G(x, 112 + 40 * h, 322 * e), F, UP, (5, 5, 38), W.BLUE if h % 3 else C)
        w.part = "weight"
        for h in range(3):
            w.plate(G(x - 26, 60 + (300 - up) * 0.6 + 21 * h, 320 * e), UP, F, (24, 18, 30), A if h % 2 else B)
    w.part = "sun"                                                # there are two men on the sun, and it squeaks
    c = G(-10, 372, -96)
    for a in (-1, 0, 1):
        hoop(w, c + UP * 26 * a, UP, F, 41 if a == 0 else 27, 11 if a == 0 else 8, 26, 10, (C,), tilt=0.7 * a)
    for j in range(11):
        a = math.tau * j / 11
        o = S * math.cos(a) + UP * math.sin(a)
        w.plate(c + o * 70, F, o, (13, 7, 30), C if j % 2 else W.BLUE)
    w.part = "hand"
    for e in (-1, 1):
        person(w, G(-10, BEAM + 24, -96 + 34 * e), W.unit(UP - S * e * 0.4), -S * e, A, C, (1.2, 1.2), 0.9)
    w.part = "cloud"                                              # so they do it behind this
    for i in range(3):
        for a in (-1, 0, 1):
            g = (30, 40, 28)[i]
            hoop(w, G(24, 336 + g * 0.55 * a, -150 + 56 * i), UP, F, g * (1 if a == 0 else 0.66), 8, g * 0.56, 7, (W.BLUE, W.BLUE, A), tilt=0.7 * a)
    w.part = "moon"                                               # and here comes the other one
    c = G(96, 330, 142)
    for i in range(9):
        a = 0.75 + 4.8 * i / 8
        o = S * math.cos(a) + UP * math.sin(a)
        wd = 26 * math.sin(math.pi * (i + 0.6) / 9.2) + 5
        w.plate(c + o * 46, F, np.cross(F, o), (wd, 11, 29), W.BLUE if i % 3 else A)
    for h in range(2):
        w.plate(c + UP * (76 + 34 * h), F, UP, (5, 5, 32), W.BLUE)


def left_(w):
    w.part = "sheep"                                              # somebody always leaves one
    c = G(98, 6, -62)
    f = W.unit(S + F * 0.4)
    q = np.cross(UP, f)
    for x in (-15, 5, 24):
        hoop(w, c + UP * 38 + f * x, f, UP, 20, 8, 19, 8, (W.BLUE,))
    w.plate(c + UP * 50 + f * 47, UP, f, (17, 20, 26), B)
    for x in (-14, 22):
        for e in (-1, 1):
            w.plate(c + f * x + q * 10 * e + UP * 9, f, UP, (8, 8, 19), B)
    w.part = "basket"                                             # the birds are taken off in this
    c = G(-256, 8, 150)
    for h in range(3):
        hoop(w, c + UP * (12 + 21 * h), UP, F, 33 + 4 * h, 10, 21, 7, (C, B), off=0.5 * (h % 2), tilt=-0.15)
    for i in range(7):
        a = 2.4 * i
        o = F * math.cos(a) + S * math.sin(a)
        p = c + UP * (74 + 5 * (i % 3)) + o * 22
        w.plate(p, UP, o, (11, 11, 21), (C, A, W.BLUE)[i % 3])
        w.plate(p + o * 13 + UP * 7, UP, o, (8, 8, 9), W.BLUE)
    w.part = "owl"
    c = G(96, 372 - 90, 60)
    p = G(-40, 84 + profile(1, 60) + 4, 60)
    for h in range(3):
        hoop(w, p + UP * (10 + 17 * h), UP, F, (15, 17, 15)[h], 7, 17, 7, (B, W.BLUE))
    for e in (-1, 1):
        w.plate(p + UP * 45 + F * 18 + S * 7 * e, F, UP, (11, 6, 11), C)
        w.plate(p + UP * 63 + S * 10 * e, F, W.unit(UP + S * e * 0.4), (6, 6, 14), B)
    w.part = "local"                                              # they do not look up
    for i, (x, z) in enumerate(((-170, -150), (-90, 120), (4, -190), (10, 70), (186, 130), (188, -170), (270, 20))):
        q = 2.4 * i
        person(w, G(x, 5, z), UP, F * math.cos(q) + S * math.sin(q), (C, A, B)[i % 3], (B, C, W.BLUE)[i % 3], (0.5, 0.9), 0.75)

    def clear(d, x, z):
        return d @ UP > 0.52

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        day = d @ F < 0
        if k % 3 == 0:
            home(w, d, f, (W.BLUE, C)[k // 3 % 2] if day else (B, W.BLUE)[k // 3 % 2], C if (k // 3 % 2 == 0 or not day) else A, 1.05, 1 + k % 2, A if day else C)
            return
        c = d * rise(d)
        w.part = "tree"
        w.plate(c + d * 14, f, d, (10, 10, 26), C)
        for h, r in ((0, 24), (1, 32), (2, 20)):
            hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, A, W.BLUE) if day else (B, B, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 150, clear, put)

    def paint(d, i, h):
        if d @ UP > 0.7:
            return ("floor", (B if int((d @ S) / (d @ UP) * 13 + 40) % 2 else W.BLUE), False, 0)
        return ("land", ((C, A, W.BLUE, A) if d @ F < 0 else (B, W.BLUE, B, C))[(i // 2 + 2 * h) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C if int((lat + 2) * 5) % 2 else W.BLUE) if math.sin(q) > 0 else (B if int((lat + 2) * 5) % 2 else A), 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hands(w)
    left_(w)
    loft(w)
    flats(w)
    core(w)
    air.fill(w, "star", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="moon")
    land.first(w, "hand", "local", "owl", "basket", "sheep", "moon", "sun", "cloud", "weight", "rope", "batten", "post", "walk", "beam", "dayhill", "nighthill", "window", "door", "house", "roof", "tree", "floor", "land", "core", "core")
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
    "whole": look(F * 940 + S * 320 + UP * 880, UP * 660, 104, UP),
    "between": look(G(-172, 180, -240), G(-172, 230, 200), 108, UP),
    "under": look(G(372, 70, 40), G(-200, 250, -20), 106, UP),
    "sun": look(G(190, 420, 60), G(-10, 350, -96), 104, UP),
    "ropes": look(G(-400, 160, 290), G(100, 190, 330), 104, UP),
    "far": look(-F * 940 + S * 420 + UP * 860, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Itwasonlydamp", "cytoplasm": ("Confetti", "streams"), "sky": "Twilight"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vulture", "Time", 2), ("Stegosaur", "Mass", 2), ("Fox", "Time", 2), ("Kentrosaurus", "Charge", 2), ("Pachycephalosaurus", "Space", 2))]
HIVES = []
