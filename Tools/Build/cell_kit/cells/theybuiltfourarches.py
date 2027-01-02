"""A long stone bridge that stops in the middle of the river, with everybody from the town dancing on it in rings.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theybuiltfourarches"
SEED = 4366
NAME = "It Does Not Go to the Other Side"
DESCRIPTION = "It had twenty two arches, and the river has had eighteen of them, one at a time, and after that they stopped putting them back. So it goes out from the town wall over the water, very grandly, with a chapel on it, and stops. It is no use at all as a bridge. But it is flat, and there is a nice breeze, and somebody brought a fiddle. They dance on it in rings, everybody, holding hands, first the ladies go like this and then the gentlemen go like that, and the ring on the end has to be a bit careful. There is a song about it, and it goes round and round. In the song they dance on the bridge, and people who know about these things say that it was really underneath it, on the island, where the wine was. They are dancing there as well, to be on the safe side."
ORIGIN = {
    "maker": "a town that has stopped putting it back",
    "today": "four arches out of twenty two",
    "needs": "somebody with a fiddle",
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


SPAN, DEEP, DECK = 126.0, 52.0, 126.0


def near(z):
    return -236 + 18 * math.sin(0.012 * z)


def far_(z):
    return 330 + 26 * math.sin(0.010 * z + 1)


def isle(x, z):
    return (x - 40) ** 2 / 118.0 ** 2 + (z - 150) ** 2 / 92.0 ** 2


def rise(d):
    x, z = flat(d)
    if d @ UP < -0.8:
        return R + 12
    if near(z) < x < far_(z):
        return R + 18 if isle(x, z) < 1 else R + 5
    return R + 20 + (70 * smooth(0, 150, near(z) - x) if x < 0 else 10 * math.sin(0.03 * x) * math.sin(0.03 * z))


def bridge(w):
    half = SPAN / 2 - 14
    spring = 44.0
    for i in range(5):                                            # one more pier than it needs now
        x = -226 + SPAN * i
        d, f, s = axes(x, 0)
        w.part = "pier"
        for h in range(3):
            for g in (-1, 1):
                w.plate(at(x + 12 * g, 0, 14 + 16 * h), f * g, s, (15, 10, 2 * DEEP + 8), B if (h + i) % 3 else W.BLUE)
        for g in (-1, 1):
            w.plate(at(x, g * (DEEP + 12), 30), W.unit(s * g + f * 0.5), d, (30, 9, 50), B)
            w.plate(at(x, g * (DEEP + 12), 30) + f * 13, W.unit(s * g - f * 0.5), d, (22, 9, 50), W.BLUE)
            for h in range(3):
                w.part = "face"
                w.plate(at(x, g * (DEEP + 2), 66 + 17 * h), s * g, f, (16, 9, 24 + 9 * h * h), B if (h + i) % 3 else W.BLUE)
                w.part = "pier"
    for i in range(4):
        x = -226 + SPAN * (i + 0.5)
        d, f, s = axes(x, 0)
        w.part = "arch"
        for j in range(9):
            q = math.pi * (j + 0.5) / 9
            o = f * math.cos(q) + d * math.sin(q)
            for m in range(4):
                w.plate(at(x, 0, spring) + o * half + s * (m - 1.5) * 26, o, W.unit(d * math.cos(q) - f * math.sin(q)), (25, 11, math.pi * half / 9 * 1.06), B if (j + m) % 4 else C)
    n = 22
    for i in range(n):
        x = -252 + 560 * (i + 0.5) / n
        d, f, s = axes(x, 0)
        long = 560 / n * (1 + DECK / R) * 0.96
        if x > 300:
            break
        w.part = "deck"
        for m in range(3):
            if x > 268 and m != 1:                                # and stops
                continue
            w.plate(at(x, (m - 1) * 36, DECK), d, f, (35, 8, long), C if (i + m) % 5 else W.BLUE)
        w.part = "face"
        if x < 264:
            for g in (-1, 1):
                w.plate(at(x, g * (DEEP + 5), DECK + 13), s * g, f, (20, 7, long), B if i % 3 else W.BLUE)
    c = at(-164, 34, DECK + 6)                                    # with a chapel on it
    d, f, s = axes(-164, 34)
    w.part = "chapel"
    for h in range(3):
        for g in (-1, 1):
            w.plate(c + f * 34 * g + d * (16 + 31 * h), f, s, (30, 7, 44), W.BLUE if h % 2 == 0 else B)
            w.plate(c + s * 22 * g + d * (16 + 31 * h), s, f, (30, 7, 62), W.BLUE if h % 2 else B)
    w.part = "chaproof"
    for g in (-1, 1):
        w.plate(c + s * 14 * g + d * 108, W.unit(d + s * g * 0.9), f, (40, 7, 82), C)
    w.part = "bell"
    stick(w, c + d * 122, c + d * 158, 6, 6, W.BLUE)
    w.plate(c + d * 146 + f * 9, f, d, (13, 11, 15), C)
    for k in range(3):                                            # the river has had the rest of them
        w.part = "stump"
        for g in (-1, 1):
            w.plate(at(-226 + SPAN * (5 + k * 0.72) + 44, 18 * g + 9 * k, 13 - 2 * k), W.unit(axes(320, 0)[0] + F * 0.2 * g), axes(320, 0)[2], (38, 16, 32), B)


def ring(w, x, z, y, n, r, K, k0, half_=False):
    d, f, s = axes(x, z)
    c = at(x, z, y)
    for k in range(n):
        a = math.tau * k / n + 0.3 * k0
        o = f * math.cos(a) + s * math.sin(a)
        person(w, c + o * r + d * (5 if k % 2 else 0), W.unit(d + o * 0.12), -o, (A, C, B)[(k + k0) % 3], (W.BLUE, A, C)[(k // 2 + k0) % 3], (1.5, 1.5), K)


def dancing(w):
    for k, (x, r, n) in enumerate(((-40, 41, 9), (58, 43, 10), (156, 40, 9), (238, 30, 7))):
        ring(w, x, 0, DECK + 6, n, r, 0.50, k)
        d, f, s = axes(x, 0)
        if k % 2 == 0:
            person(w, at(x, 0, DECK + 6), d, W.unit(f + s), B, C, (1.7, 1.2), 0.56)
            w.part = "fiddle"
            w.plate(at(x, 0, DECK + 46) + W.unit(f + s) * 17, W.unit(d + s * 0.3), W.unit(f + s), (10, 4, 26), C)
    ring(w, 24, 146, 20, 11, 56, 0.66, 1)                         # and here as well, to be on the safe side
    ring(w, 98, 164, 20, 7, 32, 0.60, 2)
    d, f, s = axes(24, 146)
    w.part = "barrel"
    hoop(w, at(24, 146, 40), d, f, 15, 8, 32, 6, (B, C))
    w.plate(at(24, 146, 58), d, f, (22, 4, 22), W.BLUE)
    for k, (x, z) in enumerate(((-34, 180), (50, 212), (116, 108), (-12, 92))):
        d, f, s = axes(x, z)
        w.part = "trunk"
        stick(w, at(x, z, 20), at(x, z, 96), 9, 9, C)
        w.part = "leaf"
        for m in range(5):
            a = 2.4 * m + k
            w.plate(at(x, z, 104 + 13 * (m % 3)) + (f * math.cos(a) + s * math.sin(a)) * 21, d, f, (38, 15, 38), A)


def town(w):
    # the wall that it goes out from
    for j in range(17):
        z = -400 + 50 * j
        x = near(z) - 24
        d, f, s = axes(x, z)
        for h in range(3):
            if abs(z) < 60 and h < 2:
                continue
            w.part = "wall"
            w.plate(at(x, z, 34 + 40 * h), f, s, (38, 12, 48), W.BLUE if (h + j) % 3 == 0 else B)
        w.part = "tooth"
        for g in (-1, 1):
            w.plate(at(x, z + 12 * g, 146), f, d, (13, 11, 15), W.BLUE)
        if j % 4 == 2:
            for g in (-1, 0, 1):
                w.part = "tower"
                for m in range(2):
                    w.plate(at(x + 17, z + 28 * g, 44 + 62 * (m + 0.5)) - f * 9 * abs(g), W.unit(f + s * 0.8 * g), d, (30, 9, 60), B)

    def clear(d, x, z):
        return d @ UP > -0.8 and near(z) - 76 < x < far_(z) + 44

    def put(k, d, x, z):
        f = turned(d, UP + F * 0.02)
        if d @ F < 0 and k % 8 == 3:                              # a palace, with towers
            c = d * (rise(d) + 3)
            w.part = "tower"
            for h in range(4):
                hoop(w, c + d * (26 + 46 * h), d, f, 34, 8, 44, 8, (W.BLUE, B) if h % 2 else (B,))
            w.part = "tooth"
            hoop(w, c + d * 192, d, f, 40, 8, 16, 8, (C, W.BLUE))
        elif d @ F < 0:
            home(w, d, f, (W.BLUE, C, W.BLUE)[k % 3], C if k % 3 != 1 else B, 0.92, 1 + k % 3, A)
        else:                                                     # and the side that it does not go to
            c = d * (rise(d) + 2)
            s = np.cross(d, f)
            w.part = "bush"
            for m in range(9):
                w.plate(c + f * 26 * (m % 3 - 1) + s * 34 * (m // 3 - 1) + d * 11, W.unit(d + s * 0.2), f, (22, 18, 24), B if m // 3 != 1 else C)
    spread(w, 142, clear, put)


def river(w):
    def paint(d, i, h):
        x, z = flat(d)
        if d @ UP > -0.8 and near(z) < x < far_(z) and isle(x, z) >= 1:
            return ("water", A if (i + 2 * h) % 7 else W.BLUE, False, 0)
        if isle(x, z) < 1 and d @ UP > 0:
            return ("land", C if (i + h) % 3 else W.BLUE, False, 0)
        return ("land", (C if (i // 2 + h // 2) % 2 else W.BLUE) if d @ F < 0 else (B if (i + h) % 3 else W.BLUE), (i + h) % 2 == 0, 0)
    ground(w, rise, 58, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.2 else (B, 0))


def build(w):
    dancing(w)
    bridge(w)
    town(w)
    river(w)
    core(w)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    dancing(w)
    bridge(w)
    town(w)
    river(w)
    core(w)
    air.fill(w, "hat", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="boat")
    land.first(w, "hat", "head", "arm", "man", "fiddle", "barrel", "bell", "chaproof", "chapel", "deck", "arch", "pier", "face", "stump", "tooth", "tower", "wall", "window", "house", "roof", "trunk", "leaf", "bush", "water", "land", "core", "core")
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
    "whole": look(F * 640 + S * 860 + UP * 860, UP * 540, 104, UP),
    "dance": look(at(276, 30, 250), at(110, 0, 150), 104, axes(276, 0)[0]),
    "under": look(at(-14, 250, 60), at(-20, 0, 76), 104, UP),
    "end": look(at(420, -90, 170), at(230, 0, 110), 104, UP),
    "side": look(at(120, -330, 150), at(20, 0, 90), 104, UP),
    "far": look(-F * 760 - S * 760 + UP * 520, UP * 420, 104, UP),
}
PARTS = {"nucleus": "Peel", "membrane": "Viaduct", "cytoplasm": ("Goingup", "streams"), "sky": "Gondolas"}
FLORA = [
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dytiscus", "Mass", 4), ("Chelodina", "Space", 4), ("Manatee", "Charge", 2), ("FlyingFrog", "Time", 3), ("Aix", "Time", 4))]
HIVES = []
