"""A room in a palace with little bits of mirror stuck all over the walls and the ceiling, and one candle.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lightjusttheone"
SEED = 4334
NAME = "Now Blow It Out and Do It Again"
DESCRIPTION = "The queen liked to sleep outside so that she could see the stars. Then it was winter, so the king had the stars brought in. There are two million pieces of looking glass up there, each about as big as your thumbnail, set in white plaster and not one of them quite level. You go in and it is as black as a boot. Then a man in a turban lights one candle and holds it up, and walks. Everybody says oh. They all say it, every time, the man has been counting. You can see yourself up there forty thousand times, all of you with your mouths open. Fly in between the pillars, straight up into the biggest dome, and round the candle to watch the stars move"
ORIGIN = {
    "maker": "a king whose wife liked to sleep outside",
    "today": "two million bits of looking glass, none of them quite level",
    "needs": "a match",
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


BIG, WALL, SPRING = 176.0, 352.0, 236.0


def rise(d):
    return R + 6


def place(q, rho, h):
    a = rho / (R + 70)
    return (UP * math.cos(a) + (F * math.cos(q) + S * math.sin(q)) * math.sin(a)) * (R + h)


def way(q, rho):
    u = W.unit(place(q, rho, 0))
    o = W.unit((F * math.cos(q) + S * math.sin(q)) - u * (u @ (F * math.cos(q) + S * math.sin(q))))
    return u, o, np.cross(u, o)


def star(q, t):
    """the pattern on the inside of the dome: t from the rim to the top"""
    p = 16 * q / math.tau
    k = abs(p - round(p)) * 2
    if t > 0.90:
        return C
    if t > 0.58 and k < (0.90 - t) * 3.0:
        return A
    p = 8 * q / math.tau + 0.5
    k = abs(p - round(p)) * 2
    if 0.10 < t < 0.62 and k < 0.75 * min(t - 0.10, 0.62 - t) * 2.6:
        return B
    if t < 0.08:
        return C
    return W.BLUE


def dome(w):
    rows = 17
    w.part = "mirror"
    for j in range(rows):
        t = (j + 0.5) / rows
        g = t * math.pi / 2
        rho, h = BIG * math.cos(g), SPRING + 14 + BIG * 1.05 * math.sin(g)
        n = max(6, 16 * round(math.tau * rho / 20 / 16)) if rho > 40 else 8
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            u, o, s = way(q, rho)
            wob = 0.24
            v = W.unit(-(o * math.cos(g) + u * math.sin(g)) + s * wob * math.sin(12.9 * i + 7.1 * j) + u * wob * math.cos(9.7 * i + 4.3 * j))
            w.plate(place(q, rho, h), v, s, (BIG * math.pi / 2 / rows * 0.86, 6, math.tau * rho * (1 + h / R * 0.25) / n * 0.84), star(q, t))


def ceiling(w):
    # small round hollows over the walk, one to each bay
    w.part = "mirror"
    rows = 8
    for j in range(rows):
        rho = BIG + 12 + (WALL - BIG - 16) * (j + 0.5) / rows
        n = 16 * round(math.tau * rho / 23 / 16)
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            p = 8 * q / math.tau
            e = math.hypot((p - math.floor(p) - 0.5) * 2.3, (rho - (BIG + WALL) / 2) / 80)
            h = SPRING + 8 + 56 * math.sqrt(max(0.0, 1 - min(1, e) ** 2))
            u, o, s = way(q, rho)
            v = W.unit(-u + s * 0.26 * math.sin(11.3 * i + 5 * j) + o * 0.26 * math.cos(8.1 * i + 3 * j))
            w.plate(place(q, rho, h), v, s, ((WALL - BIG) / rows * 0.86, 6, math.tau * rho * 1.28 / n * 0.86), C if e < 0.24 else A if e < 0.55 else W.BLUE if e < 0.95 else B)


def pillars(w):
    for i in range(8):
        q = math.tau * i / 8
        for rho in (BIG + 4,):
            u, o, s = way(q, rho)
            c = place(q, rho, 8)
            for h in range(7):
                w.part = "pillar"
                y = 14 + 27 * h
                r = (22, 15, 13, 13, 13, 15, 23)[h]
                hoop(w, c + u * y, u, o, r, 8, 25, 6, (A, W.BLUE) if h in (0, 6) else (W.BLUE, C) if h % 2 else (C, W.BLUE), 0.0, 0.5 * (h % 2))
        for j in range(10):                                       # and the scalloped arches between
            t = (j + 0.5) / 10
            qq = q + math.tau / 8 * t
            y = SPRING - 36 + 34 * math.sin(math.pi * t) + 5 * abs(math.sin(5 * math.pi * t))
            u, o, s = way(qq, BIG + 4)
            w.part = "arch"
            w.plate(place(qq, BIG + 4, y), W.unit(u - s * 0.55 * math.cos(math.pi * t)), s, (24, 8, math.tau * (BIG + 4) * 1.32 / 80 * 0.95), C if j % 2 else W.BLUE)


def walls(w):
    rows, n = 9, 80
    for j in range(rows):
        h = 20 + 25 * j
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            p = 8 * q / math.tau
            k = abs(p - math.floor(p) - 0.5) * 2
            if k < 0.52 and h < 150 + 40 * (1 - (k / 0.52) ** 2):
                continue                                          # eight doors
            u, o, s = way(q, WALL)
            w.part = "wall"
            hue = B if k > 0.8 and 1 < j < 8 and (i + j) % 2 else A if j == 8 else C if (3 * i + 5 * j) % 11 == 0 else W.BLUE
            w.plate(place(q, WALL, h), W.unit(-o + u * 0.2 * math.sin(7 * i + 3 * j) + s * 0.2 * math.cos(5 * i + 9 * j)), s, (22.5, 6, math.tau * WALL * 1.05 * (1 + h / R * 0.6) / n * 0.88), hue)


def candle(w):
    u, o, s = way(0.0, 0.0)
    c = place(0.0, 26.0, 9)
    u = W.unit(c)
    person(w, c, u, F, C, C, (0.5, 2.75), 0.95)
    q = c + u * 126 + S * 19 + F * 5
    w.part = "candle"
    w.plate(q, F, u, (9, 9, 44), W.BLUE)
    w.part = "flame"
    for h, (r, y) in enumerate(((6, 29), (9, 38), (6, 49))):
        hoop(w, q + u * y, u, F, r, 5, 11, 5, (C,), (-0.4, 0, 0.6)[h])
    n = 0
    for rho, m in ((104, 10), (228, 20), (290, 24)):              # everybody says oh
        for i in range(m):
            a = math.tau * (i + 0.5) / m + 0.1 * math.sin(3 * i)
            if rho > 200 and i % 5 == 2:
                continue
            n += 1
            u, o, s = way(a, rho)
            person(w, place(a, rho, 8), W.unit(u + o * 0.16), -o, (B, A, W.BLUE)[n % 3], (C, B, A)[(n // 2) % 3], (2.5, 0.4) if n % 4 == 0 else (0.5, 0.5), 0.62)


def palace(w):
    for i in range(16):                                           # little pavilions on the roof edge
        q = math.tau * (i + 0.5) / 16
        u, o, s = way(q, WALL + 46)
        c = place(q, WALL + 46, 8)
        big = i % 2 == 0
        w.part = "turret"
        for h in range(5 if big else 3):
            hoop(w, c + u * (20 + 38 * h), u, o, 30, 8, 36, 8, (B, W.BLUE) if h % 2 else (W.BLUE, B))
        y = 200 if big else 124
        w.part = "cupola"
        for h, (r, t) in enumerate(((37, -0.2), (33, 0.5), (18, 1.4))):
            hoop(w, c + u * (y + 14 + 21 * h), u, o, r, 9, 21, 7, (C,), t)
        w.plate(c + u * (y + 82), o, u, (6, 6, 30), A)


def town(w):
    def clear(d, x, z):
        return d @ UP > math.cos(500 / (R + 70))

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.01)
        c = d * (R + 8)
        if k % 4 == 0:
            w.part = "tree"
            stick(w, c, c + d * 60, 10, 10, C)
            for h in range(7):
                a = math.tau * h / 7
                o = f * math.cos(a) + np.cross(d, f) * math.sin(a)
                w.plate(c + d * 62 + o * 24, W.unit(d + o * 0.5), o, (13, 5, 42), A)
        else:
            home(w, d, f, (B, W.BLUE, W.BLUE)[k % 3], (C, A, C)[k % 3], 0.92, 1 + k % 2, C if k % 3 else A)
    spread(w, 150, clear, put)


def floor(w):
    def paint(d, i, h):
        a = math.acos(max(-1.0, min(1.0, d @ UP))) * (R + 70)
        if a < WALL:
            return ("floor", W.BLUE if (int(a / 44) + 0) % 2 else B, False, 0)
        return ("land", W.BLUE if (i + 2 * h) % 5 else C, a > 520 and (i + h) % 2 == 0, 0)
    ground(w, rise, 54, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (B, 0))


def build(w):
    candle(w)
    dome(w)
    ceiling(w)
    pillars(w)
    walls(w)
    palace(w)
    town(w)
    floor(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    candle(w)
    dome(w)
    ceiling(w)
    pillars(w)
    walls(w)
    palace(w)
    town(w)
    floor(w)
    core(w)
    air.fill(w, "candle", "trail", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="star")
    land.first(w, "hat", "head", "arm", "man", "flame", "candle", "mirror", "arch", "pillar", "wall", "cupola", "turret", "window", "house", "roof", "tree", "floor", "land", "core", "core")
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
    "whole": look(F * 760 + S * 560 + UP * 900, UP * 560, 104, UP),
    "dome": look(place(0.6, 62, 60), place(0.6, 0.0, 420), 104, F),
    "oh": look(place(2.2, 262, 118), place(0.4, 40, 200), 104, UP),
    "candle": look(place(3.4, 120, 190), place(0.2, 40, 170), 104, UP),
    "walk": look(place(0.39, 262, 120), place(1.4, 268, 170), 104, UP),
    "far": look(-F * 960 - S * 520 + UP * 420, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Heisstandingin", "cytoplasm": ("Birthday", "even"), "sky": "Armsfolded"}
FLORA = [
    {"species": "BleedingHeart", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Moonwort", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Wolf", "Time", 2), ("Zeus", "Mass", 4), ("Duskbat", "Charge", 4), ("Wisp", "Space", 4), ("Deinopis", "Time", 4))]
HIVES = []
