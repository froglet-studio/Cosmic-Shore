"""You run at the edge, and you keep on running, and after a bit you notice that you have stopped needing to.
"""
import math

import numpy as np

import land
import world as W

KEY = "gliders"
SEED = 2053
NAME = "Do What the Buzzard Does"
DESCRIPTION = "Patchwork farms, seen by people who have jumped off a hill. The sun has warmed four fields, and over each one a slow wheel of hang gliders is going up under its own small cloud, with a buzzard at the top showing them how. Join a wheel at the bottom and climb round it from wing to wing. Somebody has come down on the target, and somebody else has come down in a tree."
ORIGIN = {
    "maker": "warm air, which has never asked for any credit",
    "today": "nothing here rises unless it is grown upward",
    "needs": "ground that breathes out where it is warm",
}
G0 = 474.0
H = W.frame([0.30, 0.88, 0.36], [0.92, -0.32, 0.05])
DIR = lambda v: W.unit(H @ np.array(v, float))
WARM = [DIR(v) for v in ((1, 0.5, 0.35), (-0.75, 0.75, 0.45), (0.15, -0.55, 1), (-0.2, -0.45, -1))]
HILLS = [(DIR(v), a, h) for v, a, h in (((0.3, 1, -0.3), 0.42, 58), ((-1, -0.35, 0.3), 0.40, 52), ((0.85, -0.7, -0.35), 0.44, 60), ((-0.35, 0.35, -1), 0.30, 40), ((0.35, 0.35, 1), 0.28, 36))]
FIELDS = W.fibonacci(44)
TURN = [2.4 * k for k in range(44)]


def height(d):
    return sum(h * math.exp(-(math.acos(max(-1, min(1, float(d @ c)))) / a) ** 2 * 1.6) for c, a, h in HILLS)


def fields(w):
    """One crop to a field, drilled in rows, and a hedge round it."""
    for i, d in enumerate(W.fibonacci(2350)):
        warp = W.unit(d + 0.06 * np.array([math.sin(7 * d[1]), math.sin(6 * d[2] + 1), math.sin(7 * d[0] + 2)]))
        q = sorted(((float(warp @ c), k) for k, c in enumerate(FIELDS)), reverse=True)[:2]
        k = q[0][1]
        a, b = W.tangent_pair(FIELDS[k])
        v = a * math.cos(TURN[k]) + b * math.sin(TURN[k])
        h = height(d)
        v = W.unit(v - d * (v @ d))
        s = np.cross(d, v)
        n = W.unit(d - v * (height(W.unit(d + v * 0.03)) - h) / (0.03 * G0) - s * (height(W.unit(d + s * 0.03)) - h) / (0.03 * G0))
        p = d * (G0 + h - 14)
        if q[0][0] - q[1][0] < 0.013:
            w.part = "hedge"
            w.plate(p + d * 9, n, v, (24, 20, 24), W.TEAMS[1] if i % 2 else W.BLUE)
            if i % 9 == 0:
                w.sow(p + d * 18, d, (W.CLIMB, W.BED, W.LEDGE)[(i // 9) % 3])
            continue
        w.part = "field"
        crop = k * 7 % 5
        hue = (W.BLUE, W.TEAMS[2], W.TEAMS[0], W.BLUE, W.TEAMS[1])[crop]
        w.plate(p, n, v, (24, 8, 33), hue)


def wing(w, c, f, u, span, A, C, pilot=True):
    """A sail on a bent pair of tubes. f is where it is going, u is up out of the top of it."""
    s = np.cross(u, f)
    q = span / 100.0
    P = lambda x, y, z: c + (s * x + f * y + u * z) * q
    w.part = "sail"
    m = 7
    for z in (-1, 1):
        for i in range(m):
            x = 50 * (i + 0.5) / m
            lead = 20 - 0.62 * x
            back = -13 - 0.12 * x + (3 if i % 2 else 0)
            if i == m - 1:
                back = lead - 9
            mid = (lead + back) / 2
            lift = 0.05 * x + 1.8 * math.sin(math.pi * x / 50)
            hue = C if i in (1, 4) else A
            w.plate(P(z * x, mid + (lead - back) * 0.22, lift + 1.4), W.unit(u - s * z * 0.10 - f * 0.10), W.unit(f), (50 / m * q * 0.92, 5, (lead - back) * 0.50 * q), hue)
            w.plate(P(z * x, mid - (lead - back) * 0.27, lift), W.unit(u - s * z * 0.10 + f * 0.16), W.unit(f), (50 / m * q * 0.92, 5, (lead - back) * 0.42 * q), hue)
        w.part = "frame"
        a, b = P(z * 1.0, 22, 1.5), P(z * 50, -9, 5)
        for i in range(4):
            w.plate(a + (b - a) * (i + 0.5) / 4, u, b - a, (1.6 * q, 1.6 * q, np.linalg.norm(b - a) / 4 * 0.95), W.BLUE)
        a, b = P(z * 1.0, 2, -1), P(z * 9, 7, -21)
        w.plate((a + b) / 2, f, b - a, (1.3 * q, 1.3 * q, np.linalg.norm(b - a) * 0.95), W.BLUE)
        w.part = "sail"
    w.part = "frame"
    w.plate(P(0, 7, -22), u, s, (1.4 * q, 1.4 * q, 19 * q), W.BLUE)
    w.plate(P(0, 2, 8), f, u, (1.2 * q, 1.2 * q, 12 * q), W.BLUE)
    if pilot:
        w.part = "pilot"
        for i in range(3):
            w.plate(P(0, -4 - 9 * i, -15 + 0.4 * i), u, f, ((8, 7, 5)[i] * q, (6.5, 5.5, 4.5)[i] * q, 8.4 * q), C)
        w.plate(P(0, 4.6, -13.6), u, f, (5.6 * q, 5.8 * q, 6 * q), A)
        for z in (-1, 1):
            a, b = P(z * 4.5, 0, -15), P(z * 6, 6.6, -21)
            w.plate((a + b) / 2, u, b - a, (2.2 * q, 2.2 * q, np.linalg.norm(b - a) * 0.95), C)
        w.plate(P(0, -4, -6.5), f, u, (0.9 * q, 0.9 * q, 9 * q), W.BLUE)


def buzzard(w, c, f, u, span):
    s = np.cross(u, f)
    q = span / 100.0
    P = lambda x, y, z: c + (s * x + f * y + u * z) * q
    w.part = "buzzard"
    for i in range(3):
        w.plate(P(0, 12 - 13 * i, 0), u, f, ((9, 12, 8)[i] * q, (8, 9, 5)[i] * q, 12.5 * q), W.TEAMS[1])
    w.plate(P(0, 22, 0), u, f, (4 * q, 4 * q, 7 * q), W.TEAMS[2])
    for i in range(5):
        a = 0.28 * (i - 2)
        w.plate(P(17 * math.sin(a), -22 - 9 * math.cos(a), 0), u, W.unit(-f * math.cos(a) + s * math.sin(a)), (5 * q, 3 * q, 19 * q), W.TEAMS[2] if i % 2 else W.TEAMS[1])
    for z in (-1, 1):
        for i in range(5):
            x = 10 + 6.8 * i
            w.plate(P(z * x, 3 - 0.10 * x, 0.16 * x), W.unit(u - s * z * 0.18), f, (6.3 * q, 3 * q, 21 * q), W.TEAMS[1] if i % 2 == 0 else W.BLUE)
        for i in range(5):                                       # fingers
            a = 0.30 * (i - 1.4)
            v = W.unit(s * z * math.cos(a) + f * math.sin(a) * 1.1 + u * 0.35)
            w.plate(P(z * 43, 1 + 3.5 * (i - 2), 7) + v * 9 * q, W.unit(u - s * z * 0.3), v, (3.2 * q, 2 * q, 17 * q), W.TEAMS[1])


def wheels(w):
    for k, c in enumerate(WARM):
        a, b = W.tangent_pair(c)
        A = [W.TEAMS[(k + j) % 3] for j in range(3)]
        spin = 1 if k % 2 else -1
        n = 7
        for i in range(n + 1):
            t = (i + 0.4) / n
            e = spin * 2.05 * i + k
            r = 176 + 26 * math.sin(1.7 * i)
            h = 640 + 330 * min(t, 1.0)
            o = a * math.cos(e) + b * math.sin(e)
            f = (b * math.cos(e) - a * math.sin(e)) * spin
            f = W.unit(f + c * 0.14)
            bank = 0.55
            u = W.unit(c * math.cos(bank) - o * math.sin(bank))
            u = W.unit(u - f * (u @ f))
            p = c * h + o * r
            if i == n:
                buzzard(w, c * 965 + o * 92, f, u, 128)
            else:
                wing(w, p, f, u, 232, A[i % 3], A[(i + 1) % 3])
        cloud(w, c, a, b)
        w.part = "warm"                                          # the air itself, going up in a corkscrew
        for j in range(3):
            pts = []
            for i in range(60):
                t = i / 59
                e = spin * (5.6 * t) + math.tau * j / 3
                pts.append(c * (G0 + 40 + 480 * t) + (a * math.cos(e) + b * math.sin(e)) * (58 + 20 * t))
            L = W.resample(np.array(pts), 30)
            for i, (p, q) in enumerate(zip(L[:-1], L[1:])):
                o = p - c * (p @ c)
                w.plate((p + q) / 2, W.unit(o), q - p, (15, 4, np.linalg.norm(q - p) * 0.62), W.TEAMS[2] if i % 4 == 0 else W.BLUE)


def cloud(w, c, a, b):
    """Flat underneath and heaped on top."""
    w.part = "cloud"
    balls = [(c * 1078 + (a * x + b * y), r) for x, y, r in ((0, 0, 78), (86, 22, 60), (-82, 30, 62), (10, -84, 58), (-36, 88, 54), (72, -66, 44), (-84, -52, 46))]
    for k, (m, r) in enumerate(balls):
        for i, d in enumerate(W.fibonacci(round(4 * math.pi * r * r / 900))):
            p = m + d * r
            if (p - c * 1078) @ c < -14 or (p - c * 1078) @ c > 62 or any(np.linalg.norm(p - m2) < r2 for j, (m2, r2) in enumerate(balls) if j != k):
                continue
            w.plate(p, d, W.tangent_pair(d)[0], (26, 8, 26), W.BLUE)


def down(w):
    """One where it should be, one where it should not, and one just going."""
    d = DIR((0.1, 0.15, 1.0))
    d = DIR((-0.35, 0.10, 0.95))
    a, b = W.tangent_pair(d)
    g = G0 + height(d)
    w.part = "target"
    for j, r in enumerate((14, 44, 74)):
        m = max(1, round(math.tau * r / 27))
        for i in range(m):
            e = math.tau * i / m
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (g + 4) + o * r, d, np.cross(d, o), (26, 6, math.tau * r / m * 0.94), W.TEAMS[2] if j % 2 == 0 else W.BLUE)
    f = W.unit(a * 0.6 + b)
    u = W.unit(d - f * 0.55)
    wing(w, d * (g + 92) - f * 20, W.unit(f + d * 0.5), W.unit(u - W.unit(f + d * 0.5) * (u @ W.unit(f + d * 0.5))), 232, W.TEAMS[0], W.TEAMS[2])
    w.part = "sock"
    base = d * g + a * 150
    for i in range(4):
        w.plate(base + d * (15 + 30 * i), a, d, (7, 7, 28), W.BLUE)
    for i in range(6):
        r = 20 - 2 * i
        for j in range(6):
            e = math.tau * j / 6
            v = W.unit(b - d * 0.12 * i)
            x = np.cross(v, d)
            o = x * math.cos(e) + np.cross(v, x) * math.sin(e)
            w.plate(base + d * (118 - 4 * i * i * 0.4) + b * (14 + 23 * i) + o * r, o, v, (r * 1.0, 4, 21), W.TEAMS[2] if i % 2 == 0 else W.BLUE)
    t = DIR((0.95, -0.12, -0.32))                                # the tree
    a, b = W.tangent_pair(t)
    g = G0 + height(t)
    w.part = "tree"
    for i in range(4):
        w.plate(t * (g + 14 + 27 * i), a, t, (22, 22, 26), W.BLUE)
    for m, r in ((t * (g + 150), 62), (t * (g + 128) + a * 50, 42), (t * (g + 132) - a * 44 + b * 20, 44)):
        for d2 in W.fibonacci(round(4 * math.pi * r * r / 700)):
            w.plate(m + d2 * r, d2, W.tangent_pair(d2)[0], (23, 7, 23), W.TEAMS[0])
    f = W.unit(b * 0.5 - t)
    wing(w, t * (g + 232) + a * 12, f, W.unit(b + t * 0.5), 232, W.TEAMS[2], W.TEAMS[1])
    for k in (0, 1, 2):                                          # off the top of a hill, running
        c = HILLS[k][0]
        a, b = W.tangent_pair(c)
        f = a * math.cos(2.1 * k) + b * math.sin(2.1 * k)
        g = G0 + HILLS[k][2]
        u = W.unit(c - f * 0.10)
        p = c * (g + 88) + f * 44
        wing(w, p, W.unit(f + c * 0.1), u, 232, W.TEAMS[k], W.TEAMS[(k + 1) % 3], False)
        w.part = "pilot"
        s = np.cross(c, f)
        base = c * (g + 2) + f * 30
        w.plate(base + c * 48 + f * 6, f, W.unit(c + f * 0.3), (19, 13, 28), W.TEAMS[(k + 1) % 3])
        w.plate(base + c * 74 + f * 14, f, c, (14, 14, 14), W.TEAMS[k])
        for z in (-1, 1):
            v = W.unit(c * 0.85 + f * 0.6 * z)
            w.plate(base + s * z * 6 + c * 17 - f * 9 * z, s, v, (8, 8, 32), W.BLUE)


def build(w):
    wheels(w)
    down(w)
    fields(w)
    land.first(w, "pilot", "buzzard", "sail", "frame", "sock", "target", "tree", "cloud", "warm", "hedge", "field")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def beside(k, away, turn, h, th, fov=86):
    a, b = W.tangent_pair(WARM[k])
    return look(WARM[k] * h + (a * math.cos(turn) + b * math.sin(turn)) * away, WARM[k] * th, fov, WARM[k])


SHOTS = {
    "whole": {"azimuth": 20, "elevation": 20, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "wheel": beside(0, 520, 0.4, 800, 800),
    "climb": beside(1, 340, 2.2, 640, 900, 92),
    "above": beside(2, 330, 1.0, 1010, 700, 92),
    "target": look(DIR((-0.35, 0.10, 0.95)) * 760 + W.tangent_pair(DIR((-0.35, 0.10, 0.95)))[0] * 260, DIR((-0.35, 0.10, 0.95)) * 550, 84),
    "tree": look(DIR((0.95, -0.12, -0.32)) * 700 + W.tangent_pair(DIR((0.95, -0.12, -0.32)))[1] * 330, DIR((0.95, -0.12, -0.32)) * 640, 84),
}
PARTS = {"nucleus": "Balloons", "membrane": "Lethimoutabit", "cytoplasm": ("Flatout", "streams"), "sky": "Balloons"}
FLORA = [
    {"species": "Barley", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lupin", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 7), ("Hare", "Space", 4), ("Beetle", "Mass", 4), ("Firefly", "Charge", 5))]
HIVES = []
