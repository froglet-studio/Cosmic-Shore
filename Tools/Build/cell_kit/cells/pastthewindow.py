"""A main road that goes straight across the middle of an airport's only runway, with a barrier.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "pastthewindow"
SEED = 4134
NAME = "Look Both Ways, and Up"
DESCRIPTION = "There was one flat piece of land, and the road was there first. So the runway goes across the road. When there is an aeroplane coming a bell rings and a barrier comes down, and everybody stops, the bus and the bicycles and the man with the trolley of oranges, and it goes past in front of them, with its wheels down, at a hundred and fifty miles an hour. Then the barrier goes up and they all walk over. Wait at the barrier, then go down the runway just behind it."
ORIGIN = {
    "maker": "a small country with one flat place in it",
    "today": "an airport and a main road that both wanted it",
    "needs": "a bell, and a man with a barrier who takes it very seriously",
}
G0 = 456.0
H = W.frame([0.24, 0.95, 0.20], [0.90, 0.05, 0.43])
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


X0 = 1.1                                                          # where the road goes over
HW = 0.150                                                        # half the runway


def onroad(k):
    """along the road, that goes over the runway and off both ways"""
    d = W.unit(at(X0) * math.cos(k) + UP * math.sin(k))
    u = d
    f = W.unit(-at(X0) * math.sin(k) + UP * math.cos(k))
    s = np.cross(u, f)
    return d * (R + 3), u, f, s


def hoop(w, c, f, u, rx, ry, n, thick, long, cols, open=()):
    s = np.cross(u, f)
    for j in range(n):
        g = math.tau * (j + 0.5) / n
        if j in open:
            continue
        o = s * math.cos(g) + u * math.sin(g)
        w.plate(c + s * math.cos(g) * rx + u * math.sin(g) * ry, o, f, (math.tau * (rx + ry) / 2 / n * 0.90, thick, long), cols(j))


def liner(w):
    """it has just missed the bus, by the usual amount"""
    b0 = X0 + 0.24
    p, u, f, s = seat(b0, 0.0)
    f = W.unit(f + u * 0.02)
    u = np.cross(s, f) * -1
    u = u if u @ p > 0 else -u
    c = p + u * 108
    n = 15
    for i in range(n):
        x = (i - n / 2 + 0.5) * 37
        t = x / (n * 37 / 2)
        r = 46 * (1 - max(0.0, t) ** 6) ** 0.5 if t > 0 else 46 * (1 - 0.72 * max(0.0, -t - 0.35) ** 1.2 * 1.4)
        lift = 24 * max(0.0, -t - 0.35)
        w.part = "liner"
        hoop(w, c + f * x + u * lift, f, u, r, r, 12, 8, 35, lambda j: C if j in (2, 3) else B if j > 7 else W.BLUE, open=(0, 5) if 2 < i < 14 else ())
        if 2 < i < 14:                                            # everybody is looking out of the window
            for m in (-1, 1):
                w.part = "seat"
                w.plate(c + f * x + u * (lift - 10) + s * m * 22, u, f, (22, 6, 20), A)
                w.plate(c + f * (x - 9) + u * (lift + 5) + s * m * 22, f, u, (22, 6, 24), A)
                w.plate(c + f * (x + 3) + u * (lift + 3) + s * m * 22, f, u, (13, 10, 17), (C, B)[(i + m) % 2])
                w.plate(c + f * (x + 3) + u * (lift + 18) + s * m * 22, f, u, (10, 10, 10), W.BLUE)
    for m in (-1, 1):
        for i in range(6):
            w.part = "liner"
            q = c + f * (30 - 30 * i) + s * m * (62 + 43 * i) + u * (-18 + 6 * i)
            w.plate(q, W.unit(u - s * m * 0.14), W.unit(s * m - f * 0.65), (112 - 13 * i, 9, 50), W.BLUE if i % 2 else C)
        e = c + f * 38 + s * m * 138 - u * 40
        for i in range(3):
            w.part = "engine"
            hoop(w, e + f * (i - 1) * 27, f, u, 21 - 2 * (i == 0), 21 - 2 * (i == 0), 8, 7, 25, lambda j: A if i == 2 else B)
        for i in range(3):
            w.part = "liner"
            w.plate(c - f * (235 + 13 * i) + s * m * (28 + 30 * i) + u * 24, u, W.unit(s * m - f * 0.5), (52 - 9 * i, 7, 34), C if i % 2 else W.BLUE)
        w.part = "wheels"
        w.plate(c + s * m * 40 - f * 24 - u * 68, f, u, (9, 9, 52), W.BLUE)
        for e2 in (-1, 1):
            w.plate(c + s * m * 40 - f * (24 + 17 * e2) - u * 91, s, f, (28, 15, 28), B)
    for i in range(4):
        w.part = "liner"
        w.plate(c - f * (212 + 17 * i) + u * (66 + 32 * i), s, W.unit(u - f * 0.5), (82 - 12 * i, 8, 33), (B, C)[i % 2])
    w.part = "wheels"
    w.plate(c + f * 205 - u * 68, f, u, (9, 9, 50), W.BLUE)
    w.plate(c + f * 205 - u * 91, s, f, (28, 15, 28), B)


def cars(w):
    for m in (-1, 1):
        for k in range(17):
            p, u, f, s = onroad(m * (HW + 0.125 + 0.098 * k))
            f = f * -m                                            # all pointing at the barrier
            s = np.cross(u, f)
            for lane in (-1, 1):
                q = p + s * lane * 24 + u * 8
                n = (k * 2 + (lane + 1) // 2 + (m + 1)) % 7
                col = (C, A, B, W.BLUE, C, B, A)[n]
                if n in (2, 5) and lane == 1:                     # some of them only have a bicycle
                    w.part = "bicycle"
                    for e in (-1, 1):
                        for j in range(6):
                            g = math.tau * j / 6
                            o = f * math.cos(g) + u * math.sin(g)
                            w.plate(q + f * e * 14 + u * 9 + o * 11, o, np.cross(s, o), (4, 4, 11), W.BLUE)
                    w.part = "person"
                    person(w, q + u * 5, u, f, col, C, (1.5, 1.5), 0.46)
                    continue
                if n == 0 and k % 2 == 0:                         # that is the bus
                    for i in range(4):
                        x = (i - 1.5) * 22
                        for e in (-1, 1):
                            w.part = "car"
                            w.plate(q + f * x + s * e * 17 + u * 21, s, f, (22, 5, 20), C)
                            w.plate(q + f * (x + 10) + s * e * 17 + u * 41, s, u, (4, 4, 18), C)
                        w.plate(q + f * x + u * 53, u, f, (38, 6, 20), C)
                    for e in (-1, 1):
                        w.plate(q + f * e * 45 + u * 21, f, s, (22, 5, 31), W.BLUE)
                        for z in (-1, 1):
                            w.part = "wheel"
                            w.plate(q + f * z * 25 + s * e * 21 + u * 5, s, f, (17, 5, 17), B)
                    continue
                w.part = "car"
                w.plate(q + u * 14, u, f, (32, 13, 66), col)
                w.plate(q + u * 27 - f * 4, u, f, (28, 11, 36), W.BLUE if col is not W.BLUE else A)
                for e in (-1, 1):
                    for z in (-1, 1):
                        w.part = "wheel"
                        w.plate(q + f * z * 20 + s * e * 20 + u * 3, s, f, (16, 6, 16), B if col is not B else W.BLUE)


def barrier(w):
    for m in (-1, 1):
        p, u, f, s = onroad(m * (HW + 0.058))
        w.part = "barrier"
        for i in range(9):                                        # red and white, or it would be, if there were any red
            w.plate(p + s * (i - 4) * 16 + u * 39, f, s, (10, 7, 15), C if i % 2 == 0 else W.BLUE)
        for e in (-1, 1):
            w.plate(p + s * e * 76 + u * 26, f, u, (13, 13, 52), B)
            w.plate(p + s * e * 76 + u * 66, f, u, (22, 9, 22), A)
        w.part = "person"
        person(w, p + s * 100 - f * m * 8, u, -f * m, C, B, (2.9, 0.4), 0.72)
        q, u, f, s = onroad(m * (HW + 0.075))
        for i in range(7):
            if abs(i - 3) == 3:
                w.part = "person"
                person(w, q + s * (i - 3) * 37 + f * m * 14, u, -f * m, (A, B)[i % 2], (C, W.BLUE)[i // 3 % 2], (2.7, 2.7), 0.6)


def flat(w):
    n = 74
    for i in range(n):
        b = math.tau * i / n
        for j in range(5):
            p, u, f, s = seat(b, (j - 2) * HW / 2.5)
            near = abs(math.remainder(b - X0, math.tau)) < 0.10
            col = A if near and (i + j) % 2 else C if j == 2 and i % 2 else W.BLUE if j in (0, 4) else B
            w.part = "runway"
            w.plate(p + u * 1, u, f, (HW / 2.5 * R * 0.94, 9, math.tau * R / n * 0.94), col)
        if i % 2 == 0 and abs(math.remainder(b - X0, math.tau)) > 0.13:
            for m in (-1, 1):
                p, u, f, s = seat(b, m * (HW + 0.035))
                w.part = "light"
                w.plate(p + u * 15, f, u, (9, 9, 20), A)
    for k in range(66):
        g = math.tau * k / 66
        p, u, f, s = onroad(g)
        if abs(lat(u)) < HW + 0.045:
            continue
        for e in (-1, 1):
            w.part = "road"
            w.plate(p + s * e * 25, u, f, (45, 9, math.tau * R / 66 * 0.95), B)
        w.plate(p + s * 0 + u * 7, u, f, (4, 5, 21), W.BLUE)


def country(w):
    SEEN.clear()
    N = np.cross(at(X0), UP)                                      # keep off the road
    p, u, f, s = seat(X0 + 0.62, 0.34)                            # the tower, which has seen it all before
    d = W.unit(p)
    f = turned(d, at(X0))
    s = np.cross(d, f)
    for h in range(6):
        for j in range(4):
            o = (f, s, -f, -s)[j]
            w.part = "tower"
            w.plate(d * (R + 20 + 40 * h) + o * 19, o, d, (32, 7, 38), W.BLUE if h % 2 else B)
    for j in range(8):
        g = math.tau * j / 8
        o = f * math.cos(g) + s * math.sin(g)
        w.plate(d * (R + 252) + o * 42, W.unit(o - d * 0.3), d, (31, 7, 16), C)
        w.plate(d * (R + 282) + o * 48, W.unit(o - d * 0.3), d, (5, 5, 38), A)
        w.plate(d * (R + 306) + o * 25, W.unit(d + o * 0.3), o, (30, 7, 45), C)
    w.part = "person"
    person(w, d * (R + 246), d, f, B, A, (2.8, 1.4), 0.52)
    SEEN.append(d)
    for k in range(230):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        if abs(lat(e)) < HW + 0.14 or abs(e @ N) < 0.20 or any(e @ q > math.cos(0.19) for q in SEEN):
            continue
        SEEN.append(e)
        n = len(SEEN)
        f = turned(e, -UP * np.sign(z))
        s = np.cross(e, f)
        c = e * (R + 1)
        if n % 5 == 4:
            for i in range(3):
                w.part = "tree"
                w.plate(c + e * (22 + 38 * i) + s * 2 * i * i, f, e, (11, 11, 37), B)
            for j in range(6):
                g = math.tau * j / 6
                o = f * math.cos(g) + s * math.sin(g)
                w.plate(c + e * 124 + s * 8 + o * 26, W.unit(e + o * 0.5), W.unit(o - e * 0.5), (15, 5, 46), A)
            continue
        H = 1 + n % 3
        col = (W.BLUE, C, W.BLUE, B, W.BLUE)[n % 5]
        for h in range(H):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 32 + e * (23 + 45 * h), f, s, (43, 7, 74), col)
                w.plate(c + s * m * 40 + e * (23 + 45 * h), s, f, (43, 7, 56), col)
        for m in (-1, 1):
            w.part = "roof"
            w.plate(c + f * m * 19 + e * (45 * H + 14), W.unit(e + f * m * 0.8), s, (47, 7, 88), (C, B, A)[n % 3])

    def paint(e, i, h):
        return ("field", (A, W.BLUE, B, W.BLUE)[(i // 3 + h // 2) % 4], abs(lat(e)) > 0.3 and abs(e @ N) > 0.16 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    liner(w)
    barrier(w)
    cars(w)
    flat(w)
    country(w)
    core(w)
    air.fill(w, "plane", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="cone")
    land.first(w, "seat", "person", "wheel", "bicycle", "wheels", "engine", "car", "liner", "barrier", "light", "tower", "tree", "roof", "house", "runway", "road", "field", "core")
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
    "whole": look(at(X0 + 0.15, 0.55, 1080), at(X0 + 0.15, 0.0, 540), 104, at(X0 + 1.5)),
    "barrier": look(onroad(HW + 0.33)[0] * 1.17, onroad(0.02)[0] * 1.10, 104, at(X0)),
    "behind": look(at(X0 - 0.52, 0.04, 590), at(X0 + 0.2, 0.0, 570), 104, at(X0 - 0.2)),
    "cabin": look(at(X0 + 0.02, 0.0, 612), at(X0 + 0.40, 0.0, 600), 104, at(X0 + 0.2)),
    "queue": look(onroad(HW + 1.2)[0] * 1.24, onroad(HW + 0.5)[0] * 1.02, 104, onroad(HW + 0.8)[1]),
    "far": look(at(X0 + 0.6, 0.60, 1150), at(X0 + 0.3, 0.0, 500), 104, at(X0 + 0.5)),
}
PARTS = {"nucleus": "Windcups", "membrane": "Youmissedthecorner", "cytoplasm": ("Dart", "streams"), "sky": "Leavingtown"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WeaverBird", "Mass", 4), ("Apteryx", "Space", 4), ("Corgi", "Time", 4), ("Uroplatus", "Charge", 4), ("Tapirus", "Charge", 2))]
HIVES = []
