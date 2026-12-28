"""It did. Both of them saw it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "caughttheedge"
SEED = 2543
NAME = "It Caught the Edge"
DESCRIPTION = "The inside of a great hoop is one table tennis table that never comes to an end, with a net across it every so often and a big round bat on each side of every net. The ball goes all the way round from bat to bat, and you can see every place it has been. One ball has gone into the net. One has caught the very edge of the table and gone off sideways, and two people are standing beside the mark having a talk about it. The core is the spare ball. Fly the line of the ball and go over every net."
ORIGIN = {
    "maker": "a youth club with one table and no clock",
    "today": "nobody here keeps the score of anything",
    "needs": "a net, two bats, and an honest friend",
}
G0 = 456.0
H = W.frame([0.20, -0.72, 0.66], [0.88, 0.42, 0.20])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
R, WIDE = 1062.0, 262.0
N = 6
STEP = math.tau / N


def at(e, y=0.0, inn=0.0):
    """(place over the table, up, on round)"""
    g = X * math.cos(e) + Z * math.sin(e)
    return g * (R - inn) + Y * y, -g, Z * math.cos(e) - X * math.sin(e)


def table(w):
    w.part = "table"
    n, rows = 90, 9
    for j in range(rows):
        y = -WIDE + 2 * WIDE * (j + 0.5) / rows
        for i in range(n):
            p, u, f = at(math.tau * (i + 0.5) / n, y)
            line = j in (0, rows - 1)
            w.plate(p, u, f, (2 * WIDE / rows * 0.96, 11, math.tau * R / n * 0.97), C if line else W.BLUE)
            if line and i % 7 == 3:
                w.sow(p + Y * (24 if j else -24), Y if j else -Y, W.BED if j else W.LEDGE)
    w.part = "line"
    for i in range(n):                                           # down the middle, standing a little proud
        p, u, f = at(math.tau * (i + 0.5) / n, 0, 11)
        w.plate(p, u, f, (15, 7, math.tau * R / n * 0.97), C)


def nets(w):
    for k in range(N):
        e = STEP * k
        w.part = "net"
        for i in range(19):
            for j in range(3):
                p, u, f = at(e, -270 + 540 * (i + 0.5) / 19, 26 + 30 * j)
                w.plate(p, f, u, (6, 6, 29), W.BLUE)
                w.plate(p + Y * 14 + u * 14, f, Y, (6, 6, 21), W.BLUE)
        w.part = "tape"
        for i in range(12):
            p, u, f = at(e, -285 + 570 * (i + 0.5) / 12, 122)
            w.plate(p, u, Y, (14, 14, 45), (A, B, C)[k % 3])
        for z in (-1, 1):
            for j in range(3):
                p, u, f = at(e, z * 292, 18 + 40 * j)
                w.plate(p, Y, u, (20, 20, 37), (A, B, C)[k % 3])


def bat(w, c, n, down, hue):
    """Its face looks along n, its handle goes down."""
    s = np.cross(n, down)
    q = 108.0
    w.part = "bat"
    for z in (-1, 1):
        for j in range(4):
            r = q * (j + 0.5) / 4
            m = (5, 12, 19, 26)[j]
            for i in range(m):
                a = math.tau * (i + 0.5) / m
                d = s * math.cos(a) + down * math.sin(a)
                w.plate(c + d * r + n * z * 11, n, down * math.cos(a) - s * math.sin(a), (q / 4 * 0.93, 8, math.tau * r / m * 0.93), hue if z > 0 else W.BLUE)
    for i in range(24):
        a = math.tau * i / 24
        d = s * math.cos(a) + down * math.sin(a)
        w.plate(c + d * (q + 6), d, down * math.cos(a) - s * math.sin(a), (30, 8, 27), W.BLUE)
    w.part = "handle"
    for i in range(4):
        w.plate(c + down * (q + 26 + 29 * i), n, down, (40 - 3 * i, 26, 27), C if i % 2 else hue)


def rally(e):
    """How high the ball is, and how far across, e of the way round."""
    t = (e / STEP) % 1.0                                         # nets at 0; bats at 0.5 by turns
    k = int(e / STEP) % N
    x = t * 2 if t < 0.5 else (t - 0.5) * 2
    side = (90, -120, 130, -70, 110, -130)
    y0, y1 = side[k], side[(k + 1) % N]
    if t < 0.5:                                                  # over the net, down, and up to the bat
        h = 24 + 175 * abs(math.cos(math.pi * (0.10 + 0.92 * x)))
    else:
        h = 24 + 175 * abs(math.cos(math.pi * (1.02 - 0.92 * x)))
    return h, y0 + (y1 - y0) * t


def ballat(w, c, hue, K=1.0):
    w.part = "ball"
    for t, n in ((-0.9, 5), (0.0, 8), (0.9, 5)):
        for i in range(n):
            a = math.tau * i / n
            d = (X * math.cos(a) + Z * math.sin(a)) * math.cos(t) + Y * math.sin(t)
            w.plate(c + d * 19 * K, d, Z * math.cos(a) - X * math.sin(a), (14 * K, 6 * K, math.tau * 19 * math.cos(t) / n * 0.74 * K), hue)


def play(w):
    m = 78
    for i in range(m):
        e = math.tau * (i + 0.5) / m
        h, y = rally(e)
        if abs((e / STEP) % 1.0 - 0.5) < 0.035:
            continue
        ballat(w, at(e, y, h)[0], C)
    for k in range(N):                                           # one bat in the middle of each length, struck from both sides by turns
        for z in (-1, 1):
            e = STEP * (k + 0.5) + z * 0.085
            h, y = rally(STEP * (k + 0.5))
            p, u, f = at(e, y * 1.0 + z * 130, h + 20)
            down = W.unit(Y * z * 0.75 - u * 0.55)
            n = W.unit(f * -z + u * 0.25)
            down = W.unit(down - n * (down @ n))
            bat(w, p, n, down, (A, B)[(k + (z > 0)) % 2])
    p = at(STEP * 2 - 0.035, -170, 50)[0]                        # in the net
    ballat(w, p, B, 1.6)
    for i in range(12):                                          # off the edge
        t = i / 11
        p, u, f = at(STEP * 4.24 + 0.17 * t, 262 + 330 * t, 26 + 170 * math.sin(2.2 * t) * (0.2 + t))
        ballat(w, p, A, 1.2)
    w.part = "people"
    K = 1.9
    e = STEP * 4.24
    p, u, f = at(e - 0.085, 190, 6)
    person(w, p, u, W.unit(f + Y * 0.3), A, C, (1.5, 0.3), K)
    p, u, f = at(e + 0.075, 170, 6)
    person(w, p, u, W.unit(-f + Y * 0.4), B, C, (0.4, 2.4), K)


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


def core(w):
    """The spare one, with the join round the middle and a maker's mark."""
    def hue(lat, q):
        if abs(lat) < 0.05:
            return A, 4
        x, y = (q - 1.3 if q < 4.4 else q - 4.44) * math.cos(lat), lat - 0.55 if q < 4.4 else lat + 0.55
        d = math.hypot(x, y)
        return ((B, 5) if 0.24 < d < 0.36 or d < 0.10 else (C, 5) if 0.42 < d < 0.50 else (W.BLUE, 0))
    ball(w, 40, 24, hue)


def build(w):
    play(w)
    nets(w)
    core(w)
    table(w)
    land.first(w, "people", "bat", "handle", "tape", "ball", "net", "core", "line", "table")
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
    "whole": look(Y * 720 + at(2.2, 0, 560)[0], at(5.3, 0, 360)[0], 96, Y),
    "net": look(at(STEP * 1 - 0.36, 60, 260)[0], at(STEP * 1 + 0.2, 0, 110)[0], 92, at(STEP)[1]),
    "bats": look(at(STEP * 2.5 - 0.42, -60, 330)[0], at(STEP * 2.5, 0, 130)[0], 92, at(STEP * 2.5)[1]),
    "edge": look(at(STEP * 4.24 - 0.30, 420, 300)[0], at(STEP * 4.24 + 0.04, 250, 60)[0], 88, at(STEP * 4.24)[1]),
    "line": look(at(STEP * 5.1, 0, 460)[0], at(STEP * 5.9, 0, 80)[0], 96, at(STEP * 5.5)[1]),
    "spare": look(at(1.7, 330, 330)[0], at(1.3, 0, 760)[0], 92, Y),
}
PARTS = {"nucleus": "Bud", "membrane": "Balloonmorning", "cytoplasm": ("Roost", "streams"), "sky": "Stormfront"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Hare", "Time", 4), ("Hummingbird", "Charge", 4), ("Beetle", "Mass", 3))]
HIVES = []
