"""You can hear breathing.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "stillclean"
SEED = 2683
NAME = "One of Us Is Still Clean"
DESCRIPTION = "It is the last ten minutes of the paintball. The core is covered from top to bottom in splats, orange over blue over purple, and so are the boards and the crates and the tyres, and so is everybody. There are balls in the air with long tails of paint behind them, and one of them is just about to arrive. Somebody has not been hit at all. That one is standing perfectly still behind the last board, without a mark on it, breathing in. Fly between the boards and see if you can come out the way you went in."
ORIGIN = {
    "maker": "an office, on what it says here is a team-building day",
    "today": "every colour here belongs to somebody, and it is never this messy",
    "needs": "paint in little round balls, goggles, and a grudge",
}
G0 = 456.0
H = W.frame([0.70, -0.24, 0.67], [0.18, 0.96, 0.16])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
LAST = W.unit(X * 0.9 + Y * 0.25 - Z * 0.2)
SPOTS = [LAST] + [d for d in (X * p[0] + Y * p[1] + Z * p[2] for p in W.fibonacci(23)) if d @ LAST < 0.80][:19]


def splat(w, c, n, r, k, hue, wet=None):
    """A middle, and arms of all lengths with a drop at the end of each."""
    s, f = W.tangent_pair(n)
    if wet is not None:
        s = W.unit(wet - n * (wet @ n)); f = np.cross(n, s)
    m = 9 + k % 4
    w.plate(c, n, s, (r * 0.86, 9, r * 0.86), hue)
    for j in range(m):
        b = math.tau * (j + 0.3 * math.sin(3 * j + k)) / m
        q = s * math.cos(b) + f * math.sin(b)
        long = r * (0.55 + 0.55 * abs(math.sin(2.3 * j + 1.7 * k)))
        w.plate(c + q * (r * 0.42 + long * 0.5), n, q, (math.tau * r * 0.5 / m * 0.80, 9, long * 0.92), hue)
        if long > r * 0.85:
            w.plate(c + q * (r * 0.52 + long + 9), n, q, (r * 0.20, 9, r * 0.20), hue)


def floor(w):
    w.part = "splat"
    for k, o in enumerate(W.fibonacci(62)):
        d = X * o[0] + Y * o[1] + Z * o[2]
        d = W.unit(d + 0.05 * np.array([math.sin(7 * k), math.sin(5 * k + 1), math.cos(3 * k)]))
        if d @ LAST > 0.95:                                      # nobody has shot here yet
            continue
        r = (66, 44, 72, 38, 60)[k % 5]
        splat(w, d * (G0 + 9 + 0 * k), d, r, k, (C, A, B)[(k * 7 // 3) % 3])


def cover(w):
    """Boards, crates and heaps of tyres."""
    for k, d in enumerate(SPOTS):
        a = W.unit(np.cross(d, Y + X * math.sin(2.1 * k) + Z * math.cos(1.3 * k)))
        b = np.cross(d, a)
        if k == 0 or k % 3 == 1:                                 # a board, leaning a little
            w.part = "board"
            wide, tall = (5, 5) if k == 0 else (4, 4)
            n = W.unit(b + d * 0.08)
            u = W.unit(d - n * (d @ n))
            for i in range(wide):
                for j in range(tall):
                    w.plate(d * (G0 + 22) + a * (i - (wide - 1) / 2) * 50 + u * 50 * j + d * 8, n, u, (47, 12, 47), W.BLUE)
            for z in (-1, 1):
                w.plate(d * (G0 + 70) + a * z * 70 - b * 42, a, W.unit(u + b * 0.55), (11, 11, 150), W.BLUE)
            if k:
                w.part = "mess"
                for i in range(2):
                    x, h = 44 * (-1) ** (i + k), 62 + 78 * i
                    splat(w, d * (G0 + 22) + a * x + u * h + n * (17 + 3 * (i % 2)), n, 44 + 8 * i, i + k, (A, C, B)[(i + k) % 3], -u)
                    for q in range(3):                           # and it runs
                        w.plate(d * (G0 + 22) + a * (x + 10 * (q - 1)) + u * (h - 62 - 9 * q) + n * 17, n, u, (6, 7, 26 + 9 * q), (A, C, B)[(i + k) % 3])
        elif k % 3 == 2:                                         # crates
            w.part = "crate"
            for (x, h) in ((-44, 0), (44, 0), (0, 86)):
                c = d * (G0 + 44 + h) + a * x
                for n, u in ((a, d), (b, d), (d, a)):
                    for z in (-1, 1):
                        for q in (-1, 1):
                            w.plate(c + n * z * 37 + np.cross(n, u) * q * 20, n, u, (37, 9, 74), B if (k + q) % 4 else W.BLUE)
        else:                                                    # tyres
            w.part = "tyre"
            for i in range(6):
                c = d * (G0 + 17 + 30 * i) + a * 7 * math.sin(2 * i)
                for j in range(12):
                    x = math.tau * (j + 0.5 * (i % 2)) / 12
                    q = a * math.cos(x) + b * math.sin(x)
                    w.plate(c + q * 54, q, b * math.cos(x) - a * math.sin(x), (27, 20, 26), A if i % 2 else W.BLUE)


def shots(w):
    """In the air."""
    w.part = "shot"
    n = len(SPOTS)
    for k in range(1, 15):
        p, q = SPOTS[k] * (G0 + 150), SPOTS[(k * 5 + 3) % n]
        ax = np.cross(SPOTS[k], q)
        if np.linalg.norm(ax) < 0.25:
            continue
        ax = W.unit(ax)
        side = np.cross(ax, SPOTS[k])
        ang = math.acos(np.clip(SPOTS[k] @ q, -1, 1))
        far = 0.45 + 0.4 * abs(math.sin(k * 1.9))
        r = lambda t: G0 + 150 + (190 + 24 * (k % 5)) * 4 * t * (1 - t)
        fn = lambda t: (SPOTS[k] * math.cos(ang * t) + side * math.sin(ang * t)) * r(t)
        m = int(ang * 620 * far / 42)
        hue = (A, B, C)[k % 3]
        for i in range(m):
            t0, t1 = far * i / m, far * (i + 0.86) / m
            a, b = fn(t0), fn(t1)
            wide = 6 + 20 * (i / m) ** 2
            w.plate((a + b) / 2, ax, b - a, (wide, wide, np.linalg.norm(b - a)), hue)
        c = fn(far + 0.02)
        v = W.unit(fn(far + 0.03) - fn(far + 0.01))
        for o in W.fibonacci(14):
            w.plate(c + o * 24, o, W.unit(np.cross(o, v + ax * 0.3)), (17, 7, 17), hue)


def team(w):
    K = 1.7
    a = W.unit(np.cross(LAST, Y))
    b = np.cross(LAST, a)
    d = W.unit(LAST * G0 - b * 62)                               # not a mark
    person(w, d * (G0 - 4), d, b, W.BLUE, W.BLUE, (0.2, 0.2), K)
    for k in range(1, len(SPOTS)):
        d = SPOTS[k]
        a = W.unit(np.cross(d, Y + X * math.sin(2.1 * k) + Z * math.cos(1.3 * k)))
        b = np.cross(d, a)
        e = W.unit(d * G0 - b * 112 + a * 40)
        f = W.unit(b - e * (b @ e))
        hue, two = (A, B, C)[k % 3], (C, A, B)[k % 3]
        person(w, e * (G0 - 4), e, f, hue, two, (1.45, 1.45) if k % 4 else (2.7, 2.7), K)
        s = np.cross(e, f)
        w.part = "people"
        if k % 4:
            w.plate(e * (G0 - 4) + (e * 84 + f * 58) * K, s, f, (11 * K, 11 * K, 52 * K), W.BLUE)
            w.plate(e * (G0 - 4) + (e * 98 + f * 44) * K, e, f, (17 * K, 13 * K, 17 * K), two)
        for i in range(3):                                       # some of what has hit them
            w.plate(e * (G0 - 4) + (e * (66 + 13 * i) + s * 9 * (-1) ** i - f * 14) * K, f, W.unit(e + s * math.sin(i)), (11 * K, 8 * K, 15 * K), (B, C, A)[(k + i) % 3])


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    team(w)
    cover(w)
    shots(w)
    floor(w)
    core(w)
    land.first(w, "people", "board", "mess", "tyre", "crate", "shot", "splat", "core")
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


def by(k, back, side, up, h=80, fov=92):
    d = SPOTS[k]
    a = W.unit(np.cross(d, Y + X * math.sin(2.1 * k) + Z * math.cos(1.3 * k)))
    b = np.cross(d, a)
    return look(d * (G0 + up) + b * back + a * side, d * (G0 + h), fov, d)


SHOTS = {
    "whole": look(W.unit(Y * 0.8 - X) * 1090, X * 0, 90, Y),
    "clean": look(LAST * 640 - W.unit(np.cross(LAST, W.unit(np.cross(LAST, Y)))) * 290 + Y * 110, LAST * 540, 92, LAST),
    "board": by(4, 300, 60, 190, 100, 88),
    "tyres": by(3, 340, 160, 220, 110),
    "shots": look(W.unit(SPOTS[6] + SPOTS[9]) * 880, SPOTS[9] * 620, 98, SPOTS[6]),
    "low": by(7, 420, -200, 130, 150, 98),
}
PARTS = {"nucleus": "Iris", "membrane": "Cilia", "cytoplasm": ("Bubbles", "clumps"), "sky": "Window"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 5), ("Hare", "Time", 4), ("Swallow", "Space", 4), ("Beetle", "Mass", 3))]
HIVES = []
