"""A wall that goes over the top of every hill there is, right round the world, with fires on the towers.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "greatwall"
SEED = 3986
NAME = "It Goes Over Every Single Hill"
DESCRIPTION = "There was a way round every one of these hills. The wall goes over the top, with a tower at each bend, and when one of them lights a fire the next one does. A man on the other side has brought a ladder."
ORIGIN = {
    "maker": "a great many people carrying a stone each",
    "today": "a wall that nobody has ever got all the way along",
    "needs": "somebody to say why it could not go round",
}
G0 = 456.0
H = W.frame([0.94, 0.28, -0.20], [-0.27, 0.96, 0.06])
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

N = 132


def way(a):
    return dirn(a, 0.52 * math.sin(2 * a) + 0.19 * math.sin(5 * a + 1))


PATH = np.array([way(math.tau * i / 720) for i in range(720)])


def rise(d):
    """All the hills are under the wall. That is not an accident, somebody chose them."""
    c = PATH @ d
    i = int(np.argmax(c))
    q = math.acos(min(1.0, max(-1.0, float(c[i]))))
    a = math.tau * i / 720
    high = 74 + 48 * math.sin(6 * a) + 14 * math.sin(11 * a + 1)
    return 462 + high * math.exp(-(q / 0.17) ** 2) + 7 * math.sin(7 * (d @ X)) * math.sin(6 * (d @ Z))


def spot(i):
    a = math.tau * i / N
    d = way(a)
    e = way(a + 0.02)
    p, q = d * rise(d), e * rise(e)
    v = W.unit(q - p)                                             # along it, and up it
    u = W.unit(d - v * (d @ v))
    return d, p, v, u, np.cross(u, v)


BROKEN = (58, 59, 60, 61)


def wall(w):
    for i in range(N):
        d, p, v, u, s = spot(i)
        e = spot(i + 1)[1]
        L = np.linalg.norm(e - p)
        m = (p + e) / 2
        if i in BROKEN:                                           # it has been going to be mended for some time
            for j in range(3):
                w.part = "rubble"
                w.plate(m + s * (-40 + 40 * j) + u * 13 + v * 9 * math.sin(5 * j + i), W.unit(u + s * math.sin(3 * j + i)), v, (27, 17, 22), C if j % 2 else W.BLUE)
            continue
        w.part = "deck"
        w.plate(m + u * 59, u, v, (38, 9, L * 0.97), W.BLUE)
        for z in (-1, 1):
            w.part = "wall"
            for h in range(2):
                w.plate(m + s * z * (29 - 2 * h) + u * (12 + 35 * h), W.unit(s * z + u * 0.08), v, (33, 12, L * 0.96), C if (i + h) % 2 else (C if h else B))
            w.part = "tooth"
            w.plate(m + s * z * 27 + u * 75, s, v, (21, 9, L * 0.5), C)


def towers(w):
    for k, i in enumerate(range(0, N, 11)):
        if i in BROKEN:
            continue
        d, p, v, u, s = spot(i)
        f = turned(d, v)
        g = np.cross(d, f)
        for h in range(3):
            R = 45 - 3 * h
            for j in range(4):
                e = (f, g, -f, -g)[j]
                w.part = "tower"
                if h == 1 and j % 2 == 0:
                    for z in (-1, 1):                             # the way through
                        w.plate(p + d * 87 + e * R + np.cross(d, e) * z * 31, e, d, (23, 11, 50), B)
                    continue
                w.plate(p + d * (33 + 54 * h) + e * R, e, d, (2 * R - 2, 11, 51), B if h != 1 else A)
        for e in (f, -f):
            w.part = "roof"
            w.plate(p + d * 178 + e * 29, W.unit(d + e * 0.6), np.cross(d, e), (52, 8, 104), A)
        if k % 5 != 3:                                            # each one lights it when he sees the one before
            for h in range(4):
                for j in range(5 - h):
                    a = math.tau * (j + 0.5 * h) / (5 - h)
                    o = f * math.cos(a) + g * math.sin(a)
                    w.part = "fire"
                    w.plate(p + d * (208 + 25 * h) + o * (17 - 4.4 * h), W.unit(o + d * 0.2), W.unit(d + np.cross(d, o) * 0.3), (17 - 2 * h, 7, 31), C)
        else:                                                     # and he is asleep
            w.part = "people"
            person(w, p + d * 190 - g * 20, W.unit(g + d * 0.25), d, C, W.BLUE, (0.2, 0.2), 0.8)


def guards(w):
    for k in range(11):
        i = 4 + 12 * k
        if i in BROKEN:
            continue
        d, p, v, u, s = spot(i)
        w.part = "people"
        person(w, p + u * 64, d, turned(d, v if k % 2 else s), (A, B)[k % 2], C, (0.5, 1.5), 0.78)
        w.part = "spear"
        w.plate(p + u * 64 + s * 25 + d * 52, s, d, (6, 6, 104), W.BLUE)


def ladder(w):
    """He says he is just looking."""
    d, p, v, u, s = spot(74)
    f = turned(d, s)
    foot = W.unit(p + f * 100)
    foot = foot * (rise(foot) + 3)
    top = p + f * 34 + d * 104
    ax = W.unit(top - foot)
    L = np.linalg.norm(top - foot)
    g = np.cross(d, f)
    w.part = "ladder"
    for z in (-1, 1):
        bar(w, foot + g * z * 17, top + g * z * 17, 3, 8, A)
    for i in range(7):
        w.plate(foot + ax * L * (i + 0.5) / 7, np.cross(ax, g), g, (7, 7, 27), W.BLUE)
    w.part = "people"
    person(w, foot + ax * L * 0.42 + f * 15, W.unit(d - f * 0.45), -f, W.BLUE, B, (2.3, 1.7), 0.85)
    for k in range(3):
        e = W.unit(p + f * (175 + 14 * k) + g * (-55 + 55 * k))
        person(w, e * (rise(e) + 4), e, turned(e, -f), B, W.BLUE, (0.4, 2.2 if k == 1 else 0.4), 0.85)


def menders(w):
    d, p, v, u, s = spot(60)
    for k in range(3):
        e = W.unit(p + s * (70 - 20 * k) + v * (-46 + 46 * k))
        w.part = "people"
        person(w, e * (rise(e) + 4), e, turned(e, p - e * 470), A, C, (1.5, 1.5), 0.85)
        w.part = "stone"
        w.plate(e * (rise(e) + 60) + turned(e, p - e * 470) * 36, e, v, (25, 21, 29), C)


def woods(w):
    for i, d in enumerate(W.fibonacci(190)):
        q = math.acos(min(1.0, float((PATH @ d).max())))
        if q < 0.20:
            continue
        if i % 4 == 0:
            w.sow(d * (rise(d) + 8), d, (W.BED, W.CLIMB, W.LEDGE)[i // 4 % 3])
        elif i % 4 < 3:
            round_tree(w, d * rise(d), d, 0.75 + 0.3 * abs(math.sin(2.1 * i)), A if i % 3 else B)


def hills(w):
    def paint(d, i, h):
        r = rise(d) - 462
        return ("hill", (A if (i + h) % 3 == 0 else W.BLUE) if r < 28 else (B if r < 72 else W.BLUE), False, 0)
    ground(w, rise, 34, paint, Y)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    ladder(w)
    guards(w)
    towers(w)
    menders(w)
    wall(w)
    woods(w)
    hills(w)
    core(w)
    air.fill(w, "lantern", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="letter")
    land.first(w, "people", "roof", "spear", "ladder", "fire", "stone", "tooth", "rubble", "tower", "deck", "wall", "trunk", "leaf", "hill", "core")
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
    "whole": look(Y * 700 + X * 720 - Z * 420, Y * 0, 106, Y),
    "along": look(way(0.62) * 690, way(0.98) * 590, 106, way(0.75)),
    "over": look(way(2.30) * 760 + Y * 60, way(2.75) * 580, 106, way(2.5)),
    "ladder": look(spot(74)[1] * 1.12 + spot(74)[4] * 300 + spot(74)[2] * 130, spot(74)[1] * 1.10, 100, spot(74)[0]),
    "gap": look(spot(55)[1] * 1.36, spot(61)[1], 104, spot(58)[0]),
    "far": look(-X * 860 + Y * 330 + Z * 560, Y * 0, 108, Y),
}
PARTS = {"nucleus": "Lamp", "membrane": "Cathedralworks", "cytoplasm": ("Ash", "streams"), "sky": "Pagodas"}
FLORA = [
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tyrannosaurus", "Charge", 2), ("Kentrosaurus", "Time", 2), ("Weta", "Mass", 4), ("Pachycephalosaurus", "Space", 2), ("Stegosaur", "Mass", 2))]
HIVES = []
