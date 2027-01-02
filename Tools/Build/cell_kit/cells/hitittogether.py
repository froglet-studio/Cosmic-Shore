"""Twenty blacksmiths in a ring in a dark shed by the harbour, hitting one white-hot anchor as big as a house.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "hitittogether"
SEED = 4493
NAME = "If You Are Late You Hit Somebody's Hammer"
DESCRIPTION = "It is too big for a machine, so it is being done by twenty people and a song. It came out of the fire on a chain, so bright that nobody can look at it, and they have about four minutes. They stand all the way round. The hammers go up one after another, like people in a wave, and they come down one after another, and it sounds like a very large clock that is in a hurry. If you are early you hit nothing. If you are late you hit somebody's hammer. When it goes red they stop and it goes back in the fire, and there is a boy whose whole job is the beer."
ORIGIN = {
    "maker": "twenty people and a song",
    "today": "coal, a chain and about four minutes",
    "needs": "a boy whose whole job is the beer",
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


def rise(d):
    return table(d, 470, 1.0)


def anchor(w):
    """it came out of the fire on a chain"""
    w.part = "anvil"
    for x in (-128, 0, 128):
        for z in (-1, 1):
            w.plate(G(x, 22, 26 * z), UP, F, (48, 42, 62), W.BLUE)
    w.part = "anchor"
    H = 62.0
    for m in range(9):                                            # the shank
        x = -178 + 41 * m
        w.plate(G(x, H, 0), UP, F, (40 - 1.2 * m, 34, 39), C)
    for g in (-1, 1):                                             # the arms
        for m in range(6):
            a = 0.14 + 0.19 * m
            x, z = -190 + 190 * (1 - math.cos(a)) - 6, 190 * math.sin(a)
            v = W.unit(F * math.sin(a) + S * g * math.cos(a))
            w.plate(G(x, H, z * g), UP, v, (42 - 3 * m, 33 - 2 * m, 37), C)
        a = 1.24
        c = G(-190 + 190 * (1 - math.cos(a)), H, 190 * math.sin(a) * g)
        v = W.unit(F * math.sin(a) + S * g * math.cos(a))
        n = np.cross(UP, v)
        for e in (-1, 1):
            w.plate(c + n * 22 * e - v * 8, UP, W.unit(v + n * e * -0.5), (40, 26, 62), C)
        w.plate(c + v * 34, UP, v, (24, 24, 40), C)
    for m in range(6):                                            # the bar across, and the ring
        w.plate(G(146, H + 30, 44 * (m - 2.5)), UP, S, (24, 24, 42), W.BLUE if m in (0, 5) else C)
    hoop(w, G(214, H + 6, 0), W.unit(UP + F * 0.2), F, 37, 11, 15, 14, (C,))
    w.part = "spark"
    for m in range(70):
        a = 2.39996 * m
        r = 60 + 2.3 * m
        x, z = 0.85 * r * math.cos(a), r * math.sin(a)
        y = 92 + 60 * abs(math.sin(1.7 * m)) + 0.5 * m
        v = W.unit(F * math.cos(a) + S * math.sin(a) + UP * 0.8)
        w.plate(G(x, y, z), W.unit(np.cross(v, UP)), v, (5, 5, 17), C)


def ring(w):
    n = 0
    for m in range(20):                                           # they stand all the way round
        a = math.tau * (m + 0.5) / 20
        x, z = 268 * math.cos(a), 236 * math.sin(a)
        c = G(x, 3, z)
        f = W.unit(G(x * 0.35, 0, 0) - G(x, 0, z))
        ph = (m % 5) / 5                                          # one after another, like people in a wave
        up = 2.75 - 1.75 * ph
        k = 1.35
        person(w, c, W.unit(UP + f * (0.30 * ph - 0.08)), f, (A, B, A, W.BLUE)[m % 4], (B, W.BLUE, A)[m % 3], (up, up), k)
        s = np.cross(UP, f)
        q = 1.5 - 2.0 * ph                                        # how high the hammer is
        v = W.unit(f * math.cos(q) + UP * math.sin(q))
        p = c + UP * (100 + 34 * (1 - ph)) + f * 24
        w.part = "handle"
        for i in range(3):
            stick(w, p + v * 40 * i, p + v * (40 * i + 38), 7, 7, W.BLUE)
        w.part = "hammer"
        w.plate(p + v * 126, v, W.unit(np.cross(s, v)), (26, 26, 50), B)
    person(w, G(372, 3, -150), UP, W.unit(-F + S * 0.5), W.BLUE, C, (1.5, 1.5), 1.0)       # his whole job
    w.part = "beer"
    w.plate(G(346, 74, -138), UP, S, (30, 5, 52), C)
    for i in range(3):
        hoop(w, G(346, 88, -154 + 16 * i), UP, F, 6, 6, 18, 4, (A,))


def fire(w):
    c = G(-396, 0, 0)
    w.part = "furnace"
    for m in range(9):
        a = math.pi * (m + 0.5) / 9
        for i in range(3):
            r = 104 + 0 * i
            v = S * math.cos(a) + UP * math.sin(a) * 1.35
            w.plate(c + F * (34 - 44 * i) + v * r, W.unit(S * math.cos(a) * 1.35 + UP * math.sin(a)), W.unit(-S * math.sin(a) + UP * 1.35 * math.cos(a)), (42, 20, 42), B if (m + i) % 3 else W.BLUE)
    w.part = "coal"
    for m in range(4):
        for i in range(5):
            w.plate(c + F * (24 - 34 * m) + S * 34 * (i - 2) + UP * 16, UP, F, (31, 22, 31), C if (m + i) % 4 else B)
    w.part = "flame"
    for m in range(7):
        x, z = 10 - 22 * (m % 3), 26 * (m - 3)
        hh = 34 + 20 * ((m * 3) % 4)
        w.plate(c + F * x + S * z + UP * (30 + hh / 2), F, W.unit(UP + S * 0.1 * (-1) ** m), (18, 8, hh), C)
    w.part = "chimney"
    for m in range(9):
        hoop(w, c - F * 30 + UP * (168 + 46 * m), UP, F, 56 - 3 * m, 10, 44, 11, (B, B, W.BLUE), tilt=0.06, off=0.5 * (m % 2))


def shed(w):
    w.part = "post"
    for x in (-250, -84, 84, 250):
        for g in (-1, 1):
            for m in range(4):
                w.plate(G(x, 41 + 80 * m, 344 * g), F, UP, (22, 22, 77), W.BLUE if m % 2 else A)
    w.part = "truss"
    for x in (-250, -84, 84, 250):
        for g in (-1, 1):
            for m in range(4):
                a, b = G(x, 330 + 42 * m, (344 - 84 * m) * g), G(x, 330 + 42 * (m + 1), (344 - 84 * (m + 1)) * g)
                stick(w, a, b, 16, 12, A)
        for m in range(8):
            w.plate(G(x, 330, 84 * (m - 3.5)), UP, S, (12, 12, 81), A)
    w.part = "slate"
    for g in (-1, 1):
        for m in range(4):
            if m == 3:
                continue                                          # open along the top, for the smoke
            for i in range(8):
                if (i + 2 * m) % 7 == 3:
                    continue
                c = (G(0, 330 + 42 * m, (344 - 84 * m) * g) + G(0, 330 + 42 * (m + 1), (344 - 84 * (m + 1)) * g)) / 2
                w.plate(c + UP * 16 + F * 71 * (i - 3.5), W.unit(UP * 2 + S * g), F, (90, 9, 68), B)
    w.part = "chain"                                              # and it hangs from this
    for m in range(9):
        w.plate(G(214, 130 + 25 * m, 0), S if m % 2 else F, UP, (15, 7, 23), W.BLUE)
    w.plate(G(214, 366, 0), UP, F, (26, 26, 60), W.BLUE)
    w.part = "cold"                                               # these two are finished
    for g in (-1, 1):
        c = G(120, 0, 420 * g)
        for m in range(5):
            w.plate(c + UP * (30 + 36 * m) + S * 6 * g, F, UP, (17, 17, 34), A)
        for e in (-1, 1):
            for m in range(3):
                a = 0.3 + 0.42 * m
                w.plate(c + F * e * 76 * math.sin(a) + UP * (92 - 76 * math.cos(a)) + S * 6 * g, S, W.unit(F * e * math.cos(a) + UP * math.sin(a)), (16, 15, 30), A)
        w.plate(c + UP * 196 + S * 6 * g, UP, S, (13, 13, 66), A)


def city(w):
    def clear(d, x, z):
        return d @ UP > 0.62 or d @ F > 0.62

    def put(k, d, x, z):
        home(w, d, turned(d, UP), (W.BLUE, B, W.BLUE)[k % 3], (B, C, B)[k % 3], 1.25, 1 + k % 2, C)
    spread(w, 124, clear, put)
    w.part = "boat"
    for m in range(9):
        q, r = 0.75 * ((m % 3) - 1), 1.18 + 0.30 * (m // 3)
        d = W.unit(UP * math.cos(r) + (F * math.cos(q) + S * math.sin(q)) * math.sin(r))
        f = turned(d, UP if m % 2 else S)
        s = np.cross(d, f)
        c = d * (rise(d) + 8)
        for i in range(5):
            wd = (18, 34, 38, 34, 18)[i]
            w.plate(c + f * 26 * (i - 2) + d * 4, d, f, (wd, 9, 25), C)
            for g in (-1, 1):
                w.plate(c + f * 26 * (i - 2) + s * wd * 0.6 * g + d * 15, W.unit(s * g - d * 0.4), f, (22, 6, 25), B)
        w.plate(c + d * 78, f, d, (7, 7, 130), W.BLUE)
        for h in range(3):
            w.plate(c + d * (52 + 32 * h) - f * 22, s, d, (54 - 14 * h, 4, 30), C if h % 2 else W.BLUE)

    def paint(d, i, h):
        if d @ F > 0.70:
            return ("sea", A if (i + h) % 4 else W.BLUE, (i + h) % 3 == 0, 12)
        if d @ UP > 0.68:
            return ("yard", W.BLUE if (i + h) % 4 else B, False, 0)
        return ("land", C if (i + h) % 4 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (C, 0) if math.sin(3 * lat + 2 * q) > 0.2 else (W.BLUE, 0))


def build(w):
    ring(w)
    anchor(w)
    fire(w)
    shed(w)
    city(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    ring(w)
    anchor(w)
    fire(w)
    shed(w)
    city(w)
    core(w)
    air.fill(w, "anchor", "rope", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="star")
    land.first(w, "beer", "handle", "hammer", "hat", "arm", "man", "anchor", "spark", "chain", "flame", "coal", "furnace", "chimney", "anvil", "post", "truss", "slate", "cold", "boat", "window", "house", "wall", "roof", "yard", "sea", "land", "core", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 1130, UP * 640, 104, UP),
    "ring": look(G(330, 210, 120), G(-60, 60, -20), 104, UP),
    "low": look(G(120, 44, 160), G(-90, 120, -140), 110, UP),
    "fire": look(G(60, 210, 70), G(-400, 100, 0), 104, UP),
    "over": look(G(20, 310, 10), G(-20, 40, 0), 112, F),
    "far": look(-F * 760 + S * 460 + UP * 980, UP * 640, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Firestation", "cytoplasm": ("Lookup", "streams"), "sky": "Aurora"}
FLORA = [
    {"species": "DevilsClaw", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hoodia", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.32},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Heterocentrotus", "Space", 4), ("AngelShark", "Charge", 4), ("Cowfish", "Time", 4), ("Aurelia", "Mass", 4), ("Hammerhead", "Charge", 2))]
HIVES = []
