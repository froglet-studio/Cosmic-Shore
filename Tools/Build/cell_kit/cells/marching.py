"""Left. Left. Left, right, left.
"""
import math

import numpy as np

import land
import world as W

KEY = "marching"
SEED = 2143
NAME = "All out of Step but Gerald"
DESCRIPTION = "A marching band goes all the way round and has caught itself up. There are drums at the front, then horns, then slides, then the great curled basses with bells you could fly into, and then the drums again. Every left foot is down and every right knee is up, except for one. Go along between the ranks, under the flags, and see if you can find him. His mother already has."
ORIGIN = {
    "maker": "somebody with a stick and a very tall hat",
    "today": "nothing here has ever kept time with anything else on purpose",
    "needs": "ninety people willing to begin with the same foot",
}
RW = 1000.0
G0 = 454.0
H = W.frame([0.24, 0.92, 0.30], [0.94, -0.26, 0.04])
X, Y, Z = H[:, 0], H[:, 1], H[:, 2]
SG = 1.0


def at(e, lat=0.0, h=0.0):
    """(place, up, forward, right). Up is toward the core."""
    g = X * math.cos(e) + Z * math.sin(e)
    f = Z * math.cos(e) - X * math.sin(e)
    return g * (RW - h) + Y * lat, -g, f, np.cross(-g, f)


def tube(w, pts, radii, hue, n=6, thick=6, hue2=None):
    a = None
    for i, (p, q) in enumerate(zip(pts[:-1], pts[1:])):
        v = W.unit(q - p)
        if a is None:
            a = W.tangent_pair(v)[0]
        a = W.unit(a - v * (a @ v))
        b = np.cross(v, a)
        r = (radii[i] + radii[i + 1]) / 2
        lean = math.atan2(radii[i + 1] - radii[i], np.linalg.norm(q - p))
        for j in range(n):
            t = math.tau * (j + 0.5) / n
            o = a * math.cos(t) + b * math.sin(t)
            w.plate((p + q) / 2 + o * r, W.unit(o * math.cos(lean) - v * math.sin(lean)), W.unit(v * math.cos(lean) + o * math.sin(lean)),
                    (max(5, math.tau * min(radii[i], radii[i + 1]) / n * 0.92), thick, np.linalg.norm(q - p) / math.cos(lean) * 0.93), hue2 if hue2 is not None and i % 2 else hue)


def marcher(w, p, u, f, s, coat, plume, wrong=False, K=1.45, arms=((0.9, 0.0), (0.9, 0.0))):
    """Left foot down, right knee up."""
    P = lambda x, y, z: p + (s * x + f * y + u * z) * K
    w.part = "marcher" if not wrong else "gerald"
    down, up = (1, -1) if wrong else (-1, 1)
    w.plate(P(down * 9, -2, 28), f, u, (13 * K, 14 * K, 52 * K), W.BLUE)
    w.plate(P(up * 9, 17, 50), u, f, (13 * K, 13 * K, 30 * K), W.BLUE)
    w.plate(P(up * 9, 31, 29), f, u, (12 * K, 12 * K, 32 * K), W.BLUE)
    w.plate(P(0, 0, 78), f, u, (33 * K, 19 * K, 44 * K), coat)
    w.plate(P(0, 1, 111), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, 0, 134), f, u, (21 * K, 21 * K, 26 * K), coat)
    w.plate(P(0, 3, 161), f, u, (8 * K, 8 * K, 26 * K), plume)
    for z, (a, spread) in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * spread)
        w.plate(P(z * 21, 2, 92) + v * 19 * K, s, v, (10 * K, 10 * K, 36 * K), coat)
    return P


def drum(w, P, u, f, s, hue, big, K):
    w.part = "drum"
    r, long_ = (46, 40) if big else (22, 24)
    c = P(0, 44 if big else 36, 74 if big else 66)
    ax = s if big else W.unit(u + f * 0.25)
    a, b = W.tangent_pair(ax)
    n = 12 if big else 8
    for i in range(n):
        t = math.tau * (i + 0.5) / n
        o = a * math.cos(t) + b * math.sin(t)
        w.plate(c + o * r * K, o, ax, (math.tau * r / n * 0.92 * K, 6, long_ * K), hue if i % 2 else W.BLUE)
        for z in (-1, 1):
            w.plate(c + (o * r * 0.55 + ax * z * long_ * 0.5) * K, ax, o, (math.tau * r * 0.5 / n * 0.9 * K, 5, r * 0.80 * K), W.BLUE)
    for z in (-1, 1):                                            # sticks
        w.plate(P(z * (30 if not big else 58), 30, 96), f, W.unit(u + f * 0.6 - s * z * 0.7), (5, 5, 40 * K), W.TEAMS[2])


def horn(w, P, hue, K):
    w.part = "horn"
    pts = [P(0, 16 + 17 * i, 108 + 3 * i) for i in range(6)]
    tube(w, pts, [k * K for k in (4, 5, 6, 8, 13, 24)], hue, 6)


def slide(w, P, u, f, s, hue, K, out):
    w.part = "horn"
    for z in (-1, 1):
        w.plate(P(z * 6 + 9, 50 + out / 2, 104), s, f, (6, 6, (66 + out) * K), hue)
    w.plate(P(9, 84 + out, 104), f, s, (6, 6, 18 * K), hue)
    tube(w, [P(-13, -22 + 17 * i, 118 + 2 * i) for i in range(5)], [k * K for k in (5, 6, 8, 13, 25)], hue, 6)


def bass(w, P, u, f, s, hue, K):
    """Worn, more than carried."""
    w.part = "horn"
    pts = []
    for i in range(15):
        t = 2.5 + i * 0.44
        pts.append(P(0, 0, 88) + (s * math.cos(t) * 40 + u * math.sin(t) * 40 + f * (-16 + 2.6 * i)) * K)
    tube(w, pts, [(6 + 0.7 * i) * K for i in range(15)], hue, 5)
    c = P(-14, 0, 128)
    tube(w, [c, P(-16, -4, 156), P(-16, 2, 180), P(-16, 16, 202), P(-16, 36, 214)], [k * K for k in (16, 17, 22, 34, 62)], hue, 10)


SECTIONS = ("side", "bass", "horn", "horn", "slide", "slide", "tuba", "tuba", "side", "big", "horn", "horn", "slide", "slide", "tuba", "tuba")
GERALD = (5, 1)


def band(w):
    rows = len(SECTIONS)
    for r, kind in enumerate(SECTIONS):
        for c in range(5 if kind not in ("tuba", "big") else 3):
            many = 5 if kind not in ("tuba", "big") else 3
            lat = (c - (many - 1) / 2) * (112 if many == 5 else 190)
            e = math.tau * (r + 0.10) / rows
            p, u, f, s = at(e, 0, 6)
            p = p + s * lat
            wrong = (r, c) == GERALD
            coat = W.TEAMS[(r // 2) % 2] if not wrong else W.TEAMS[1]
            K = 1.45
            arms = ((1.25, -0.35), (1.25, -0.35)) if kind != "tuba" else ((1.0, 0.3), (1.9, 0.1))
            P = marcher(w, p, u, f, s, coat, W.TEAMS[2] if not wrong else W.TEAMS[0], wrong, K, arms)
            if kind in ("side", "bass"):
                drum(w, P, u, f, s, W.TEAMS[(r // 2 + 1) % 2], False, K)
            elif kind == "big":
                drum(w, P, u, f, s, W.TEAMS[2], True, K)
            elif kind == "horn":
                horn(w, P, W.TEAMS[2], K)
            elif kind == "slide":
                slide(w, P, u, f, s, W.TEAMS[2], K, 22 if not wrong else -6)
            else:
                bass(w, P, u, f, s, W.TEAMS[2], K)
    for e, hue in ((-0.20, W.TEAMS[2]), (math.pi - 0.20, W.TEAMS[2])):   # in front, with the stick
        p, u, f, s = at(e, 0, 6)
        P = marcher(w, p, u, f, s, hue, W.TEAMS[0], False, 1.9, ((0.3, 0.7), (2.7, 0.5)))
        w.part = "marcher"
        v = W.unit(s * 0.8 + u)
        for i in range(5):
            w.plate(P(36, 14, 150) + v * (i - 2) * 38, f, v, (9, 9, 36), W.BLUE if i % 2 else W.TEAMS[0])
        w.plate(P(36, 14, 150) + v * 108, f, v, (26, 26, 26), W.TEAMS[0])


def road(w):
    w.part = "road"
    n = 120
    for i in range(n):
        for j in range(-4, 5):
            p, u, f, s = at(math.tau * (i + 0.5 * (j % 2)) / n, 0, -4)
            w.plate(p + s * j * 72, u, f, (68, 8, math.tau * RW / n * 0.93), W.TEAMS[1] if j == 0 and i % 4 < 2 else W.BLUE)
            if abs(j) == 4 and i % 4 == 0:
                w.sow(p + s * j * 72 + u * 7, u, (W.BED, W.CLIMB, W.LEDGE)[(i // 4 + (j > 0)) % 3])
    w.part = "flag"                                              # strung across from one side to the other
    for k in range(8):
        e = math.tau * (k + 0.55) / 8
        a = at(e, 0, 0)
        for z in (-1, 1):
            for h in range(6):
                w.plate(a[0] + a[3] * z * 318 + a[1] * (28 + 54 * h), a[2], a[1], (15, 15, 51), W.BLUE if h % 2 else W.TEAMS[1])
        m = 13
        for i in range(m):
            t = (i + 0.5) / m * 2 - 1
            c = a[0] + a[3] * t * 312 + a[1] * (322 - 62 * (1 - t * t))
            v = W.unit(a[3] + a[1] * 0.40 * t)
            w.plate(c, a[2], v, (5, 5, 46), W.BLUE)
            for q in range(3):
                w.plate(c - a[1] * (12 + 13 * q), a[2], v, (12, 5, 36 - 12 * q), W.TEAMS[i % 3])


def crowd(w):
    """On the core, on tiptoe, all the way round, and thickest under the route."""
    n = 0
    for i, d in enumerate(W.fibonacci(230)):
        if abs(d @ Y) > 0.72:
            continue
        flat = W.unit(d - Y * (d @ Y))
        n += 1
        c = d * (G0 - 6)
        s = np.cross(d, Y)
        s = W.unit(s)
        f = np.cross(s, d)
        hue = W.TEAMS[(n * 5 + n // 4) % 3]
        w.part = "crowd"
        w.plate(c + d * 21, f, d, (21, 14, 40), W.BLUE)
        w.plate(c + d * 57, f, d, (28, 16, 30), hue)
        w.plate(c + d * 84, f, d, (17, 17, 18), W.BLUE)
        if n % 3 == 0:
            for z in (-1, 1):
                v = W.unit(d + s * z * 0.5)
                w.plate(c + d * 64 + s * z * 18 + v * 20, f, v, (8, 8, 37), hue)
        elif n % 3 == 1:                                         # a small flag on a stick
            w.plate(c + d * 100 + s * 22, f, d, (5, 5, 74), W.BLUE)
            w.plate(c + d * 126 + s * 38, f, s, (22, 5, 28), W.TEAMS[(n // 3) % 3])
    w.part = "green"
    m = 40
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        c = max(4, round(math.tau * r / 48))
        for i in range(c):
            q = math.tau * (i + 0.5 * (j % 2)) / c
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            g = Z * math.cos(q) - X * math.sin(q)
            w.plate(d * (G0 - 14), d, g, (math.pi * G0 / m * 0.90, 8, math.tau * r / c * 0.90), W.TEAMS[0] if abs(j - 19.5) > 15 and (i + j) % 2 else W.BLUE)
            if (3 * i + 5 * j) % 17 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    band(w)
    road(w)
    crowd(w)
    land.first(w, "gerald", "drum", "horn", "marcher", "flag", "crowd", "road", "green")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}


def see(row, ahead, side, h, th=120, fov=88):
    e = math.tau * (row + 0.1) / len(SECTIONS)
    p, u, f, s = at(e + ahead, 0, h)
    return look(p + s * side, at(e, 0, th)[0], fov, u)


SHOTS = {
    "whole": look(Y * 960 + X * 420, Y * 60 - X * 60, 84, Z),
    "front": see(0.6, 0.62, 60, 300, 130),
    "bass": see(7, 0.62, -150, 330, 170),
    "gerald": see(5, 0.27, -150, 170, 90, 90),
    "along": see(9.5, -0.75, 20, 390, 120, 94),
    "crowd": look(at(4.4, 0, 300)[0] + Y * 560, at(4.9, 0, 260)[0], 94, Y),
}
PARTS = {"nucleus": "Flock", "membrane": "Drizzle", "cytoplasm": ("Note", "streams"), "sky": "Foothills"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Firefly", "Charge", 4), ("Silkmoth", "Time", 5), ("Beetle", "Mass", 4))]
HIVES = []
