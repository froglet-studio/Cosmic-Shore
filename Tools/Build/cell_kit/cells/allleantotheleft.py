"""A railway that goes over a valley on tall thin arches, bent like a horseshoe, with a steam train on it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "allleantotheleft"
SEED = 4329
NAME = "Everybody Has Gone to the Left-Hand Side"
DESCRIPTION = "It has to bend, or the engine could not get up. There are twenty-one arches and each one is as tall as a church, and they are built on nothing much. When the train gets to the middle you can see the front of it out of the window, going the other way, and everybody goes across to look and the whole carriage leans. The driver always blows the whistle here. He does not need to. Down below there is a stag who has heard it every day at ten to three and does not look up. Fly through the arches in and out like a needle, along beside the carriage windows, and back through the steam"
ORIGIN = {
    "maker": "an engineer who had been told it would not stand up",
    "today": "twenty-one arches and a very steep glen",
    "needs": "a reason to blow the whistle",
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


RAD = 330.0
RAIL = 262.0
SPAN = 2 * math.radians(136) / 21


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def rise(d):
    x, z = flat(d)
    if d @ UP < 0.1:
        return R + 16 + 14 * math.sin(5 * (d @ F)) * math.sin(5 * (d @ S))
    burn = abs(z - 60 * math.sin(0.008 * x))
    hill = smooth(-196, -330, x) * smooth(560, 420, abs(z))
    side = smooth(470, 640, abs(z)) * 0.42
    return R + 5 + 9 * smooth(26, 52, burn) + (RAIL + 70) * hill + 170 * side * smooth(620, 480, abs(x))


def curve(a, r=RAD, h=0.0):
    """a point on the bend, and its frame: up, the way the train goes, and in towards the middle"""
    x, z = r * math.cos(a), r * math.sin(a)
    p = at(x, z, h)
    u = W.unit(p)
    f = W.unit(at(r * math.cos(a + 0.01), r * math.sin(a + 0.01), h) - at(r * math.cos(a - 0.01), r * math.sin(a - 0.01), h))
    f = W.unit(f - u * (f @ u))
    return p, u, f


def viaduct(w):
    half = SPAN * RAD / 2 - 10
    spring = RAIL - 20 - half
    for i in range(22):
        a = -math.radians(136) + SPAN * i
        base = rise(W.unit(curve(a)[0])) - R
        if base > spring - 8:
            continue
        w.part = "pier"
        for h in range(4):
            y0, y1 = base + (spring - base) * h / 4, base + (spring - base) * (h + 1) / 4
            p, u, f = curve(a, RAD, (y0 + y1) / 2)
            wide = 30 - 3.0 * h
            w.plate(p, f, u, (58 - 4 * h, wide * 0.72, (y1 - y0) * 0.97), C)
        p, u, f = curve(a, RAD, spring + 3)
        w.plate(p, u, f, (56, 6, 27), W.BLUE)
    for i in range(21):
        a = -math.radians(136) + SPAN * (i + 0.5)
        if rise(W.unit(curve(a)[0])) - R > RAIL - 40:
            continue
        w.part = "arch"
        for j in range(7):
            g = math.pi * (j + 0.5) / 7
            p, u, f = curve(a, RAD, spring + 8)
            o = f * math.cos(g) + u * math.sin(g)
            w.plate(p + o * half, o, W.unit(u * math.cos(g) - f * math.sin(g)), (46, 9, math.pi * half / 7 * 0.96), C if j % 2 else W.BLUE)
    w.part = "deck"
    n = 60
    for i in range(n):
        a = -math.radians(146) + math.radians(292) * (i + 0.5) / n
        long = math.radians(292) * RAD / n * 0.96
        p, u, f = curve(a, RAD, RAIL)
        w.plate(p, u, f, (52, 8, long), W.BLUE)
        for g in (-1, 1):
            w.part = "parapet"
            p, u, f = curve(a, RAD + 27 * g, RAIL + 13)
            w.plate(p, u, f, (6, 18, long * (1 + g * 0.08)), C)
            w.part = "deck"


def carriage(w, a, k):
    p, u, f = curve(a, RAD, RAIL)
    s = np.cross(u, f)
    w.part = "coach"
    w.plate(p + u * 16, u, f, (30, 8, 66), W.BLUE)
    for g in (-1, 1):
        w.plate(p + u * 28 + s * 17 * g, s, f, (15, 5, 66), A)
        w.plate(p + u * 57 + s * 17 * g, s, f, (8, 5, 66), A)
        for h in range(4):
            w.part = "pane"
            w.plate(p + u * 44.5 + s * 16.5 * g + f * (h - 1.5) * 16.5, s, f, (16, 4, 11), B if (h + k) % 3 else C)
            w.part = "coach"
    for g in (-1, 0, 1):
        w.plate(p + u * (68 - 5 * abs(g)) + s * 13 * g, W.unit(u + s * g * 0.55), f, (13, 5, 69), A)
    for h in (-1, 1):
        for g in (-1, 1):
            w.part = "wheel"
            w.plate(p + u * 9 + s * 11 * g + f * 22 * h, s, W.unit(f + u), (12, 5, 12), W.BLUE)
    inward = W.unit(at(0, 0, RAIL) - p)                           # and everybody is on this side
    inward = W.unit(inward - u * (inward @ u))
    for h in range(3):
        q = p + inward * 27 + u * 47 + f * ((h - 1) * 20 + 4 * math.sin(3 * k + h))
        w.part = "head"
        w.plate(q, inward, u, (9, 9, 10), W.BLUE)
        w.part = "hat"
        w.plate(q + u * 8, u, f, (12, 4, 14), (C, B)[(h + k) % 2])
        w.part = "arm"
        w.plate(q + inward * 9 - u * 6 + f * 6, f, W.unit(inward + u * 0.7), (4, 4, 14), C)


HEAD = math.radians(66)


def engine(w):
    a = HEAD
    p, u, f = curve(a, RAD, RAIL)
    s = np.cross(u, f)
    w.part = "engine"
    for h in range(4):
        hoop(w, p + u * 39 + f * (34 - 16 * h), f, u, 15, 8, 15.5, 6, (B, B) if h % 3 else (C, C), off=0.5)
    w.plate(p + u * 39 + f * 43, f, u, (23, 6, 23), C)
    w.plate(p + u * 17 + f * 2, u, f, (34, 8, 92), W.BLUE)
    w.part = "funnel"
    hoop(w, p + u * 66 + f * 33, u, f, 7, 6, 19, 5, (C,), tilt=-0.15)
    w.plate(p + u * 60 + f * 8, u, f, (13, 13, 13), C)
    w.part = "cab"
    for g in (-1, 1):
        w.plate(p + u * 44 + s * 18 * g - f * 32, s, u, (24, 5, 42), B)
        w.part = "wheel"
        for h in range(3):
            hoop(w, p + u * 13 + s * 19 * g + f * (22 - 22 * h), s, u, 7, 6, 5, 5, (C,))
        w.part = "cab"
    w.plate(p + u * 68 - f * 32, u, f, (42, 5, 32), C)
    w.part = "coal"
    for h in range(9):
        w.plate(p + u * (34 + 6 * (h % 2)) - f * (62 + 7 * (h // 3)) + s * (h % 3 - 1) * 9, W.unit(u + s * math.sin(h) * 0.6), f, (8, 8, 8), W.BLUE)
    w.part = "cab"
    w.plate(p + u * 26 - f * 69, u, f, (32, 14, 34), B)
    person(w, p + u * 14 - f * 32 + s * 27, u, f, A, C, (2.5, 1.2), 0.42)


def carriages(w):
    for k in range(8):
        carriage(w, HEAD - (118 + 73 * k) / RAD, k)


def steam(w):
    # goes back over everybody
    w.part = "steam"
    for i in range(30):
        a = HEAD - 0.02 - 0.062 * i + 0.09
        for j in range(5):
            g = math.tau * j / 5 + 0.9 * i
            big = 5 + 1.35 * i
            p, u, f = curve(a, RAD - 0.9 * i + big * 0.75 * math.cos(g), RAIL + 98 + 3.4 * i + big * 0.75 * math.sin(g))
            o = W.unit(u * math.sin(g) + np.cross(u, f) * math.cos(g) + f * 0.4 * math.sin(2 * i))
            if j < 3 or i > 5:
                w.plate(p, o, f, (big * 0.72, 6, big * 0.85), W.BLUE)


def tunnel(w):
    # both ends go into the hill
    for g in (-1, 1):
        a = g * math.radians(147)
        p, u, f = curve(a, RAD, RAIL)
        s = np.cross(u, f)
        w.part = "portal"
        for j in range(11):
            q = -0.35 + (math.pi + 0.7) * j / 10
            o = s * math.cos(q) + u * math.sin(q)
            w.plate(p + u * 42 + o * 52, o, f, (22, 15, 20), C if j % 2 else W.BLUE)


def beast(w, c, u, f, K, hue, horns, down):
    s = np.cross(u, f)
    P = lambda x, y, z: c + (f * x + s * y + u * z) * K
    w.part = "stag"
    for x in (-22, 0, 22):
        w.plate(P(x, 0, 58 + abs(x) * 0.08), u, f, (24, 26 * K, 22 * K * 0.97), hue)
    for x in (-25, 25):
        for y in (-9, 9):
            w.plate(P(x + (3 if y > 0 else -3), y, 22), s, u, (7 * K, 7 * K, 42 * K), hue)
    if down:
        w.plate(P(42, 0, 50), s, W.unit(f - u * 0.75), (15 * K, 12 * K, 38 * K), hue)
        q, m = P(62, 0, 27), W.unit(f * 0.4 - u)
    else:
        w.plate(P(40, 0, 78), s, W.unit(f * 0.5 + u), (15 * K, 12 * K, 38 * K), hue)
        q, m = P(56, 0, 100), W.unit(f - u * 0.25)
    w.plate(q, s, m, (14 * K, 12 * K, 27 * K), W.BLUE)
    if horns:
        o = W.unit(np.cross(s, m))
        o = o if o @ u > 0 else -o
        w.part = "antler"
        for g in (-1, 1):
            v = W.unit(o + s * g * 0.6)
            e = q + v * 12 * K - m * 8 * K
            w.plate(e + v * 22 * K, W.unit(m + s * 0.01), v, (5 * K, 5 * K, 50 * K), C)
            for h in range(3):
                t = W.unit(m * 0.8 + v * 0.7 - s * g * 0.2 * h)
                w.plate(e + v * (12 + 15 * h) * K + t * 12 * K, W.unit(np.cross(t, s)), t, (4 * K, 4 * K, 20 * K), C)


def glen(w):
    d = W.unit(at(60, -110, 0))
    beast(w, d * (rise(d) + 4), d, turned(d, F * 0.5 + S), 1.35, A, True, True)
    for i, (x, z) in enumerate(((-60, -150), (120, -170), (150, 120), (30, 160), (460, 110), (520, -90), (440, -210), (-90, 170))):
        d = W.unit(at(x, z, 0))
        beast(w, d * (rise(d) + 3), d, turned(d, F * math.cos(2.2 * i) + S * math.sin(2.2 * i)), 0.62, (W.BLUE, C)[i % 2], False, i % 3 != 0)
    for i, (x, z) in enumerate(((250, 40), (232, 66), (268, 72))):    # three people who came for the whistle
        d = W.unit(at(x - 40, z, 0))
        person(w, d * (rise(d) + 4), d, turned(d, F), (B, A, C)[i], (C, C, A)[i], (2.6, 0.4) if i != 1 else (0.5, 2.5), 0.62)


def woods(w):
    def clear(d, x, z):
        return d @ UP > 0.35 and (math.hypot(x, z) < 410 or (x < -120 and abs(z) < 300)) or abs(z - 60 * math.sin(0.008 * x)) < 60 and d @ UP > 0.1

    def put(k, d, x, z):
        f = turned(d, UP * 0.6 + F * math.sin(k) + S * math.cos(k))
        c = d * (rise(d) + 3)
        if k % 9 == 0:
            home(w, d, f, W.BLUE, C, 0.72, 1, A)
            return
        w.part = "pine"
        K = 0.85 + 0.4 * abs(math.sin(1.7 * k))
        stick(w, c, c + d * 26 * K, 9, 9, C)
        for h in range(3):
            hoop(w, c + d * (32 + 26 * h) * K, d, f, (25 - 7 * h) * K, 6, 30 * K, 6, (B, A) if h % 2 else (A, B), 0.75, 0.3 * h)
    spread(w, 190, clear, put)


def moor(w):
    def paint(d, i, h):
        x, z = flat(d)
        if d @ UP > 0.1 and abs(z - 60 * math.sin(0.008 * x)) < 30 and x > -250:
            return ("burn", A, False, 0)
        y = rise(d) - R
        return ("land", B if y > 60 else C if (3 * i + h) % 4 == 0 and d @ UP < 0.3 else W.BLUE, (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (B, 0))


def build(w):
    engine(w)
    carriages(w)
    steam(w)
    viaduct(w)
    tunnel(w)
    glen(w)
    woods(w)
    moor(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    engine(w)
    carriages(w)
    steam(w)
    viaduct(w)
    tunnel(w)
    glen(w)
    woods(w)
    moor(w)
    core(w)
    air.fill(w, "case", "train", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="post")
    land.first(w, "hat", "head", "arm", "man", "wheel", "funnel", "coal", "pane", "coach", "cab", "engine", "stag", "antler", "steam", "parapet", "deck", "arch", "pier", "portal", "window", "house", "roof", "pine", "land", "burn", "core", "core")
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
    "whole": look(F * 820 + S * 420 + UP * 900, UP * 600, 104, UP),
    "bend": look(at(250, 250, 350), at(300, -60, 250), 104, UP),
    "under": look(at(120, 60, 60), at(330, -10, 200), 104, UP),
    "needle": look(at(390, 190, 170), at(260, -190, 160), 104, UP),
    "window": look(at(150, -236, 350), at(280, 60, 280), 104, UP),
    "far": look(F * 420 - S * 1000 + UP * 560, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Rails", "cytoplasm": ("Cinders", "streams"), "sky": "Heardaboutyou"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macroglossum", "Time", 4), ("Rhamphorhynchus", "Space", 4), ("Owlfly", "Mass", 4), ("Badger", "Charge", 4), ("Harvestman", "Space", 4))]
HIVES = []
