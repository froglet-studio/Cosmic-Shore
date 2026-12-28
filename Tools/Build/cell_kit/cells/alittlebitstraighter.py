"""A white marble bell tower that started leaning before it was finished, with everybody underneath pretending to hold it up.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "alittlebitstraighter"
SEED = 4177
NAME = "We Only Want It a Little Bit Straighter"
DESCRIPTION = "It went over when they had built three floors, so they made the next floors taller on one side, and now it is leaning and it is bent as well. It took them two hundred years. Not very long ago they hung six hundred tons of lead on the high side, and took the earth out from under it with a long drill, a bucket at a time. It came back as far as your arm. Then they stopped, because nobody would come to see it if it was straight. Everybody on the lawn has their hands up in the air for a photograph. Go round and round inside the arches, and come out at the bells."
ORIGIN = {
    "maker": "soft ground on one side",
    "today": "two hundred years, and six hundred tons of lead",
    "needs": "somebody to stand further back and tell them left a bit",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.21], [0.93, 0.02, 0.36])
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


FL = 8
HF = 56.0
LEAN = 0.17


def axis(h):
    """it leans, and then it thinks better of it"""
    x = LEAN * h - 0.00012 * h * h
    t = LEAN - 0.00024 * h
    return P(-30, 0, 0) + S * x + UP * h, W.unit(UP + S * t)


def tower(w):
    for i in range(FL):
        c, u = axis(10 + HF * i)
        v = W.unit(S - u * (S @ u))
        k = np.cross(u, v)
        rad = 92 if i < FL - 1 else 66
        n = 15 if i < FL - 1 else 9
        for j in range(n):
            g = math.tau * j / n
            o = v * math.cos(g) + k * math.sin(g)
            t = np.cross(u, o)
            wide = math.tau * rad / n
            w.part = "column"
            w.plate(c + o * rad + u * 20, o, u, (9, 10, 36), C)
            g2 = g + math.pi / n
            o2 = v * math.cos(g2) + k * math.sin(g2)
            t2 = np.cross(u, o2)
            w.part = "arch"
            for m in (-1, 1):
                w.plate(c + o2 * rad + u * 43 + t2 * m * wide * 0.25, o2, W.unit(t2 * m - u * 0.75), (9, 10, wide * 0.5), W.BLUE)
            w.part = "floor"
            w.plate(c + o2 * (rad - 8) + u * 53, u, t2, (34, 8, wide * 0.97), B if i % 2 else W.BLUE)
        n = 9
        for j in range(n):
            g = math.tau * (j + 0.5 * (i % 2)) / n
            o = v * math.cos(g) + k * math.sin(g)
            w.part = "drum"
            if i < FL - 1:
                w.plate(c + o * 60 + u * 24, o, u, (math.tau * 60 / n * 0.93, 10, 45), W.BLUE if j % 3 else A)
        for j in range(3):                                        # the stairs go up inside the wall
            g = math.tau * (0.9 * i + 0.3 * j)
            o = v * math.cos(g) + k * math.sin(g)
            w.part = "stair"
            w.plate(c + o * 36 + u * (6 + 18 * j), u, o, (22, 6, 30), C)
    c, u = axis(10 + HF * (FL - 1))
    v = W.unit(S - u * (S @ u))
    k = np.cross(u, v)
    for j in range(4):                                            # they do not ring the big one any more
        o = (v, k, -v, -k)[j]
        w.part = "bell"
        for q in range(4):
            g = math.tau * q / 4
            e = o * math.cos(g) + np.cross(u, o) * math.sin(g)
            w.plate(c + o * 30 + u * 24 + e * 11, W.unit(e + u * 0.3), u, (18, 5, 26), A)
    c, u = axis(10 + HF * FL + 4)
    for h in range(3):
        w.part = "flag"
        w.plate(c + u * (18 + 34 * h), F, u, (7, 7, 32), W.BLUE)
    for i in range(3):
        w.plate(c + u * 106 - S * (22 + 31 * i), F, S, (34, 5, 29), C)


def lead(w):
    """on the high side. Six hundred tons"""
    for h in range(4):
        for i in range(5):
            a = (i - 2) * 0.27
            o = -S * math.cos(a) + F * math.sin(a)
            for r in range(2):
                w.part = "lead"
                w.plate(P(-30, 0, 20 + 27 * h - 9 * r) + o * (128 + 34 * r), o, F * math.cos(a) + S * math.sin(a), (24, 28, 36 + 7 * r), B)
    for i in range(3):                                            # and the drill, a bucket at a time
        p = P(-120 + 90 * i, -300, -52)
        q = P(-80 + 50 * i, -170, -22)
        w.part = "drill"
        d = W.unit(q - p)
        for j in range(4):
            w.plate(p + (q - p) * (j + 0.2) / 4, UP, d, (15, 15, 34), C)
        w.plate(p - d * 34 + UP * 22, UP, d, (54, 42, 48), A)


def tourists(w):
    k = 0
    for h in range(7):
        r = 0.50 + 0.085 * h
        n = round(math.tau * math.sin(r) * R / 74)
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            if -2.5 < a - math.tau * (a > math.pi) < -0.7 and h < 4:
                continue
            d = spot(a, r)
            if d @ -F > 0.2 and abs(d @ S) < 0.55:
                continue
            k += 1
            col = (C, A, C, W.BLUE)[k % 4]
            c = d * (R + 3)
            v = turned(d, S)                                      # push
            f = turned(d, F * (1 if d @ F > 0 else -1))
            if k % 4 == 3:                                        # and the ones with the camera
                g = turned(d, UP * 1.0)
                w.part = "tourist"
                w.plate(c + d * 24, g, d, (24, 18, 46), B)
                w.plate(c + d * 56, g, d, (15, 15, 15), W.BLUE)
                w.part = "camera"
                w.plate(c + d * 55 + g * 21, g, np.cross(d, g), (14, 11, 21), A)
                continue
            w.part = "tourist"
            for m in (-1, 1):
                w.plate(c + d * 17 + v * m * 13, f, W.unit(d - v * m * 0.55), (12, 13, 36), W.BLUE)
                w.plate(c + d * 60 - v * 27 + np.cross(d, v) * m * 9, f, W.unit(-v + d * 0.25), (8, 9, 34), W.BLUE)
            w.plate(c + d * 50, f, d, (25, 18, 32), col)
            w.plate(c + d * 75, f, d, (16, 16, 16), W.BLUE)


def church(w):
    """nobody ever looks at this. It is perfectly straight"""
    for i in range(9):
        r = 0.42 + 0.088 * i
        d = spot(math.pi, r)
        f = turned(d, UP)
        s = np.cross(d, f)
        L = 0.088 * R * 1.06
        c = d * R
        for h in range(3):
            for m in (-1, 1):
                w.part = "wall"
                w.plate(c + d * (24 + 41 * h) + s * m * 78, s, f, (39, 10, L), (W.BLUE, B)[h % 2])
                if h == 1 and i % 2:
                    w.part = "window"
                    w.plate(c + d * 66 + s * m * 86, s, d, (17, 5, 30), A)
        for m in (-1, 1):
            w.part = "roof"
            w.plate(c + d * 148 + s * m * 40, W.unit(d + s * m * 0.45), f, (86, 9, L), C)
    d = spot(math.pi, 0.78)
    f = turned(d, UP)
    s = np.cross(d, f)
    for h in range(5):
        e = 0.12 + 0.31 * h
        rr = 74 * math.cos(e)
        n = max(5, 13 - 2 * h)
        for j in range(n):
            g = math.tau * j / n
            o = f * math.cos(g) + s * math.sin(g)
            w.part = "dome"
            w.plate(d * (R + 184 + 84 * math.sin(e)) + o * rr, W.unit(o * math.cos(e) + d * math.sin(e)), W.unit(np.cross(d, o)), (27, 9, math.tau * rr / n * 0.94), A if h % 2 else W.BLUE)


def town(w):
    SEEN.clear()
    for k in range(330):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.33 or any(d @ q > math.cos(0.225) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        if n % 4 == 0:                                            # cypresses
            for m in (-1, 1):
                for h in range(4):
                    w.part = "cypress"
                    q = W.unit(d * R + s * m * 31)
                    w.plate(q * (R + 20 + 40 * h), f, q, (25 - 5 * abs(h - 1), 25 - 5 * abs(h - 1), 38), A)
            continue
        for h in range(2 + n % 2):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + d * (22 + 41 * h) + f * m * 33, f, s, (39, 8, 72), B if n % 3 else W.BLUE)
                w.plate(c + d * (22 + 41 * h) + s * m * 40, s, f, (39, 8, 58), B if n % 3 else W.BLUE)
        for m in (-1, 1):
            w.part = "roof"
            w.plate(c + d * (41 * (2 + n % 2) + 16) + f * m * 20, W.unit(d + f * m * 0.5), s, (47, 8, 92), C)

    def paint(d, i, h):
        z = d @ UP
        if z > 0.40:
            return ("lawn", A if (i + 2 * h) % 3 else W.BLUE, False, 0)
        return ("street", (W.BLUE, B, W.BLUE, C)[(i // 2 + h) % 4], z < 0.3 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 8, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    tower(w)
    lead(w)
    tourists(w)
    church(w)
    town(w)
    core(w)
    air.fill(w, "bell", "rope", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="chair")
    land.first(w, "camera", "bell", "column", "arch", "stair", "flag", "window", "tourist", "drum", "floor", "drill", "lead", "wall", "dome", "roof", "cypress", "house", "lawn", "street", "core")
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
    "whole": look(F * 900 + S * 200 + UP * 830, UP * 610, 104, UP),
    "lawn": look(spot(0.35, 0.86) * 590, P(-30, 30, 230), 104, UP),
    "up": look(P(-30, 6, 22), P(-30, 60, 420), 104, F),
    "gallery": look(P(66, -88, 320), P(-30, 200, 250), 104, UP),
    "bells": look(P(150, -40, 520), P(-30, 60, 425), 104, UP),
    "far": look(-F * 640 - S * 800 + UP * 520, UP * 500, 104, UP),
}
PARTS = {"nucleus": "Bells", "membrane": "Clocktower", "cytoplasm": ("Uncorked", "clumps"), "sky": "Steeples"}
FLORA = [
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "BirdOfParadise", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Centrocercus", "Space", 4), ("Parasaurolophus", "Mass", 2), ("Cacatua", "Time", 4), ("Opisthocomus", "Charge", 4), ("Agapornis", "Charge", 4))]
HIVES = []
