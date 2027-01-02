"""Big round steps going down into the ground like the seats round a circus ring, with something different growing on every step.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "takeyourcoatoff"
SEED = 4346
NAME = "Take Your Coat Off as You Go Down"
DESCRIPTION = "At the top it is freezing. You go down one step, by four stones that stick out of the wall, and it is a little bit less freezing. There are twelve steps, and by the last one you are in your vest. Somebody six hundred years ago worked out that if you dig a hole the right shape then every ring of it has got its own weather, so they had the potatoes at the top, and then the beans, and the corn, and right down in the middle in the sun there was something they were just trying out. It has never once filled up with rain and nobody can find the plughole. There is a llama on step four who should not be there. Fly round and down from ring to ring to the little green circle in the bottom, and look up"
ORIGIN = {
    "maker": "somebody who had thought about it for a very long time",
    "today": "twelve rings, and a different kind of day in each",
    "needs": "to know where the water goes",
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


RINGS, HIGH, OUT, FIRST = 12, 26.0, 27.0, 56.0
LAST = FIRST + OUT * (RINGS - 1)
FLOOR = R + 16.0
TOPS = FLOOR + HIGH * (RINGS - 1)
RIM = math.atan2(LAST, TOPS)
CREST = math.hypot(LAST, TOPS)


def rise(d):
    t = math.acos(max(-1.0, min(1.0, d @ UP)))
    q = math.atan2(d @ S, d @ F)
    out = (CREST + 4 - R - 6) * smooth(1.18, RIM + 0.10, t)
    peaks = 230 * smooth(1.0, 1.5, t) * smooth(2.5, 1.7, t) * (0.6 + 0.4 * math.sin(5 * q + 0.6)) * (0.8 + 0.2 * math.cos(3 * q))
    return R + 6 + out + peaks


def spot2(q, rho, y=0.0):
    return UP * (FLOOR + y) + (F * math.cos(q) + S * math.sin(q)) * rho


def way(q):
    o = F * math.cos(q) + S * math.sin(q)
    return o, S * math.cos(q) - F * math.sin(q)


CROP = (A, C, B)


def rings(w):
    for i in range(RINGS):
        rho = FIRST + OUT * i
        y = HIGH * i
        if i == 0:
            w.part = "floor"
            for j, r in enumerate((14, 41)):
                n = 6 + 9 * j
                for k in range(n):
                    o, t = way(math.tau * k / n)
                    w.plate(UP * FLOOR + o * r, UP, t, (25, 8, math.tau * r / n * 0.94), A)
            continue
        n = max(12, round(math.tau * rho / 42))
        for k in range(n):
            q = math.tau * (k + 0.5 * (i % 2)) / n
            o, t = way(q)
            w.part = "wall"
            w.plate(spot2(q, rho - OUT + 2, y - HIGH / 2 - 1), -o, t, (HIGH - 5, 7, math.tau * (rho - OUT) / n * 0.95), W.BLUE if (k + i) % 4 else C)
            w.part = "floor"
            w.plate(spot2(q, rho - OUT / 2 + 1, y), UP, t, (OUT - 2, 7, math.tau * (rho - OUT / 2) / n * 0.95), CROP[i % 3])


def crops(w):
    for i in range(1, RINGS):
        rho = FIRST + OUT * i - OUT / 2 + 2
        n = round(math.tau * rho / (22 if i % 3 else 26))
        for k in range(n):
            q = math.tau * (k + 0.3 * (i % 2)) / n
            if abs(math.sin(2 * q + 0.3)) < 0.10:
                continue
            o, t = way(q)
            c = spot2(q, rho, HIGH * i + 4)
            hue = CROP[(i + 1) % 3]
            w.part = "crop"
            if i % 3 == 0:                                        # corn
                w.plate(c + UP * 16, o, UP, (5, 5, 31), A)
                w.plate(c + UP * 25 + t * 4, t, UP, (6, 6, 13), C)
                if k % 2:
                    w.plate(c + UP * 14 - t * 5, W.unit(t + UP * 0.5), UP, (5, 3, 17), A)
            elif i % 3 == 1:                                      # potatoes
                for g in (-1, 1):
                    w.plate(c + UP * 6 + t * 5 * g, W.unit(UP + t * g * 0.8), o, (11, 4, 14), hue)
            else:                                                 # beans, up sticks
                for g in (-1, 1):
                    w.plate(c + UP * 13 + t * 4 * g, o, W.unit(UP - t * g * 0.35), (4, 4, 27), W.BLUE)
                w.plate(c + UP * 19, o, UP, (11, 6, 11), hue)
    w.part = "crop"                                               # what they were just trying out
    for h in range(4):
        hoop(w, UP * (FLOOR + 14 + 12 * h), UP, F, 13 - 2 * h, 6, 16, 4, (C, B)[h % 2:h % 2 + 1], -1.2 + 0.5 * h, 0.5 * (h % 2))
    w.plate(UP * (FLOOR + 24), F, UP, (6, 6, 44), A)


def stones(w):
    # four of them, sticking out of the wall
    for i in range(1, RINGS):
        for m in range(4):
            q = m * math.pi / 2 - 0.15
            rho = FIRST + OUT * (i - 1)
            o, t = way(q)
            for h in range(4):
                w.part = "stone"
                w.plate(spot2(q, rho - 7, HIGH * (i - 1) + 5 + 6 * h) + t * (8 * h - 12), UP, o, (8, 5, 17), C if CROP[(i - 1) % 3] is not C else W.BLUE)


def visitors(w):
    k = 0
    for i in range(RINGS):
        for m in range(3 if i else 1):
            k += 1
            q = m * math.pi / 2 - 0.15 + 0.2 + 0.05 * math.sin(3 * i) + (math.pi / 2 if i % 2 else 0)
            rho = FIRST + OUT * i - OUT / 2 + 2 if i else 34
            o, t = way(q)
            person(w, spot2(q, rho, HIGH * i + 5), UP, W.unit(-o + t * 0.6 * math.sin(k)), (W.BLUE, B, A, C)[k % 4], (C, A, B)[k % 3], (2.7, 2.4) if i < 3 else (0.4, 0.5), 0.40)
    q = 2.1                                                       # who should not be there
    o, t = way(q)
    llama(w, spot2(q, FIRST + OUT * 8 - OUT / 2 + 2, HIGH * 8 + 5), UP, t, 0.62, W.BLUE)


def llama(w, c, u, f, K, hue):
    s = np.cross(u, f)
    P = lambda x, y, z: c + (f * x + u * y + s * z) * K
    w.part = "llama"
    w.plate(P(0, 48, 0), u, f, (30 * K, 28 * K, 56 * K), hue)
    for a in (-20, 20):
        for b in (-9, 9):
            w.plate(P(a, 17, b), s, u, (8 * K, 8 * K, 33 * K), hue)
    w.plate(P(33, 82, 0), s, W.unit(u + f * 0.15), (14 * K, 14 * K, 48 * K), hue)
    w.plate(P(44, 108, 0), u, f, (14 * K, 13 * K, 28 * K), C)
    for b in (-6, 6):
        w.plate(P(36, 122, b), s, u, (4 * K, 5 * K, 17 * K), C)
    w.plate(P(0, 64, 0), u, s, (30 * K, 5 * K, 34 * K), C)


def tops(w):
    for i in range(16):                                           # with all of their coats on
        q = math.tau * i / 16 + 0.05 * math.sin(3 * i)
        o, t = way(q)
        d = W.unit(o * math.sin(RIM + 0.07) + UP * math.cos(RIM + 0.07))
        person(w, d * (rise(d) + 4), d, turned(d, -o), (B, A, C)[i % 3], (C, C, B)[i % 3], (0.8, 0.8) if i % 3 else (0.5, 2.5), 0.72)

    def clear(d, x, z):
        return d @ UP > math.cos(RIM + 0.17)

    def put(k, d, x, z):
        if rise(d) > R + 210 and d @ UP < 0.3:
            return
        f = turned(d, UP + F * 0.01)
        if k % 3 == 0:
            home(w, d, f, (W.BLUE, C)[k % 2], B, 0.85, 1, A)
        elif k % 3 == 1:
            llama(w, d * (rise(d) + 3), d, turned(d, F * math.cos(k) + S * math.sin(k) + UP * 0.1), 0.95, (W.BLUE, B, W.BLUE)[k % 9 // 3])
        else:
            w.part = "tuft"
            c = d * (rise(d) + 3)
            s = np.cross(d, f)
            for h in range(5):
                g = math.tau * h / 5
                o = f * math.cos(g) + s * math.sin(g)
                w.plate(c + d * 18 + o * 17, W.unit(o - d * 0.6), W.unit(d + o * 0.6), (9, 4, 34), C)
    spread(w, 120, clear, put)


def hills(w):
    def paint(d, i, h):
        t = math.acos(max(-1.0, min(1.0, d @ UP)))
        if t < RIM + 0.02:
            return None
        y = rise(d) - R
        if t > 1.1 and y > 190:
            return ("snow", W.BLUE, False, 0)
        return ("land", A if t < 1.1 and (i + h) % 5 else (B if (i // 2 + h // 2) % 2 else C) if t > 1.1 else C, t > RIM + 0.2 and (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint, UP)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0 else (B, 0))


def build(w):
    visitors(w)
    stones(w)
    crops(w)
    rings(w)
    tops(w)
    hills(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    visitors(w)
    stones(w)
    crops(w)
    rings(w)
    tops(w)
    hills(w)
    core(w)
    air.fill(w, "boot", "steps", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "hat", "head", "arm", "man", "llama", "stone", "crop", "floor", "wall", "window", "house", "roof", "tuft", "snow", "land", "core", "core")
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
    "whole": look(F * 460 + S * 420 + UP * 1080, UP * 640, 104, UP),
    "down": look(spot2(0.5, 330, 400), spot2(3.4, 120, 60), 104, UP),
    "ring": look(spot2(1.2, 235, 262), spot2(3.0, 220, 190), 104, UP),
    "bottom": look(spot2(0.2, 66, 74), spot2(3.3, 260, 230), 104, UP),
    "up": look(spot2(0.8, 30, 60), spot2(0.8, 0, 500), 104, F),
    "far": look(-F * 860 - S * 620 + UP * 560, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Meander", "membrane": "Roundandup", "cytoplasm": ("Lawn", "layers"), "sky": "Trilithons"}
FLORA = [
    {"species": "MossCampion", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Welwitschia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Mass", 4), ("Paradisaea", "Charge", 4), ("Geococcyx", "Time", 4), ("Owlfly", "Space", 4), ("Drongo", "Charge", 4))]
HIVES = []
