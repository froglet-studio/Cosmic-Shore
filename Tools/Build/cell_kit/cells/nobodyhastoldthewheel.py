"""A water wheel as high as a church tower, painted red, on the side of a wet green hill, going round for a mine that has shut.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nobodyhastoldthewheel"
SEED = 4342
NAME = "Nobody Has Told the Wheel"
DESCRIPTION = "It is for getting the water out of the mine. The stream comes in at the top, and there are a hundred and sixty-eight buckets, and it turns round twice in a minute like somebody very large thinking something over. Then a long wooden rod goes off along the hill on arches, backwards and forwards, backwards and forwards, all the way to the pump. The mine shut in 1929. The rod is still going up there and back as if it had left something behind. Children are allowed up the spiral stairs one school at a time, and they all shout the same word from the top. Fly through between the spokes, round inside the rim with the buckets emptying past you, and along the rod over the arches"
ORIGIN = {
    "maker": "a mine with too much water in it",
    "today": "a hundred and sixty-eight buckets, and one stream",
    "needs": "somebody to go and tell it",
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


HUB, BIG = 268.0, 236.0


def rise(d):
    x, z = flat(d)
    if d @ UP < 0:
        return R + 6 + 20 * math.sin(4 * (d @ F)) * math.sin(4 * (d @ S)) + 14
    y = 238 * smooth(170, 720, x) + 190 * smooth(-190, -470, z) * smooth(-640, -300, x) * smooth(700, 420, x)
    y *= smooth(0.0, 0.3, d @ UP)
    return R + 6 + y


def rim(a, r, z=0.0):
    return at(0, z, HUB) + (F * math.cos(a) + UP * math.sin(a)) * r


def wheel(w):
    n = 56
    for i in range(n):
        a = math.tau * i / n
        o = F * math.cos(a) + UP * math.sin(a)
        t = UP * math.cos(a) - F * math.sin(a)
        w.part = "rim"
        for g in (-1, 1):
            w.plate(rim(a, BIG, 27 * g), S, t, (25, 8, math.tau * BIG / n * 0.95), C)
        w.plate(rim(a, BIG - 13, 0), o, t, (45, 5, math.tau * BIG / n * 0.80), W.BLUE)
        a += math.pi / n
        o = F * math.cos(a) + UP * math.sin(a)
        t = UP * math.cos(a) - F * math.sin(a)
        w.part = "bucket"
        w.plate(rim(a, BIG + 2, 0), W.unit(t + o * 0.5), S, (24, 5, 44), C)
        if -1.35 < a < 1.5 or a > math.tau - 1.2:
            w.part = "water"
            w.plate(rim(a, BIG + 3, 0) + t * 7, UP, S, (15, 9, 40), A)
    for i in range(20):
        a = math.tau * (i + 0.5) / 20
        for g in (-1, 1):
            w.part = "spoke"
            p, q = rim(a, 28, 30 * g), rim(a, BIG - 15, 24 * g)
            stick(w, p, (p + q) / 2, 8, 6, W.BLUE)
            stick(w, (p + q) / 2, q, 8, 6, C)
    w.part = "hub"
    for g in (-1, 0, 1):
        hoop(w, at(0, 0, HUB) + S * 27 * g, S, UP, 24, 10, 24, 8, (B,))
    for i in range(16):                                           # emptying itself
        w.part = "water"
        a = -0.95 - 0.045 * i
        w.plate(rim(a, BIG - 6 + 9 * math.sin(2 * i), 14 * math.sin(3 * i)) - UP * (11 + 2 * i), S, UP, (9, 6, 23), A)


def pit(w):
    for i in range(18):
        x = -272 + 32 * i
        for g in (-1, 1):
            d, f, s = axes(x, g * 60)
            for h in range(2 if abs(x) > 180 else 3):
                w.part = "stone"
                w.plate(at(x, g * 60, 20 + 28 * h), s * g, f, (26.5, 13, 30), W.BLUE if (i + h) % 3 else B)
    d, f, s = axes(0, 0)
    for g in (-1, 1):                                             # what holds the middle of it up
        for h in range(8):
            for m in (-1, 1):
                w.plate(at(0, 0, 20 + 30 * h) + S * g * 63 + F * m * (44 - 4.6 * h), S, W.unit(UP - F * m * 0.15), (30, 11, 29), B if h % 2 else W.BLUE)


def stairs(w):
    c = at(-96, 128, 8)
    u = W.unit(c)
    f = turned(u, F)
    s = np.cross(u, f)
    for h in range(19):
        w.part = "stone"
        hoop(w, c + u * (14 + 28 * h), u, f, 33, 9, 26.5, 9, (W.BLUE, B, W.BLUE), 0.0, 0.5 * (h % 2))
    n = 104
    for i in range(n):
        a = math.tau * i / 15.0
        o = f * math.cos(a) + s * math.sin(a)
        t = s * math.cos(a) - f * math.sin(a)
        y = 14 + 5.0 * i
        w.part = "step"
        w.plate(c + u * y + o * 54, u, o, (21, 4, 30), C)
        if i % 2:
            w.plate(c + u * (y + 24) + o * 68, o, t, (5, 4, 45), C)
        if i % 13 == 6:                                           # one school at a time
            person(w, c + u * (y + 2) + o * 53, u, t, (A, B, W.BLUE)[i // 13 % 3], (C, A)[i // 13 % 2], (2.6, 0.6) if i % 2 else (0.4, 1.4), 0.48)
    w.part = "deck"
    top = c + u * 548
    hoop(w, top, u, f, 34, 10, 7, 30, (C,))
    for a in range(12):
        q = math.tau * a / 12
        o = f * math.cos(q) + s * math.sin(q)
        w.plate(top + u * 16 + o * 50, o, u, (5, 5, 27), W.BLUE)
    for a in range(4):
        q = math.tau * a / 4 + 0.4
        o = f * math.cos(q) + s * math.sin(q)
        person(w, top + u * 5 + o * 32, u, o, (B, A, C, W.BLUE)[a], (C, C, A, B)[a], (2.7, 2.7), 0.5)
    w.part = "flume"                                              # and the stream comes in at the top
    p, q = top + u * -26 - s * 34, rim(1.72, BIG + 34, 0)
    for h in range(4):
        a, b = p + (q - p) * h / 4, p + (q - p) * (h + 1) / 4
        v = W.unit(b - a)
        w.plate((a + b) / 2, W.unit(u - v * (u @ v)), v, (30, 6, np.linalg.norm(b - a) * 0.96), C)
        w.part = "water"
        w.plate((a + b) / 2 + u * 8, W.unit(u - v * (u @ v)), v, (22, 6, np.linalg.norm(b - a) * 0.9), A)
        w.part = "flume"


def rod(w):
    # there and back, there and back
    z = -92.0
    n = 11
    step = 58.0
    for i in range(n + 1):
        x = 84 + step * i
        base = rise(W.unit(at(x, z, 0))) - R
        d, f, s = axes(x, z)
        w.part = "pier"
        m = max(1, round((HUB - 52 - base) / 34))
        for h in range(m):
            y = base + (HUB - 52 - base) * (h + 0.5) / m
            if HUB - 52 - base > 12:
                w.plate(at(x, z, y), f, s, ((HUB - 52 - base) / m * 0.95, 15, 36), W.BLUE if (h + i) % 3 else B)
        if i < n:
            xm = x + step / 2
            if rise(W.unit(at(xm, z, 0))) - R > HUB - 34:
                continue
            d, f, s = axes(xm, z)
            w.part = "arch"
            for j in range(6):
                g = math.pi * (j + 0.5) / 6
                o = f * math.cos(g) + d * math.sin(g)
                w.plate(at(xm, z, HUB - 50) + o * 26, o, W.unit(d * math.cos(g) - f * math.sin(g)), (36, 8, math.pi * 26 / 6 * 0.95), B if j % 2 else W.BLUE)
            w.part = "way"
            w.plate(at(xm, z, HUB - 14), d, f, (38, 7, step * 1.42), W.BLUE)
    for i in range(17):
        a, b = at(26 + 40 * i, z, HUB + 6), at(26 + 40 * (i + 1), z, HUB + 6)
        w.part = "rod"
        stick(w, a, b, 11, 11, C)
        if i % 2 == 0:
            d, f, s = axes(26 + 40 * i, z)
            hoop(w, a - d * 13, s, d, 7, 6, 24, 4, (A,))
    w.part = "rod"
    stick(w, at(0, 0, HUB) + S * -44 + UP * 20, at(26, z, HUB + 6), 11, 11, C)
    x = 772.0
    e = W.unit(at(x, z, 0))
    home(w, e, turned(e, -F), W.BLUE, C, 1.5, 2, A)


def hill(w):
    def clear(d, x, z):
        return d @ UP > 0.15 and (math.hypot(x, z) < 330 or (x > 0 and x < 860 and abs(z + 92) < 80))

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.01)
        c = d * (rise(d) + 3)
        if k % 6 == 0:
            home(w, d, f, W.BLUE, C, 0.85, 1, C)
        elif k % 6 == 1:
            w.part = "sheep"
            s = np.cross(d, f)
            for a in range(2):
                e = c + s * 44 * a
                w.plate(e + d * 19, d, f, (18, 17, 29), W.BLUE)
                w.plate(e + d * 24 + f * 20, d, f, (9, 10, 12), B)
                for b in (-9, 9):
                    w.plate(e + d * 6 + f * b, f, s, (11, 5, 14), B)
        else:
            w.part = "tree"
            K = 0.9 + 0.3 * abs(math.sin(1.3 * k))
            stick(w, c, c + d * 36 * K, 10, 10, C)
            for h in range(3):
                hoop(w, c + d * (42 + 26 * h) * K, d, f, (25 - 7 * h) * K, 6, 29 * K, 7, (B, W.BLUE) if h % 2 else (B,), 0.7, 0.4 * h)
    spread(w, 170, clear, put)


def green(w):
    def paint(d, i, h):
        x, z = flat(d)
        if d @ UP > 0 and abs(z - 22 * math.sin(0.02 * x)) < 34 and x < -150:
            return ("beck", W.BLUE, False, 0)
        return ("land", (A, B, C, A, W.BLUE, B)[(i // 2 + 2 * (h // 2)) % 6], (i + h) % 2 == 0, 0)
    ground(w, rise, 56, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    wheel(w)
    stairs(w)
    rod(w)
    pit(w)
    hill(w)
    green(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    wheel(w)
    stairs(w)
    rod(w)
    pit(w)
    hill(w)
    green(w)
    core(w)
    air.fill(w, "wheel", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="barrel")
    land.first(w, "hat", "head", "arm", "man", "hub", "water", "bucket", "spoke", "rim", "rod", "step", "deck", "flume", "stone", "arch", "way", "pier", "sheep", "window", "house", "roof", "tree", "beck", "land", "core", "core")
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
    "whole": look(F * 460 - S * 860 + UP * 900, UP * 620, 104, UP),
    "wheel": look(at(-250, -300, 190), at(0, 0, 270), 104, UP),
    "spokes": look(at(150, 0, 0) * 0 + rim(0.5, 130, 0), rim(3.5, 180, 0), 104, UP),
    "top": look(at(-190, 210, 610), at(120, -60, 330), 104, UP),
    "rod": look(at(560, -10, 330), at(40, -70, 280), 104, UP),
    "far": look(-F * 900 + S * 620 + UP * 460, UP * 520, 104, UP),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Cartwheels", "cytoplasm": ("Sawmill", "layers"), "sky": "Whatisitfor"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tiger", "Time", 2), ("Hobby", "Time", 3), ("Styracosaurus", "Mass", 2), ("Pterosaur", "Space", 2), ("Rupicola", "Charge", 4))]
HIVES = []
