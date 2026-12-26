"""Left a bit. No, the other left.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "netisoverthere"
SEED = 2659
NAME = "The Net Is Over There"
DESCRIPTION = "There was a drum roll, and then a very loud bang, and somebody in a cape is now going round the core head first through a row of burning hoops. The four people with the net are running as fast as they can, and they are running the wrong way. At the far end stands a big painted board that says where the show is. It has a hole in it in the shape of a person with a cape, from yesterday. Fly out of the cannon, through the smoke and all the hoops, and through the hole."
ORIGIN = {
    "maker": "a circus with a big cannon and a small budget",
    "today": "a great deal here is thrown round the core, and none of it bows first",
    "needs": "a cannon, five hoops, and somebody who can judge distance",
}
G0 = 456.0
H = W.frame([-0.30, 0.38, 0.87], [0.62, 0.78, -0.12])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
FROM, TO = 0.20, 5.05


def path(a):
    """Round the core, up and slowly down again."""
    t = (a - FROM) / (TO - FROM)
    r = 640 + 195 * math.sin(math.pi * min(1, max(0, t))) ** 0.8
    return (X * math.cos(a) + Y * math.sin(a)) * r + Z * 55 * math.sin(2.2 * a)


def frame(a):
    p, v = path(a), W.unit(path(a + 0.002) - path(a - 0.002))
    s = W.unit(np.cross(v, p))
    return p, v, np.cross(s, v), s


def drum(w, c, v, r, n, long, thick, tint):
    s, f = W.tangent_pair(v)
    for j in range(n):
        b = math.tau * j / n
        q = s * math.cos(b) + f * math.sin(b)
        w.plate(c + q * r, q, v, (math.tau * r / n * 0.93, thick, long), tint)


def cannon(w):
    w.part = "cannon"
    p, v, o, s = frame(FROM)
    m = 12
    for i in range(m):                                           # the barrel, thicker at the back
        r = 112 - 3.2 * i + (13 if i in (0, 4, m - 1) else 0)
        drum(w, p - v * (400 - 34 * i), v, r, 14, 32, 15, A if i in (0, 4, m - 1) else B)
    for i in range(3):
        drum(w, p - v * (428 + 16 * i), v, 84 - 28 * i, 9, 15, 22, B)
    w.plate(p - v * 482, s, v, (32, 32, 30), A)
    base = W.unit(p - v * 250)
    for z in (-1, 1):                                            # wheels
        c = base * (G0 + 96) + s * z * 172
        f = W.unit(np.cross(s, base))
        for j in range(20):
            b = math.tau * j / 20
            q = base * math.cos(b) + f * math.sin(b)
            w.plate(c + q * 92, q, f * math.cos(b) - base * math.sin(b), (24, 15, 27), C)
            if j % 4 == 0:
                w.plate(c + q * 46, s, q, (13, 13, 68), C)
        w.plate(c, s, base, (24, 34, 24), A)
    w.part = "smoke"
    for i in range(9):                                           # the bang
        c = p + v * (40 + 26 * i)
        r = 60 + 13 * i
        n = 9 + i
        for j in range(n):
            b = math.tau * (j + 0.5 * (i % 2)) / n
            q = o * math.cos(b) + s * math.sin(b)
            k = 1 + 0.16 * math.sin(3 * j + 2 * i)
            w.plate(c + q * r * k, W.unit(q + v * 0.5 * math.sin(j)), W.unit(np.cross(v, q)), (30, 13, 30), W.BLUE if (i + j) % 3 else A)


def trail(w):
    """Three ribbons of smoke, going round each other, as far as the cape."""
    w.part = "trail"
    n = 62
    end = 3.05
    for i in range(n):
        for k in range(3):
            def at(q):
                p, v, o, s = frame(FROM + 0.42 + (end - FROM - 0.42) * q)
                b = math.tau * (k / 3 + 1.6 * q)
                r = 26 + 22 * (1 - q)
                return p + (o * math.cos(b) + s * math.sin(b)) * r
            c, e = at(i / n), at((i + 0.94) / n)
            w.plate((c + e) / 2, W.unit(frame(FROM + 0.42 + (end - FROM - 0.42) * i / n)[2]), e - c, (22, 10, np.linalg.norm(e - c)), (A, B, C)[k])


def flyer(w):
    w.part = "people"
    K = 2.3
    p, v, o, s = frame(3.22)
    P = lambda a, b, h: p + (s * a + o * b + v * h) * K
    w.plate(P(0, 0, 0), o, v, (30 * K, 17 * K, 36 * K), B)
    w.plate(P(0, 4, 28), o, v, (19 * K, 19 * K, 19 * K), W.BLUE)
    w.plate(P(0, 9, 34), v, o, (24 * K, 10 * K, 26 * K), A)      # the crash helmet
    for z in (-1, 1):
        w.plate(P(z * 11, 0, 45 - 6), o, W.unit(v + s * z * 0.15), (9 * K, 9 * K, 40 * K), B) if False else w.plate(P(z * 24, 2, 32), o, W.unit(v + s * z * 0.15), (9 * K, 9 * K, 42 * K), B)
        w.plate(P(z * 9, 0, -38), o, W.unit(v + s * z * 0.12), (12 * K, 12 * K, 40 * K), W.BLUE)
    for i in range(6):                                           # the cape
        for j in (-1, 0, 1):
            h = 12 - 17 * i
            w.plate(P(j * (13 + 2.2 * i), 15 + 6 * math.sin(1.1 * i) + 1.5 * i, h), W.unit(o + v * 0.32 * math.cos(1.1 * i)), v, ((12 + 2.1 * i) * K, 5 * K, 16 * K), C)


HOOPS = (1.35, 2.05, 2.75, 3.62, 4.25)


def hoops(w):
    for k, a in enumerate(HOOPS):
        p, v, o, s = frame(a)
        r = (168, 158, 148, 138, 128)[k]
        n = 26
        w.part = "hoop"
        for j in range(n):
            b = math.tau * (j + 0.5) / n
            q, t = o * math.cos(b) + s * math.sin(b), s * math.cos(b) - o * math.sin(b)
            w.plate(p + q * r, q, t, (30, 13, math.tau * r / n * 0.94), A if k % 2 else B)
        w.part = "fire"
        for j in range(n):
            b = math.tau * (j + 0.5) / n
            q = o * math.cos(b) + s * math.sin(b)
            for i in range(2 + (j + k) % 2):
                w.plate(p + q * (r + 26 + 27 * i) - v * (8 + 13 * i * i), v, W.unit(q - v * (0.2 + 0.4 * i)), (22 - 6 * i, 9, 25), C)
        w.part = "post"
        d = W.unit(p)
        low, high = G0 + 4, np.linalg.norm(p) - r - 12
        m = max(1, int((high - low) / 40))
        for i in range(m):
            w.plate(d * (low + (high - low) * (i + 0.5) / m), s, d, (14, 14, (high - low) / m * 0.94), W.BLUE)


def poster(w):
    """The board, and yesterday."""
    w.part = "board"
    p, v, o, s = frame(TO)
    p = p + o * 62
    n, x, y = -v, None, o
    x = np.cross(y, v)                                           # to the right, for somebody flying at it
    S = 24.0
    hole = ("......xxx......", "......xxx......", "x.....xxx.....x", "xx...xxxxx...xx", ".xxxxxxxxxxxxx.", "...xxxxxxxxx...", "....xxxxxxx....", "...xxxxxxxxx...", "...xxxxxxxxx...", "..xxxxxxxxxxx..", "..xxxx...xxxx..", ".xxxx.....xxxx.", ".xxx.......xxx.")
    for r in range(-4, 17):
        for q in range(-3, 18):
            if 0 <= r < 13 and 0 <= q < 15 and hole[r][q] == "x":
                continue
            c = p + x * (q - 7) * S + y * (6.5 - r) * S
            if np.linalg.norm(c) < G0 + 22 or np.linalg.norm(c) > 1120:
                continue
            rim = r in (-4, 16) or q in (-3, 17)
            edge = any(0 <= r + i < 13 and 0 <= q + j < 15 and hole[r + i][q + j] == "x" for i in (-1, 0, 1) for j in (-1, 0, 1))
            tilt = 0.45 * math.sin(3 * r + 2 * q) if edge else 0.0
            w.plate(c + v * (18 if edge else 0), W.unit(n + x * tilt), y, (S * 0.94, 10, S * 0.94), A if rim else C if edge else B if (r + q) % 6 < 3 else W.BLUE)


def ground(w):
    w.part = "people"
    K = 1.8
    a0 = 3.22
    for (i, j) in ((-1, -1), (-1, 1), (1, -1), (1, 1)):          # the net, going the wrong way
        d = W.unit((X * math.cos(a0) + Y * math.sin(a0)) * G0 + Z * (190 + 62 * j) + (X * -math.sin(a0) + Y * math.cos(a0)) * 72 * i)
        f = W.unit(X * math.sin(a0) - Y * math.cos(a0))
        f = W.unit(f - d * (f @ d))
        person(w, d * (G0 - 4), d, f, A, B, (2.4, 2.4), K)
    w.part = "net"
    d = W.unit((X * math.cos(a0) + Y * math.sin(a0)) * G0 + Z * 190)
    s, f = np.cross(d, W.unit(Z - d * (Z @ d))), W.unit(Z - d * (Z @ d))
    for i in range(12):
        b = math.tau * i / 12
        q, t = s * math.cos(b) + f * math.sin(b), f * math.cos(b) - s * math.sin(b)
        w.plate(d * (G0 + 262) + q * 118, d, t, (15, 12, 57), C)
    for i in range(-2, 3):
        long = 2 * math.sqrt(104 ** 2 - (i * 40) ** 2)
        for (u, v, h) in ((s, f, 0), (f, s, 12)):
            for z in (-1, 1):
                w.plate(d * (G0 + 240 + h) + u * i * 40 + v * z * long / 4, d, v, (6, 6, long / 2 * 0.94), W.BLUE)
    w.part = "people"
    for k in range(34):                                          # and everybody who has paid, looking up
        a = FROM + 0.6 + (TO - FROM - 0.8) * (k % 17 + 0.5) / 17
        z = -1 if k < 17 else 1
        lat = z * (0.62 + 0.13 * (k % 2))
        if z > 0 and abs(a - a0) < 0.62:
            continue
        d = W.unit((X * math.cos(a) + Y * math.sin(a)) * math.cos(lat) + Z * math.sin(lat))
        f = W.unit(-Z * z - d * (-Z * z @ d))
        person(w, d * (G0 - 4), d, f, (A, B, C)[k % 3], (B, C, A)[k % 3], ((0.3, 0.3), (2.6, 2.6), (0.3, 2.3), (1.2, 1.2))[k % 4], 1.35)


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
    """The ring, with sawdust in it."""
    def hue(lat, q):
        d = X * math.cos(q) * math.cos(lat)
        return W.BLUE, 0
    ball(w, 32, 12, hue)


def build(w):
    ground(w)
    flyer(w)
    cannon(w)
    hoops(w)
    poster(w)
    trail(w)
    core(w)
    land.first(w, "people", "net", "cannon", "hoop", "board", "fire", "trail", "smoke", "post", "core")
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


def by(a, side, up, back, ahead, fov=92):
    p, v, o, s = frame(a)
    return look(p + s * side + o * up - v * back, p + v * ahead, fov, o)


SHOTS = {
    "whole": look(Z * 1010 + X * -420, X * -120, 96, Y),
    "bang": by(FROM + 0.30, 330, 170, 0, -180, 94),
    "flyer": by(3.22, -260, 130, 190, 30, 88),
    "through": by(1.05, 0, 95, 0, 420, 98),
    "hole": by(4.52, 0, 60, 40, 400, 90),
    "net": look(W.unit((X * math.cos(3.22) + Y * math.sin(3.22)) * G0 + Z * 190) * 800 + Z * 330, path(3.22) * 0.86, 96, W.unit(path(3.22))),
}
PARTS = {"nucleus": "Balloons", "membrane": "Lampions", "cytoplasm": ("Fairground", "streams"), "sky": "Neighbour"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Firefly", "Charge", 5), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []
