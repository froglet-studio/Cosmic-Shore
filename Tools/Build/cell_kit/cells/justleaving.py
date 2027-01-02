"""A bus station with sixty buses in it, painted all over, and every one of them is just about to leave.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "justleaving"
SEED = 4138
NAME = "This One Is Leaving Right Now"
DESCRIPTION = "There is no timetable. A bus leaves when it is full. So a boy hangs out of every door shouting that this is the one, that it is going now, this minute, and it has been going now since a quarter to six. They have painted them with lions and saints and mothers. There is a sofa on that one, and a man with some chickens on another, and somebody is selling peanuts through the window. Fly down between the rows, over the roofs and the luggage, and choose one."
ORIGIN = {
    "maker": "a bus station with no timetable",
    "today": "sixty buses, and a pot of paint for every one",
    "needs": "one more passenger. Then it will go. Really",
}
G0 = 456.0
H = W.frame([0.23, 0.94, 0.25], [0.92, 0.04, 0.39])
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
R = 466.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def bus(w, d, f, k):
    s = np.cross(d, f)
    c = d * (R + 8)
    L, D, H = 158.0, 58.0, 82.0
    m1, m2, m3 = ((C, A, B), (A, B, C), (B, C, A), (W.BLUE, C, A), (C, B, W.BLUE))[k % 5]
    n = 5
    for i in range(n):
        x = (i - (n - 1) / 2) * L / n
        for m in (-1, 1):
            door = m == 1 and i == 3
            w.part = "bus"
            if not door:
                w.plate(c + f * x + s * m * D / 2 + d * 27, s, f, (32, 7, L / n * 0.95), m1 if i % 2 else m2)
            w.plate(c + f * x + s * m * D / 2 + d * 76, s, f, (12, 7, L / n * 0.95), m3)
            w.plate(c + f * (x + L / n / 2) + s * m * D / 2 + d * 56, s, d, (6, 6, 25), m1) if i < n - 1 else None
            w.part = "badge"                                      # a lion, or a saint, or somebody's mother
            if i % 2 == k % 2 and not door:
                w.plate(c + f * x + s * m * (D / 2 + 7) + d * 27, s, W.unit(f + d), (15, 5, 15), W.BLUE if m1 is not W.BLUE else A)
            w.part = "rider"
            if not door and i < 4 and (i + k + m) % 3:
                w.plate(c + f * x + s * m * D * 0.28 + d * 40, d, f, (13, 26, 17), (A, C, B)[(i + k) % 3])
                w.plate(c + f * x + s * m * D * 0.28 + d * 60, d, f, (11, 12, 11), W.BLUE)
        w.part = "bus"
        w.plate(c + f * x + d * (H + 6), d, f, (D, 7, L / n * 0.95), m2 if i % 2 else m1)
        w.plate(c + f * x + d * 10, d, f, (D, 6, L / n * 0.95), B)
    for e in (-1, 1):
        w.part = "bus"
        w.plate(c + f * e * L / 2 + d * 27, f, s, (34, 7, D * 0.92), m3)
        w.plate(c + f * e * L / 2 + d * 78, f, s, (15, 7, D * 0.92), m1)
        for m in (-1, 1):
            w.part = "lamp"
            w.plate(c + f * e * (L / 2 + 7) + s * m * 19 + d * 20, f, s, (12, 5, 12), A if m3 is not A else C)
            w.part = "wheel"
            for t in (0, 1):
                g = math.pi / 4 * t
                w.plate(c + f * e * L * 0.31 + s * m * (D / 2 + 10) + d * 9, s, f * math.cos(g) + d * math.sin(g), (24, 7, 24), B if m1 is not B else W.BLUE)
    top = c + d * (H + 10)                                        # on top, everything they own
    w.part = "luggage"
    j = k % 6
    if j == 0:
        w.plate(top + d * 13, d, s, (24, 17, 48), C if m1 is not C else A)
        w.plate(top + d * 30 - f * 15, f, s, (30, 8, 48), C if m1 is not C else A)
        for m in (-1, 1):
            w.plate(top + d * 24 + s * m * 27, s, f, (22, 7, 27), W.BLUE)
    elif j == 1:
        for i in range(3):
            q = top + f * (i - 1) * 38
            for m in (-1, 1):
                w.plate(q + s * m * 13 + d * 15, s, f, (26, 4, 28), W.BLUE)
            w.plate(q + d * 13, d, f, (13, 13, 16), C)
            w.plate(q + d * 25 + f * 8, d, f, (8, 11, 8), A)
    elif j == 2:
        for i in range(7):
            w.plate(top + f * ((i % 4) - 1.5) * 34 + s * (9 if i % 2 else -11) + d * (13 + 22 * (i > 3)), d, W.unit(f + s * 0.3 * math.sin(i)), (28, 20, 26), (A, C, W.BLUE, B)[i % 4])
    elif j == 3:
        for i in range(3):
            for g in range(4):
                b = math.tau * g / 4
                o = s * math.cos(b) + d * math.sin(b)
                w.plate(top + f * (i - 1) * 40 + d * 21 + o * 15, o, f, (25, 5, 33), (B, W.BLUE, C)[i])
    elif j == 4:
        w.plate(top + d * 24, s, d, (6, 6, 40), W.BLUE)
        w.plate(top + d * 33 + f * 14, d, f, (17, 17, 42), W.BLUE)
        w.plate(top + d * 50 + f * 38, d, f, (13, 15, 17), B)
        for e in (-1, 1):
            for m in (-1, 1):
                w.plate(top + d * 12 + f * (14 + 14 * e) + s * m * 7, f, d, (5, 5, 21), B)
    else:
        for m in (-1, 1):
            w.plate(top + d * 24 + f * m * 32, s, f, (42, 6, 8), A)
        w.plate(top + d * 38, d, f, (34, 8, 78), A)
        w.plate(top + d * 56, d, f, (26, 14, 18), C)
    for m in (0, 1):                                              # this one, this one, it is going now
        w.part = "boy"
        q = c + f * (L / n * (1 + 0.05)) + s * (D / 2 + 15)
        if m == 0:
            person(w, q + d * 12, W.unit(d + s * 0.25), W.unit(s + f * 0.4), W.BLUE if m1 is not W.BLUE else C, m3, (2.9, 0.4), 0.52)


def rows(w):
    AT.clear()
    DONE.clear()
    k = 0
    for r, n in ((0.30, 5), (0.68, 10), (1.06, 13), (1.44, 15), (1.82, 14)):
        for j in range(n):
            a = math.tau * (j + 0.5 * (n % 2)) / n + 0.35 * r
            if n == 14 and j % 7 == 3:
                continue
            d = spot(a, r)
            o = turned(d, F * math.cos(a) + S * math.sin(a))
            s = np.cross(d, o)
            f = W.unit(o * math.cos(0.45) + s * math.sin(0.45))   # all parked on the slant
            bus(w, d, f, k)
            AT.append((d, f))
            k += 1


def people(w):
    """with peanuts, and water, and a very large mattress"""
    k = 0
    for i in range(420):
        z = 1 - 2 * ((i * 0.7549 + 0.3) % 1.0)
        a = math.tau * ((i * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z < -0.45 or z > 0.985 or any(abs((d - q) @ g) < 0.215 and abs((d - q) @ np.cross(q, g)) < 0.108 and d @ q > 0.8 for q, g in AT) or any(d @ q > math.cos(0.075) for q in DONE):
            continue
        DONE.append(d)
        q, g = max(AT, key=lambda t: t[0] @ d)
        f = turned(d, q - d)
        w.part = "seller"
        person(w, d * (R + 4), d, f, (A, B, C, W.BLUE)[k % 4], (C, A, W.BLUE, B)[k % 4], ((2.9, 2.9), (0.6, 2.6), (1.5, 1.5))[k % 3], 0.55)
        if k % 3 == 0:
            w.part = "tray"
            w.plate(d * (R + 71), d, f, (38, 7, 30), W.BLUE)
            for j in range(3):
                w.plate(d * (R + 80) + np.cross(d, f) * (j - 1) * 12, d, f, (9, 9, 20), (C, A, C)[j])
        k += 1


def post(w):
    """a clock with a hand missing. It has not been needed"""
    for h in range(9):
        r = 21 if h < 8 else 28
        for j in range(4):
            g = math.tau * (j + 0.5) / 4
            o = F * math.cos(g) + S * math.sin(g)
            w.part = "clock"
            w.plate(UP * (R + 20 + 36 * h) + o * r, o, UP, (r * 1.5, 7, 34), B if h % 2 else W.BLUE)
    for j in range(4):
        g = math.tau * (j + 0.5) / 4
        o = F * math.cos(g) + S * math.sin(g)
        v = np.cross(UP, o)
        c = UP * (R + 380) + o * 46
        for t in range(12):
            b = math.tau * t / 12
            q = v * math.cos(b) + UP * math.sin(b)
            w.part = "clock"
            w.plate(c + q * 38, o, np.cross(o, q), (9, 8, 18), C)
        w.part = "hand"
        w.plate(c + o * 3 + v * 11 + UP * 9, o, W.unit(v + UP * 0.8), (6, 6, 32), A)
        w.part = "clock"
        w.plate(UP * (R + 440) + o * 23, W.unit(o + UP * 0.8), v, (46, 7, 50), B)


def town(w):
    SEEN.clear()
    for k in range(260):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > -0.52 or any(d @ q > math.cos(0.18) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        for h in range(1 + n % 3):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 31 + d * (22 + 44 * h), f, s, (42, 7, 70), (W.BLUE, C, W.BLUE, B)[n % 4])
                w.plate(c + s * m * 38 + d * (22 + 44 * h), s, f, (42, 7, 54), (W.BLUE, C, W.BLUE, B)[n % 4])
            w.part = "roof"
            w.plate(c + d * (46 + 44 * h), d, f, (78, 5, 66), A if h == n % 3 else W.BLUE)

    def paint(d, i, h):
        if d @ UP < -0.45:
            return ("street", (W.BLUE, B)[(i // 2 + h // 2) % 2], (i + 2 * h) % 2 == 0, 0)
        return ("tarmac", W.BLUE if (i + 2 * h) % 4 else C, (i + 2 * h) % 4 == 0, 0)
    ground(w, lambda d: R - 6, 46, paint)


AT, SEEN, DONE = [], [], []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    rows(w)
    post(w)
    people(w)
    town(w)
    core(w)
    air.fill(w, "case", "road", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="car")
    land.first(w, "hand", "lamp", "badge", "boy", "rider", "luggage", "wheel", "tray", "seller", "bus", "clock", "roof", "house", "tarmac", "street", "core")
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
    "whole": look(F * 620 + S * 420 + UP * 880, UP * 300, 104, UP),
    "row": look(spot(0.5, 0.87) * 590, spot(1.3, 0.87) * 545, 104, spot(0.9, 0.87)),
    "roofs": look(spot(3.2, 1.25) * 690, spot(3.7, 0.75) * 530, 104, UP),
    "clock": look(spot(2.0, 0.42) * 860, UP * 610, 104, UP),
    "boys": look(spot(5.3, 1.60) * 555, spot(4.9, 1.10) * 540, 104, spot(5.1, 1.3)),
    "far": look(F * -860 + S * 480 + UP * 420, UP * 100, 104, UP),
}
PARTS = {"nucleus": "Traffic", "membrane": "Trams", "cytoplasm": ("Fare", "layers"), "sky": "Lastoneforthebus"}
FLORA = [
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Greyhound", "Charge", 4), ("Hornet", "Time", 4), ("Dryocopus", "Space", 4), ("WeaverBird", "Mass", 4), ("Harvestman", "Space", 4))]
HIVES = []
