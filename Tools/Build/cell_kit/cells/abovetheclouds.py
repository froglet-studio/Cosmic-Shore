"""A road over the clouds, hung from tall masts on great fans of cable, with nothing to be seen underneath.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "abovetheclouds"
SEED = 3700
NAME = "You Cannot See What Is Holding It Up"
DESCRIPTION = "You drive up out of the fog with the lights on, and suddenly it is a beautiful day. There is the road, going on ahead, and on both sides of it there is nothing, only cloud, quite flat, like a bed that somebody has made. The masts come up through it. They are taller than anything you have ever seen, and you can only see the top half. The road hangs from them on cables, dozens and dozens of cables, spread out like fans, and every one of them is pulling just as hard as the one on the other side. Somewhere below there is a valley, and a river, and a town where it is raining. They look up sometimes. They cannot see what it is holding up, either."
ORIGIN = {
    "maker": "a valley, and a road that does not want to go down into it",
    "today": "a fan of cables pulling as hard one way as the other",
    "needs": "somebody who has to paint it",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.26], [0.95, -0.16, -0.26])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


MASTS = 7
ROAD = 800.0


def way(q):
    """The middle of the road. It bends a little, first one way and then the other."""
    return at(q, ROAD + 14 * math.sin(3 * q), 0.13 * math.sin(2 * q + 0.6))


def going(q):
    p = way(q)
    f = W.unit(way(q + 0.002) - way(q - 0.002))
    u = W.unit(p)
    u = W.unit(u - f * (u @ f))
    return p, f, u, np.cross(u, f)


def road(w):
    n = 104
    for i in range(n):
        p, f, u, s = going(math.tau * (i + 0.5) / n)
        L = math.tau * ROAD / n
        w.part = "road"
        for z in (-1, 1):
            w.plate(p + s * z * 27, u, f, (44, 12, L * 0.97), W.BLUE)
            w.plate(p + s * z * 57 - u * 3, W.unit(s * z - u * 0.7), f, (28, 9, L * 0.97), B)
        w.plate(p + u * 2, u, f, (6, 12, L * 0.5), C)
        w.plate(p - u * 23, u, f, (38, 16, L * 0.97), B)


def mast(k):
    q = math.tau * (k + 0.5) / MASTS
    p, f, u, s = going(q)
    return q, p, f, u, s


LEG = 236.0


def masts(w):
    """An upside down Y: two legs up past the road, and one on from where they meet."""
    for k in range(MASTS):
        q, p, f, u, s = mast(k)
        w.part = "mast"
        for z in (-1, 1):
            lo, mid_, hi = p + s * z * 118 - u * LEG, p + s * z * 88, p + u * 96 + s * z * 9
            for a, b, m in ((lo, mid_, 4), (mid_, hi, 2)):
                d = W.unit(b - a)
                L = np.linalg.norm(b - a)
                for j in range(m):
                    w.plate(a + d * L * (j + 0.5) / m, f, d, (26, 30, L / m * 0.98), A)
        for j in range(3):
            w.plate(p + u * (118 + 51 * (j + 0.5)), f, u, (27, 30, 50), A)
        w.plate(p + u * 281, u, f, (13, 18, 13), C)
        w.part = "beam"
        w.plate(p - u * 44, u, s, (28, 17, 176), A)


def cables(w):
    """Both sides alike, so that the mast is not pulled over."""
    w.part = "cable"
    gap = math.tau / MASTS
    for k in range(MASTS):
        q, p, f, u, s = mast(k)
        for e in (-1, 1):
            for j in range(9):
                g = (j + 1.0) / 9.6
                r = q + e * gap * 0.5 * g
                P, F, U, S = going(r)
                top = p + u * (128 + 15.5 * j) + f * e * 15
                for z in (-1, 1):
                    foot = P + S * z * 50 + U * 8
                    a = top + s * z * 14
                    d = W.unit(foot - a)
                    L = np.linalg.norm(foot - a)
                    m = max(1, round(L / 92))
                    for i in range(m):
                        w.plate(a + d * L * (i + 0.5) / m, W.unit(np.cross(d, s)), d, (10, 10, L / m * 0.98), C)


def cloud(d):
    """The top of the fog, with slow waves in it, and it comes up round the masts."""
    x, y, z = d @ X, d @ Y, d @ Z
    a = abs(math.sin(3.1 * x + 1.6 * y + 0.4)) + abs(math.sin(3.7 * z - 2.2 * y + 1)) + 0.5 * abs(math.sin(7 * y + 5 * x))
    return 508 + 46 * a                                           # round on the top and sharp in between, like something boiling


def fog(w):
    w.part = "fog"
    rows = 27
    for h in range(rows):
        lat = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(lat) * 556 / 72))
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit(at(q, 1, lat))
            r = cloud(d)
            t = frame(q)[1]
            v = W.unit(np.cross(t, d))
            g = [(cloud(W.unit(d + e * 0.04)) - cloud(W.unit(d - e * 0.04))) / (0.08 * r) * 0.8 for e in (t, v)]
            nn = W.unit(d - t * g[0] - v * g[1])
            crest = r > 603
            w.plate(d * r, nn, t, (math.pi * r / rows * 0.93, 15, math.tau * math.cos(lat) * r / n * 0.95), A if crest else W.BLUE)
            if h % 4 == 2 and i % 9 == 4:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i // 9 % 3])
    w.part = "hill"                                               # the tops of three hills, that nobody told
    for q, lat, big in ((0.5, 0.78, 1.0), (2.4, -0.70, 1.25), (4.3, 0.66, 0.9)):
        u = W.unit(at(q, 1, lat))
        x, y = W.tangent_pair(u)
        for h in range(4):
            r = big * (84 - 21 * h)
            for j in range(6):
                a = math.tau * (j + 0.5 * (h % 2)) / 6
                e = x * math.cos(a) + y * math.sin(a)
                w.plate(u * (590 + 31 * big * h) + e * r * 0.8, W.unit(e + u * 0.72), np.cross(u, e), (40 * big, 10, 1.0 * r), B)


def traffic(w):
    w.part = "car"
    for i in range(22):
        q = math.tau * i / 22 + 0.05 * math.sin(5 * i)
        z = 1 if i % 2 else -1
        p, f, u, s = going(q)
        c = p + s * z * 27
        big = i % 5 == 2
        L, H = (62, 34) if big else (38, 13)
        hue = (A, C, B)[i % 3]
        w.plate(c + u * (15 + H / 2), u, f, (25, H, L), hue)
        if not big:
            w.plate(c + u * 34 - f * z * 3, u, f, (21, 11, 19), W.BLUE)
        else:
            w.plate(c + u * 24 + f * z * 43, u, f, (23, 24, 17), W.BLUE)
    w.part = "people"                                             # the one who has to paint it, and has got to the third
    q, p, f, u, s = mast(2)
    c = p + u * 252 + f * 58
    w.plate(c - u * 3, u, f, (40, 7, 62), C)
    person(w, c, u, -f, C, B, (2.4, 0.3), 0.62)
    w.plate(c + s * 14 + f * 22 + u * 7, u, f, (12, 14, 12), A)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(5 * lat + 1.2 * math.sin(2 * q)) < 0.5 else (C, 0))


def build(w):
    traffic(w)
    masts(w)
    cables(w)
    road(w)
    fog(w)
    core(w)
    land.first(w, "people", "car", "mast", "beam", "road", "cable", "hill", "fog", "core")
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




def on(q, up, side=0.0):
    p, f, u, s = going(q)
    return p + u * up + s * side


SHOTS = {
    "whole": look(eye(0.9, 900, 760), Y * 0, 108, Y),
    "road": look(on(0.02, 46, -30), on(0.45, 60), 104, on(0.2, 0)),
    "fan": look(on(1.05, 150, 300), on(1.346, 110), 104, on(1.2, 0)),
    "under": look(on(3.0, -120, 210), on(3.5, 40), 106, on(3.2, 0)),
    "painter": look(on(2.0, 330, 170), on(2.244, 230), 96, on(2.2, 0)),
    "gate": look(on(4.05, 70), on(4.488, 90), 100, on(4.3, 0)),
}
PARTS = {"nucleus": "Peaks", "membrane": "Balloonmorning", "cytoplasm": ("Drop", "layers"), "sky": "Brisk"}
FLORA = [
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macroglossum", "Charge", 4), ("Snakefly", "Space", 4), ("Archaeopteryx", "Mass", 4), ("Spoonwing", "Time", 4), ("Quetzalcoatlus", "Charge", 2))]
HIVES = []
