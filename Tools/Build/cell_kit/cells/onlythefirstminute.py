"""A square hole cut in the ice of a lake, and people in woolly hats swimming in it on purpose.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlythefirstminute"
SEED = 4315
NAME = "It Is Only the First Minute"
DESCRIPTION = "The ice is as thick as a mattress, so they do it with a saw. They cut out a swimming pool with proper lanes, and put in a ladder, and keep it stirred all night so that it does not heal up. Then forty people come out of a shed in their swimming costumes and woolly hats, and get in. Nobody shouts. They breathe out. They go up and down as if it were August, and an official in a fur coat times them. Afterwards they run, pink all over, to a hut with a chimney. Fly along the lanes between the woolly hats, down under the edge of the ice where it is green, and up out of the hole by the ladder"
ORIGIN = {
    "maker": "a saw, and people who do this on purpose",
    "today": "one hole with proper lanes, stirred all night",
    "needs": "a hut with a chimney, for afterwards",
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


LONG = 260.0
WIDE = 178.0
ICE = 92.0


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def under(d):
    x, z = flat(d)
    return d @ UP > 0 and abs(x) < LONG + 96 and abs(z) < WIDE + 96


def rise(d):
    x, z = flat(d)
    if under(d):
        return R + 8
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    if q < 1.32:
        return R + ICE + 8
    return R + ICE + 14 + 34 * smooth(1.32, 1.7, q) * (1 + 0.7 * math.sin(3 * d @ F * 2 + 4 * d @ S))


def ice(w):
    # as thick as a mattress
    m, n = 15, 12
    dx, dz = 2 * (LONG + 100) / m, 2 * (WIDE + 100) / n
    for i in range(m):
        for j in range(n):
            x, z = dx * (i - (m - 1) / 2), dz * (j - (n - 1) / 2)
            if abs(x) < LONG - dx * 0.3 and abs(z) < WIDE - dz * 0.3:
                continue
            d, f, s = axes(x, z)
            edge = abs(x) < LONG + dx * 0.8 and abs(z) < WIDE + dz * 0.8
            w.part = "ice"
            w.plate(at(x, z, ICE), d, f, (dz * shrink(z) * 0.95, 13, dx * 0.95), W.BLUE)
            w.part = "thick"
            if edge:
                w.plate(at(x, z, ICE - 23), d, f, (dz * shrink(z) * 0.93, 26, dx * 0.93), A)


def shrink(z):
    return math.cos(z / (R + ICE))


def pool(w):
    lanes = 6
    w.part = "rope"
    for j in range(1, lanes):
        z = -WIDE + 2 * WIDE * j / lanes
        for i in range(22):
            x = -LONG + 2 * LONG * (i + 0.5) / 22
            d, f, s = axes(x, z)
            w.plate(at(x, z, 44), d, f, (10, 10, 20), C if i % 2 else W.BLUE)
    n = 0
    for j in range(lanes):                                        # up and down as if it were August
        z = -WIDE + 2 * WIDE * (j + 0.5) / lanes
        for i in range(5):
            x = -LONG + 46 + 100 * i + 31 * ((j * 0.618) % 1)
            if x > LONG - 30:
                continue
            n += 1
            d, f, s = axes(x, z)
            go = f if j % 2 else -f
            r = np.cross(d, go)
            c = at(x, z, 42)
            w.part = "swimmer"
            w.plate(c - go * 24 - d * 3, d, go, (21, 11, 52), C)
            w.part = "head"
            w.plate(c + go * 13 + d * 10, d, go, (15, 16, 15), C)
            w.part = "hat"
            hue = (B, A, B)[n % 3]
            hoop(w, c + go * 12 + d * 23, d, go, 9, 6, 13, 7, (hue,), 0.35)
            w.plate(c + go * 12 + d * 35, d, go, (9, 9, 9), W.BLUE)
            w.part = "arm"
            for g in (-1, 1):
                v = W.unit(go * (1 if g > 0 else -0.6) + r * g * 0.6 + d * (0.55 if g > 0 else -0.1))
                w.plate(c + r * 13 * g + v * 23, W.unit(np.cross(v, d)), v, (8, 7, 42), C)
            w.part = "wash"
            for g in (-1, 1):
                w.plate(c - go * 66 + r * 13 * g + d * 3, W.unit(d + r * g * 0.4), W.unit(go - r * g * 0.4), (9, 6, 30), W.BLUE)
            w.part = "breath"
            for k in range(3):
                w.plate(c + go * (27 + 8 * k) + d * (25 + 17 * k), W.unit(d + r * math.sin(k + n)), go, (9 + 4 * k, 6, 9 + 4 * k), W.BLUE)
    w.part = "ladder"
    for k in range(2):
        x = LONG - 4 if k else -LONG + 4
        d, f, s = axes(x, 34 if k else -34)
        c = at(x, 34 if k else -34, 28)
        for g in (-1, 1):
            w.plate(c + s * 17 * g + d * 58, f, d, (7, 7, 122), C)
        for h in range(6):
            w.plate(c + d * (8 + 19 * h), f, s, (6, 6, 28), C)
        person(w, c + d * 40 - f * (15 if k else -15), d, f if k else -f, C, B, (1.3, 1.7), 0.74)


def crowd(w):
    n = 0
    for k in range(3):
        m = 34 + 6 * k
        for i in range(m):
            a = math.tau * (i + 0.5 * (k % 2)) / m
            r = 1 / max(abs(math.cos(a)) / (LONG + 62 + 44 * k), abs(math.sin(a)) / (WIDE + 62 + 44 * k))
            x, z = r * math.cos(a), r * math.sin(a)
            if x > LONG + 30 and abs(z) < 75:                     # that is where they run
                continue
            n += 1
            d, f, s = axes(x, z)
            person(w, at(x, z, ICE + 9), d, -W.unit(f * math.cos(a) + s * math.sin(a)), (B, W.BLUE, B, A)[n % 4], (W.BLUE, A, C)[n % 3], (0.4, 0.4) if n % 4 else (2.3, 0.6), 0.88 if n % 6 else 0.58)
    for i in range(5):                                            # pink all over
        x = LONG + 86 + 62 * i
        d, f, s = axes(x, 22 * (-1) ** i)
        person(w, at(x, 22 * (-1) ** i, ICE + 11), W.unit(d + f * 0.25), f, C, (B, A)[i % 2], (1.5, 0.3) if i % 2 else (0.3, 1.5), 0.88)
    d, f, s = axes(LONG + 460, 0)
    home(w, d, -f, C, B, 1.7, 1, A)
    c = d * (rise(d) + 2)
    w.part = "smoke"
    for k in range(9):
        w.plate(c + d * (238 + 34 * k) + s * (30 + 30 * math.sin(0.7 * k)) + f * 10 * k, W.unit(d + s * math.sin(k)), f, (26 + 6 * k, 14, 28 + 6 * k), W.BLUE)
    d, f, s = axes(-LONG - 118, -112)                             # times them
    c = at(-LONG - 118, -112, ICE + 9)
    w.part = "chair"
    for g in (-1, 1):
        for y in (-1, 1):
            stick(w, c + s * 26 * g + f * 26 * y, c + s * 17 * g + f * 15 * y + d * 108, 7, 7, C)
    w.plate(c + d * 112, d, f, (42, 7, 42), C)
    person(w, c + d * 117, d, f, B, B, (2.0, 0.4), 1.0)


def shore(w):
    made = []
    k = 0
    for i in range(520):
        d = spot(2.399963 * i, math.acos(0.26 - 1.24 * (i + 0.5) / 520))
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q < 1.36 or any(d @ e > 0.974 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, UP)
        c = d * (rise(d) + 2)
        if k % 8 == 0:
            home(w, d, f, C, W.BLUE, 0.95, 1, C)
            continue
        z = 0.8 + 0.4 * ((k * 0.618) % 1)
        w.part = "trunk"
        stick(w, c, c + d * 30 * z, 11, 11, C)
        w.part = "pine"
        for h in range(4):
            hoop(w, c + d * (36 + 28 * h) * z, d, f, (33 - 7 * h) * z, 7, 33 * z, 8, (B, B, A)[k % 3:k % 3 + 1], 0.85)


def lake(w):
    def paint(d, i, h):
        if under(d):
            return ("water", A, False, 0)
        q = math.acos(max(-1.0, min(1.0, d @ UP)))
        if q < 1.32:
            return ("frozen", W.BLUE, False, 0)
        return ("snow", C if (i + h) % 2 else W.BLUE, (i + 2 * h) % 3 == 0, 0)
    ground(w, rise, 50, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    pool(w)
    crowd(w)
    ice(w)
    shore(w)
    lake(w)
    core(w)
    air.fill(w, "sledge", "river", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="hat")
    land.first(w, "hat", "head", "arm", "man", "swimmer", "breath", "wash", "rope", "ladder", "chair", "smoke", "window", "house", "roof", "thick", "ice", "trunk", "pine", "water", "frozen", "snow", "core")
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
    "whole": look(-F * 420 + S * 560 + UP * 1010, UP * 470, 104, UP),
    "lanes": look(at(-250, 0, 215), at(60, 0, 40), 104, UP),
    "under": look(at(-236, 60, 62), at(60, 20, 52), 104, UP),
    "swim": look(at(170, 2, 100), at(-120, 10, 50), 104, UP),
    "run": look(at(330, 190, 210), at(620, 0, 130), 104, UP),
    "far": look(F * 900 - S * 420 + UP * 560, UP * 300, 104, UP),
}
PARTS = {"nucleus": "Icebloom", "membrane": "Crazing", "cytoplasm": ("Thaw", "even"), "sky": "Highboard"}
FLORA = [
    {"species": "Holly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Spruce", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.43},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Peacock", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paradisaea", "Charge", 4), ("Smilodon", "Mass", 2), ("Elasmotherium", "Space", 2), ("Megaloceros", "Time", 2), ("Caprella", "Mass", 4))]
HIVES = []
