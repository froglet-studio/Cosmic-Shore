"""A street at breakfast time with forty people on bicycles going both ways through the traffic, each with a tray of a hundred loaves on their head.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "athursday"
SEED = 4365
NAME = "He Is Signalling Left with Both Hands Full"
DESCRIPTION = "There is a wooden tray as big as a door, and it has got a hundred round loaves on it, piled up, all hot, and he has put it on his head and got on a bicycle. That was the easy part. He has one hand for the tray and one for the handlebars, and he needs one for the bell and one for his cousin, who is on the back. They come down the hill out of the bakery one after another, all morning, between the buses and the taxis and a man with nine goats, and nobody stops, and nobody has ever dropped one. That is not quite true. There was a Thursday. The pigeons still talk about it. When he goes round a corner the bicycle leans and he leans and the tray does not, and that is the whole secret, he says, you have to let the bread think that it is standing still."
ORIGIN = {
    "maker": "a baker with a lot of cousins",
    "today": "a hundred loaves, on a tray, on a head, on a bicycle",
    "needs": "everybody to get out of the way",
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


HALF = 118.0


def rise(d):
    return R + (4 if abs(d @ S) * R < HALF else 9)


def road(q, z):
    """q all the way round, z across it. The ground there, and the way along"""
    b = z / R
    d = W.unit((UP * math.cos(q) + F * math.sin(q)) * math.cos(b) + S * math.sin(b))
    return d, W.unit(F * math.cos(q) - UP * math.sin(q))


def bicycle(w, c, d, f, K, hue, k, loaves, cousin, lean):
    """c is on the road between the wheels"""
    s0 = np.cross(d, f)
    u = W.unit(d + s0 * lean)
    s = np.cross(u, f)
    P = lambda a, y, b=0.0: c + (f * a + u * y + s * b) * K
    w.part = "tyre"
    n = 12 if K > 2 else 7
    for g in (-1, 1):
        hoop(w, P(30 * g, 20), s, u, 18 * K, n, 5 * K, 4 * K, (W.BLUE,))
        w.part = "frame"
        for m in range(2 if K > 2 else 1):
            w.plate(P(30 * g, 20), s, W.unit(u * math.cos(1.57 * m + k) + f * math.sin(1.57 * m + k)), (2.4 * K, 2.4 * K, 32 * K), C)
        w.part = "tyre"
    w.part = "frame"
    for a, b in (((-30, 20), (-9, 45)), ((-9, 45), (22, 47)), ((22, 47), (0, 19)), ((0, 19), (-9, 45)), ((-30, 20), (0, 19)), ((22, 50), (30, 20))):
        stick(w, P(*a), P(*b), 3.4 * K, 3.4 * K, C)
    w.plate(P(24, 57), u, s, (3.4 * K, 3.4 * K, 30 * K), C)
    w.plate(P(-10, 49), u, f, (9 * K, 4 * K, 15 * K), W.BLUE)
    w.part = "man"                                                # and he sits up very straight
    w.plate(P(-6, 71), W.unit(f), u, (18 * K, 11 * K, 30 * K), hue)
    for g in (-1, 1):
        stick(w, P(-7, 54, 6 * g), P(12, 41 + 6 * g * (-1) ** k, 8 * g), 7 * K, 7 * K, W.BLUE)
        stick(w, P(12, 40 + 6 * g * (-1) ** k, 8 * g), P(2, 19 + 7 * g * (-1) ** k, 8 * g), 6 * K, 6 * K, W.BLUE)
    w.part = "arm"
    stick(w, P(-3, 81, -11), P(22, 60, -13), 5 * K, 5 * K, hue)
    stick(w, P(-5, 82, 12), P(-3, 104, 19), 5 * K, 5 * K, hue)
    w.part = "head"
    w.plate(P(-5, 95), f, u, (11 * K, 11 * K, 13 * K), C if hue is not C else B)
    w.part = "tray"
    e, t = d, W.unit(f - d * (f @ d))                             # the tray does not
    p = P(-5, 106)
    r = np.cross(e, t)
    w.plate(p, e, t, (52 * K, 3.5 * K, 78 * K), W.BLUE)
    w.part = "loaf"
    rows = ((5, 3), (4, 2), (3, 1)) if loaves else ((3, 2), (2, 1))
    size = 14.2 if loaves else 21.0
    for h, (a, b) in enumerate(rows):
        for i in range(a):
            for j in range(b):
                w.plate(p + (t * size * 1.07 * (i - (a - 1) / 2) + r * size * 1.1 * (j - (b - 1) / 2) + e * (6.4 + (9.6 if loaves else 11.5) * h)) * K, W.unit(e + t * 0.1 * (-1) ** (i + j)), t, (size * K, (8.5 if loaves else 10.5) * K, size * K), C if (i + j + h) % 4 else B)
    if cousin:
        w.part = "man"
        w.plate(P(-33, 60), f, u, (16 * K, 10 * K, 26 * K), A if hue is not A else B)
        for g in (-1, 1):
            stick(w, P(-33, 47, 9 * g), P(-31, 24, 15 * g), 6 * K, 6 * K, W.BLUE)
            stick(w, P(-31, 68, 9 * g), P(-13, 65, 12 * g), 4.5 * K, 4.5 * K, A if hue is not A else B)
        w.part = "head"
        w.plate(P(-33, 80), f, u, (10 * K, 10 * K, 11 * K), C)


def him(w):
    d, f = road(0.0, 0)
    bicycle(w, d * (R + 5), d, f, 3.3, A, 1, True, True, 0.09)


def cousins(w):
    for k in range(34):
        lane = (-88, 84, -44, 46)[k % 4]
        q = math.tau * (k + 0.35 * math.sin(3 * k)) / 34 + 0.05
        if min(q % math.tau, math.tau - q % math.tau) < (0.40 if abs(lane) < 60 else 0.0):
            continue
        d, f = road(q, lane)
        g = 1 if lane > 0 else -1
        bicycle(w, d * (R + 5), d, f * g, 1.12, (B, C, A)[k % 3], k, False, k % 5 == 0, 0.12 * math.sin(2 * k))


def traffic(w):
    for k in range(13):
        q = 0.62 + (math.tau - 1.2) * k / 13
        d, f = road(q, 0)
        s = np.cross(d, f)
        c = d * (R + 6)
        if k % 4 == 2:                                            # a man with nine goats
            person(w, c, d, f, W.BLUE, C, (2.4, 0.6), 0.9)
            for m in range(6):
                e = c + f * (40 + 24 * (m // 2)) + s * (12 * (-1) ** m)
                w.part = "goat"
                w.plate(e + d * 21, d, f, (11, 14, 24), W.BLUE if m % 3 else C)
                w.plate(e + d * 34 + f * 15, f, d, (8, 9, 12), W.BLUE if m % 3 else C)
                for g in (-1, 1):
                    w.plate(e + f * 9 * g + d * 7, f, d, (8, 3, 13), W.BLUE if m % 3 else C)
            continue
        long, tall = (118, 62) if k % 3 == 0 else (66, 26)
        hue = (B, C, A)[k % 3]
        w.part = "bus"
        for g in (-1, 1):
            w.plate(c + s * 19 * g + d * (12 + tall / 4), s, f, (tall / 2, 5, long), hue)
            w.plate(c + f * long / 2 * g + d * (12 + tall / 2), f, s, (tall, 5, 32), hue)
            w.part = "glass"
            for m in range(int(long // 28)):
                w.plate(c + s * 19 * g + d * (14 + tall * 0.75) + f * (28 * m - 14 * (long // 28 - 1)), s, f, (tall * 0.42, 4, 23), W.BLUE)
            w.part = "wheel"
            for m in (-1, 1):
                w.plate(c + s * 23 * g + f * long * 0.3 * m + d * 9, s, f, (17, 5, 17), W.BLUE)
            w.part = "bus"
        w.plate(c + d * (15 + tall), d, f, (40, 5, long), hue)


def houses(w):
    def clear(d, x, z):
        return abs(d @ S) * R < HALF + 66

    def put(k, d, x, z):
        f = turned(d, -S if d @ S > 0 else S)
        s = np.cross(d, f)
        c = d * (rise(d) + 3)
        n = 2 + (k * 5) % 3
        hue = (C, B, W.BLUE, B)[k % 4]
        for h in range(n):
            y = 24 + 46 * h
            w.part = "wall"
            for g in (-1, 1):
                w.plate(c + f * 36 * g + d * y, f, s, (43, 7, 88), hue)
                w.plate(c + s * 42 * g + d * y, s, f, (43, 7, 62), hue)
            w.part = "shutter"
            for m in (-1, 1):
                w.plate(c + f * 41 + s * 21 * m + d * y, f, d, (18, 4, 27), A if hue is not A else B)
            if h and (h + k) % 2:
                w.part = "balcony"
                w.plate(c + f * 53 + d * (y - 17), d, s, (22, 4, 70), W.BLUE)
                w.plate(c + f * 63 + d * (y - 8), f, s, (13, 3, 70), C if hue is not C else B)
        w.part = "roof"
        w.plate(c + d * (46 * n + 6), d, f, (92, 7, 82), W.BLUE if hue is not W.BLUE else C)
        if k % 3 == 0:
            w.part = "awning"
            w.plate(c + f * 58 + d * 40, W.unit(d + f * 0.45), s, (38, 4, 84), A)
        if k % 4 == 1:
            w.part = "dish"
            w.plate(c + d * (46 * n + 26) + s * 22, W.unit(d + f), s, (24, 4, 24), W.BLUE)
    spread(w, 142, clear, put)
    for k in range(46):                                           # everybody who is waiting for theirs
        g = 1 if k % 2 else -1
        d, f = road(math.tau * k / 46 + 0.02 * math.sin(4 * k), g * (HALF + 14))
        person(w, d * (R + 12), d, -S * g if k % 3 else f, (A, C, B)[k % 3], (B, W.BLUE, C)[(k // 2) % 3], (2.6, 0.5) if k % 4 == 0 else (0.5, 0.6), 0.72)


def street(w):
    def paint(d, i, h):
        z = abs(d @ S) * R
        if z < HALF:
            return ("tarmac", A if (i + 2 * h) % 6 else W.BLUE, False, 0)
        return ("land", (C if (i // 2 + h) % 3 else W.BLUE) if z < 330 else (B if (i + h) % 3 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    him(w)
    cousins(w)
    traffic(w)
    houses(w)
    street(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    him(w)
    cousins(w)
    traffic(w)
    houses(w)
    street(w)
    core(w)
    air.fill(w, "cup", "road", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="letter")
    land.first(w, "hat", "head", "arm", "frame", "man", "loaf", "tray", "tyre", "goat", "glass", "wheel", "bus", "shutter", "balcony", "awning", "wall", "dish", "roof", "tarmac", "land", "core", "core")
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
    "whole": look(F * 640 + S * 820 + UP * 860, UP * 540, 104, UP),
    "him": look(UP * (R + 250) + F * 350 + S * 150, UP * (R + 190), 104, UP),
    "bread": look(UP * (R + 500) - F * 130 + S * 120, UP * (R + 350) + F * 20, 104, UP),
    "street": look(road(-1.15, 20)[0] * (R + 120), road(-0.75, 10)[0] * (R + 80), 104, road(-1.15, 0)[0]),
    "wheels": look(UP * (R + 60) - F * 290 + S * 50, UP * (R + 90) + F * 60, 104, UP),
    "far": look(-F * 700 - S * 760 + UP * 560, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Pennyfarthings", "membrane": "Highstreet", "cytoplasm": ("Commuters", "clumps"), "sky": "Rooftops"}
FLORA = [
    {"species": "Artichoke", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mouse", "Time", 3), ("Lion", "Mass", 1), ("Kangaroo", "Charge", 2), ("Koala", "Space", 2), ("Vulture", "Time", 2))]
HIVES = []
