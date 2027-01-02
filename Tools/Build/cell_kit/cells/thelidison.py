"""A street with one enormous rock lying on top of all the houses, instead of roofs.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thelidison"
SEED = 4338
NAME = "It Has Not Come Down So Far"
DESCRIPTION = "Nobody here has ever bought a tile. They found a place where the river had scooped out the bottom of the cliff, and they built a front on it, with a door and two windows and a geranium, and that was a house. The rock is as thick as four churches and it goes right out over the street and comes down on the other side, so the street is indoors as well. It is always the same temperature. People in the cafe look up, and then they look at their coffee. Everybody who has just arrived walks with a bit of a stoop. Fly along the street under the rock between the white house fronts, past the people having lunch, and up over the top, where there is an olive grove and a goat"
ORIGIN = {
    "maker": "a river, and then some people who did not like carrying tiles",
    "today": "half a street, and a cliff to finish it",
    "needs": "a bit of a stoop",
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


LONG = 560.0


def rise(d):
    x, z = flat(d)
    return R + 6


def gap(x, q):
    """where the rock stops, so that you can see out"""
    return -40 < x < 285 and q < 0.98


def shell(x, q, r, high):
    k = 1 + 0.055 * math.sin(0.013 * x + 2.1 * q) + 0.04 * math.sin(0.031 * x - 3 * q)
    return at(x, r * math.cos(q) * k, 26 + (high - 26) * math.sin(q) * k)


def slab(w, r, high, part, sign, n, long):
    nx = round(2 * LONG / long)
    for i in range(nx):
        x = -LONG + 2 * LONG * (i + 0.5) / nx
        for j in range(n):
            q = math.pi * (j + 0.5) / n
            if gap(x, q):
                continue
            p = shell(x, q, r, high)
            a, b = shell(x, q - 0.03, r, high), shell(x, q + 0.03, r, high)
            e, g = shell(x - 6, q, r, high), shell(x + 6, q, r, high)
            v, t = W.unit(b - a), W.unit(g - e)
            o = W.unit(np.cross(v, t))
            if o @ (p - at(x, 0, 40)) < 0:
                o = -o
            size = np.linalg.norm(b - a) / 0.06 * math.pi / n
            w.part = part
            wob = 0.16
            hue = (W.BLUE if (3 * i + 7 * j) % 5 == 0 else B) if sign > 0 else (B if (2 * i + 5 * j) % 7 else W.BLUE)
            w.plate(p, W.unit(o + t * wob * math.sin(5 * i + 3 * j) + v * wob * math.cos(3 * i + 7 * j)), t, (size * 0.95, 13, np.linalg.norm(g - e) / 12 * 2 * LONG / nx * 0.95), hue)


def rock(w):
    slab(w, 186.0, 226.0, "under", -1, 13, 46.0)
    slab(w, 318.0, 372.0, "over", 1, 17, 56.0)
    for i in range(15):                                           # how thick it is
        q = math.pi * (i + 0.5) / 15
        for x, g in ((-LONG, -1), (LONG, 1)):
            for k in (0.17, 0.5, 0.83):
                p = shell(x, q, 186 + 132 * k, 226 + 146 * k)
                d, f, s = axes(x, 0)
                w.part = "cut"
                v = W.unit(shell(x, q, 318, 372) - shell(x, q, 186, 226))
                w.plate(p, f * g, v, (0.92 * math.pi * (200 + 146 * k) / 15, 11, 44), (C, B, W.BLUE)[(i + int(3 * k)) % 3])
    for i in range(7):
        x = -40 + 325 * (i + 0.5) / 7
        for k in (0.17, 0.5, 0.83):
            p = shell(x, 0.94, 186 + 132 * k, 226 + 146 * k)
            v = W.unit(shell(x, 0.94, 318, 372) - shell(x, 0.94, 186, 226))
            o = W.unit(shell(x, 0.80, 250, 300) - shell(x, 0.94, 250, 300))
            w.part = "cut"
            w.plate(p, W.unit(o - v * (o @ v)), v, (43, 11, 44), (C, B, W.BLUE)[(i + int(3 * k)) % 3])


def houses(w):
    k = 0
    for g in (-1, 1):
        for i in range(13):
            x = -516 + 86 * i
            if g > 0 and -84 < x < 326:
                continue
            k += 1
            high = (112, 138, 124, 146)[k % 4]
            z = 118 + 7 * math.sin(3.3 * k)
            d, f, s = axes(x, g * z)
            hue = W.BLUE if k % 4 else A
            w.part = "wallw"
            rows = 5
            for h in range(rows):
                for m in range(4):
                    dx = -30 + 20 * m
                    y = 8 + (high - 8) * (h + 0.5) / rows
                    if (m in (0, 3) and h == 3) or (m == 1 and h in (0, 1)) or (m == 3 and h == 1):
                        continue
                    w.plate(at(x + dx, g * z, y), -s * g, f, ((high - 8) / rows * 0.95, 8, 19.4 * (1 + y / R)), hue)
            w.part = "door"
            w.plate(at(x - 10, g * (z + 5), 32), -s * g, d, (17, 5, 46), C)
            w.part = "shutter"
            for m, h in ((0, 3), (3, 3), (3, 1)):
                y = 8 + (high - 8) * (h + 0.5) / rows
                w.plate(at(x - 30 + 20 * m, g * (z + 5), y), -s * g, f, (21, 4, 16), A if k % 4 else B)
                w.part = "pot"
                w.plate(at(x - 30 + 20 * m, g * (z - 10), y - 16), d, f, (8, 8, 17), C)
                w.part = "shutter"
            for m in (-1, 1):                                     # and the side of it, going into the rock
                w.part = "wallw"
                w.plate(at(x + 41 * m, g * (z + 30), high / 2 + 4), f * m, s, (high - 12, 6, 50), W.BLUE)


def cafe(w):
    n = 0
    for i in range(11):
        x = -470 + 92 * i
        z = 52 * (1 if i % 2 else -1)
        d, f, s = axes(x, z)
        c = at(x, z, 8)
        w.part = "table"
        hoop(w, c + d * 34, d, f, 11, 6, 21, 5, (C, W.BLUE), 5.0)
        stick(w, c, c + d * 30, 5, 5, C)
        for a in range(2 + i % 2):
            n += 1
            q = 2.2 * a + i
            o = f * math.cos(q) + s * math.sin(q)
            up = n % 3 == 0                                       # who is looking up
            person(w, c + o * 36 - d * 8, W.unit(d + o * (0.42 if up else 0.05)), -o, (A, B, W.BLUE)[n % 3], (C, A)[n % 2], (1.3, 1.3), 0.6)
    for i in range(15):                                           # who have just arrived
        x = -520 + 74 * i
        d, f, s = axes(x, 9 * math.sin(3 * i))
        person(w, at(x, 9 * math.sin(3 * i), 8), W.unit(d + f * 0.42), f, (B, W.BLUE, A)[i % 3], C, (0.7, 0.7), 0.62)


def lamps(w):
    for i in range(12):
        x = -500 + 91 * i
        d, f, s = axes(x, 0)
        w.part = "string"
        for m in range(6):
            z = -88 + 35 * m
            y = 152 - 26 * math.sin(math.pi * (m + 0.5) / 6)
            w.plate(at(x, z, y), d, s, (4, 4, 34), W.BLUE)
            if m % 2 == 0:
                w.part = "bulb"
                w.plate(at(x, z, y - 9), d, f, (10, 12, 10), C)
                w.part = "string"


def top(w):
    for i in range(26):
        x = -500 + 41 * i
        q = 1.62 + 0.52 * math.sin(2.4 * i)
        if gap(x, q - 0.1):
            continue
        p = shell(x, q, 318, 372)
        d, f, s = axes(x, 0)
        u = W.unit(p)
        o = W.unit(p - at(x, 0, 60))
        c = p + o * 6
        if i % 9 == 4:                                            # and a goat
            w.part = "goat"
            v = turned(u, F)
            t = np.cross(u, v)
            K = 1.15
            w.plate(c + u * 34 * K, u, v, (19 * K, 21 * K, 44 * K), W.BLUE)
            for a in (-15, 15):
                for b in (-7, 7):
                    w.plate(c + (v * a + t * b + u * 13) * K, t, u, (6 * K, 6 * K, 24 * K), W.BLUE)
            w.plate(c + (v * 31 + u * 50) * K, t, W.unit(v + u * 0.4), (14 * K, 12 * K, 24 * K), A)
            for b in (-1, 1):
                w.plate(c + (v * 21 + u * 66 + t * 5 * b) * K, t, W.unit(u - v * 0.6), (5 * K, 4 * K, 21 * K), C)
            continue
        w.part = "olive"
        stick(w, c, c + u * 30, 9, 9, C)
        hoop(w, c + u * 40, u, f, 24, 7, 22, 8, (A,), -0.3)
        hoop(w, c + u * 60, u, f, 18, 6, 25, 8, (A, W.BLUE), 0.7)


def outside(w):
    def clear(d, x, z):
        return abs(z) < 360 and abs(x) < 640

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.01)
        c = d * (R + 8)
        if k % 4 == 0:
            home(w, d, f, W.BLUE, C, 0.95, 1, A)
        else:
            w.part = "olive"
            stick(w, c, c + d * 32, 10, 10, C)
            hoop(w, c + d * 45, d, f, 27, 8, 25, 8, (A,), -0.2)
            hoop(w, c + d * 66, d, f, 19, 6, 27, 8, (W.BLUE, A), 0.7)
    spread(w, 110, clear, put)


def floor(w):
    def paint(d, i, h):
        x, z = flat(d)
        if d @ UP > 0 and abs(x) < 640 and abs(z) < 100:
            return ("street", W.BLUE if (i + h) % 2 else C, False, 0)
        if d @ UP > 0 and -40 < x < 285 and 150 < z < 330:
            return ("river", A, False, 0)
        return ("land", C if (i // 2 + h // 2) % 4 == 0 else W.BLUE, abs(z) > 340 and (i + h) % 2 == 0, 0)
    ground(w, rise, 52, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (B, 0))


def build(w):
    cafe(w)
    lamps(w)
    houses(w)
    top(w)
    rock(w)
    outside(w)
    floor(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    cafe(w)
    lamps(w)
    houses(w)
    top(w)
    rock(w)
    outside(w)
    floor(w)
    core(w)
    air.fill(w, "pot", "washing", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="house")
    land.first(w, "hat", "head", "arm", "man", "pot", "door", "shutter", "bulb", "string", "table", "wallw", "goat", "under", "cut", "over", "window", "house", "roof", "olive", "street", "river", "land", "core", "core")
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
    "whole": look(F * 460 + S * 960 + UP * 800, UP * 560, 104, UP),
    "street": look(at(-450, 6, 96), at(0, 0, 110), 104, axes(-450, 0)[0]),
    "lunch": look(at(-20, -20, 120), at(-330, 10, 90), 104, UP),
    "window": look(at(120, 330, 190), at(110, -60, 110), 104, UP),
    "top": look(at(-130, 20, 510), at(270, -20, 400), 104, UP),
    "far": look(-F * 900 - S * 560 + UP * 520, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Pumice", "membrane": "Flats", "cytoplasm": ("Kerbside", "layers"), "sky": "Skylights"}
FLORA = [
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Mouse", "Mass", 4), ("Cockroach", "Time", 4), ("Dachshund", "Charge", 4), ("Dryocopus", "Space", 4), ("Greyhound", "Mass", 4))]
HIVES = []
