"""A long thin point of sand where two seas run into each other head on, and their waves meet in the middle and jump.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "claphands"
SEED = 4332
NAME = "They Clap Hands All Day"
DESCRIPTION = "One sea is green and comes from the left. The other one is dark blue and comes from the right. They have been told about each other and they do not mix. So all day long the waves from this side run into the waves from that side along one line, and go straight up with a noise like clapping, and people come from everywhere to stand on the last bit of sand with one foot in each. You must not swim. There is a lighthouse and a great many seals. Fly out along the sand to the very end, then on down the line between the two seas under the jumping water"
ORIGIN = {
    "maker": "two seas that have been told about each other",
    "today": "a point of sand a mile long",
    "needs": "somebody to stand with one foot in each",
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


TIP = 130.0


def flat(d):
    return math.atan2(d @ F, d @ UP) * R, math.asin(max(-1.0, min(1.0, d @ S))) * R


def half(x):
    """how wide the sand is, each side"""
    return 0.0 if x > TIP else 34 * math.sqrt((TIP - x) / 60) + 270 * smooth(-400, -720, x)


def rise(d):
    x, z = flat(d)
    if x < -1000:
        x += math.tau * R
    k = half(x) - abs(z)
    return R + 4 + (13 + 26 * smooth(0, 130, k) + 9 * math.sin(0.03 * x) * smooth(20, 90, k)) * smooth(-14, 10, k)


def hands(w):
    # clapping, all the way along
    for i in range(11):
        x0 = 215 + 122 * i
        high = 205 + 55 * math.sin(2.3 * i)
        for g, hue in ((-1, A), (1, B)):
            for k in range(5):
                x = x0 + 23 * (k - 2) + (3 if g > 0 else -3)
                top = high * (0.62, 0.93, 1.0, 0.95, 0.8)[k]
                n = 8
                pts = []
                for j in range(n + 1):
                    t = j / n
                    lean = 78 * math.cos(t * 1.38) - 4 if k else 88 - 34 * t
                    pts.append(at(x + (k - 2) * 5 * t, g * max(9.0, lean), 14 + top * math.sin(t * 1.5)))
                for j in range(n):
                    w.part = "tip" if j >= n - 2 else "hand"
                    d, f, s = axes(x, 0)
                    v = W.unit(pts[j + 1] - pts[j])
                    o = W.unit(np.cross(f, v))
                    w.plate((pts[j] + pts[j + 1]) / 2, o, v, (17 - 0.9 * j, 9, np.linalg.norm(pts[j + 1] - pts[j]) * 0.96), W.BLUE if j >= n - 2 else hue)
        w.part = "drop"
        for j in range(13):
            a = 2.399963 * (j + 3 * i)
            x, z = x0 + 58 * math.cos(a) * ((j * 0.618) % 1), 42 * math.sin(a)
            d, f, s = axes(x, z)
            w.plate(at(x, z, high + 34 + 74 * ((j * 0.7549) % 1)), W.unit(d + f * math.sin(j) + s * math.cos(j)), f, (11, 7, 11), (W.BLUE, A, B)[j % 3])


def waves(w):
    # coming in from each side, one behind another
    for i in range(15):
        for g, hue in ((-1, A), (1, B)):
            x0 = -560 + 128 * i
            for j in range(10):
                z = 104 + 31 * j
                x = x0 + 0.62 * z + 14 * math.sin(0.02 * z + i)
                if z < half(x) + 26 or x > 1560:
                    continue
                d, f, s = axes(x, g * z)
                v = W.unit(s * g + f * 0.62)
                back = W.unit(np.cross(v, d))
                back = back if back @ f > 0 else -back
                big = 46 * smooth(430, 150, z) + 14
                c = at(x, g * z, 8)
                w.part = "wave"
                w.plate(c + d * big * 0.45 + back * big * 0.5, W.unit(d + back * 0.9), v, (big * 1.3, 8, 36), hue)
                w.plate(c + d * big * 0.62 - back * big * 0.16, W.unit(-back + d * 0.12), v, (big * 0.95, 7, 36), hue)
                w.part = "foam"
                w.plate(c + d * big * 1.12 - back * big * 0.36, W.unit(d * 0.8 - back), v, (13 + big * 0.12, 7, 34), W.BLUE)


def light(w):
    c, (d, f, s) = at(-585, 20, 0), axes(-585, 20)
    c = d * (rise(d) + 2)
    for h in range(11):
        w.part = "lighthouse"
        hoop(w, c + d * (14 + 27 * h), d, f, 43 - 2.0 * h, 12, 26, 9, (C, C) if h % 2 else (W.BLUE, W.BLUE), 0.07, 0.5 * (h % 2))
    w.part = "gallery"
    hoop(w, c + d * 306, d, f, 34, 12, 7, 17, (C,))
    w.part = "lamp"
    for h in range(2):
        hoop(w, c + d * (322 + 19 * h), d, f, 15, 7, 18, 7, (A,))
    w.part = "gallery"
    hoop(w, c + d * 366, d, f, 15, 9, 24, 7, (C,), 0.9)
    for i, (x, z) in enumerate(((-690, 90), (-700, -60), (-520, -95), (-770, 10))):
        e = W.unit(at(x, z, 0))
        home(w, e, turned(e, F), W.BLUE, C, 0.9, 1, A)


def seals(w):
    for i in range(30):
        x = -430 + 17.5 * i
        g = -1 if i % 2 else 1
        z = g * half(x) * (0.72 if i % 3 else 0.45)
        if abs(z) < 24:
            continue
        d = W.unit(at(x, z, 0))
        f = turned(d, F * math.cos(2.4 * i) + S * math.sin(2.4 * i))
        s = np.cross(d, f)
        c = d * (rise(d) + 9)
        K = 0.75 + 0.35 * abs(math.sin(1.3 * i))
        w.part = "seal"
        for j, (a, y, m) in enumerate(((-26, 7, 11), (-8, 10, 19), (12, 12, 20))):
            w.plate(c + (f * a + d * y) * K, d, f, (m * 1.35 * K, m * K, 19 * K), (A, B, W.BLUE)[i % 3])
        w.plate(c + (f * 27 + d * 25) * K, W.unit(f - d * 0.6), W.unit(d + f * 0.6), (16 * K, 14 * K, 27 * K), (A, B, W.BLUE)[i % 3])
        w.plate(c + (f * 41 + d * 41) * K, d, f, (13 * K, 12 * K, 17 * K), W.BLUE)
        for g in (-1, 1):
            w.plate(c + (f * 14 + s * g * 22 + d * 4) * K, W.unit(d + s * g * 0.4), W.unit(s * g - f * 0.4), (10 * K, 4 * K, 19 * K), C)


def visitors(w):
    d, f, s = axes(TIP - 12, 0)                                   # one foot in each
    person(w, at(TIP - 14, 0, 19), d, f, C, A, (1.9, 1.9), 0.95)
    n = 0
    for i in range(24):
        x = TIP - 62 - 15.5 * i
        z = 0.42 * half(x) * math.sin(2.6 * i)
        d = W.unit(at(x, z, 0))
        n += 1
        person(w, d * (rise(d) + 5), d, turned(d, F + S * 0.8 * math.sin(3 * i)), (A, W.BLUE, B)[n % 3], (C, B, A)[(n // 2) % 3], (2.6, 0.5) if n % 4 == 0 else (0.5, 1.2), 0.6)


def boats(w):
    def clear(d, x, z):
        return abs(z) < 440 or abs(d @ S) > 0.985

    def put(k, d, x, z):
        g = 1 if z > 0 else -1
        f = turned(d, F + UP * 0.3 * math.sin(k))
        s = np.cross(d, f)
        c = d * (R + 10)
        w.part = "boat"
        for m in (-1, 1):
            w.plate(c + s * 12 * m + d * 9, W.unit(s * m - d * 0.4), f, (19, 6, 62), C)
        w.part = "sail"
        for h in range(3):
            w.plate(c + d * (36 + 27 * h) - f * 3 * h, s, f, (25, 5, 50 - 15 * h), W.BLUE if k % 3 == 0 else C)
    spread(w, 100, clear, put)


def seas(w):
    def paint(d, i, h):
        x, z = flat(d)
        if rise(d) > R + 11:
            return ("sand", C, i % 2 == 0, 0)
        if abs(z) < 24 and x > TIP - 10:
            return ("sea", W.BLUE, False, 0)
        return ("sea", (A if z < 0 else B) if (i + h) % 5 % 2 == 0 else W.BLUE, abs(z) > 430 and (i + h) % 3 == 0, 0)
    ground(w, rise, 60, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.1 else (C, 0))


def build(w):
    hands(w)
    waves(w)
    light(w)
    seals(w)
    visitors(w)
    boats(w)
    seas(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hands(w)
    waves(w)
    light(w)
    seals(w)
    visitors(w)
    boats(w)
    seas(w)
    core(w)
    air.fill(w, "trumpet", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "hat", "head", "arm", "man", "seal", "tip", "hand", "drop", "lamp", "gallery", "lighthouse", "window", "house", "roof", "foam", "wave", "boat", "sail", "sand", "sea", "core", "core")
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
    "whole": look(F * 760 + S * 420 + UP * 820, UP * 420 + F * 260, 104, UP),
    "point": look(at(-70, 14, 150), at(260, 0, 110), 104, UP),
    "clap": look(at(170, 0, 84), at(420, 0, 118), 104, axes(170, 0)[0]),
    "side": look(at(330, -330, 230), at(400, 20, 130), 104, UP),
    "light": look(at(-330, 130, 330), at(-585, 20, 190), 104, UP),
    "far": look(F * 880 - S * 760 - UP * 220, F * 420, 104, UP),
}
PARTS = {"nucleus": "Splash", "membrane": "Musicfestival", "cytoplasm": ("Tideline", "clumps"), "sky": "Moonroad"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaHolly", "element": "Space", "count": 3, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Delphinapterus", "Mass", 2), ("AngelShark", "Charge", 4), ("SpiderCrab", "Time", 4), ("Zalophus", "Space", 2), ("WhaleShark", "Time", 2))]
HIVES = []
