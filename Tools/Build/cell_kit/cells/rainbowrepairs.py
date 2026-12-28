"""A rainbow has come down across a farm and they are mending it by teatime.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "rainbowrepairs"
SEED = 4667
NAME = "Has Anybody Got Any More Yellow"
DESCRIPTION = "It is hollow and there were sheep in it already. The red has come away at the join and gone down the lane. Seven men have a pot each and one of them is new, and is indigo, and does not know which it is. They are holding it up with chairs. A woman wants the end of it out of her kitchen. You have to paint it while it is raining and it has to be sunny as well. There is a ladder against the green. Somebody has walked through it in his boots. Fly up the inside, over the men, and out where the red has gone."
ORIGIN = {
    "maker": "seven men, with a pot each",
    "today": "one rainbow, on a farm",
    "needs": "some more yellow",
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
    return R + 9 + 9 * math.sin(4 * (d @ X)) * math.cos(5 * (d @ Z))


T0, T1 = -1.95, 1.75
PIPE = 128.0
BANDS = ("red", "orange", "yellow", "green", "blue", "indigo", "violet")
HUES = {"red": C, "orange": C, "yellow": None, "green": A, "blue": A, "indigo": B, "violet": B}


def arch(t):
    """it has come down, and it did not come down straight"""
    y = 104 + 92 * smooth(0.5, -0.4, t) * smooth(-1.9, -1.1, t) + 300 * smooth(1.05, 1.75, t)
    z = 44 * math.sin(1.7 * t)
    return z, y


def fr(t):
    z, y = arch(t)
    z2, y2 = arch(t + 0.01)
    p, d, f, s = at_(t, z, y)
    v = W.unit(at_(t + 0.01, z2, y2)[0] - p)
    u = W.unit(d - v * (d @ v))
    return p, u, v, np.cross(u, v), d


def bow_(w):
    """you can get inside. There were sheep"""
    n = 62
    for i in range(n):
        t = T0 + (T1 - T0) * (i + 0.5) / n
        p, u, v, s, d = fr(t)
        L = float(np.linalg.norm(fr(t + 0.005)[0] - fr(t - 0.005)[0])) / 0.01 * (T1 - T0) / n
        for k, name in enumerate(BANDS):
            for g in range(2):
                a = math.pi * (0.10 + 0.80 * (2 * k + g + 0.5) / 14) - math.pi / 2
                a = a * 1.42
                o = u * math.cos(a) + s * math.sin(a)
                q = p + o * PIPE
                if q @ W.unit(q) < R + 22:
                    continue
                if name == "red" and -0.5 < t < 0.55:             # that has gone down the lane
                    continue
                if name == "green" and (i * 7 + g * 3) % 13 == 0:
                    continue
                hue = HUES[name]
                if hue is None:
                    hue = W.BLUE
                w.part = name
                w.plate(q, o, v, (PIPE * 0.1965 * 1.42 * 0.9, 9, L * 0.97), hue if (i + g) % 7 else W.BLUE)
        if i % 4 == 0:
            w.part = "hoop_"
            for h in range(12):
                a = -1.9 + 3.8 * (h + 0.5) / 12
                o = u * math.cos(a) + s * math.sin(a)
                if (p + o * 114) @ W.unit(p + o * 114) > R + 20:
                    w.plate(p + o * 114, o, np.cross(o, v), (13, 7, 34), W.BLUE)


def lane(w):
    """and it was the red one"""
    n = 26
    for i in range(n):
        t = -0.45 + 0.062 * i
        z = -205 - 60 * math.sin(1.9 * (t + 0.45)) - 26 * math.cos(3 * t)
        p, d, f, s = at_(t, z, 0)
        c = d * (rise(d) + 9 + 17 * abs(math.sin(1.4 * i)))
        w.part = "loose"
        for g in range(2):
            w.plate(c + s * (31 * g - 15), W.unit(d - f * 0.45 * math.cos(1.4 * i)), f, (29, 8, 33), C if (i + g) % 6 else W.BLUE)
    w.part = "man"
    for i in range(3):                                            # come back here
        p, d, f, s = at_(1.22 - 0.13 * i, -262 + 14 * i, 0)
        person(w, d * (rise(d) + 5), d, f, (A, B, W.BLUE)[i], (C, C, B)[i], (2.2, 1.4), 1.0)


def menders(w):
    n = 0
    for i in range(14):                                           # they are holding it up with chairs
        t = -1.0 + 0.19 * i
        e = (-1) ** i
        z, y = arch(t)
        p, d, f, s = at_(t, z + 148 * e, 0)
        if t > 1.1:
            continue
        c = d * (rise(d) + 4)
        w.part = "chair"
        w.plate(c + d * 34, d, f, (36, 7, 36), W.BLUE)
        w.plate(c + d * 58 + s * 16 * e, s, d, (36, 7, 42), C if i % 2 else B)
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + d * 16 + f * 13 * a + s * 13 * b, f, d, (6, 6, 30), W.BLUE)
    for i in range(7):                                            # one of these does not know which he is
        t = -1.45 + 0.42 * i
        z, y = arch(t)
        e = (-1) ** i
        p, d, f, s = at_(t + 0.06, z + 212 * e, 0)
        c = d * (rise(d) + 4)
        w.part = "man"
        person(w, c, d, -s * e, W.BLUE, (C, C, W.BLUE, A, A, B, B)[i], (2.5, 1.0), 1.15)
        w.part = "pot"
        q = c + s * 40 * e + d * 16
        hoop(w, q, d, f, 19, 7, 31, 7, ((C, C, W.BLUE, A, A, B, B)[i], W.BLUE), tilt=-0.2)
        w.plate(q + d * 14, d, f, (22, 5, 22), (C, C, W.BLUE, A, A, B, B)[i])
        w.part = "ladder"                                         # and that one is against the green
        a, b = c - s * 22 * e + f * 58, at_(t + 0.16, z + 116 * e, y + 92)[0]
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        for g in (-1, 1):
            for h in range(5):
                w.plate(a + (b - a) * (h + 0.5) / 5 + f * 17 * g, f, v, (7, 8, L / 5 * 0.95), C)
        for h in range(int(L / 27)):
            w.plate(a + v * (27 * h + 14), np.cross(v, f), f, (7, 7, 27), W.BLUE)
    for i in range(13):                                           # there were sheep in it already
        t = -1.75 + 0.2 * i
        p, u, v, s, d = fr(t)
        d = W.unit(p + s * 44 * math.sin(2.4 * i))
        c = d * (rise(d) + 4)
        f = turned(d, v * (-1) ** i + s * 0.6)
        r = np.cross(d, f)
        w.part = "sheep"
        w.plate(c + d * 30, d, f, (30, 28, 42), W.BLUE)
        w.plate(c + d * 40 + f * 27, d, f, (16, 18, 18), B)
        for a in (-1, 1):
            for b in (-1, 1):
                w.plate(c + d * 8 + f * 13 * a + r * 9 * b, f, d, (6, 6, 15), B)


def rest(w):
    d0 = at_(-2.05, arch(-1.95)[0], 0)[1]                         # she wants the end of it out of here
    hs(w, d0 * (rise(d0) + 4), d0, at_(-2.05)[2] * -1, W.BLUE, B, 2, 2.2)

    def clear(d, x, z):
        t = math.atan2(d @ F, d @ UP)
        return -2.35 < t < 1.7 and abs(z) < 285 or d @ d0 > 0.93

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.2)
        c = d * rise(d)
        if k % 4 == 0:
            hs(w, c + d * 3, d, f, (W.BLUE, B, A)[k // 4 % 3], C, 1, 1.0)
        elif k % 4 == 1:
            w.part = "stook"
            hoop(w, c + d * 21, d, f, 27, 8, 22, 42, (C, C, W.BLUE), tilt=0.4)
            hoop(w, c + d * 52, d, f, 14, 7, 17, 25, (C,), tilt=0.7)
        else:
            w.part = "tree"
            w.plate(c + d * 14, f, d, (10, 10, 26), C)
            for h, r in ((0, 24), (1, 31), (2, 19)):
                hoop(w, c + d * (38 + 23 * h), d, f, r, 7, 25, 8, (A, B, W.BLUE), tilt=(h - 1) * 0.6)
    spread(w, 130, clear, put)

    def paint(d, i, h):
        t, z = math.atan2(d @ F, d @ UP), math.asin(max(-1.0, min(1.0, d @ S))) * R
        k = int((z + 700) / 150) + 2 * int((t + 4) / 0.5)
        return ("field", (A, C, B, W.BLUE, B)[k % 5], (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((C, C, W.BLUE, A, A, B, B)[int((lat + 1.571) / 3.1416 * 6.99)], 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    menders(w)
    bow_(w)
    lane(w)
    rest(w)
    core(w)
    air.fill(w, "ladder", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="bucket")
    land.first(w, "sheep", "man", "pot", "ladder", "chair", "hoop_", "red", "orange", "yellow", "green", "blue", "indigo", "violet", "loose", "window", "door", "house", "roof", "stook", "tree", "field", "core", "core")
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
    "whole": look(S * 940 + UP * 660 - F * 260, UP * 400, 104, UP),
    "inside": look(at_(-1.7, arch(-1.7)[0], arch(-1.7)[1] + 26)[0], at_(-0.9, arch(-0.9)[0], arch(-0.9)[1] + 40)[0], 108, at_(-1.3)[1]),
    "gone": look(at_(-0.35, -330, 260)[0], at_(0.2, 0, 150)[0], 104, at_(0)[1]),
    "lane": look(at_(-0.3, -240, 120)[0], at_(0.6, -260, 30)[0], 106, at_(0.2)[1]),
    "up": look(at_(0.75, arch(0.75)[0], 150)[0], at_(1.5, arch(1.5)[0], arch(1.5)[1] + 20)[0], 106, at_(1.1)[1]),
    "kitchen": look(at_(-1.5, 260, 250)[0], at_(-2.05, 0, 110)[0], 104, at_(-1.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Lampions", "cytoplasm": ("Puddle", "clumps"), "sky": "Lattice"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hops", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Space", 4), ("Meleagris", "Mass", 4), ("Bactrianus", "Charge", 2), ("Hydrochoerus", "Time", 4), ("Sagittarius", "Time", 4))]
HIVES = []
