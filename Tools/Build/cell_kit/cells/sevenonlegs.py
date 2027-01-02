"""Seven iron forts standing on legs in the middle of the sea, with thin bridges between them and nobody in.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sevenonlegs"
SEED = 3920
NAME = "Nobody Has Told Them It Is Over"
DESCRIPTION = "They are a long way out. You can only see them on a clear day, and they look like something that is walking to the shore and has just thought of something. Each one is an iron house with two floors on four fat legs, and there are seven to a set, one in the middle, with a bridge from each to the next that you had to run across, in a tin hat. A hundred and twenty men lived in it. They grew tomatoes. Then the war stopped, and they took down the guns, and went home, and forgot to do anything about the legs. For a time there was somebody in one of them with a record player, playing music to the whole country, and it was against the law, and everybody listened. Now it is only cormorants. The bridge to number five has gone. They are still looking out for something."
ORIGIN = {
    "maker": "a war, and a lot of iron",
    "today": "seven people looking out to sea in the same direction",
    "needs": "somebody to say that it is all right now",
}
G0 = 456.0
H = W.frame([0.10, 0.96, 0.26], [0.96, -0.17, 0.24])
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


SETS = [W.unit(X * v[0] + Y * v[1] + Z * v[2]) for v in ((0.35, 0.85, 0.40), (-0.80, -0.10, 0.59), (0.45, -0.75, -0.48))]
DECK = 700.0


def spots(k):
    u = SETS[k]
    x, y = W.tangent_pair(u)
    out = [u]
    for j in range(6):
        a = math.tau * j / 6 + 0.4 * k
        out.append(W.unit(u + (x * math.cos(a) + y * math.sin(a)) * 0.52))
    return out


def fort(w, u, turn, k, j):
    x, y = W.tangent_pair(u)
    f = x * math.cos(turn) + y * math.sin(turn)
    s = np.cross(u, f)
    c = u * DECK
    R = 74
    w.part = "leg"
    for z in (-1, 1):
        for g in (-1, 1):
            top = c + s * z * 36 + f * g * 36
            foot = u * 440 + s * z * 98 + f * g * 98
            v = W.unit(foot - top)
            m = 5
            for i in range(m):
                p = top + (foot - top) * (i + 0.5) / m
                e, o = W.tangent_pair(v)
                for b in range(4):
                    q = math.tau * b / 4
                    n = e * math.cos(q) + o * math.sin(q)
                    w.plate(p + n * 11, n, v, (19, 6, np.linalg.norm(foot - top) / m * 0.97), C if i % 2 else W.BLUE)
    for i in range(2):
        q = 610 - 70 * i
        t = (DECK - q) / (DECK - 440)
        r = 36 + 62 * t
        for n, o in ((s, f), (f, s)):
            for z in (-1, 1):
                w.part = "brace"
                w.plate(u * q + n * z * r, n, o, (9, 9, r * 1.8), W.BLUE)
    for h in range(3):                                            # two floors, and a lid
        w.part = "house"
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            e = f * math.cos(a) + s * math.sin(a)
            hole = (h == 1 and i % 2 == 0)
            if not hole:
                w.plate(c + u * (14 + 44 * h) * (1 if h < 2 else 0.955) + e * R * 0.95, e, np.cross(u, e), (42 if h < 2 else 14, 9, math.tau * R / 8 * 0.98), (B, W.BLUE, A)[h] if h != 1 else B)
            else:
                w.part = "window"
                w.plate(c + u * 58 + e * R * 0.88, e, np.cross(u, e), (24, 6, 38), A)
                w.part = "house"
            w.plate(c - u * 10 + e * R * 0.58, u, np.cross(u, e), (R * 0.72, 9, math.tau * R * 0.58 / 8 * 0.94), W.BLUE)
            w.plate(c + u * 88 + e * R * 0.62, W.unit(u + e * 0.12), np.cross(u, e), (R * 0.78, 9, math.tau * R * 0.62 / 8 * 0.94), B)
    if j == 0:                                                    # the middle one looks after the rest, and has the wireless
        w.part = "mast"
        for i in range(5):
            w.plate(c + u * (116 + 52 * i), f, u, (10 - i, 10 - i, 50), A if i % 2 else C)
        for i in range(3):
            w.plate(c + u * (190 + 60 * i), f, s, (6, 6, 92 - 22 * i), C)
    elif j % 3 == 1:
        w.part = "gun"
        w.plate(c + u * 106, u, f, (36, 25, 44), C)
        v = W.unit(f + u * 0.55)
        for i in range(3):
            w.plate(c + u * 116 + v * (34 + 37 * i), s, v, (13 - 2 * i, 13 - 2 * i, 36), W.BLUE if i < 2 else C)
    elif j % 3 == 2:                                              # tomatoes
        w.part = "tomato"
        for i in range(6):
            g = -40 + 16 * i
            w.plate(c + u * 105 + f * g, f, s, (20, 7, 74), A)
            for b in range(3):
                w.plate(c + u * 121 + f * g + s * (22 * b - 22), u, f, (11, 11, 11), C)
        w.sow(c + u * 98 + f * 52, u, W.BED)
    else:
        w.part = "bird"
        for i in range(5):
            p = c + u * 96 + (f * math.cos(i * 1.3) + s * math.sin(i * 1.3)) * 50
            w.plate(p + u * 13, f, u, (10, 9, 25), W.BLUE)
            for z in (-1, 1):                                     # holding them out to dry
                w.plate(p + u * 17 + s * z * 17, f, W.unit(s * z + u * 0.4), (15, 4, 26), B if i % 2 else W.BLUE)
            w.plate(p + u * 31 + f * 5, u, f, (6, 6, 15), C)
    w.sow(c + u * 98 - f * 50, u, (W.CLIMB, W.LEDGE)[j % 2])
    w.sow(u * 520 + s * 78, s, (W.BED, W.CLIMB, W.LEDGE)[(j + k) % 3])


def forts(w):
    for k in range(3):
        for j, u in enumerate(spots(k)):
            fort(w, u, 0.7 * j + k, k, j)


def bridges(w):
    for k in range(3):
        p = spots(k)
        for j in range(1, 7):
            if j == 5:                                            # that one went in the winter
                continue
            a, b = p[0] * (DECK + 6), p[j] * (DECK + 6)
            v = W.unit(b - a)
            a, b = a + v * 82, b - v * 82
            n = 8
            L = np.linalg.norm(b - a)
            for i in range(n):
                t = (i + 0.5) / n
                c = a + (b - a) * t
                u = W.unit(c)
                c = c - u * 13 * math.sin(math.pi * t)
                s = np.cross(u, v)
                w.part = "bridge"
                w.plate(c, u, v, (27, 6, L / n * 0.92), C)
                for z in (-1, 1):
                    w.plate(c + s * z * 15 + u * 22, s, v, (5, 5, L / n * 0.97), W.BLUE)
                    w.plate(c + s * z * 15 + u * 11, s, u, (4, 4, 20), W.BLUE)
            if j % 2:
                w.part = "people"
                m = (a + b) / 2
                person(w, m - W.unit(m) * 8, W.unit(m), v, A, C, (2.4, 1.0), 0.6)


def rise(d):
    return 466 + 13 * math.sin(9 * (d @ X) + 3 * math.sin(4 * (d @ Y))) + 6 * math.sin(14 * (d @ Z) + 5 * (d @ Y))


def sea(w):
    ground(w, rise, 28, lambda d, i, h: ("sea", A if rise(d) > 476 else W.BLUE if rise(d) > 457 else B, False, 0))


def boat(w):
    """The man who comes out to look at them, on a Tuesday."""
    for q, t in ((0.0, -0.15), (3.8, 0.55)):
        d = dirn(q, t)
        f = frame(q)[1]
        s = np.cross(d, f)
        c = d * 492
        w.part = "boat"
        for z in (-1, 1):
            w.plate(c + s * z * 30 + d * 12, W.unit(s * z - d * 0.35), f, (38, 7, 110), C)
            w.plate(c + s * z * 16 + f * 80 + d * 16, W.unit(s * z + f * 0.5), W.unit(f - s * z * 0.45), (36, 7, 62), C)
        w.plate(c - f * 56 + d * 12, f, s, (36, 7, 60), C)
        w.plate(c + d * 8, d, f, (52, 6, 108), W.BLUE)
        w.plate(c - f * 18 + d * 42, f, s, (52, 40, 42), A)
        w.plate(c + f * 20 + d * 70, f, d, (6, 6, 96), W.BLUE)
        w.part = "people"
        person(w, c + f * 38 + d * 12, d, f, B, C, (2.4, 0.4), 0.85)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    forts(w)
    bridges(w)
    boat(w)
    sea(w)
    core(w)
    air.fill(w, "anchor", "rope", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="gulls")
    land.first(w, "people", "bird", "tomato", "gun", "window", "mast", "boat", "bridge", "house", "leg", "brace", "sea", "core")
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
    "whole": look(eye(0.9, 1020, 380), Y * 0, 104, Y),
    "seven": look(SETS[0] * 1130 + W.tangent_pair(SETS[0])[0] * 160, SETS[0] * 640, 96, W.tangent_pair(SETS[0])[1]),
    "legs": look(spots(1)[2] * 560 + W.tangent_pair(spots(1)[2])[0] * 40, spots(1)[0] * 660, 106, spots(1)[1]),
    "bridge": look(W.unit(spots(2)[1] * 0.3 + spots(2)[0]) * 760, spots(2)[2] * 745, 104, spots(2)[0]),
    "roof": look(spots(0)[2] * 900 + W.tangent_pair(SETS[0])[1] * 120, spots(0)[4] * 720, 102, SETS[0]),
    "far": look(eye(3.4, 1020, -420), Y * 0, 104, Y),
}
PARTS = {"nucleus": "Lamp", "membrane": "Captainsbeard", "cytoplasm": ("Overboard", "streams"), "sky": "Moonroad"}
FLORA = [
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Space", 5), ("Paradisaea", "Time", 4), ("Carassius", "Charge", 4), ("Paddlefish", "Mass", 4), ("Tadpole", "Time", 4))]
HIVES = []
