"""A canal on a bridge over another canal, and the bridge swinging round sideways with the water still in it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "withthewaterin"
SEED = 4173
NAME = "It Swings Round with the Water Still In"
DESCRIPTION = "There is a small canal up here and a big canal down there, and a ship is coming along the big one that is taller than the bridge. So they shut a door at each end of the small one, and turn the whole bridge round, with all the water in it, fifteen hundred tons, and a boat too if there was one on it. There is a man in a tower in the middle who does it with a lever. Nobody has ever been spilt. Go along the water on the bridge while it is turning, and then drop down and follow the ship."
ORIGIN = {
    "maker": "two canals, one of them on top of the other",
    "today": "a bridge with doors at both ends, a man with a lever, and a very tall ship",
    "needs": "a boat that forgot to get off",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.92, 0.02, 0.39])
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
S1, S2 = X, Z
R = 468.0


def at(b, y=0.0, r=1.0):
    return ((S1 * math.cos(b) + S2 * math.sin(b)) * math.cos(y) + UP * math.sin(y)) * r


def seat(b, y=0.0, way=1):
    d = at(b, y)
    f = turned(d, at(b + 0.02 * way, y) - d)
    return d * (R + 5), d, f, np.cross(d, f)


def lat(d):
    return math.asin(max(-1.0, min(1.0, d @ UP)))


LEAD = 0.5
BANK = 150.0
TURN = 0.98                                                       # it is about half way round


def up(q):
    q = abs(q)
    x = max(0.0, min(1.0, (q - 0.29) / 0.07))
    return BANK * x * x * (3 - 2 * x)


def trough(w, c, u, v, L, part="span", gates=False, water=True):
    """a canal in a box. It is always full"""
    s = np.cross(u, v)
    n = round(L / 42)
    g = L / n
    for i in range(n):
        x = (i - (n - 1) / 2) * g
        w.part = part
        w.plate(c + v * x - u * 6, u, v, (92, 11, g * 0.95), B)
        for m in (-1, 1):
            w.part = part
            w.plate(c + v * x + s * m * 48 + u * 15, s, v, (32, 8, g * 0.95), B if i % 2 else W.BLUE)
            w.plate(c + v * x + s * m * 66 + u * 30, u, v, (26, 6, g * 0.95), W.BLUE)
            w.part = "rail"
            w.plate(c + v * x + s * m * 78 + u * 48, s, v, (6, 5, g * 0.95), C)
            w.plate(c + v * (x + g / 2 * 0.9) + s * m * 78 + u * 38, s, u, (5, 5, 18), C)
        if water:
            w.part = "water"
            w.plate(c + v * x + u * 16, u, v, (80, 8, g * 0.95), A)
    if gates:
        for m in (-1, 1):
            w.part = "gate"
            w.plate(c + v * m * (L / 2 + 6) + u * 20, v, s, (52, 9, 88), C)
            for e in (-1, 1):
                w.plate(c + v * m * (L / 2 + 6) + s * e * 52 + u * 36, v, u, (15, 15, 84), W.BLUE)


def swinging(w):
    d = at(LEAD)
    f = turned(d, at(LEAD + 0.1) - at(LEAD))
    top = R + BANK + 26
    v = UP * math.cos(TURN) + f * math.sin(TURN)
    s = np.cross(d, v)
    c = d * top
    trough(w, c, d, v, 296, "span", True)
    for m in (-1, 1):                                             # iron, over the top
        for i in range(8):
            x0, x1 = -148 + 37 * i, -148 + 37 * (i + 1)
            z = lambda x: 44 + 66 * (1 - (x / 148) ** 2)
            p, q = v * x0 + d * z(x0), v * x1 + d * z(x1)
            w.part = "truss"
            w.plate(c + (p + q) / 2 + s * m * 92, s, W.unit(q - p), (11, 9, np.linalg.norm(q - p) * 0.96), C)
            if i:
                w.plate(c + v * x0 + d * (22 + z(x0) / 2) + s * m * 92, s, d, (7, 7, z(x0) - 28), W.BLUE)
    for h in range(4):                                            # what it goes round on
        n = 10
        for j in range(n):
            g = math.tau * (j + 0.5 * h) / n
            o = UP * math.cos(g) + f * math.sin(g)
            w.part = "pier"
            w.plate(d * (R + 20 + 38 * h) + o * 46, o, np.cross(d, o), (35, 13, 27), W.BLUE if (j + h) % 3 else B)
    for j in range(12):
        g = math.tau * j / 12
        o = UP * math.cos(g) + f * math.sin(g)
        w.part = "wheel"
        w.plate(d * (top - 24) + o * 64, np.cross(d, o), d, (20, 9, 20), C)
    t = c + d * 122                                               # and that is his window
    for m in (-1, 1):
        w.part = "cabin"
        for e in (-1, 1):
            w.plate(c + s * m * 38 + v * e * 28 + d * 78, s, d, (9, 9, 88), W.BLUE)
        w.plate(t + s * m * 38 + d * 12, s, v, (22, 7, 74), C)
        w.plate(t + v * m * 38 + d * 12, v, s, (22, 7, 68), C)
        w.part = "glass"
        w.plate(t + s * m * 38 + d * 34, s, v, (20, 4, 70), A)
        w.plate(t + v * m * 38 + d * 34, v, s, (20, 4, 64), A)
        w.part = "cabin"
        w.plate(t + d * 58 + s * m * 21, W.unit(d + s * m * 0.5), v, (50, 7, 90), B)
    w.part = "people"
    w.plate(t + d * 26, v, d, (18, 14, 28), A)
    narrowboat(w, c + d * 24 - v * 86, d, v, C, A)
    for e in (-1, 1):                                             # and it stops here, for now
        y = 0.325 * e
        p = at(LEAD, 0.345 * e)
        k = W.unit(UP - p * (UP @ p))
        trough(w, p * top, p, k, 78)
        w.part = "gate"
        w.plate(p * top - k * e * 44 + p * 20, k, np.cross(p, k), (52, 9, 88), C)
        for i in range(2):
            for q in (-1, 1):
                w.part = "pier"
                w.plate(p * (R + 22 + 42 * i) - k * e * 10 + np.cross(p, k) * q * 30, k, p, (30, 24, 40), W.BLUE)


def narrowboat(w, c, u, f, col, trim):
    s = np.cross(u, f)
    for i in range(4):
        w.part = "boat"
        w.plate(c + f * (i - 1.5) * 27 + u * 5, u, f, (36, 15, 26), col)
        if i < 3:
            for m in (-1, 1):
                w.plate(c + f * (i - 1.5) * 27 + u * 23 + s * m * 13, s, f, (20, 6, 25), trim if i % 2 else W.BLUE)
            w.plate(c + f * (i - 1.5) * 27 + u * 36, u, f, (34, 5, 26), col)
    w.part = "people"
    w.plate(c + f * 42 + u * 26, f, u, (17, 14, 28), B if col is not B else A)
    w.plate(c + f * 42 + u * 47, f, u, (13, 13, 13), W.BLUE)


def canals(w):
    for m in (-1, 1):                                             # up here
        for i in range(17):
            y = m * (0.44 + 0.066 * i)
            p = at(LEAD, y) * (R + BANK)
            u = at(LEAD, y)
            k = W.unit(UP - u * (UP @ u))
            s = np.cross(u, k)
            w.part = "water"
            w.plate(p + u * 12, u, k, (84, 9, 40), A)
            for e in (-1, 1):
                w.part = "bank"
                w.plate(p + u * 14 + s * e * 56, W.unit(u - s * e * 0.3), k, (26, 20, 40), W.BLUE)
            if i in (3, 8, 12):
                narrowboat(w, p + u * 20, u, k * (1 if i % 2 else -1), (C, B)[i % 2], (A, C)[i % 2])


def ship(w):
    b = LEAD + 0.72
    for i in range(12):
        q = b + (i - 5.5) * 0.072
        d = at(q)
        f = turned(d, at(q + 0.1) - at(q))
        s = np.cross(d, f)
        k = 1 - 0.74 * max(0, abs(i - 5.5) - 3.6) / 1.9
        g = 0.073 * R
        for m in (-1, 1):
            for h in range(2):
                w.part = "ship"
                w.plate(d * (R + 22 + 37 * h) + s * m * 54 * k * (1 + 0.1 * h), W.unit(s * m - d * 0.1), f, (35, 10, g * 1.04), C if h == 0 else B)
        w.plate(d * (R + 78), d, f, (100 * k, 8, g * 1.04), W.BLUE)
        if 1 < i < 9:
            for h in range(3 if i in (6, 7, 8) else 1):
                w.part = "deck"
                for m in (-1, 1):
                    w.plate(d * (R + 100 + 40 * h) + s * m * 34, s, f, (36, 8, g), W.BLUE)
                w.plate(d * (R + 122 + 40 * h), d, f, (78, 7, g), W.BLUE if h % 2 else A)
    d = at(b + 0.05)
    f = turned(d, at(b + 0.15) - d)
    for h in range(3):                                            # that is the bit that will not go under
        for j in range(6):
            g = math.tau * j / 6
            o = f * math.cos(g) + UP * math.sin(g)
            w.part = "funnel"
            w.plate(d * (R + 262 + 34 * h) + o * 23, o, d, (25, 7, 33), C if h != 1 else A)


def banks(w):
    HERE.clear()
    for k in range(360):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        q = abs(lat(e))
        o = e @ np.cross(UP, at(LEAD))
        if q < 0.44 or (abs(o) < 0.24 and e @ at(LEAD) > -0.2) or any(e @ v > math.cos(0.215) for v in HERE):
            continue
        HERE.append(e)
        n = len(HERE)
        f = turned(e, UP * -np.sign(z))
        s = np.cross(e, f)
        c = e * (R + BANK + 1)
        if n % 4 == 0:
            for m in (-1, 1):
                w.part = "shed"
                w.plate(c + e * 24 + f * m * 30, f, s, (44, 8, 84), C)
                w.plate(c + e * 24 + s * m * 41, s, f, (44, 8, 54), C)
                w.plate(c + e * 58 + f * m * 18, W.unit(e + f * m * 0.8), s, (46, 7, 92), B)
            w.plate(c + e * 96 + s * 26, f, e, (18, 18, 60), W.BLUE)
        else:
            for h in range(3):
                r = (25, 33, 20)[h]
                for j in range(5):
                    g = math.tau * (j + 0.5 * h) / 5
                    v = f * math.cos(g) + s * math.sin(g)
                    w.part = "tree"
                    w.plate(c + e * (48 + 29 * h) + v * r, W.unit(v + e * 0.5 * (h - 1)), W.unit(np.cross(e, v)), (30, 8, r * 1.12), A if n % 3 else B)
            w.plate(c + e * 17, f, e, (12, 12, 32), W.BLUE)
    for i in range(22):
        b = LEAD - 0.62 + 0.056 * i
        m = 1 if i % 2 else -1
        if abs(b - LEAD) < 0.13:
            continue
        e = at(b, m * 0.385)
        w.part = "people"
        person(w, e * (R + BANK + 3), e, turned(e, -UP * m), (A, C, W.BLUE, B)[i % 4], (B, A, C)[i % 3], ((0.6, 2.6), (0.6, 0.6), (1.4, 0.6))[i % 3], 0.62)


def valley(w):
    def paint(e, i, h):
        q = abs(lat(e))
        if q < 0.275:
            return ("canal", A if (i + 2 * h) % 5 else W.BLUE, False, 0)
        if q < 0.38:
            return ("side", W.BLUE if (i + h) % 4 else B, False, 0)
        return ("field", (B, W.BLUE, C, W.BLUE)[(i // 2 + h) % 4], q > 0.6 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6 + up(lat(e)), 46, paint)


HERE = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    swinging(w)
    canals(w)
    ship(w)
    banks(w)
    valley(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="duck")
    land.first(w, "glass", "cabin", "people", "gate", "rail", "water", "truss", "wheel", "boat", "span", "funnel", "deck", "ship", "pier", "bank", "shed", "tree", "side", "canal", "field", "core")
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
    "whole": look(at(LEAD - 0.62, 0.34, 1130), at(LEAD, 0.0, 640), 104, at(LEAD)),
    "bridge": look(at(LEAD - 0.62, 0.03, 690), at(LEAD, 0.0, 650), 104, at(LEAD - 0.3)),
    "water": look(at(LEAD, 0.62, R + BANK + 110), at(LEAD, 0.0, R + BANK + 40), 104, at(LEAD, 0.4)),
    "ship": look(at(LEAD - 0.10, 0.16, 800), at(LEAD + 0.72, 0.0, 600), 104, at(LEAD + 0.3)),
    "under": look(at(LEAD - 0.52, -0.12, 500), at(LEAD, 0.02, 575), 104, at(LEAD - 0.2)),
    "far": look(at(LEAD + 1.4, -0.66, 1150), at(LEAD + 0.7, 0.0, 560), 104, at(LEAD + 1.0)),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Astride", "cytoplasm": ("Moorings", "layers"), "sky": "Downtown"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GiantPad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Betta", "Mass", 4), ("Gharial", "Space", 2), ("Phoenicopterus", "Charge", 4), ("Salamander", "Time", 4), ("Egret", "Mass", 4))]
HIVES = []
