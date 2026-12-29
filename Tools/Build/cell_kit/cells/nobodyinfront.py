"""Any minute now.
"""
import math

import numpy as np

import land
import world as W

KEY = "nobodyinfront"
SEED = 2437
NAME = "Neither of Them Is Going to Go"
DESCRIPTION = "A cycle track goes all the way round the core like the inside of a bowl, so steep at the top that you would slide off it if you stopped. Two riders have stopped on it. Whoever goes second will win, so neither of them is going to go, and they have been standing on their pedals looking at each other for some time while everybody else goes past. Ride round low on the line, then swing up to the top of the bank."
ORIGIN = {
    "maker": "a great many thin planks, and two very stubborn people",
    "today": "every race here is won by whoever is in front",
    "needs": "a steep bank, a bell, and patience",
}
G0 = 456.0
H = W.frame([0.30, 0.88, 0.36], [0.92, -0.36, 0.12])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
IN, OUT = 610.0, 1035.0


def track(e, x, h=0.0):
    """(place, up out of the boards, on round, up the bank); x from the bottom to the top"""
    g = X * math.cos(e) + Z * math.sin(e)
    f = Z * math.cos(e) - X * math.sin(e)
    steep = 1 + 0.30 * math.cos(2 * e)                           # steeper at the two ends
    p = lambda q: g * (IN + (OUT - IN) * (q * 1.22 - 0.22 * q * q)) + Y * (-190 + 400 * steep * (0.35 * q + 0.65 * q * q))
    v = W.unit(p(x + 0.01) - p(x - 0.01))
    u = np.cross(f, v)
    u = u if u @ Y > 0 else -u
    return p(x) + u * h, u, f, v


def boards(w):
    w.part = "track"
    rows, n = 13, 104
    for j in range(rows):
        x = (j + 0.5) / rows
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            p, u, f, v = track(e, x)
            L = np.linalg.norm(track(e + math.pi / n, x)[0] - track(e - math.pi / n, x)[0])
            R = np.linalg.norm(track(e, x + 0.5 / rows)[0] - track(e, x - 0.5 / rows)[0])
            hue = A if j == 0 else B if j == 5 else C if j == 2 else W.BLUE
            w.plate(p, u, f, (R * 0.95, 9, L * 0.96), hue)
    w.part = "line"                                              # where it ends, in squares
    for j in range(26):
        for i in range(3):
            if (i + j) % 2:
                continue
            p, u, f, v = track(-0.034 + 0.020 * (i + 0.5), (j + 0.5) / 26, 11)
            w.plate(p, u, f, (20, 7, 17), C)
    w.part = "fence"
    for i in range(n):
        e = math.tau * (i + 0.5) / n
        p, u, f, v = track(e, 1.0)
        for h, wide in ((34, 40), (86, 15)):
            w.plate(p + Y * h + v * 6, v, f, (wide, 8, math.tau * OUT / n * 0.95), (A, B, C)[i // 8 % 3] if h == 34 else W.BLUE)
        if i % 4 == 2:
            w.plate(p + Y * 60 + v * 14, f, Y, (10, 10, 70), W.BLUE)


def rider(w, e, x, hue, hat, K=2.3, stood=False, turn=0.0):
    """And what they are on, which is mostly wheels."""
    p, u, f, v = track(e, x, 12)
    u = W.unit(u * 0.7 + Y * 0.3) if stood else u
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    f, s = f * math.cos(turn) + s * math.sin(turn), s * math.cos(turn) - f * math.sin(turn)
    P = lambda a, b, h: p + (s * a + f * b + u * h) * K
    w.part = "wheel"
    for y in (-30, 30):
        m = 14
        for i in range(m):
            a = math.tau * (i + 0.5) / m
            d = f * math.cos(a) + u * math.sin(a)
            w.plate(P(0, y, 25) + d * 22 * K, d, np.cross(s, d), (7 * K, 6 * K, math.tau * 22 / m * K * 0.86), hue)
    w.part = "bike"
    for a, b in (((-30, 25), (-9, 54)), ((-9, 54), (22, 52)), ((-9, 54), (-2, 24)), ((-2, 24), (22, 50)), ((-30, 25), (-3, 24)), ((30, 27), (22, 56))):
        q0, q1 = P(0, *a), P(0, *b)
        w.plate((q0 + q1) / 2, s, q1 - q0, (6 * K, 6 * K, np.linalg.norm(q1 - q0) * 0.86), W.BLUE)
    w.part = "rider"
    up = 12 if stood else 0
    lean = W.unit(f + u * (0.75 if stood else 0.28))
    hip = P(0, -10, 64 + up)
    w.plate(hip + lean * 20 * K, np.cross(s, lean), lean, (24 * K, 14 * K, 42 * K), hue)
    w.plate(hip + lean * 50 * K + u * 5 * K, f, u, (15 * K, 17 * K, 15 * K), W.BLUE)
    w.plate(hip + lean * 50 * K + u * 17 * K, u, f, (18 * K, 10 * K, 30 * K), hat)
    for z in (-1, 1):
        sh, hd = hip + lean * 36 * K + s * z * 14 * K, P(z * 15, 27, 58)
        w.plate((sh + hd) / 2, s, hd - sh, (7 * K, 7 * K, np.linalg.norm(hd - sh) * 0.9), hue)
        kn, ft = P(z * 9, 12 + 6 * z, 46 + 7 * z + up * 0.4), P(z * 9, -2 + 9 * z, 24 - 8 * z)
        hp = hip + s * z * 8 * K
        for a, b in ((hp, kn), (kn, ft)):
            w.plate((a + b) / 2, s, b - a, (10 * K, 10 * K, np.linalg.norm(b - a) * 0.88), W.BLUE)


STOOD = 0.62


def race(w):
    rider(w, STOOD, 0.66, A, C, 2.8, True, 0.24)                 # the two of them
    rider(w, STOOD + 0.22, 0.80, C, A, 2.8, True, -0.30)
    for i in range(7):                                           # everybody else
        rider(w, 2.9 + 0.19 * i, 0.20 + 0.035 * math.sin(2 * i), W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3])
    for i in range(3):
        rider(w, 4.9 + 0.20 * i, 0.46 - 0.05 * i, B, C)


def crowd(w):
    w.part = "crowd"
    rng = np.random.default_rng(SEED)
    for i in range(34):
        e = math.tau * (i + rng.uniform(-0.2, 0.2)) / 34
        p, u, f, v = track(e, 1.0)
        g = X * math.cos(e) + Z * math.sin(e)
        person(w, p + g * 36 + Y * 44, Y, -g, W.TEAMS[i % 3], W.TEAMS[(i + 2) % 3], (rng.uniform(0.2, 2.7), rng.uniform(0.2, 2.7)), 1.0)
    w.part = "bell"                                              # nobody has rung it
    p, u, f, v = track(0.0, 0.0)
    g = X
    c = p - g * 38 + Y * 70
    for j in range(5):
        r = 14 + 24 * math.sin(math.pi / 2 * (j + 0.5) / 5)
        for i in range(9):
            a = math.tau * i / 9
            d = g * math.cos(a) + f * math.sin(a)
            w.plate(c - Y * 11 * (j - 2) + d * r, W.unit(d + Y * (0.9 - 0.18 * j)), np.cross(Y, d), (12, 6, math.tau * r / 9 * 0.9), C)
    for z in (-1, 1):
        w.plate(c + f * z * 52 - Y * 10, f, Y, (9, 9, 110), W.BLUE)
    w.plate(c + Y * 46, Y, f, (10, 9, 104), W.BLUE)


def middle(w):
    """What they go round: laps, counted off in strips."""
    w.part = "core"
    m = 30
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(6, round(math.tau * r / 58))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            hue = B if j in (6, 7) else A if j in (10, 11) else C if j in (22, 23) else W.BLUE
            w.plate(d * (G0 - 14), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / m * 0.94, 9, math.tau * r / n * 0.94), hue)
            if (3 * i + 5 * j) % 10 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    race(w)
    crowd(w)
    middle(w)
    boards(w)
    land.first(w, "rider", "bike", "wheel", "crowd", "bell", "line", "fence", "core", "track")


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




def on(e, x, h, e2, x2, h2, fov=92):
    p, u = track(e, x, h)[:2]
    return look(p, track(e2, x2, h2)[0], fov, W.unit(u + Y))


SHOTS = {
    "whole": look(Y * 900 + track(STOOD + 2.6, 0.9)[0] * 0.85, track(STOOD, 0.6)[0] * 0.35, 96, Y),
    "two": on(STOOD + 0.56, 0.22, 170, STOOD + 0.10, 0.76, 80, 86),
    "low": on(2.62, 0.22, 70, 3.1, 0.24, 50, 94),
    "bank": on(4.55, 0.92, 100, 5.1, 0.45, 20, 94),
    "bell": on(0.22, 0.10, 120, 0.0, 0.05, 70, 88),
    "bunch": on(4.42, 0.50, 190, 3.85, 0.20, 40, 90),
}
PARTS = {"nucleus": "Meander", "membrane": "Wicker", "cytoplasm": ("Tenpastten", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Hare", "Time", 2), ("Firefly", "Charge", 4), ("Beetle", "Mass", 3))]
HIVES = []
