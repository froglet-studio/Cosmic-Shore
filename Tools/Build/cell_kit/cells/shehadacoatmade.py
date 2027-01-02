"""A giraffe walking five hundred and fifty miles to see a king, in a yellow coat, with three cows in front and the whole of the town at the windows.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shehadacoatmade"
SEED = 4393
NAME = "She Had a Coat Made for the Rain"
DESCRIPTION = "She came on a ship, with a hole cut in the deck for her neck. Nobody here has ever seen one, and they had thought that it was a joke. The cows are for the milk. The upstairs people have the best of it, because she looks in. By the time she gets there all the ladies will be doing their hair three feet high, and by the spring after nobody will remember why."
ORIGIN = {
    "maker": "one king who wanted another king to like him",
    "today": "one giraffe, three cows, and a very long road",
    "needs": "forty one days",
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


HALF = 118.0


def rise(d):
    x, z = flat(d)
    return R + (8 if abs(z) < HALF else 18 + 14 * smooth(330, 620, abs(z)))


def P(a, y, b=0.0):
    """she is standing on the very top of the world. a is the way that she is going"""
    return UP * (R + 13 + y) + F * a + S * b


def giraffe(w):
    def hide(n, k):
        return [W.BLUE if (j + 2 * k) % 4 == 3 else B for j in range(n)]
    for a, g, step in ((62, -1, 26), (62, 1, -14), (-66, -1, -22), (-66, 1, 16)):
        hip, knee, toe = P(a, 214, 27 * g), P(a + step * 0.7 + (8 if a > 0 else -10), 112, 27 * g), P(a + step, 6, 27 * g)
        w.part = "leg"
        for p, q, r, m in ((hip, knee, 20, 3), (knee, toe, 13, 4)):
            v = W.unit(q - p)
            for h in range(m):
                c = p + (q - p) * (h + 0.5) / m
                hoop(w, c, v, S, r - 2 * h, 8, np.linalg.norm(q - p) / m * 0.94, 6, hide(8, h) if r > 14 else (B, B, W.BLUE), off=0.5 * (h % 2))
        w.part = "hoof"
        w.plate(toe - UP * 1, UP, F, (25, 11, 28), W.BLUE)
    w.part = "coat"                                               # it is yellow, and it does up in front
    for h in range(7):
        a = -92 + 31 * h
        r = (50, 60, 64, 65, 67, 68, 58)[h]
        hoop(w, P(a, 252 + 3.4 * h), F, UP, r, 16, 29.5, 9, (C, C, W.BLUE) if h in (1, 4) else (C,), off=0.5 * (h % 2), flat=0.74)
    w.part = "collar"
    base, tip = P(96, 296), P(176, 520)
    v = W.unit(tip - base)
    hoop(w, base + v * 16, v, S, 50, 14, 21, 9, (A,), tilt=0.5)
    w.part = "button"
    for h in range(4):
        w.plate(P(116 - 4 * h, 270 - 20 * h, 0), F, UP, (12, 6, 12), A)
    w.part = "neck"
    for h in range(9):
        c = base + (tip - base) * (h + 1.0) / 10 + F * 10 * math.sin(math.pi * h / 9)
        hoop(w, c, v, S, 38 - 2.0 * h, 11, 23, 7, hide(11, h), off=0.5 * (h % 2), flat=0.86)
    w.part = "mane"
    for h in range(10):
        c = base + (tip - base) * (h + 1.0) / 10.4 + F * 10 * math.sin(math.pi * h / 9)
        w.plate(c - W.unit(np.cross(v, S)) * (-46 + 2.1 * h) * -1 * (1 if np.cross(v, S) @ F > 0 else -1), S, v, (17, 6, 21), W.BLUE)
    w.part = "head"
    look_ = W.unit(F * 0.92 + S * 0.42 - UP * 0.16)               # she looks in at the upstairs people
    side = W.unit(np.cross(UP, look_))
    top = np.cross(look_, side)
    h0 = tip + UP * 18
    for h, (a, r) in enumerate(((-16, 21), (8, 28), (32, 25), (56, 19), (76, 15))):
        hoop(w, h0 + look_ * a, look_, side, r, 9, 22.5, 7, hide(9, h) if h < 3 else (W.BLUE,), flat=0.86, tilt=(-0.4, 0, 0.15, 0.2, 0.3)[h])
    w.part = "eye"
    for g in (-1, 1):
        w.plate(h0 + look_ * 20 + side * 32 * g + top * 8, side * g, look_, (13, 6, 17), W.BLUE)
        w.plate(h0 + look_ * 21 + side * 36 * g + top * 8, side * g, look_, (8, 4, 9), A)
    w.part = "ear"
    for g in (-1, 1):
        u = W.unit(side * g + top * 0.45 - look_ * 0.2)
        w.plate(h0 - look_ * 9 + u * 44, W.unit(np.cross(u, top)), u, (15, 5, 41), B)
        w.part = "horn"
        stick(w, h0 + look_ * 1 + side * 11 * g + top * 26, h0 - look_ * 5 + side * 14 * g + top * 54, 9, 9, B)
        w.plate(h0 - look_ * 6 + side * 14.5 * g + top * 60, top, look_, (15, 11, 15), W.BLUE)
        w.part = "ear"
    w.part = "tail"
    stick(w, P(-116, 262), P(-134, 170), 7, 7, B)
    w.plate(P(-137, 148), F, UP, (17, 13, 42), W.BLUE)
    w.part = "rope"
    for g in (-1, 1):
        q = P(214, 74, 58 * g)
        p = base + v * 34 + S * 40 * g
        for h in range(5):
            stick(w, p + (q - p) * h / 5, p + (q - p) * (h + 0.94) / 5, 4, 4, A)


def cow(w, x, z, k):
    d, f, s = axes(x, z)
    c = d * (R + 12)
    K = 1.15
    L = lambda a, y, b=0.0: c + (f * a + d * y + s * b) * K
    w.part = "cow"
    for m in range(3):
        for h in range(2):
            w.plate(L(27 * (m - 1), 40 + 21 * h), d, f, (38 * K, 20 * K, 26 * K), (W.BLUE, A)[(m + h + k) % 2])
    for a in (-1, 1):
        for b in (-1, 1):
            w.plate(L(30 * a, 15, 12 * b), f, d, (9 * K, 9 * K, 28 * K), W.BLUE)
    w.plate(L(52, 62), f, d, (22 * K, 21 * K, 25 * K), A if k % 2 else W.BLUE)
    w.plate(L(68, 56), f, s, (15 * K, 10 * K, 17 * K), W.BLUE)
    w.part = "horn"
    for b in (-1, 1):
        w.plate(L(50, 80, 13 * b), f, W.unit(d + s * b * 0.7), (5 * K, 5 * K, 17 * K), C)
    w.part = "pail"
    hoop(w, L(6, 12, 38), d, f, 10, 7, 21, 4, (C, W.BLUE), tilt=-0.15)


def party(w):
    for k, z in enumerate((-46, 4, 48)):
        cow(w, 330 + 62 * k, z, k)
    for g in (-1, 1):
        d, f, s = axes(214, 58 * g)
        person(w, d * (R + 12), d, f, C, B, (1.3, 0.4), 0.95)
    n = 0
    for g in (-1, 1):                                             # and somebody to keep the people back
        for k in range(12):
            x = -300 + 74 * k
            n += 1
            d, f, s = axes(x, 88 * g)
            person(w, d * (R + 12), d, f, A, B, (0.3, 0.3), 0.72)
            w.part = "gun"
            stick(w, d * (R + 34) + s * 19, d * (R + 108) + s * 19, 4, 4, W.BLUE)


def street(w):
    n = 0
    for g in (-1, 1):
        for k in range(26):
            x = 122 * (k - 12.5)
            d, f, s = axes(x, 178 * g)
            c = d * (rise(d) + 2)
            m = 3 + (k * 5 + (g > 0)) % 3
            hue = (B, W.BLUE, A, W.BLUE)[(k + (g > 0)) % 4]
            near = abs(x) < 640
            w.part = "wall"
            for h in range(m):
                y = 26 + 52 * h
                for b in (-1, 1):
                    w.plate(c - s * g * 32 + f * 42 * b + d * y, s, d, (28, 7, 50), hue)
                    w.plate(c + f * 55 * b + d * y, f, s, (50, 6, 62), hue)
                w.plate(c - s * g * 32 + d * (y - 19), s, f, (12, 7, 52), hue)
                w.plate(c + s * g * 32 + d * y, s, f, (50, 6, 104), hue)
                if near and h:
                    w.part = "shutter"
                    for b in (-1, 1):
                        w.plate(c - s * g * 42 + f * 39 * b + d * (y + 3), W.unit(s + f * 0.5 * b * -g), d, (15, 3, 32), C)
                    n += 1
                    if n % 4:                                     # everybody is up here
                        person(w, c - s * g * 20 + d * (y - 27), d, W.unit(-s * g - d * 0.0), (C, A, B)[n % 3], (C, W.BLUE)[n % 2], (2.3, 0.9) if n % 3 else (1.4, 2.7), 0.52)
                        if n % 3 == 0:                            # they are doing it already
                            w.part = "hair"
                            hoop(w, c - s * g * 20 + d * (y + 38), d, f, 9, 6, 25, 5, (B, C), tilt=-0.2)
                    w.part = "wall"
            w.part = "roof"
            for b in (-1, 1):
                w.plate(c + s * 20 * b + d * (52 * m + 17), W.unit(d + s * b * 0.9), f, (56, 6, 112), B if hue is not B else C)


def country(w):
    def clear(d, x, z):
        return abs(z) < 262

    def put(k, d, x, z):
        f = turned(d, F)
        c = d * (rise(d) + 2)
        if k % 6 == 5:
            home(w, d, f, W.BLUE, B, 0.9, 1, C)
            return
        w.part = "poplar"
        for h in range(4):
            hoop(w, c + d * (32 + 29 * h), d, f, (12, 17, 15, 8)[h], 6, 28, 6, (A,), off=0.5 * (h % 2), tilt=(0, 0, 0.2, 0.4)[h])
        w.part = "trunk"
        stick(w, c, c + d * 18, 8, 8, C)
    spread(w, 130, clear, put)


def road(w):
    def paint(d, i, h):
        x, z = flat(d)
        if abs(z) < HALF:
            return ("land", W.BLUE if (i + h) % 4 else B, False, 0)
        if z > 0:
            return ("land", C, (i + h) % 2 == 0 and z > 260, 0)
        return ("land", A if (i + 2 * h) % 5 else W.BLUE, (i + h) % 2 == 0 and z < -260, 0)
    ground(w, rise, 58, paint, S)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (C, 0))


def build(w):
    giraffe(w)
    party(w)
    street(w)
    country(w)
    road(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    giraffe(w)
    party(w)
    street(w)
    country(w)
    road(w)
    core(w)
    air.fill(w, "tree", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "hat", "arm", "hair", "man", "eye", "horn", "ear", "mane", "button", "collar", "head", "hoof", "tail", "rope", "coat", "neck", "leg", "pail", "gun", "cow", "shutter", "wall", "roof", "trunk", "poplar", "window", "house", "land", "core", "core")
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
    "whole": look(F * 1010 + S * 560 + UP * 960, UP * 620, 104, UP),
    "street": look(at(420, 0, 190), P(60, 300), 104, axes(200, 0)[0]),
    "window": look(P(150, 470, 210), P(180, 540, 10), 104, UP),
    "under": look(P(-190, 70, 0), P(120, 190, 0), 104, UP),
    "over": look(P(-240, 560, 90), P(200, 240, 0), 104, UP),
    "far": look(-F * 860 - S * 760 + UP * 640, UP * 480, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Bunting", "cytoplasm": ("Hemming", "streams"), "sky": "Allofithis"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Peafowl", "Time", 4), ("Gallus", "Mass", 4), ("Buceros", "Charge", 4), ("Poodle", "Space", 4), ("Casuarius", "Charge", 2))]
HIVES = []
