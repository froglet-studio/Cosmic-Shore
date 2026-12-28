"""A whole country measured in triangles, from hill to hill, with a flag on every hill.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mapmakers"
SEED = 4013
NAME = "It Was Eleven Yards Out"
DESCRIPTION = "They measured the whole country in triangles, from one hill to another hill to another hill, and it took them thirty-one years. When they had got all the way round it was eleven yards out."
ORIGIN = {
    "maker": "thirty-one years, and three pencils",
    "today": "a country with string on it",
    "needs": "eleven yards",
}
G0 = 456.0
H = W.frame([0.28, 0.88, -0.38], [-0.52, 0.60, 0.61])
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
COUNT = 36
HILLS = [W.unit(X * v[0] + Y * v[1] + Z * v[2] + (X * math.sin(2.1 * k) + Y * math.sin(3.7 * k) + Z * math.sin(5.3 * k)) * 0.13) for k, v in enumerate(W.fibonacci(COUNT))]
TALL = [44 + 38 * (0.5 + 0.5 * math.sin(4.9 * k + 1)) for k in range(COUNT)]


def mesh():
    """Every three hills with nothing in between: that is a triangle, and you can see from each corner to the others."""
    H = np.array(HILLS)
    out = []
    for i in range(COUNT):
        for j in range(i + 1, COUNT):
            for k in range(j + 1, COUNT):
                n = np.cross(H[j] - H[i], H[k] - H[i])
                if n @ H[i] < 0:
                    n = -n
                if np.all((H - H[i]) @ n < 1e-9):
                    out.append((i, j, k))
    return out


TRIANGLES = mesh()
EDGES = sorted({tuple(sorted(e)) for t in TRIANGLES for e in ((t[0], t[1]), (t[1], t[2]), (t[0], t[2]))})
FIRST = max(range(COUNT), key=lambda k: HILLS[k] @ UP)            # where they set out from


def rise(d):
    r = 0.0
    for h, t in zip(HILLS, TALL):
        r = max(r, t * math.exp(-((math.acos(max(-1.0, min(1.0, d @ h))) / 0.135) ** 2)))
    return 462 + r


def country(w):
    def paint(d, i, h):
        near = sorted(((d @ q, k) for k, q in enumerate(HILLS)), reverse=True)
        gap = near[0][0] - near[1][0]
        up = rise(d) - 462
        if gap < 0.020 and up < 24:
            return ("river", A, False, 0)
        if up > 40:
            return ("top", W.BLUE, (i + h) % 2 == 0, 0)
        if up > 15:
            return ("hill", (B, C, B, W.BLUE)[near[0][1] % 4], (i + h) % 5 == 0, 0)
        return ("plain", W.BLUE, (i * 3 + h) % 8 == 0, 0)
    ground(w, rise, 38, paint)


HIGH = 128                                                        # the top of a tower, over the top of its hill


def top(k):
    return HILLS[k] * (462 + TALL[k] + HIGH)


def towers(w):
    for k in range(COUNT):
        d = HILLS[k]
        x, y = W.tangent_pair(d)
        c = d * (462 + TALL[k] + 6)
        for i in range(4):
            a = math.tau * i / 4 + 0.6 * k
            o = x * math.cos(a) + y * math.sin(a)
            w.part = "leg"
            bar(w, c + o * 34, c + o * 10 + d * (HIGH - 16), 2, 9, B)
            t = np.cross(d, o)
            for j in range(2):
                r = 27 - 12 * j
                w.part = "brace"
                w.plate(c + (o + t) * 0.5 * r * 1.35 + d * (34 + 40 * j), W.unit(o + t), W.unit(t - o), (6, 5, r * 1.35), W.BLUE)
        w.part = "platform"
        w.plate(c + d * (HIGH - 12), d, x, (34, 6, 34), B)
        w.part = "flag"
        w.plate(c + d * (HIGH + 42), x, d, (5, 5, 62), W.BLUE)
        for j in range(2):
            w.plate(c + d * (HIGH + 58) + x * (15 + 22 * j), W.unit(y + x * 0.35 * (-1) ** j), x, (28, 4, 21), C if j else B)
        if k % 2 == 0:
            w.part = "looking"
            a = 0.6 * k + 0.7
            o = x * math.cos(a) + y * math.sin(a)
            person(w, c + d * (HIGH - 8) - o * 6, d, o, B, A, (1.7, 1.4), 0.46)
            w.plate(c + d * (HIGH + 26) + o * 13, d, o, (6, 6, 24), A)


def lines(w):
    """Nobody has actually put any string up. You have to imagine it, and they have been imagining it for thirty-one years."""
    for n, (i, j) in enumerate(EDGES):
        p, q = top(i), top(j)
        v = W.unit(q - p)
        if FIRST in (i, j) and (i + j) % 2 == 0:
            continue
        size = np.linalg.norm(q - p) - 40
        m = max(2, round(size / 52))
        for k in range(m):
            c = p + v * (20 + size * (k + 0.5) / m)
            w.part = "line"
            w.plate(c, W.unit(c), v, (8, 7, size / m * 0.96), A)


def sums(w):
    """Every triangle has its three corners marked, and they have all been added up, twice."""
    for n, t in enumerate(TRIANGLES):
        for a, b, c in ((t[0], t[1], t[2]), (t[1], t[0], t[2]), (t[2], t[0], t[1])):
            p = top(a)
            u, v = W.unit(top(b) - p), W.unit(top(c) - p)
            nrm = W.unit(np.cross(u, v))
            ang = math.acos(max(-1.0, min(1.0, u @ v)))
            g = W.unit(np.cross(nrm, u))
            m = 3
            for k in range(m):
                e = ang * (0.16 + 0.68 * (k + 0.5) / m)
                o = u * math.cos(e) + g * math.sin(e)
                w.part = "corner"
                w.plate(p + o * 70, nrm, np.cross(nrm, o), (8, 5, 70 * ang * 0.68 / m * 0.93), (B, C)[n % 2])


def wrong(w):
    """Here is where they started, and here is where they came back to. One of these is wrong, and they are not going round again."""
    d = HILLS[FIRST]
    x, y = W.tangent_pair(d)
    c = d * (462 + TALL[FIRST] + HIGH)
    q = c + x * 96 + d * 22
    w.part = "wrong"
    w.plate(q - d * 32, x, d, (7, 7, 210), W.BLUE)
    for j in range(4):
        w.plate(q + d * 48 + x * (24 + 34 * j), W.unit(y + x * 0.35 * (-1) ** j), x, (54, 6, 33), C)
    for j in range(4):
        w.plate(c + x * (22 + 20 * j) + d * (8 + 4 * j), y, W.unit(x + d * 0.2), (9, 9, 12), A if j % 2 else C)
    for k, (a, hue) in enumerate(((0.4, B), (1.5, A), (2.6, C), (4.0, B))):
        o = x * math.cos(a) + y * math.sin(a)
        e = W.unit(d * 520 + o * 78)
        w.part = "arguing"
        person(w, e * (rise(e) + 7), e, turned(e, d * (-1) ** k * -1 + x * math.sin(k)), hue, W.BLUE, (0.5 + 1.8 * (k % 2), 2.3 - 1.5 * (k % 2)), 0.9)


def camps(w):
    for n, t in enumerate(TRIANGLES):
        if n % 5:
            continue
        d = W.unit(HILLS[t[0]] + HILLS[t[1]] + HILLS[t[2]])
        c = d * (rise(d) + 7)
        f = turned(d, HILLS[t[0]] - d)
        s = np.cross(d, f)
        w.part = "tent"
        for z in (-1, 1):
            w.plate(c + s * z * 20 + d * 24, W.unit(s * z + d * 0.75), f, (57, 6, 72), B if n % 2 else C)
        w.part = "chain"                                          # a real chain, for the bits that they had to walk
        for k in range(7):
            e = W.unit(d * 470 + f * (58 + 25 * k) + s * 9 * math.sin(k))
            w.plate(e * (rise(e) + 9), e, f, (8, 7, 20), A if k % 2 else W.BLUE)
        e = W.unit(d * 470 + f * 242)
        person(w, e * (rise(e) + 7), e, turned(e, -f), A, B, (1.4, 0.4), 0.84)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    wrong(w)
    towers(w)
    lines(w)
    sums(w)
    camps(w)
    country(w)
    core(w)
    air.fill(w, "page", "trail", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="tent")
    land.first(w, "wrong", "arguing", "looking", "flag", "corner", "line", "platform", "leg", "brace", "chain", "tent", "river", "top", "hill", "plain", "core")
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
    "whole": look(X * 760 + UP * 560 + Z * 680, UP * 0, 104, UP),
    "hill": look(HILLS[EDGES[40][0]] * 730 + turned(HILLS[EDGES[40][0]], HILLS[EDGES[40][1]]) * -190, HILLS[EDGES[40][1]] * 590, 104, HILLS[EDGES[40][0]]),
    "wrong": look(HILLS[FIRST] * 830 + W.tangent_pair(HILLS[FIRST])[1] * 330, HILLS[FIRST] * 640 + W.tangent_pair(HILLS[FIRST])[0] * 40, 98, HILLS[FIRST]),
    "under": look(W.unit(HILLS[TRIANGLES[20][0]] + HILLS[TRIANGLES[20][1]] + HILLS[TRIANGLES[20][2]]) * 530, HILLS[TRIANGLES[20][0]] * 640, 106, W.unit(HILLS[TRIANGLES[20][0]] + HILLS[TRIANGLES[20][1]])),
    "lines": look(W.unit(HILLS[TRIANGLES[9][0]] + HILLS[TRIANGLES[9][1]] + HILLS[TRIANGLES[9][2]]) * 800, HILLS[TRIANGLES[9][1]] * 560, 104, UP),
    "far": look(-X * 900 - UP * 330 - Z * 520, UP * 0, 106, UP),
}
PARTS = {"nucleus": "Signposts", "membrane": "Itwasbyatree", "cytoplasm": ("Blowyday", "clumps"), "sky": "Lattice"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "RockTripe", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.05},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Weta", "Mass", 4), ("Kudu", "Time", 2), ("Tiger", "Space", 2), ("Diplodocus", "Charge", 2), ("Pachycephalosaurus", "Charge", 2))]
HIVES = []
