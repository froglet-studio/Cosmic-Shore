"""Pillars of rock as tall as mountains with a monastery sitting on the top of each, and a net on a rope to go up in.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "whenitbreaks"
SEED = 3913
NAME = "They Change the Rope When It Breaks"
DESCRIPTION = "There is no path. There is a net. You sit in the net, with your knees up by your ears, and a very long way above you four monks walk round and round a winch, and up you go, turning gently. It takes half an hour. You will see a great deal of the rock and then a great deal of everything. It is usual at this point to ask how often they change the rope, and the monk who is in with you, who has been waiting for it, says that they change it when it breaks. They came up here to be left alone, six hundred years ago, and somebody had to climb it the first time without any net, and nobody has ever found out how. There is a cat at the top. Nobody has found that out either."
ORIGIN = {
    "maker": "a river, and then no river",
    "today": "a lot of people being alone near one another",
    "needs": "a rope",
}
G0 = 456.0
H = W.frame([0.08, 0.98, -0.18], [0.97, -0.11, -0.22])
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


PILLARS = []
for i, v in enumerate(W.fibonacci(13)):
    PILLARS.append((W.unit(X * v[0] + Y * v[1] + Z * v[2]), 806.0 + 92 * math.sin(2.4 * i + 0.5), 62.0 + 13 * math.sin(3.3 * i)))


def wide(k, t):
    """How fat the rock is: round shouldered, with a waist, because water did it."""
    return PILLARS[k][2] * (1.42 - 0.62 * t + 0.16 * math.sin(9 * t + k) + 0.34 * smooth(0.74, 0.96, t))


def rocks(w):
    for k, (u, top, R) in enumerate(PILLARS):
        x, y = W.tangent_pair(u)
        m = round((top - 445) / 36)
        for h in range(m):
            t = (h + 0.5) / m
            r = wide(k, t)
            n = max(7, round(math.tau * r / 46))
            for j in range(n):
                a = math.tau * (j + 0.5 * (h % 2)) / n
                bump = 1 + 0.10 * math.sin(3 * a + k) + 0.05 * math.sin(5 * a - 6 * t)
                e = x * math.cos(a) + y * math.sin(a)
                w.part = "rock"
                w.plate(u * (445 + (top - 445) * t) + e * r * bump, e, np.cross(u, e), ((top - 445) / m * 0.95, 11, math.tau * r / n * 0.98), (B, W.BLUE, C, W.BLUE, B)[h % 5])
                if h % 4 == 1 and j % 5 == k % 5:
                    w.sow(u * (445 + (top - 445) * t) + e * (r * bump + 9), e, (W.BED, W.CLIMB, W.LEDGE)[(k + h) % 3])
        r = wide(k, 1.0)
        for rr, n in ((r * 0.28, 5), (r * 0.76, 11)):
            for j in range(n):
                a = math.tau * j / n
                e = x * math.cos(a) + y * math.sin(a)
                w.part = "top"
                w.plate(u * (top + 4) + e * rr, u, np.cross(u, e), (r * 0.47, 10, math.tau * rr / n * 0.94), W.BLUE)


def homes(w):
    """A church with a round top, a few cells with red roofs, a wall, and a balcony that nobody has checked."""
    for k, (u, top, R) in enumerate(PILLARS):
        x, y = W.tangent_pair(u)
        a0 = 1.7 * k
        f = x * math.cos(a0) + y * math.sin(a0)
        s = np.cross(u, f)
        c = u * (top + 10)
        r = wide(k, 1.0)
        w.part = "church"
        for j in range(8):
            a = math.tau * j / 8
            e = f * math.cos(a) + s * math.sin(a)
            g = np.cross(u, e)
            w.plate(c + e * 31 + u * 31, e, g, (60, 7, 24), A)
            w.part = "dome"
            for h, rr, tilt in ((69, 30, 0.35), (87, 20, 1.0), (97, 8, 2.6)):
                w.plate(c + e * rr + u * h, W.unit(e + u * tilt), g, (22, 6, math.tau * rr / 8 * 1.0), C)
            w.part = "church"
        w.plate(c + u * 118, f, u, (6, 6, 34), A)
        w.plate(c + u * 123, f, s, (6, 6, 19), A)
        for j in range(5):
            a = math.tau * (j + 0.5) / 5
            e = f * math.cos(a) + s * math.sin(a)
            g = np.cross(u, e)
            q = c + e * r * 0.80
            w.part = "house"
            block(w, q, u, e, (47, 38 + 9 * (j % 2), 34), W.BLUE if j % 2 else A)
            w.part = "roof"
            for z in (-1, 1):
                w.plate(q + u * (57 + 9 * (j % 2)) + e * z * 11, W.unit(u + e * z * 0.8), g, (27, 6, 55), C)
        n = 14
        for j in range(n):
            a = math.tau * j / n
            e = f * math.cos(a) + s * math.sin(a)
            w.part = "wall"
            w.plate(c + e * (r * 1.12) + u * 6, e, np.cross(u, e), (26, 7, math.tau * r * 1.12 / n * 0.95), A if j % 2 else W.BLUE)


def nets(w):
    """You sit in it. It turns."""
    for k, (u, top, R) in enumerate(PILLARS):
        x, y = W.tangent_pair(u)
        a = 1.7 * k + 0.62
        e = x * math.cos(a) + y * math.sin(a)
        s = np.cross(u, e)
        o = e * (wide(k, 1.0) * 1.12 + 44)
        w.part = "winch"
        for z in (-1, 1):
            w.plate(u * (top + 58) + e * wide(k, 1.0) * 1.0 + s * z * 15, s, W.unit(e + u * 0.25), (9, 7, 116), C)
            w.plate(u * (top + 26) + e * wide(k, 1.0) * 0.98 + s * z * 15, s, u, (9, 7, 56), C)
        low = top - 150 - 130 * ((k * 0.381966) % 1)
        w.part = "rope"
        n = 5
        for i in range(n):
            r0 = low + 66 + (top + 66 - low - 66) * (i + 0.5) / n
            w.plate(u * r0 + o, e, u, (6, 6, (top - low) / n * 0.97), A)
        c = u * low + o
        w.part = "net"
        for h, rr in ((-34, 17), (-14, 33), (10, 35), (33, 23), (52, 9)):
            for j in range(8):
                a1 = math.tau * (j + 0.5 * (h % 20 != 0)) / 8
                v = e * math.cos(a1) + s * math.sin(a1)
                w.plate(c + v * rr + u * h, W.unit(v), W.unit(u + np.cross(u, v) * (0.75 if j % 2 else -0.75)), (5, 5, 27), A)
        w.part = "people"
        person(w, c - u * 28, u, e, (C, B)[k % 2], W.BLUE, (2.4, 2.4), 0.52)
        for i in range(2):                                        # two of the four
            person(w, u * (top + 14) + e * wide(k, 1.0) * 0.62 + s * (24 if i else -24), u, s if i else -s, B, C, (1.4, 1.4), 0.62)


def bridges(w):
    """They do visit. It is only next door."""
    done = 0
    for a in range(13):
        for b in range(a):
            if PILLARS[a][0] @ PILLARS[b][0] < 0.56 or done >= 9:
                continue
            done += 1
            p, q = PILLARS[a][0] * (PILLARS[a][1] + 128), PILLARS[b][0] * (PILLARS[b][1] + 128)
            n = 12
            last = None
            for i in range(n + 1):
                t = i / n
                m = p + (q - p) * t
                m = m + W.unit(m) * (70 * math.sin(math.pi * t) * -0.4)
                if last is not None:
                    v = W.unit(m - last)
                    w.part = "line"
                    w.plate((m + last) / 2, W.unit(m), v, (5, 5, np.linalg.norm(m - last) * 0.97), W.BLUE)
                if i in (3, 5, 7, 9):                             # baskets of bread, on a string
                    o = W.unit(m)
                    g = W.tangent_pair(o)[0]
                    w.part = "basket"
                    w.plate(m - o * 24, g, o, (20, 20, 22), C if i % 4 == 1 else A)
                last = m


def rise(d):
    return 458 + 13 * math.sin(4 * (d @ X) + 1) * math.sin(4 * (d @ Z)) + 6 * math.sin(9 * (d @ Y))


def valley(w):
    def paint(d, i, h):
        v = math.sin(2.6 * (d @ X) + 1.7 * math.sin(2.2 * (d @ Y)))
        if abs(v) < 0.13:
            return ("river", A, False, 7)
        return ("ground", W.BLUE if rise(d) > 450 else B, (i + 2 * h) % 6 == 0, 0)
    ground(w, rise, 28, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    nets(w)
    homes(w)
    bridges(w)
    rocks(w)
    valley(w)
    core(w)
    air.fill(w, "bucket", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="candle")
    land.first(w, "people", "net", "rope", "basket", "winch", "dome", "roof", "church", "house", "line", "wall", "top", "rock", "river", "ground", "core")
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
    "whole": look(eye(0.4, 1130, 160), Y * 0, 98, Y),
    "up": look(PILLARS[4][0] * 560 + W.tangent_pair(PILLARS[4][0])[0] * 300, PILLARS[4][0] * 830, 100, PILLARS[4][0]),
    "top": look(PILLARS[6][0] * 1090 + W.tangent_pair(PILLARS[6][0])[0] * 290, PILLARS[6][0] * 850, 96, PILLARS[6][0]),
    "between": look(W.unit(PILLARS[2][0] + PILLARS[5][0] * 0.9) * 650, W.unit(PILLARS[7][0] + PILLARS[5][0]) * 700, 106, PILLARS[5][0]),
    "net": look(PILLARS[8][0] * 760 + (W.tangent_pair(PILLARS[8][0])[0] * math.cos(14.6) + W.tangent_pair(PILLARS[8][0])[1] * math.sin(14.6)) * 330, PILLARS[8][0] * 740, 92, PILLARS[8][0]),
    "far": look(eye(3.4, 1060, 420), Y * 0, 104, Y),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Cliffmonastery", "cytoplasm": ("Billygoat", "layers"), "sky": "Cloudtops"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Manis", "Charge", 4), ("Tyrannosaurus", "Mass", 2), ("Styracosaurus", "Space", 2), ("Stegosaur", "Time", 2), ("Dimetrodon", "Time", 2))]
HIVES = []
