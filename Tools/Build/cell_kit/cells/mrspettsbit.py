"""A quilt that a whole village has been sewing since the spring, laid over the hill to see if it fits.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mrspettsbit"
SEED = 4316
NAME = "It Nearly Fits the Hill"
DESCRIPTION = "Everybody was asked for a square. That was in April, and there are four hundred of them now, and no two people agreed what size a square is. There is one with a tractor on it and one with a fish, and one that is only a sock. Today they have carried it up and laid it over the whole hill, and there are sixty people kneeling round the edge with needles as long as spades, sewing it on to the next bit. A cow has got under it. Fly up over the patches along the stitches, past somebody on a ladder of cushions with the thread, and in under the edge where the cow is"
ORIGIN = {
    "maker": "four hundred people who were asked for a square",
    "today": "needles as long as spades and nobody measuring",
    "needs": "a cow",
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


CELL = 88.0
NX = 9
NZ = 6


def rise(d):
    q = math.acos(max(-1.0, min(1.0, d @ UP)))
    a = math.atan2(d @ S, d @ F)
    b = math.acos(max(-1.0, min(1.0, d @ W.unit(UP + F * 0.62 + S * 0.3))))
    y = 190 * math.exp(-((q / 0.52) ** 2)) + 105 * math.exp(-((b / 0.30) ** 2))
    return R + 6 + y + 30 * smooth(1.4, 2.0, q) * (1 + math.sin(3 * a + 3 * q))


def on(x, z, h):
    d, f, s = axes(x, z)
    return d * (rise(d) + h)


def patch(w, x, z, h, hue, k, lift=None):
    lift = lift or (lambda x, z: 0)
    e = CELL / 2
    p = [[on(x + g * e, z + y * e, h + lift(x + g * e, z + y * e)) for y in (-1, 1)] for g in (-1, 1)]
    u = p[1][0] + p[1][1] - p[0][0] - p[0][1]
    v = p[0][1] + p[1][1] - p[0][0] - p[1][0]
    c = (p[0][0] + p[0][1] + p[1][0] + p[1][1]) / 4
    n = W.unit(np.cross(v, u))
    n = n if n @ c > 0 else -n
    lu, lv = float(np.linalg.norm(u)) / 2, float(np.linalg.norm(v)) / 2
    u, v = W.unit(u), W.unit(np.cross(n, u))
    w.part = "patch"
    w.plate(c, n, u, (lv * 0.93, 9, lu * 0.93), hue)
    other = {A: C, B: A, C: B, W.BLUE: C}[hue]
    w.part = "picture"
    c = c + n * 9
    m = k % 9
    if m == 0:                                                    # a tractor
        w.plate(c + u * 4 + v * 3, n, u, (18, 7, 38), other)
        w.plate(c - u * 9 + v * 17, n, u, (15, 7, 16), other)
        hoop(w, c - u * 13 - v * 13, n, u, 9, 5, 7, 7, (W.BLUE,))
        w.plate(c + u * 18 - v * 14, n, u, (11, 7, 11), W.BLUE)
    elif m == 1:                                                  # a fish
        w.plate(c + u * 4, n, W.unit(u + v), (24, 7, 24), other)
        for g in (-1, 1):
            w.plate(c - u * 24 + v * 9 * g, n, W.unit(-u + v * g * 0.9), (9, 7, 21), other)
    elif m == 2:                                                  # only a sock
        w.plate(c + v * 8, n, v, (18, 7, 38), other)
        w.plate(c + u * 12 - v * 18, n, u, (15, 7, 34), other)
        w.plate(c + v * 32, n, v, (21, 7, 8), W.BLUE)
    elif m == 3:
        for i in range(6):
            o = u * math.cos(math.tau * i / 6) + v * math.sin(math.tau * i / 6)
            w.plate(c + o * 21, n, o, (13, 7, 22), other)
        w.plate(c, n, u, (13, 9, 13), W.BLUE)
    elif m == 4:
        for g in (-1, 0, 1):
            w.plate(c + v * 24 * g, n, u, (10, 7, 66), other)
    elif m == 5:                                                  # a house
        w.plate(c - v * 9, n, u, (30, 7, 38), other)
        for g in (-1, 1):
            w.plate(c + v * 16 + u * 12 * g, n, W.unit(u - v * g * 0.9), (9, 7, 34), W.BLUE)
    elif m == 6:
        for i in range(9):
            if i % 2 == 0:
                w.plate(c + u * 24 * (i % 3 - 1) + v * 24 * (i // 3 - 1), n, u, (22, 7, 22), other)
    elif m == 7:                                                  # a heart
        for g in (-1, 1):
            w.plate(c + u * 9.5 * g + v * 2, n, W.unit(v + u * g * 0.75), (17, 7, 39), other)
    else:
        for i in range(5):
            o = u * math.cos(math.tau * i / 5 + 0.3) + v * math.sin(math.tau * i / 5 + 0.3)
            w.plate(c + o * 17, n, o, (9, 7, 33), other)
    return n, u, v


def quilt(w):
    def cow(x, z):                                                # it has got under
        return 62 * math.exp(-(((x + 210) / 62) ** 2) - (((z - 150) / 84) ** 2))
    for i in range(-NX, NX + 1):
        for j in range(-NZ, NZ + 1):
            x, z = CELL * i * 0.98, CELL * j * 0.98
            if (abs(i) / (NX + 0.4)) ** 3 + (abs(j) / (NZ + 0.4)) ** 3 > 1:
                continue
            k = 5 * i + 7 * j + i * j
            hue = (B, C, A, B, W.BLUE)[(2 * i + j) % 5]
            patch(w, x, z, 20, hue, k % 9 + 9, cow)
            w.part = "stitch"
            for g in range(3):
                for a, b in ((0.5, 0), (0, 0.5)):
                    y = (g - 1) / 3
                    p = on(x + CELL * 0.98 * (a or y), z + CELL * 0.98 * (b or y), 27 + cow(x + CELL * a, z + CELL * b))
                    d, f, s = axes(x, z)
                    w.plate(p, d, s if a else f, (6, 6, 17), W.BLUE)


def sewing(w):
    n = 0
    for k in range(58):
        a = math.tau * k / 58
        r = 1 / ((abs(math.cos(a)) / (CELL * NX * 1.02)) ** 3 + (abs(math.sin(a)) / (CELL * NZ * 1.08)) ** 3) ** (1 / 3)
        x, z = (r + 48) * math.cos(a), (r + 48) * math.sin(a)
        d, f, s = axes(x, z)
        go = -W.unit(turned(d, UP))
        go = turned(d, UP)
        n += 1
        c = d * (rise(d) + 3)
        person(w, c, W.unit(d + go * 0.35), go, (A, C, W.BLUE, B)[n % 4], (W.BLUE, B, C)[n % 3], (1.5, 2.2), 0.86)
        t = np.cross(d, go)
        w.part = "needle"
        v = W.unit(d * (0.7 - 0.5 * (n % 2)) - go * 0.7 + t * 0.4)
        p = c + d * 84 + go * 38 + t * 20
        w.plate(p, W.unit(np.cross(v, d)), v, (6, 6, 92), C)
        w.part = "thread"
        q = p + v * 46
        e = c + go * 88 + d * 34
        last = q
        for j in range(5):
            h = (j + 1) / 5
            m = q + (e - q) * h + d * 26 * math.sin(math.pi * h)
            stick(w, last, m, 5, 5, C)
            last = m
    d, f, s = axes(-210, 150)                                     # that is the end with the tail
    x, z = -30, CELL * NZ + 150
    d, f, s = axes(x, z)
    c = d * (rise(d) + 3)
    for g in range(7):                                            # a ladder of cushions
        w.part = "cushion"
        w.plate(c + d * (14 + 26 * g) + f * 5 * math.sin(2 * g), W.unit(d + s * 0.08 * math.sin(g)), W.unit(f + s * 0.4 * math.sin(g)), (66, 23, 66), (B, C, A)[g % 3])
    person(w, c + d * 192, d, -s, W.BLUE, C, (2.6, 1.3), 1.0)
    w.part = "reel"
    hoop(w, c + f * 170 + d * 54, s, d, 40, 14, 92, 14, (C,))
    for g in (-1, 1):
        hoop(w, c + f * 170 + d * 54 + s * 56 * g, s, d, 30, 40, 9, 9, (W.BLUE,), 1.5)


def valley(w):
    made = []
    k = 0
    for i in range(460):
        d = spot(2.399963 * i, math.acos(0.30 - 1.28 * (i + 0.5) / 460))
        x, z = math.atan2(d @ F, d @ UP) * R, math.asin(max(-1, min(1, d @ S))) * R
        if abs(x) < 1010 and abs(z) < 660 or any(d @ e > 0.966 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if k % 3 == 0:
            home(w, d, f, W.BLUE, (C, B)[k % 2], 0.95, 1, C)
        elif k % 3 == 1:                                          # the rest of them
            w.part = "cow"
            w.plate(c + d * 42, d, f, (30, 34, 66), W.BLUE)
            w.plate(c + d * 44 + f * 2, d, f, (32, 20, 22), B)
            w.plate(c + d * 56 + f * 44, W.unit(d + f * 0.4), f, (20, 20, 27), C)
            for g in (-1, 1):
                for y in (-1, 1):
                    stick(w, c + s * 10 * g + f * 24 * y, c + s * 10 * g + f * 24 * y + d * 25, 8, 8, B)
        else:
            w.part = "tree"
            stick(w, c, c + d * 36, 12, 12, C)
            hoop(w, c + d * 56, d, f, 32, 8, 38, 9, (A,), 0.15)
            hoop(w, c + d * 86, d, f, 20, 7, 32, 9, (A,), 0.9)


def hill(w):
    def paint(d, i, h):
        return ("grass", (A, C, B)[(i + h) % 3], (i + 2 * h) % 3 == 0 and d @ UP < 0.1, 0)
    ground(w, rise, 48, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    quilt(w)
    sewing(w)
    valley(w)
    hill(w)
    core(w)
    air.fill(w, "scissors", "washing", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="button")
    land.first(w, "hat", "head", "arm", "man", "stitch", "thread", "needle", "picture", "cushion", "reel", "patch", "window", "cow", "house", "roof", "tree", "grass", "core")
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
    "whole": look(S * 620 + F * 200 + UP * 1010, UP * 540, 104, UP),
    "patches": look(on(-330, 60, 150), on(120, 0, 10), 104, UP),
    "edge": look(on(180, 720, 190), on(-60, 420, 30), 104, UP),
    "cow": look(on(-420, 330, 130), on(-190, 130, 50), 104, UP),
    "cushions": look(on(-240, 800, 150), on(0, 620, 150), 104, UP),
    "far": look(-F * 880 - S * 560 + UP * 620, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Tortoises", "membrane": "Sittinggiant", "cytoplasm": ("Linen", "clumps"), "sky": "Patchwork"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ichneumon", "Mass", 4), ("Alucita", "Time", 4), ("Badger", "Space", 4), ("StagBeetle", "Charge", 4), ("Panorpa", "Charge", 4))]
HIVES = []
