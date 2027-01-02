"""The end of the sky being held up by people who would like to swap arms.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "skyholders"
SEED = 4847
NAME = "Can Somebody Do My Nose"
DESCRIPTION = "Somebody has to hold it up at the edge. There are forty of them and they have got their arms up. Can somebody do my nose, says the one by the sea. They are going to put it down for one minute, all together, on three."
ORIGIN = {
    "maker": "forty people, taking turns",
    "today": "the edge of the sky",
    "needs": "somebody to do its nose",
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


def orb(w, c, u, f, r, hues, part="orb", rows=0, tile=38):
    """round, and not very heavy"""
    n = rows or max(5, int(round(math.pi * r / tile)))
    for i in range(n):
        a = -1.40 + 2.80 * i / (n - 1)
        rr = r * math.cos(a)
        w.part = part
        hoop(w, c + u * r * math.sin(a), u, f, max(11, rr), max(5, round(math.tau * rr / tile)), 2.8 * r / (n - 1) * 0.94, 13, hues[i % len(hues)], tilt=-a * 0.94)



def tube(w, pts, r, hue, part, tile=36):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        v = W.unit(b - a)
        L = float(np.linalg.norm(b - a))
        n = max(1, round(L / 42))
        for m in range(n):
            w.part = part
            hoop(w, a + v * L * (m + 0.5) / n, v, S if abs(v @ S) < 0.9 else F, r, max(6, round(math.tau * r / tile)), L / n * 0.96, 13, hue if m % 2 else hue[:1], tilt=0, off=m % 2)


def rise(d):
    return R + 16 + 10 * math.sin(7 * float(d @ F) + 4 * float(d @ S))


HANDS = [(0.0, 0.0)]
for k_ in range(6):
    HANDS.append((0.62, math.tau * (k_ + 0.5) / 6))
for k_ in range(11):
    HANDS.append((1.24, math.tau * k_ / 11))


def at2(a, b):
    """a from the top, b round it"""
    d = UP * math.cos(a) + (F * math.cos(b) + S * math.sin(b)) * math.sin(a)
    f = (F * math.cos(b) + S * math.sin(b)) * math.cos(a) - UP * math.sin(a)
    return d, W.unit(f), np.cross(d, W.unit(f))


HELD = [at2(*h)[0] for h in HANDS]


def sky(d):
    """it hangs down where there is nobody under it"""
    q = min(math.acos(max(-1.0, min(1.0, float(d @ h)))) for h in HELD)
    return 838 - 62 * smooth(0.05, 0.36, q)


def giant(w, d, f, k, hue, hat, look):
    """arms up, all the way to the sky"""
    s = np.cross(d, f)
    b = d * (rise(d) + 4)
    top = sky(d) - 30
    for e in (-1, 1):
        for h in range(2):
            w.part = "holder"
            w.plate(b + s * 24 * e + d * (24 + 45 * h), f, d, (33, 34, 44), B if hue != B else A)
        w.plate(b + s * 24 * e + f * 9 + d * 5, d, f, (34, 14, 58), W.BLUE)
    for h in range(3):
        w.part = "holder"
        hoop(w, b + d * (112 + 38 * h), d, f, 43 + 4 * h, 8, 37, 13, (hue, hue, W.BLUE), tilt=0, off=h % 2)
    hd = b + d * 246
    orb(w, hd, d, f, 35, ((W.BLUE,), (hat, W.BLUE)), "holder", 5, 24)
    for e in (-1, 1):
        w.part = "face"
        w.plate(hd + f * 38 + s * 13 * e + d * 6, f, d, (9, 9, 13), B)
    w.plate(hd + f * 39 - d * 12, f, s, (7, 9, 22 if look else 13), B)
    if look:                                                      # it itches
        w.plate(hd + f * 44 - d * 1, f, d, (15, 13, 18), C)
    for m in range(2):
        w.part = "holder"
        hoop(w, hd + d * (32 + 13 * m), d, f, 31 - 13 * m, 7, 14, 11, (hat,), tilt=0.4)
    for e in (-1, 1):
        a = b + d * 196 + s * 48 * e
        z = d * top + s * 74 * e
        tube(w, [a, a * 0.5 + z * 0.5 + s * 24 * e, z], 15, (hue, W.BLUE), "arm", 17)
        w.part = "hand"
        w.plate(z + d * 12, d, s, (37, 10, 44), W.BLUE)


def rest(w):
    k = 0
    for h in range(26):                                           # the end of the sky
        a = 0.058 * (h + 0.5)
        n = max(5, round(math.tau * 830 * math.sin(a) / 51))
        for i in range(n):
            b = math.tau * (i + 0.5 * (h % 2)) / n
            d, f, s = at2(a, b)
            r = sky(d)
            d1, d2 = at2(a + 0.02, b)[0], at2(a, b + 0.02)[0]
            u = W.unit(d1 * sky(d1) - d * r)
            v = W.unit(d2 * sky(d2) - d * r)
            o = np.cross(u, v)
            hem = h >= 24
            w.part = "sky"
            w.plate(d * r, o, u, (math.tau * 830 * math.sin(a) / n * 0.96, 11, 47), (C if i % 2 else W.BLUE) if hem else (B if (7 * h + 3 * i) % 11 else W.BLUE))
            k += 1
            if (h * 17 + i * 7) % 23 == 0 and not hem:            # what is on it
                for m in range(3):
                    g = math.pi * m / 3 + k
                    w.part = "star"
                    w.plate(d * (r - 19 - 5 * m), d, f * math.cos(g) + s * math.sin(g), (8, 6, 38), C)
    for i in range(34):                                           # a fringe
        b = math.tau * i / 34
        d, f, s = at2(1.52, b)
        for m in range(2):
            w.part = "sky"
            w.plate(d * (sky(d) - 6) + f * (18 + 34 * m) - d * 16 * m, W.unit(d + f * 0.4), W.unit(f - d * 0.4), (30 - 12 * m, 8, 33), A if (i + m) % 2 else W.BLUE)
    for i, (a, b) in enumerate(HANDS):
        d, f, s = at2(a, b)
        g = W.unit(s * (0.6 if i % 2 else -0.6) + f * (1 if a > 1 else -1)) if a > 0 else F
        giant(w, d, g, 1, (A, C)[i % 2], (C, A)[i % 2] if i % 3 else B, i % 3 == 0)
    for i in range(7):                                            # somebody has brought some steps
        a, b = (0.31, 0.95)[i % 2], 0.9 * i
        d, f, s = at2(a, b)
        p = d * (rise(d) + 3)
        for h in range(6):
            for e in (-1, 1):
                w.part = "steps"
                w.plate(p + s * 22 * e + d * (22 + 40 * h) + f * (3 * h), f, d, (9, 9, 39), C)
            w.plate(p + d * (22 + 40 * h) + f * (3 * h), d, s, (26, 7, 38), W.BLUE)
        w.part = "folk"
        person(w, p + d * 244 + f * 14, d, W.unit(s + f * 0.3), (B, A)[i % 2], (C, W.BLUE)[i % 2], (2.8, 1.4), 0.86)

    def clear(d, x, z):
        return any(float(d @ h) > math.cos(0.17) for h in HELD)

    def put(k, d, x, z):
        f = turned(d, UP + S * 0.4 * (-1) ** k)
        s = np.cross(d, f)
        c = d * rise(d)
        if k % 5 == 0:                                            # the next lot are having their tea
            w.part = "folk"
            person(w, c + f * 34, d, -f, (C, B)[k % 2], (A, C)[k % 2], (1.5, 0.4), 0.95)
            person(w, c - f * 34, d, f, (B, A)[k % 2], (C, B)[k % 2], (0.4, 1.5), 0.95)
            for h in range(2):
                w.part = "tea"
                hoop(w, c + d * (12 + 22 * h), d, f, 13 + 3 * h, 7, 21, 8, (C, W.BLUE), tilt=-0.1)
        elif k % 5 in (1, 3):
            hs(w, c + d * 2, d, f, (A, W.BLUE)[k % 2], (B, C)[k % 2], 1 + k % 2, 0.95, C if k % 2 == 0 else A)
        else:
            for h, r in ((0, 36), (1, 29), (2, 17)):
                w.part = "tree"
                hoop(w, c + d * (40 + 31 * h), d, f, r, 8 - h, 33, 11, (A, A, W.BLUE), tilt=0.5, off=h % 2)
            w.part = "tree"
            w.plate(c + d * 14, f, d, (12, 12, 27), W.BLUE)
    spread(w, 132, clear, put)
    ground(w, rise, 54, lambda d, i, h: ("land", ((A if (h // 3) % 2 else (C if d @ UP < 0.5 else A)) if (i + 2 * h) % 5 else W.BLUE), (i + h) % 2 == 0, 0), S)


def core(w):
    ball(w, 32, 12, lambda lat, q: ((A if int((lat + 1.6) * 5) % 2 else C) if int(q * 5) % 4 else W.BLUE, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rest(w)
    core(w)
    air.fill(w, "ladder", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="star")
    land.first(w, "face", "hand", "arm", "holder", "folk", "steps", "star", "sky", "tea", "window", "door", "house", "roof", "tree", "land", "core", "core")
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
    "whole": look(at_(1.5, 420, 640)[0], at_(0.3, 0, 200)[0], 104, at_(1.0)[1]),
    "under": look(at_(0.92, 120, 170)[0], at_(0.1, 0, 230)[0], 110, at_(0.5)[1]),
    "nose": look(at_(0.33, 60, 190)[0], at_(0.0, 0, 200)[0], 104, at_(0.1)[1]),
    "edge": look(at_(1.72, 150, 120)[0], at_(1.2, 0, 250)[0], 108, at_(1.4)[1]),
    "steps": look(at_(-0.75, 160, 260)[0], at_(-0.35, 20, 190)[0], 108, at_(-0.5)[1]),
    "bare": look(at_(3.4, 200, 480)[0], at_(2.3, 0, 200)[0], 106, at_(2.8)[1]),
}
PARTS = {"nucleus": "Peel", "membrane": "Stitches", "cytoplasm": ("Midnight", "layers"), "sky": "Coal"}
FLORA = [
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "Birch", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Flyingfish", "Charge", 5), ("Murex", "Space", 4), ("SlipperLobster", "Mass", 4), ("Albatross", "Space", 2), ("SeaDragon", "Time", 4))]
HIVES = []
