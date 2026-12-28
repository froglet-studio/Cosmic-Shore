"""A harbour full of junks with red sails like fans, all trying to get out on the same tide.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sailslikefans"
SEED = 4317
NAME = "Nobody Has Hit Anybody Yet"
DESCRIPTION = "There are thirty of them, with high backs like armchairs and an eye painted on each side of the front so that the boat can see where it is going. The sails go up with sticks across them, like fans, and they rattle. Everybody lives on board. There is a grandmother steaming dumplings on one, and a pig on the next, and washing on all of them. The tide only stays for an hour. A small boy in a tub is selling oranges in the middle of it all. Fly out through the harbour mouth between the red sails, round the back of the biggest one where the kitchen is, and low over the oranges"
ORIGIN = {
    "maker": "grandmothers, and the boats they were born on",
    "today": "thirty junks and one hour of tide",
    "needs": "a boy in a tub with oranges",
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


def rise(d):
    x, y, z = float(d @ F), float(d @ UP), float(d @ S)
    q = math.acos(max(-1.0, min(1.0, y)))
    a = math.atan2(z, x)
    land = smooth(1.62, 1.86, q + 0.16 * math.sin(3 * a) + 0.10 * math.sin(7 * a + 1)) * smooth(0.10, 0.36, abs(math.atan2(math.sin(a - 0.4), math.cos(a - 0.4))))
    return R + 6 + 5 * math.sin(9 * x + 4 * z) * (1 - land) + land * (46 + 62 * smooth(1.8, 2.5, q) * (1 + math.sin(5 * a + 4 * q)))


def isle(d):
    return rise(d) > R + 22


def junk(w, d, f, z, k):
    # with high backs like armchairs
    s = np.cross(d, f)
    c = d * (R + 4)

    def p(x, y, h):
        return c + (f * x + s * y + d * h) * z

    def deck(x):
        return 44 + 44 * max(0, -x - 0.3) ** 1.2 * 1.5 + 30 * max(0, x - 0.5)

    def beam(x):
        return (46 - 24 * max(0, x) ** 2 - 8 * max(0, -x) ** 3)
    n = 9
    w.part = "hull"
    for i in range(n):
        x = -1 + 2 * (i + 0.5) / n
        for g in (-1, 1):
            for h in range(2):
                b = beam(x) * (0.72 + 0.28 * h)
                y = deck(x) * (0.28 + 0.50 * h)
                w.plate(p(132 * x, g * b, y), W.unit(s * g - d * 0.35 * (1 - h)), W.unit(f - s * g * 0.36 * max(0, x) + d * 0.22 * (x if h else 0)), (deck(x) * 0.48 * z, 8, 264 / n * 0.95 * z), B if h else W.BLUE)
        w.part = "deck"
        w.plate(p(132 * x, 0, deck(x) * 0.80), W.unit(d - f * 0.2 * (x < -0.3)), f, (beam(x) * 1.7 * z, 7, 264 / n * 0.93 * z), B if x < -0.3 else W.BLUE)
        w.part = "hull"
    w.plate(p(136, 0, 44), W.unit(f + d * 0.3), s, (56 * z, 9, 40 * z), C)
    w.part = "stern"
    for h in range(3):
        w.plate(p(-138 - 5 * h, 0, 34 + 32 * h), W.unit(-f - d * 0.2), s, (30 * z, 9, (72 + 5 * h) * z), (B, W.BLUE, C)[h])
    w.part = "eye"
    for g in (-1, 1):                                             # so that it can see where it is going
        hoop(w, p(112, 33 * g, 42), W.unit(s * g + f * 0.5), d, 10 * z, 4, 6, 8, (W.BLUE,), 0)
        w.plate(p(114, 36 * g, 42), W.unit(s * g + f * 0.5), d, (9 * z, 7, 9 * z), A)
    for m, (x0, tall, wide, lean) in enumerate(((78, 176, 76, 0.16), (-14, 270, 118, 0.0), (-104, 170, 60, -0.14))):
        v = W.unit(d + f * lean)
        o = p(x0, 0, deck(x0 / 132) * 0.8)
        w.part = "mast"
        for h in range(4):
            w.plate(o + v * tall * z * (h + 0.5) / 4, f, v, ((12 - h) * z, (12 - h) * z, tall / 4 * 0.95 * z), W.BLUE)
        t = W.unit(-f * 0.86 + s * (0.5 if k % 2 else -0.5))      # like fans, and they rattle
        t = W.unit(t - v * (t @ v))
        e = np.cross(v, t)
        rows = 6
        for h in range(rows):
            y = tall * (0.22 + 0.78 * h / rows)
            y2 = tall * (0.22 + 0.78 * (h + 1) / rows)
            wd = wide * (1.0 - 0.10 * h) * (0.72 if h == rows - 1 else 1)
            up = W.unit(v + t * 0) 
            w.part = "sail"
            for i in range(3):
                u0 = -0.22 + 1.22 * (i + 0.5) / 3
                tilt = 0.10 * h * u0 * wd / 40
                b = 13 * math.sin(math.pi * min(1, max(0, u0 + 0.2)))
                w.plate(o + (v * ((y + y2) / 2 + tilt * 30) + t * wd * u0 + e * b) * z, W.unit(e + t * 0.25 * (u0 - 0.4)), W.unit(t + v * 0.09 * h), ((y2 - y) * 0.86 * z, 5, wd * 1.22 / 3 * 0.95 * z), C)
            w.part = "stick"
            w.plate(o + (v * y + t * wd * 0.40 + e * 15) * z, e, W.unit(t + v * 0.09 * h), (5 * z, 6, wd * 1.26 * z), W.BLUE)
    if z > 0.7:
        person(w, p(-112, 14, deck(-0.85) * 0.8 + 4), d, f, A, C, (1.4, 1.0), 0.52 * z)
        person(w, p(26, -18, 44), d, s, (W.BLUE, A)[k % 2], C, (1.7, 1.4), 0.52 * z)
        if k % 3 == 0:                                            # steaming dumplings
            w.part = "steam"
            for i in range(5):
                w.plate(p(-56 - 4 * i, 25 + 7 * math.sin(i), 66 + 19 * i), W.unit(d + s * math.sin(i + k)), f, ((9 + 3 * i) * z, 6, (10 + 3 * i) * z), W.BLUE)
        elif k % 3 == 1:                                          # a pig on the next
            w.part = "pig"
            w.plate(p(46, 15, 54), d, f, (15 * z, 15 * z, 28 * z), C)
            w.plate(p(64, 15, 56), f, d, (11 * z, 11 * z, 11 * z), C)
        else:
            w.part = "washing"
            for i in range(4):
                w.plate(p(-44 - 13 * i, -30, 84 + 2 * i), s, d, (10 * z, 4, 25 * z), (A, W.BLUE)[i % 2])


def fleet(w):
    k = 0
    made = []
    d = W.unit(UP - F * 0.05)
    junk(w, d, turned(d, F * 0.9 + S * 0.42), 1.72, 0)
    made.append((d, 0.52))
    for i in range(900):
        d = spot(2.399963 * i, 0.4 + 1.36 * math.sqrt((i + 0.5) / 900))
        z = (1.0, 0.82, 1.18)[k % 3]
        if any(d @ e < 2 and math.acos(max(-1.0, min(1.0, float(d @ e)))) < g + 0.21 * z + 0.02 for e, g in made):
            continue
        f = turned(d, F * 0.9 + S * 0.42 + UP * 0.1 * math.sin(k))
        if any(isle(W.unit(d + f * y)) for y in (-0.36, 0, 0.36)):
            continue
        k += 1
        made.append((d, 0.21 * z))
        junk(w, d, f, z, k)
        if k > 24:
            break
    n = 0
    for i in range(300):                                          # in the middle of it all
        d = spot(2.399963 * i + 1, 0.5 + 1.2 * ((i * 0.618) % 1))
        if isle(d) or any(math.acos(max(-1.0, min(1.0, float(d @ e)))) < g + 0.075 for e, g in made):
            continue
        made.append((d, 0.09))
        n += 1
        c = d * (R + 9)
        f = turned(d, F)
        w.part = "tub"
        hoop(w, c + d * 11, d, f, 27, 7, 24, 9, (W.BLUE, B), -0.2)
        person(w, c + d * 4, d, f, A, W.BLUE, (2.3, 1.2), 0.55)
        w.part = "orange"
        for g in range(7):
            q = math.tau * g / 7
            r = 15 if g % 2 else 48
            w.plate(c + d * (15 if g % 2 else 3) + (f * math.cos(q) + np.cross(d, f) * math.sin(q)) * r, d, f, (9, 9, 9), C)
        if n > 12:
            break


def town(w):
    made = []
    k = 0
    for i in range(700):
        d = spot(2.399963 * i, math.acos(0.05 - 1.03 * (i + 0.5) / 700))
        if not isle(d) or rise(d) < R + 40 or any(d @ e > 0.968 for e in made):
            continue
        made.append(d)
        k += 1
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (rise(d) + 2)
        if k % 4 == 0:
            w.part = "pine"
            stick(w, c, c + d * 66 + s * 14, 12, 12, B)
            for g in range(3):
                hoop(w, c + d * (56 + 25 * g) + s * (14 + 12 * math.sin(2 * g)), d, f, 28 - 5 * g, 26, 7, 7, (A,), 0.9)
        else:
            home(w, d, f, (W.BLUE, B)[k % 2], (A, C)[k % 2], 0.95, 1 + k % 2, C)


def harbour(w):
    def paint(d, i, h):
        if isle(d):
            return ("shore", C if rise(d) > R + 62 else B, (i + h) % 2 == 0, 0)
        return ("sea", A, False, 0)
    ground(w, rise, 52, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    fleet(w)
    town(w)
    harbour(w)
    core(w)
    air.fill(w, "anchor", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "hat", "head", "arm", "man", "eye", "orange", "pig", "steam", "washing", "stick", "sail", "mast", "stern", "deck", "hull", "tub", "window", "house", "roof", "pine", "sea", "shore", "core")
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
    "whole": look(-F * 420 - S * 700 + UP * 900, UP * 520, 104, UP),
    "great": look(spot(-0.9, 0.62) * 800, UP * 640, 104, UP),
    "between": look(spot(0.5, 0.92) * 640, spot(0.42, 0.2) * 620, 104, UP),
    "low": look(spot(2.2, 0.98) * 560, spot(1.2, 0.30) * 640, 104, UP),
    "back": look(spot(3.5, 0.62) * 690, UP * 600, 104, UP),
    "far": look(F * 860 + S * 640 + UP * 420, UP * 140, 104, UP),
}
PARTS = {"nucleus": "Sails", "membrane": "Captainsbeard", "cytoplasm": ("Regattaday", "streams"), "sky": "Everythingup"}
FLORA = [
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Halimeda", "element": "Time", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Parthenope", "Time", 4), ("BoxJelly", "Mass", 4), ("SeaDragon", "Charge", 4), ("Hammerhead", "Space", 2), ("Zalophus", "Time", 2))]
HIVES = []
