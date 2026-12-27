"""One small mountain, and a steady wind.
"""
import math

import numpy as np

import land
import world as W

KEY = "vortexstreet"
SEED = 2287
NAME = "Ever Since the Island"
DESCRIPTION = "The core is an island with a mountain on it, standing alone in a steady wind. The wind splits to go past, and it has never got over it. Behind the island the clouds curl first one way and then the other, left, right, left, right, all the way round until they meet the island again. Each curl is a funnel you can fly down. The two colours always turn in opposite directions, so ride one, let go, and the next one will catch you."
ORIGIN = {
    "maker": "wind, going past something it did not expect",
    "today": "the air here goes round things and closes up again behind them",
    "needs": "an island, and nothing else for miles",
}
G0 = 456.0
H = W.frame([0.30, 0.16, 0.94], [0.94, -0.22, -0.26])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
N = 10
R = 806.0


def middle(i):
    """(centre, its spin, how wide it has grown) of curl i. They grow as they get older."""
    e = math.tau * (i + 0.5) / N
    spin = 1 if i % 2 else -1
    return (X * math.cos(e) + Z * math.sin(e)) * (R + 34 * spin), spin, 176 + 5 * i, e


def curl(w, i):
    c, spin, wide, e = middle(i)
    a0 = e
    hue = A if spin > 0 else B
    g = X * math.cos(e) + Z * math.sin(e)
    t = np.cross(Y, g)

    def spot(r, a, z):
        return c + (g * math.cos(a) + t * math.sin(a)) * r + Y * z

    for face in (-1, 1):                                         # two mouths and one throat
        w.part = "curl"
        for arm in range(4):
            for s in range(3):
                pts = []
                for q in np.linspace(0, 1, 22):
                    r = 34 + (wide - 34) * q ** 1.25
                    a = spin * (math.tau * arm / 4 + s * 0.22 + 3.9 * (1 - q) ** 1.1)
                    z = face * (22 + 205 * (r / wide) ** 0.55 * (0.62 + 0.38 * q) + 7 * math.sin(5 * a))
                    pts.append(spot(r, a, z))
                for m, (p, q) in enumerate(zip(pts, pts[1:])):
                    v = q - p
                    L = np.linalg.norm(v)
                    mid = (p + q) / 2
                    rad = mid - c
                    rad = W.unit(rad - Y * (rad @ Y))
                    n = W.unit(np.cross(v, rad * 0.55 + Y * face * 0.8))
                    n = W.unit(np.cross(v / L, n))
                    size = (24, 19, 11)[s] * (0.55 + 0.75 * m / 21)
                    w.plate(mid, n, v / L, (size, 6, L * 0.96), hue if s < 2 else W.BLUE)


def stream(w):
    """The wind itself, weaving between them, over and under."""
    w.part = "stream"
    for y in (-268, -90, 90, 268):
        for j in range(3):
            n = 132
            pts = []
            for i in range(n + 1):
                e = math.tau * i / n
                r = R - 6 + (212 - 14 * j) * math.sin(N / 2 * e) * (0.86 if abs(y) < 100 else 1) + 15 * (j - 1)
                pts.append((X * math.cos(e) + Z * math.sin(e)) * r + Y * (y + 12 * math.sin(3 * e + j)))
            for i in range(n):
                v = pts[i + 1] - pts[i]
                L = np.linalg.norm(v)
                w.plate((pts[i] + pts[i + 1]) / 2, Y, v / L, ((9, 14, 9)[j], 5, L * 0.93), C if j == 1 else W.BLUE)


def rough(d):
    """How high the island stands, in the direction d."""
    top = Y
    a = math.acos(max(-1, min(1, float(d @ top))))
    q = math.atan2(d @ Z, d @ X)
    ridge = 0.5 + 0.5 * math.cos(5 * q + 2.2 * a)
    peak = 190 * math.exp(-(a / 0.50) ** 1.5) * (0.80 + 0.2 * ridge)
    hills = 46 * max(0, math.sin(3 * q + 1) * math.sin(4.2 * a)) * (a > 0.5) * (a < 2.2)
    return G0 + 4 + peak + hills


def island(w):
    m = 40
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r0 = G0 * math.cos(lat)
        n = max(6, round(math.tau * r0 / 50))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            f = lambda b, s: (lambda d: d * rough(d))(Y * math.sin(b) + (X * math.cos(s) + Z * math.sin(s)) * math.cos(b))
            c = f(lat, q)
            h = np.linalg.norm(c)
            a, b = f(lat + 0.03, q) - f(lat - 0.03, q), f(lat, q + 0.03) - f(lat, q - 0.03)
            u = W.unit(np.cross(a, b))
            u = u if u @ c > 0 else -u
            w.part = "island"
            sea = h < G0 + 6
            snow = h > G0 + 120
            w.plate(c - u * 6, u, b, (math.pi * G0 / m * 0.92 * min(1.7, np.linalg.norm(a) / (0.06 * G0)), 9, math.tau * (h * math.cos(lat)) / n * 0.93), C if snow else (W.BLUE if sea or (i + j) % 3 else A))
            if not sea and not snow and (i + 2 * j) % 5 == 0 or (sea and (3 * i + 5 * j) % 13 == 0):
                w.sow(c, u, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def light(w):
    """Somebody lives there."""
    w.part = "light"
    d = W.unit(X * 0.86 + Y * 0.35 - Z * 0.36)
    p = d * rough(d)
    s, f = W.tangent_pair(d)
    for j in range(8):
        r = 30 - 1.9 * j
        for i in range(8):
            a = math.tau * (i + 0.5 * (j % 2)) / 8
            g = s * math.cos(a) + f * math.sin(a)
            w.plate(p + d * (10 + 21 * j) + g * r, g, d, (math.tau * r / 8 * 0.94, 6, 20), B if j % 2 else W.BLUE)
    for i in range(6):
        a = math.tau * i / 6
        g = s * math.cos(a) + f * math.sin(a)
        w.plate(p + d * 186 + g * 17, g, d, (15, 6, 22), C)
        w.plate(p + d * 206 + g * 12, W.unit(g + d), np.cross(d, g), (22, 5, 17), B)
    for x in (0, 1):
        q = p + s * (64 + 48 * x) + f * 14
        q = W.unit(q) * rough(W.unit(q))
        w.plate(q + d * 17, d, f, (34, 34, 46), W.BLUE)
        for y in (-1, 1):
            w.plate(q + d * 44 + s * y * 11, W.unit(d + s * y * 0.9), f, (30, 5, 52), B)


def build(w):
    light(w)
    for i in range(N):
        curl(w, i)
    island(w)
    stream(w)
    land.first(w, "light", "curl", "island", "stream")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




def seen(i, side, y, ahead=0.0):
    c, spin, wide, e = middle(i)
    g = X * math.cos(e) + Z * math.sin(e)
    return c + g * side + np.cross(Y, g) * ahead + Y * y


SHOTS = {
    "whole": look(Y * 1010 + X * 330, Y * 0.0 + X * 40, 100, Z),
    "mouth": look(seen(3, -60, 350, -60), seen(3, 0, 0), 88, X),
    "street": look(seen(6, 250, 330, -330), seen(6, 40, 60, 330), 96, Y),
    "throat": look(seen(4, 14, 150, 20), seen(4, 0, -260), 98, Z),
    "island": look(X * 760 + Y * 700 - Z * 300, Y * 360 + X * 160, 84, Y),
    "side": look(seen(8, 280, 60, -260), seen(8, 120, 0, 260), 100, Y),
}
PARTS = {"nucleus": "Cone", "membrane": "Weatherworks", "cytoplasm": ("Millers", "streams"), "sky": "Eyepieces"}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "SeaPen", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 7), ("Ray", "Mass", 2), ("Firefly", "Charge", 4), ("Silkmoth", "Time", 4))]
HIVES = []
