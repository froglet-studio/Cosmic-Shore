"""A town on the very edge of a gorge, with the kitchens sticking out over the end of it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "donotlookdownatlunch"
SEED = 4340
NAME = "Do Not Drop the Spoon"
DESCRIPTION = "They ran out of hill. They did not run out of people, so they built the last row of houses half on the edge and half on nothing, with wooden balconies propped up from underneath by beams as thin as your wrist. That was in 1420 and they are still there. If you drop a spoon in the kitchen it is gone, and you count to six. The washing is hung out over three hundred feet of air by a lady who is eighty and does not hold on. There is an iron bridge across for people who are in a hurry, and everybody walks very exactly down the middle of it. Fly along under the balconies looking up between the beams, out across the gorge by the bridge, and down to the river"
ORIGIN = {
    "maker": "people who ran out of hill",
    "today": "beams as thin as your wrist, since 1420",
    "needs": "another spoon",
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


SLOT, TALL = 122.0, 286.0


def bend(x):
    return 34 * math.sin(0.0068 * x)


def rise(d):
    x, z = flat(d)
    if d @ UP > -0.2 and abs(z - bend(x)) < SLOT + 12:
        return R + 6
    return R + 6 + (TALL - 6) * smooth(-0.42, -0.1, d @ UP) + 60 * smooth(330, 520, abs(z)) * max(0, d @ UP)


def cliff(w):
    n = 38
    rows = 8
    for g in (-1, 1):
        for i in range(n):
            x = -760 + 1520 * (i + 0.5) / n
            for h in range(rows):
                y = 8 + (TALL - 8) * (h + 0.5) / rows
                d, f, s = axes(x, 0)
                w.part = "cliff"
                off = SLOT + 9 * math.sin(1.7 * h + 0.9 * i) * math.sin(2.3 * i + h)
                w.plate(at(x, bend(x) + g * off, y), W.unit(-s * g + d * 0.18 * math.sin(2 * h + i) + f * 0.16 * math.cos(3 * i + h)), f, ((TALL - 8) / rows * 0.95, 15, 1520 / n * (1 + y / R) * 0.95), W.BLUE if h % 3 == 1 else B)


def row(w):
    # the last row of houses, half on the edge and half on nothing
    k = 0
    for g in (-1, 1):
        x = -640.0
        while x < 640:
            k += 1
            wide = 74 + 14 * math.sin(2.2 * k)
            x += wide / 2
            if g < 0 and k % 4 == 0 or abs(x + 40) < 50:
                x += wide / 2 + 6
                continue
            floors = 2 + (3 * k) % 3
            z0 = bend(x) + g * (SLOT - 16)
            hue = (W.BLUE, A, W.BLUE, C)[k % 4]
            for h in range(floors):
                y = TALL + 30 + 47 * h
                d, f, s = axes(x, z0)
                m = wide * (1 + y / R) * 0.93
                w.part = "wall"
                for a in (-1, 1):
                    w.plate(at(x + a * wide * 0.33, z0, y), -s * g, f, (44, 8, m * 0.31), hue)
                    w.plate(at(x + a * wide * 0.5, z0 + g * 40, y), f * a, s, (44, 7, 78), hue)
                w.plate(at(x, z0 + g * 82, y), s * g, f, (44, 8, m), hue)
                w.part = "pane"
                w.plate(at(x, z0 + g * 3, y + 2), -s * g, f, (31, 5, m * 0.27), A if hue is C else C)
                if (h + k) % 2 == 0 or h == 0:                    # a kitchen sticks out
                    w.part = "balcony"
                    b = at(x, z0 - g * 27, y - 23)
                    d, f, s = axes(x, z0 - g * 27)
                    w.plate(b, d, f, (47, 6, m * 0.94), C)
                    for a in range(6):
                        w.plate(b - s * g * 21 + d * 13 + f * m * 0.94 * (a - 2.5) / 6, s, d, (5, 5, 20), C)
                    w.plate(b - s * g * 21 + d * 26, d, f, (7, 6, m * 0.96), C)
                    if h == 0:
                        for a in (-1, 0, 1):                      # beams as thin as your wrist
                            p = b + f * a * m * 0.40
                            stick(w, p - s * g * 19 - d * 6, at(x + a * wide * 0.36, bend(x) + g * (SLOT - 3), TALL - 78), 7, 7, C)
                    if (k + h) % 3 == 0:
                        person(w, b + d * 4 + f * 11, d, -s * g, (B, A, W.BLUE)[k % 3], (C, A)[k % 2], (1.7, 1.4), 0.46)
            d, f, s = axes(x, z0 + g * 40)
            w.part = "roof"
            y = TALL + 12 + 47 * floors
            m = wide * (1 + y / R)
            for a in (-1, 1):
                w.plate(at(x, z0 + g * 40, y + 15) + s * a * 25, W.unit(d + s * a * 0.5), f, (61, 7, m * 1.04), C if hue is not C else B)
            x += wide / 2 + 3


def washing(w):
    x = 205.0
    a, b = at(x, bend(x) - SLOT + 24, TALL + 62), at(x, bend(x) + SLOT - 24, TALL + 62)
    d, f, s = axes(x, 0)
    n = 13
    last = a
    for i in range(n):
        t = (i + 1) / n
        p = a + (b - a) * t - d * 20 * math.sin(math.pi * t)
        w.part = "line"
        stick(w, last, p, 4, 4, W.BLUE)
        if 0 < i < n - 1:
            w.part = "shirt"
            m = (last + p) / 2
            w.plate(m - d * 19, W.unit(f + d * 0.2 * math.sin(2 * i)), s, (30, 4, 12), (C, A, B, W.BLUE)[i % 4])
        last = p
    d, f, s = axes(x, bend(x) + SLOT - 40)                        # who does not hold on
    person(w, at(x + 4, bend(x) + SLOT - 40, TALL + 10), W.unit(d - s * 0.25), -s, C, B, (1.9, 2.2), 0.68)


def bridge(w):
    # for people who are in a hurry
    x = -40.0
    n = 14
    for i in range(n):
        z = bend(x) - 160 + 320 * (i + 0.5) / n
        d, f, s = axes(x, z)
        w.part = "span"
        w.plate(at(x, z, TALL + 12), d, s, (40, 7, 21.5 * 1.55), W.BLUE)
        for g in (-1, 1):
            w.plate(at(x, z, TALL + 44) + f * 24 * g, f, s, (6, 6, 35), C)
            w.plate(at(x, z, TALL + 28) + f * 24 * g, f, W.unit(d + s * (0.9 if i % 2 else -0.9)), (5, 5, 38), C)
            t = (z - bend(x)) / 160
            w.plate(at(x, z, TALL - 4 - 88 * t * t) + f * 18 * g, W.unit(d - s * 1.0 * t), W.unit(s + d * -1.0 * t), (9, 9, 40), C)
            if i % 2:
                stick(w, at(x, z, TALL - 0 - 88 * t * t) + f * 18 * g, at(x, z, TALL + 9) + f * 18 * g, 5, 5, C)
    for i in range(7):
        z = bend(x) - 126 + 42 * i
        d, f, s = axes(x, z)
        person(w, at(x, z, TALL + 17), d, s * (1 if i % 2 else -1), (B, A, W.BLUE)[i % 3], (C, B)[i % 2], (0.12, 0.12), 0.56)


def river(w):
    for i in range(16):
        x = -560 + 75 * i
        z = bend(x) + 66 * math.sin(2.6 * i)
        d, f, s = axes(x, z)
        w.part = "rock"
        w.plate(at(x, z, 16), W.unit(d + f * 0.3 * math.sin(i)), f, (31, 19, 36), (W.BLUE, B)[i % 2])
        w.part = "foam"
        w.plate(at(x + 32, z, 17), W.unit(d + f * 0.4), s, (17, 6, 44), W.BLUE)
    d, f, s = axes(150, 0)                                        # somebody has found eleven spoons
    person(w, at(150, bend(150), 10), W.unit(d + f * 0.2), f, C, A, (0.9, 2.6), 0.7)
    w.part = "spoon"
    for i in range(11):
        a = 2.4 * i
        x, z = 188 + 6 * i, bend(190) + 24 * math.sin(a)
        d, f, s = axes(x, z)
        w.plate(at(x, z, 19), W.unit(d + s * 0.4), W.unit(f + s * math.sin(3 * i)), (5, 4, 22), A)
        w.plate(at(x, z, 19) + W.unit(f + s * math.sin(3 * i)) * 15, d, f, (12, 4, 12), C)


def town(w):
    def clear(d, x, z):
        return d @ UP > -0.35 and abs(z - bend(x)) < SLOT + 118

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.01) if abs(d @ UP) < 0.98 else turned(d, F)
        c = d * (rise(d) + 3)
        if d @ UP < -0.1 or k % 4 == 0:
            w.part = "tree"
            stick(w, c, c + d * 34, 10, 10, C)
            for h in range(3):
                hoop(w, c + d * (40 + 27 * h), d, f, 26 - 7 * h, 6, 30, 7, (A,), 0.7, 0.4 * h)
        else:
            home(w, d, f, (W.BLUE, B, A)[k % 3], C, 0.95, 1 + k % 3, C if k % 3 else A)
    spread(w, 190, clear, put)


def land_(w):
    def paint(d, i, h):
        x, z = flat(d)
        if d @ UP > -0.2 and abs(z - bend(x)) < SLOT + 12:
            return ("water", A, False, 0)
        return ("land", (W.BLUE, C, W.BLUE, W.BLUE)[(i // 2 + h // 2) % 4], (i + h) % 2 == 0, 0)
    ground(w, rise, 60, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    washing(w)
    bridge(w)
    row(w)
    river(w)
    cliff(w)
    town(w)
    land_(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    washing(w)
    bridge(w)
    row(w)
    river(w)
    cliff(w)
    town(w)
    land_(w)
    core(w)
    land.first(w, "hat", "head", "arm", "man", "spoon", "shirt", "line", "pane", "balcony", "span", "wall", "window", "house", "roof", "foam", "rock", "cliff", "tree", "water", "land", "core", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 900, UP * 560, 104, UP),
    "under": look(at(330, 40, 190), at(60, 90, 330), 104, UP),
    "bridge": look(at(150, -20, 330), at(-60, 10, 300), 104, UP),
    "river": look(at(330, 10, 74), at(-40, 0, 190), 104, UP),
    "over": look(at(-250, 0, 500), at(40, 10, 180), 104, UP),
    "far": look(-F * 700 + S * 820 + UP * 520, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Crockery", "membrane": "Highbridge", "cytoplasm": ("Supper", "streams"), "sky": "Rooftops"}
FLORA = [
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Mass", 4), ("Musca", "Space", 4), ("Badger", "Charge", 4), ("Myrmecobius", "Time", 4), ("Micromys", "Space", 4))]
HIVES = []
