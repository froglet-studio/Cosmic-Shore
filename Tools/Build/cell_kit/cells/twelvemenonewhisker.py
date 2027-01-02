"""A mountain meadow at five in the morning, and twelve people cutting it with scythes, one behind the other in a slanting line.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "twelvemenonewhisker"
SEED = 4335
NAME = "Do Not Get in Front of Grandmother"
DESCRIPTION = "It has to be done before the sun gets on it, while it is wet. They start at the top corner. The first one swings and steps, and when there is room the next one swings and steps, so it goes down the hill like a staircase lying on its side, and behind them the grass is lying in twelve neat stripes. Nobody is saying anything. You can hear it, though, all of them together, like the sea breathing in. At the end of the row they stop and sharpen, and that sounds like twelve small birds. Grandmother is ninety and she is in the front. Fly low along the edge where the long grass stops, behind the slanting line, and over the stripes to the hut with the breakfast in it"
ORIGIN = {
    "maker": "grandmother, who has done it since she was nine",
    "today": "a very steep field, and nothing with an engine",
    "needs": "somebody to put the kettle on",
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


ROW = 38.0
Z0 = -190.0


def rise(d):
    x, z = flat(d)
    peak = 0.0
    if d @ UP < 0.55:
        q = math.atan2(d @ S, d @ F)
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        peak = 190 * smooth(0.98, 1.45, t) * smooth(2.5, 1.7, t) * (0.62 + 0.38 * math.sin(5 * q) * math.cos(3 * q + 1))
    return R + 6 + 30 * smooth(-460, 420, x) * smooth(700, 500, abs(z)) + peak


def front(z):
    """how far along the field it is cut, at this row"""
    i = math.floor((z - Z0) / ROW + 0.5)
    if i < 0:
        return 640.0
    return 150.0 - 40.0 * i if i < 12 else -700.0


def mowers(w):
    for i in range(12):
        z = Z0 + ROW * i
        x = front(z) - 6
        c, d = on(x, z)
        f = turned(d, F)
        s = np.cross(d, f)
        K = 0.74 if i else 0.82
        swing = 0.8 * math.sin(1.1 * i + 0.4)
        person(w, c + d * 3, W.unit(d + f * 0.24), W.unit(f + s * swing * 0.4), (B, W.BLUE)[i % 2], C if i else A, (1.15, 1.35), K)
        w.part = "scythe"
        v = W.unit(f * math.cos(swing) + s * math.sin(swing))
        hand, heel = c + d * 47 + v * 24, c + d * 9 + v * 58
        stick(w, hand + (hand - heel) * 0.5, heel, 5, 5, C)
        t = np.cross(d, v)
        for j in range(4):
            a = 0.30 * j
            o = W.unit(t * math.cos(a) - v * math.sin(a))
            w.plate(heel + t * 12 * (j + 0.6) - v * 1.8 * j * j, d, o, (9 - 1.6 * j, 3.5, 13.5), W.BLUE)


def swathes(w):
    # behind them, in twelve neat stripes, and all the ones from yesterday
    for i in range(-8, 13):
        z = Z0 + ROW * (i - 0.5)
        for j in range(34):
            x = -600 + 37 * j
            if x > min(front(z - 6), front(z + 6)) - 32 or x > 600:
                continue
            c, d = on(x, z + 3 * math.sin(0.9 * j + i))
            f = turned(d, F)
            w.part = "swathe"
            w.plate(c + d * 6, W.unit(d + f * 0.08 * math.sin(3 * j)), f, (15, 12, 35), C)


def grass(w):
    k = 0
    for i in range(0, 24):
        for j in range(54):
            z = Z0 + ROW * i * 0.75 + 9 * math.sin(4.1 * j + i)
            x = -560 + 23.5 * j + 8 * math.sin(2.7 * i + j)
            if x < front(z) + 34 or x > 690 or z > 460:
                continue
            k += 1
            c, d = on(x, z)
            f = turned(d, F)
            s = np.cross(d, f)
            high = 44 + 11 * math.sin(1.9 * k)
            lean = W.unit(d - f * 0.12 + s * 0.16 * math.sin(k))
            w.part = "grass"
            w.plate(c + lean * high / 2, W.unit(f - lean * (f @ lean)), lean, (15, 5, high), A)
            if k % 6 == 0:
                w.part = "flower"
                w.plate(c + lean * (high + 5), W.unit(d + s * 0.4), f, (11, 6, 11), (B, C, W.BLUE)[(k // 6) % 3])


def hut(w):
    c, d = on(-560, 40)
    home(w, d, turned(d, F), B, C, 1.5, 1, C)
    c, d = on(-400, 60)
    f = turned(d, F)
    s = np.cross(d, f)
    w.part = "table"
    w.plate(c + d * 34, d, s, (42, 6, 118), B)
    for g in (-1, 1):
        w.plate(c + d * 17 + s * 44 * g, s, d, (34, 6, 26), W.BLUE)
        w.plate(c + d * 18 + f * 42 * g, d, s, (13, 5, 112), W.BLUE)
    for j in range(5):
        hoop(w, c + d * 43 + s * (22 * j - 44) + f * 6 * (-1) ** j, d, f, 6, 6, 9, 4, ((A,), (C,), (W.BLUE,))[j % 3])
    person(w, on(-466, 80)[0] + d * 3, d, f, A, B, (1.7, 1.7), 0.72)


def hills(w):
    def clear(d, x, z):
        return d @ UP > 0.62

    def put(k, d, x, z):
        y = rise(d) - R
        if y > 120:
            return
        c = d * (rise(d) + 3)
        f = turned(d, UP + F * 0.01)
        if k % 7 == 0:
            home(w, d, f, W.BLUE, C, 0.8, 1, A)
        elif k % 7 == 1:
            w.part = "cock"
            for h, (r, t) in enumerate(((27, 0.2), (20, 0.7), (9, 1.6))):
                hoop(w, c + d * (11 + 18 * h), d, f, r, 8, 21, 8, (C,), t)
        else:
            w.part = "pine"
            K = 0.9 + 0.35 * abs(math.sin(1.7 * k))
            stick(w, c, c + d * 26 * K, 9, 9, C)
            for h in range(3):
                hoop(w, c + d * (32 + 26 * h) * K, d, f, (25 - 7 * h) * K, 6, 30 * K, 6, (A,), 0.75, 0.3 * h)
    spread(w, 170, clear, put)


def land_(w):
    def paint(d, i, h):
        y = rise(d) - R
        if y > 128:
            return ("land", W.BLUE if y > 172 else B, False, 0)
        if y > 62:
            return ("land", B if (i // 2 + h // 2) % 2 else C, (i + h) % 3 == 0, 0)
        return ("land", W.BLUE, d @ UP < 0.6 and (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (B, 0))


def build(w):
    mowers(w)
    swathes(w)
    grass(w)
    hut(w)
    hills(w)
    land_(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    mowers(w)
    swathes(w)
    grass(w)
    hut(w)
    hills(w)
    land_(w)
    core(w)
    air.fill(w, "barrel", "fence", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="cup")
    land.first(w, "hat", "head", "arm", "man", "scythe", "table", "flower", "grass", "swathe", "window", "house", "roof", "cock", "pine", "land", "core", "core")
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
    "whole": look(-F * 560 + S * 620 + UP * 960, UP * 480, 104, UP),
    "line": look(at(-250, -230, 150), at(60, 0, 60), 104, UP),
    "edge": look(at(215, -215, 112), at(-120, 120, 50), 104, UP),
    "low": look(at(-330, 150, 74), at(-20, 60, 60), 104, UP),
    "hut": look(at(-280, 130, 110), at(-540, 30, 60), 104, UP),
    "far": look(F * 900 - S * 560 + UP * 460, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Shears", "membrane": "Starbear", "cytoplasm": ("Threshing", "layers"), "sky": "Poplars"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Hops", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "DragonTree", "element": "Time", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gazelle", "Time", 4), ("OrchidMantis", "Charge", 4), ("Orycteropus", "Space", 4), ("Helix", "Mass", 4), ("Myrmeleon", "Charge", 4))]
HIVES = []
