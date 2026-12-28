"""A red lightship on a long chain, with a lamp on its mast, and every other ship going round it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "lightship"
SEED = 4005
NAME = "It Is a Boat That Does Not Go Anywhere"
DESCRIPTION = "It has got an anchor as big as a house, and the chain goes most of the way round the world. Every other boat goes past. It has never been anywhere, and that is what it is for."
ORIGIN = {
    "maker": "a bank of sand that has had nineteen ships",
    "today": "a red boat on a very long chain",
    "needs": "somewhere to put the tomatoes in a storm",
}
G0 = 456.0
H = W.frame([0.42, 0.88, 0.22], [0.10, -0.42, 0.90])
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


def drum(w, part, p, q, r0, r1, m, hue, other=None):
    """A round thing from p to q, of plates."""
    v = W.unit(q - p)
    e, g = W.tangent_pair(v)
    size = np.linalg.norm(q - p)
    w.part = part
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        o = e * math.cos(b) + g * math.sin(b)
        t = W.unit(v * size + o * (r1 - r0))
        s = np.cross(v, o)
        w.plate((p + q) / 2 + o * (r0 + r1) / 2, W.unit(np.cross(s, t)) * (1 if np.cross(s, t) @ o > 0 else -1), t, (math.tau * (r0 + r1) / 2 / m * 0.93, 6, math.hypot(size, r1 - r0) * 0.96), hue if other is None or i % 2 else other)


def flat(d, f):
    return W.unit(f - d * (f @ d))


TOP = Y
BOW = X
SIDE = W.unit(np.cross(TOP, BOW))
DECK = 555.0
P = lambda x, y, z: BOW * x + SIDE * y + TOP * z


def rise(d):
    e = math.atan2(d @ Z, d @ X)
    return 464 + 9 * math.sin(9 * (d @ X) + 3 * (d @ Z)) + 6 * math.sin(11 * (d @ Z) + 2 * e)


def sea(w):
    def paint(d, i, h):
        s = 9 * (d @ X) + 3 * (d @ Z)
        if d @ TOP < -0.80:
            return ("sand", C, (i + h) % 3 == 0, 0)
        if math.sin(s) > 0.72:
            return ("crest", W.BLUE, False, 0)
        return ("sea", A if math.sin(s) > -0.25 else B, (i * 3 + h) % 7 == 0, 0)
    ground(w, rise, 34, paint)


def width(x):
    """The shape of the boat from above. Both ends are pointed, because it does not mind which way it is not going."""
    return 74 * (1 - abs(x / 252) ** 3.2) + 3


LETTERS = {"H": ("101", "101", "111", "101", "101"), "E": ("111", "100", "110", "100", "111"), "R": ("110", "101", "110", "101", "101")}


def boat(w):
    n = 18
    for z in (-1, 1):
        for i in range(n):
            x0, x1 = -250 + 500 * i / n, -250 + 500 * (i + 1) / n
            for j in range(3):
                h = 468 + 32 * j
                f0, f1 = (0.72 + 0.14 * j) * width(x0), (0.72 + 0.14 * j) * width(x1)
                lift = 26 * (abs(x0 + x1) / 500) ** 3
                p, q = P(x0, z * f0, h + lift), P(x1, z * f1, h + lift)
                v = W.unit(q - p)
                w.part = "hull"
                w.plate((p + q) / 2 + TOP * 13, W.unit(np.cross(v, TOP) * -z + TOP * -0.22), v, (31, 9, np.linalg.norm(q - p) * 0.96), C)
            p, q = P(x0, z * width(x0), DECK + 11 + lift), P(x1, z * width(x1), DECK + 11 + lift)
            w.part = "rail"
            w.plate((p + q) / 2 + TOP * 6, TOP, W.unit(q - p), (13, 8, np.linalg.norm(q - p) * 0.95), W.BLUE)
        for k, ch in enumerate("HERE"):                           # so that people know
            for r in range(5):
                for c in range(3):
                    if LETTERS[ch][r][c] == "1":
                        right = np.cross(TOP, SIDE * -z)
                        w.part = "letters"
                        w.plate(right * ((k - 1.5) * 62 + (c - 1) * 15) + SIDE * z * 88 + TOP * (546 - 15 * r), SIDE * z, TOP, (13.5, 6, 13.5), W.BLUE)
    for i in range(16):
        x = -225 + 30 * i
        w.part = "deck"
        w.plate(P(x, 0, DECK), TOP, SIDE, (28, 7, 1.75 * width(x)), B if i % 2 else W.BLUE)
    for x0, L, h, hue in ((-118, 84, 46, W.BLUE), (112, 74, 40, W.BLUE)):
        for z in (-1, 1):
            w.part = "cabin"
            w.plate(P(x0, z * 36, DECK + 6 + h / 2), SIDE, BOW, (h, 7, L), hue)
            w.plate(P(x0 + z * L / 2, 0, DECK + 6 + h / 2), BOW, SIDE, (h, 7, 66), hue)
            for i in range(3):
                w.part = "porthole"
                w.plate(P(x0 + (i - 1) * 24, z * 41, DECK + 32), SIDE, BOW, (13, 5, 13), A)
        w.part = "cabin"
        w.plate(P(x0, 0, DECK + 12 + h), TOP, BOW, (84, 7, L + 14), B)


def lamp(w):
    """It is on. It is always on. That is the job."""
    for j in range(6):
        w.part = "mast"
        r = 15 - 1.4 * j
        for i in range(4):
            b = math.tau * i / 4 + 0.78
            o = BOW * math.cos(b) + SIDE * math.sin(b)
            w.plate(P(0, 0, DECK + 25 + 42 * j) + o * r * 1.7, o, TOP, (7, 7, 41), W.BLUE)
        w.plate(P(0, 0, DECK + 46 + 42 * j), TOP, BOW, (4.4 * r, 5, 4.4 * r), C if j % 2 else W.BLUE)
    c = P(0, 0, 838)
    drum(w, "lamp", c - TOP * 26, c + TOP * 26, 32, 32, 8, A)
    drum(w, "lamp", c + TOP * 31, c + TOP * 62, 38, 4, 8, C)
    w.part = "lamp"
    w.plate(c - TOP * 33, TOP, BOW, (84, 7, 84), C)
    for z, hue in ((-1, A), (1, A)):                              # two beams, going round
        o = W.unit((BOW * 0.52 + SIDE * 0.85) * z - TOP * 0.10)
        for j in range(8):
            p, q = c + o * (52 + 58 * j), c + o * (52 + 58 * (j + 1))
            drum(w, "beam", p, q, 14 + 11 * j, 14 + 11 * (j + 1), 5, hue)
    for z in (-1, 1):
        for x in (-200, 200):
            w.part = "stay"
            bar(w, P(x, z * 24, DECK + 12), P(0, z * 10, 790), 5, 4, W.BLUE)


def tomatoes(w):
    """Nine plants, all in buckets, and somebody to turn them round in the afternoon."""
    for k in range(6):
        c = P(-46 + 19 * k if k < 3 else 20 + 17 * (k - 3), 34 * (-1) ** k, DECK + 5)
        w.part = "bucket"
        w.plate(c + TOP * 9, SIDE, TOP, (15, 15, 17), B)
        w.part = "tomato"
        w.plate(c + TOP * 36, SIDE, TOP, (5, 5, 38), A)
        for j in range(3):
            w.plate(c + TOP * (27 + 12 * j) + BOW * 8 * (-1) ** j, SIDE, TOP, (10, 10, 10), C)
    w.part = "crew"
    person(w, P(-30, -8, DECK + 4), TOP, SIDE, A, C, (1.6, 1.2), 0.88)
    person(w, P(205, 0, DECK + 14), TOP, BOW, B, W.BLUE, (2.5, 0.4), 0.85)
    person(w, P(-196, 0, DECK + 12), TOP, -BOW, A, C, (0.4, 1.9), 0.85)


CHAIN = [math.radians(37) + math.radians(143) * k / 40 for k in range(41)]


def link(a, r):
    return (TOP * math.cos(a) + BOW * math.sin(a)) * r


def anchor(w):
    """The chain goes over the front and down, and then it goes on. The other end is on the other side."""
    for k in range(40):
        a0, a1 = CHAIN[k], CHAIN[k + 1]
        lift = 34 + 74 * math.cos(min(1.0, k / 9) * math.pi / 2)
        r = 478 + lift
        c, v = link((a0 + a1) / 2, r), W.unit(link(a1, r) - link(a0, r))
        flatly = SIDE if k % 2 else W.unit(c)
        across = np.cross(v, flatly)
        w.part = "chain"
        for z in (-1, 1):
            w.plate(c + across * z * 13, flatly, v, (9, 11, 34), B)
            w.plate(c + v * z * 17, flatly, across, (9, 11, 20), B)
    u = -TOP                                                      # it lies in the sand with one arm up
    c = u * 610
    w.part = "anchor"
    for j in range(5):
        w.plate(c + u * (52 * j - 104), SIDE, u, (30, 30, 50), B)
    w.plate(c + u * 92, BOW, SIDE, (20, 20, 190), B)              # the stock
    for z in (-1, 1):
        w.plate(c + u * 92 + SIDE * z * 104, u, SIDE, (32, 32, 20), C)
        for j in range(5):
            b = 1.25 * (j + 0.5) / 5
            q = c - u * 128 + u * 150 * (1 - math.cos(b)) + BOW * z * 150 * math.sin(b)
            w.part = "anchor"
            w.plate(q, SIDE, W.unit(BOW * z * math.cos(b) + u * math.sin(b)), (28, 28, 37), B)
        q = c - u * 30 + BOW * z * 158
        w.plate(q, W.unit(BOW * -z + u * 0.4), W.unit(u + BOW * z * 0.4), (78, 9, 82), C)
    for j in range(10):
        b = math.tau * j / 10
        o = SIDE * math.cos(b) + u * math.sin(b)
        w.plate(c + u * 160 + o * 34, BOW, np.cross(BOW, o), (12, 14, 21), C)


def passing(w):
    """Going somewhere. All of them wave."""
    for k in range(9):
        a = math.tau * k / 9 + 0.2
        d = W.unit((BOW * math.cos(a) + SIDE * math.sin(a)) * math.cos(0.12) + TOP * (0.13 if k % 2 else -0.36))
        f = W.unit(np.cross(TOP, d))
        s = np.cross(d, f)
        c = d * (rise(d) + 8)
        hue = (A, B, W.BLUE)[k % 3]
        K = (1.0, 1.35, 0.9)[k % 3]
        for z in (-1, 1):
            for j, (x, y, turn) in enumerate(((-46, 20, 0.0), (0, 22, 0.0), (45, 12, 0.42))):
                v = W.unit(f * math.cos(turn) - s * z * math.sin(turn))
                w.part = "passing"
                w.plate(c + (f * x + s * z * y + d * 11) * K, W.unit(np.cross(v, d) * -z - d * 0.3), v, (32 * K, 6 * K, 46 * K), B if hue != B else W.BLUE)
        w.plate(c + (d * 24) * K, d, f, (36 * K, 5 * K, 112 * K), W.BLUE)
        if k % 3 == 2:
            w.plate(c + (d * 84) * K, s, d, (6 * K, 6 * K, 118 * K), W.BLUE)
            for j in range(4):
                w.part = "sail"
                w.plate(c + (d * (46 + 25 * j) - f * (31 - 6.5 * j)) * K, s, f, (23 * K, 4, (56 - 14 * j) * K), C)
                w.plate(c + (d * (42 + 22 * j) + f * (25 - 5 * j)) * K, s, f, (20 * K, 4, (40 - 11 * j) * K), A)
        else:
            w.plate(c + (d * 42 - f * 12) * K, d, f, (30 * K, 30 * K, 52 * K), hue)
            drum(w, "funnel", c + (d * 58 - f * 18) * K, c + (d * 98 - f * 23) * K, 10 * K, 10 * K, 6, C)
            for j in range(4):
                w.part = "steam"
                R = (13 + 7 * j) * K
                w.plate(c + (d * (118 + 25 * j) - f * (34 + 23 * j)) * K, d, W.unit(f + s * 0.4 * j), (R, R * 0.7, R), W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    tomatoes(w)
    boat(w)
    lamp(w)
    anchor(w)
    passing(w)
    sea(w)
    core(w)
    air.fill(w, "anchor", "river", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="lamp")
    land.first(w, "crew", "tomato", "bucket", "letters", "porthole", "lamp", "beam", "stay", "mast", "cabin", "rail", "deck", "hull", "anchor", "chain", "steam", "funnel", "sail", "passing", "crest", "sand", "sea", "core")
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
    "whole": look(BOW * 560 + SIDE * -900 + TOP * 560, TOP * 200, 106, TOP),
    "boat": look(SIDE * -560 + TOP * 680 + BOW * 160, TOP * 575, 98, TOP),
    "deck": look(P(222, -30, DECK + 95), P(-60, 6, DECK + 70), 100, TOP),
    "chain": look(BOW * 860 + TOP * 180 + SIDE * -300, BOW * 470 - TOP * 60, 104, TOP),
    "anchor": look(-TOP * 660 + SIDE * -470 + BOW * 200, -TOP * 610, 100, -TOP),
    "far": look(-BOW * 900 + SIDE * 560 + TOP * 260, TOP * 120, 106, TOP),
}
PARTS = {"nucleus": "Lamp", "membrane": "Heisstandingin", "cytoplasm": ("Moorings", "layers"), "sky": "Everythingup"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Amphiprion", "Mass", 4), ("Remora", "Space", 4), ("Flounder", "Time", 4), ("Zalophus", "Charge", 2), ("Eunice", "Time", 4))]
HIVES = []
