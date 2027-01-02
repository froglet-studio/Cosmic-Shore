"""One lake where the lightning comes every night at the same time.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "everynightthesame"
SEED = 3953
NAME = "Set Your Watch by It"
DESCRIPTION = "A warm lake ringed by mountains where a storm stands every night and lightning forks down hundreds of times an hour, with fishing houses on stilts below."
ORIGIN = {
    "maker": "warm water, and mountains on three sides of it",
    "today": "a firework display that nobody has to pay for",
    "needs": "an umbrella, and then to put it down again",
}
G0 = 456.0
H = W.frame([0.96, 0.18, -0.20], [-0.22, 0.95, 0.20])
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


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)

def rise(d):
    """A lake, with mountains all the way round it."""
    a = math.acos(max(-1, min(1, float(d @ Z))))
    q = math.atan2(d @ Y, d @ X)
    hill = 74 + 34 * math.sin(4 * q + 1) + 22 * math.sin(9 * q)
    return 466 + hill * smooth(0.98, 1.24, a) * (1 - 0.8 * smooth(1.45, 2.2, a))


def there(q, a):
    """A place, so far from the middle of the lake."""
    o = X * math.cos(q) + Y * math.sin(q)
    return W.unit(Z * math.cos(a) + o * math.sin(a))


def storm(w):
    """It gets here at seven."""
    for k in range(17):
        q, a = 2.39996 * k, 0.135 * math.sqrt(k)
        d = there(q, a)
        R = 128 - 3.4 * k + 13 * math.sin(3 * k)
        c = d * (948 + 26 * math.sin(2 * k))
        x, y = W.tangent_pair(d)
        for n in W.fibonacci(38):
            v = x * (n @ X) + y * (n @ Y) + d * (n @ Z) * (0.86 if n @ Z > 0 else 0.42)
            if n @ Z < -0.25:
                continue
            w.part = "cloud"
            w.plate(c + v * R, W.unit(v), W.tangent_pair(W.unit(v))[0], (R * 0.47, 9, R * 0.47), B if (n @ Z) < 0.15 else W.BLUE)


def bolt(w, a, b, n, thick, team, k):
    """It has never gone straight anywhere in its life."""
    v = b - a
    s, t = W.tangent_pair(W.unit(v))
    L = np.linalg.norm(v)
    p = [a + v * i / n + (0 if i in (0, n) else 1) * L / n * (s * 0.42 * math.sin(5.1 * i + k) + t * 0.42 * math.sin(3.7 * i + 2 * k)) for i in range(n + 1)]
    for i in range(n):
        g = W.unit(p[i + 1] - p[i])
        w.part = "bolt"
        w.plate((p[i] + p[i + 1]) / 2, W.tangent_pair(g)[0], g, (thick, thick, np.linalg.norm(p[i + 1] - p[i]) * 0.94), team)
    return p


def lightning(w):
    """And it does this until about five, and then it goes home."""
    for k in range(10):
        q, a = 2.39996 * k + 0.4, 0.10 + 0.20 * math.sqrt(k)
        d, e = there(q, a * 0.85), there(q + 0.25 * math.sin(k), a)
        hue = C if k % 3 else A
        p = bolt(w, d * 905, e * 472, 10, 13, hue, k)
        for j, i in enumerate((3, 5, 7)):
            if (k + j) % 4 == 3:
                continue
            x, y = W.tangent_pair(d)
            g = x * math.cos(2.2 * j + k) + y * math.sin(2.2 * j + k)
            bolt(w, p[i] + g * 8, p[i] + g * (92 + 20 * j) - d * 105, 4, 8, hue, k + j)
        x, y = W.tangent_pair(e)
        for i in range(9):                                        # where it goes in, the water jumps
            o = x * math.cos(math.tau * i / 9) + y * math.sin(math.tau * i / 9)
            w.part = "splash"
            w.plate(e * 484 + o * 32, W.unit(o - e * 0.4), W.unit(e + o * 0.4), (20, 6, 26), A)


def stilts(w):
    """They have all brought a chair out."""
    for i in range(14):
        q = math.tau * i / 14 + 1.2
        a = 0.66 + 0.24 * (i % 2)
        d = there(q, a)
        f = W.unit(Z - d * (Z @ d))
        s = np.cross(d, f)
        c = d * 466
        hue = (C, B, A)[i % 3]
        for g in (-1, 1):
            for z in (-1, 1):
                w.part = "leg"
                w.plate(c + f * g * 34 + s * z * 34 + d * 28, f, d, (8, 8, 54), W.BLUE)
        w.part = "deck"
        for g in range(4):
            w.plate(c + d * 60 + f * (-45 + 34 * g), d, s, (32, 8, 96), B if g % 2 else W.BLUE)
        w.part = "house"
        for z in (-1, 1):
            w.plate(c + d * 86 + s * z * 34 - f * 22, s, f, (42, 8, 58), hue)
        w.plate(c + d * 86 - f * 57, f, s, (42, 8, 74), hue)
        for z in (-1, 1):
            w.part = "roof"
            w.plate(c + d * 133 + s * z * 21 - f * 20, W.unit(d * 0.74 + s * z), f, (52, 7, 78), C if hue != C else B)
        w.part = "people"
        person(w, c + d * 65 + f * 42 + s * 16, d, f, (A, C, B)[i % 3], W.BLUE, ((0.5, 0.5), (2.8, 0.5), (1.2, 1.2))[i % 3], 0.62)
        if i % 2:
            e = W.unit(d + s * 0.14)
            w.sow(e * 470, e, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])


def shore(w):
    for i in range(46):
        q = 2.39996 * i
        a = 1.34 + 1.65 * (i / 46)
        d = there(q, a)
        if i % 3 == 0:
            w.sow(d * (rise(d) + 3), d, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])
        else:
            round_tree(w, d * (rise(d) + 3), d, 1.0, (A, B)[i % 2])


def country(w):
    def paint(d, i, h):
        a = math.acos(max(-1, min(1, float(d @ Z))))
        if a < 1.02:
            return ("lake", A if (i + 2 * h) % 5 == 0 else W.BLUE, False, 0)
        if rise(d) > 512:
            return ("hill", B if (i + h) % 3 else W.BLUE, False, 0)
        return ("wood", (A, W.BLUE)[(i // 2 + h) % 2], a > 2.4 and (i + h) % 3 == 0, 0)
    ground(w, rise, 32, paint, Z)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    lightning(w)
    storm(w)
    stilts(w)
    shore(w)
    country(w)
    core(w)
    air.fill(w, "boat", "trail", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="cloud")
    land.first(w, "people", "bolt", "splash", "cloud", "roof", "house", "deck", "leg", "trunk", "leaf", "lake", "hill", "wood", "core")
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
    "whole": look(Z * 720 + X * 830 + Y * 200, Z * 600, 108, Z),
    "chairs": look(there(1.2 + 0.2, 0.92) * 590, Z * 760, 110, there(1.2, 0.8)),
    "under": look(there(3.0, 0.75) * 700, there(0.0, 0.25) * 720, 110, Z),
    "cloud": look(there(0.8, 0.62) * 1090, Z * 860, 106, Z),
    "lake": look(there(4.4, 1.15) * 690, Z * 520, 106, there(4.4, 0.7)),
    "far": look(-Z * 760 + X * 780 - Y * 240, Z * 200, 106, Z),
}
PARTS = {"nucleus": "Lamp", "membrane": "Rocklight", "cytoplasm": ("Thunderstorm", "streams"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Birch", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GiantPad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Egret", "Mass", 4), ("Sunbittern", "Charge", 4), ("Microraptor", "Space", 4), ("Rhamphorhynchus", "Time", 4), ("Anhinga", "Time", 4))]
HIVES = []
