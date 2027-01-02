"""One road over four mountainsides, with forty-eight bends in it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "isanybodygoing"
SEED = 3520
NAME = "Is Anybody Going to Be Sick"
DESCRIPTION = "The road goes up the side of the mountain, and it cannot go straight up, so it goes along, and round a bend, and back along, and round another bend. There are forty-eight of them. Each one has a number on a stone, and they count down, so that you know how many you have left, which does not help. The bus has to do every one of them in two goes, with its back end out over the edge. Everybody on the bus is looking at the ceiling. The people on bicycles have paid to be here. At the top there is a hut where you can get soup, and then you go down the other side. Take the road, or fly straight up over all of them and look down at the bus."
ORIGIN = {
    "maker": "a road that has to get over",
    "today": "along, and round, and back along",
    "needs": "forty-seven, forty-six, forty-five",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.28], [0.95, -0.16, -0.27])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


SLOPES = 4
LEGS = 12
WIDE = 0.60                       # how far a slope goes to each side of its middle, in radians


def side(k, x, v):
    """The mountainside. It looks in at the core. x is across, from -1 to 1, and v is up, from 0 to 1."""
    q = math.tau * k / SLOPES + x * WIDE * (1.0 - 0.10 * v)
    r = 538 + 412 * v + 16 * math.sin(5 * x + 7 * v + k)
    y = -480 + 800 * v ** 0.94
    return frame(q)[0] * r + Y * y


def lie(k, x, v):
    """Which way the mountain faces there, and which way is across."""
    a = side(k, x + 0.01, v) - side(k, x - 0.01, v)
    b = side(k, x, v + 0.01) - side(k, x, v - 0.01)
    n = W.unit(np.cross(a, b))
    p = side(k, x, v)
    if n @ (Y * 0.8 - W.unit(p)) < 0:
        n = -n
    return n, W.unit(a)


def road(k):
    """Along, and round, and back along. Slopes 0 and 2 go up, and 1 and 3 come down."""
    P = []
    for j in range(LEGS):
        z = 1 if j % 2 == 0 else -1
        for i in range(17):
            g = i / 16
            x = z * (2 * g - 1) * 0.86
            v = (j + 0.5 + 0.55 * (g - 0.5)) / LEGS
            P.append((x, v))
        if j < LEGS - 1:                                          # the bend swings out
            v0, v1 = (j + 0.5 + 0.275) / LEGS, (j + 1.5 - 0.275) / LEGS
            for i in range(1, 6):
                a = math.pi * i / 6
                P.append((z * (0.86 + 0.085 * math.sin(a)), v0 + (v1 - v0) * (1 - math.cos(a)) / 2))
    return P if k % 2 == 0 else P[::-1]


def roads(w):
    for k in range(SLOPES):
        P = road(k)
        for (x0, v0), (x1, v1) in zip(P, P[1:]):
            a, b = side(k, x0, v0), side(k, x1, v1)
            n, _ = lie(k, (x0 + x1) / 2, (v0 + v1) / 2)
            up = W.unit(Y * 1.0 + n * 0.35)
            mid_ = (a + b) / 2 + n * 26
            f = b - a
            L = np.linalg.norm(f)
            w.part = "road"
            w.plate(mid_, up, f, (43, 9, L * 1.0), C)
            w.part = "wall"
            down = W.unit(n - Y * 0.2)
            w.plate(mid_ + W.unit(np.cross(up, f)) * (1 if np.cross(up, f) @ n > 0 else -1) * 20 - Y * 19, down, f, (28, 8, L * 0.97), W.BLUE)
        w.part = "stone"                                          # a number at each bend
        for j in range(LEGS):
            z = 1 if j % 2 == 0 else -1
            v = (j + 1.0) / LEGS
            n, _ = lie(k, z * 0.99, v)
            p = side(k, z * 1.0, v) + n * 30
            w.plate(p + Y * 16, n, Y, (24, 11, 36), A)


def rock(w):
    """The mountain itself, in bands between the legs of the road, and the peaks over the top."""
    w.part = "rock"
    for k in range(SLOPES):
        for j in range(LEGS):
            v = (j + 0.5) / LEGS
            m = 14
            for i in range(m):
                x = 2 * (i + 0.5) / m - 1
                n, a = lie(k, x, v)
                L = np.linalg.norm(side(k, x + 1 / m, v) - side(k, x - 1 / m, v))
                H = np.linalg.norm(side(k, x, v + 0.5 / LEGS) - side(k, x, v - 0.5 / LEGS))
                w.plate(side(k, x, v) - n * 14, n, a, (H * 0.92, 11, L * 0.95), A if j < 4 else B if j < 9 else W.BLUE)
                if (5 * i + 3 * j + k) % 29 == 0:
                    w.sow(side(k, x, v) - n * 6, n, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
        w.part = "peak"
        for g in range(5):
            x = -0.8 + 0.4 * g
            p = side(k, x, 1.0)
            tall = 95 + 65 * math.sin(2.3 * g + k) ** 2
            o = W.unit(p - Y * (p @ Y))
            t = np.cross(Y, o)
            for h in range(4):
                f = (h + 0.5) / 4
                for z, e in ((1, o), (-1, o), (1, t), (-1, t)):
                    rr = 62 * (1 - f)
                    w.plate(p + e * z * rr + Y * tall * f, W.unit(e * z + Y * 0.5), np.cross(e, Y), (tall / 4 * 1.05, 9, max(13, 122 * (1 - f))), W.BLUE if h > 1 else B)
        w.part = "rock"


def passes(w):
    """The road from the top of one side to the top of the next, and from foot to foot."""
    for k in range(SLOPES):
        P0, P1 = road(k), road((k + 1) % SLOPES)
        a, b = side(k, *P0[-1]), side((k + 1) % SLOPES, *P1[0])
        n0, n1 = lie(k, *P0[-1])[0], lie((k + 1) % SLOPES, *P1[0])[0]
        a, b = a + n0 * 26, b + n1 * 26
        qa, qb = math.atan2(a[2], a[0]), math.atan2(b[2], b[0])
        qb += math.tau * round((qa - qb) / math.tau)
        if qb < qa:
            qb += math.tau
        if qb - qa > math.pi * 1.2:
            qb -= math.tau
        ra, rb = math.hypot(a[0], a[2]), math.hypot(b[0], b[2])
        n = max(8, round(abs(qb - qa) * (ra + rb) / 2 / 44))
        Q = [frame(qa + (qb - qa) * g)[0] * (ra + (rb - ra) * g) + Y * (a[1] + (b[1] - a[1]) * g + 26 * math.sin(math.pi * g)) for g in np.linspace(0, 1, n + 1)]
        w.part = "road"
        for i in range(n):
            w.plate((Q[i] + Q[i + 1]) / 2, Y, Q[i + 1] - Q[i], (43, 9, np.linalg.norm(Q[i + 1] - Q[i])), C)
            if i % 3 == 1:
                w.part = "wall"
                w.plate((Q[i] + Q[i + 1]) / 2 - Y * 50, frame(0)[0], Y, (17, 17, 84), W.BLUE)
                w.part = "road"
        if k % 2 == 0:                                            # soup
            m = Q[n // 2]
            o = W.unit(m - Y * (m @ Y))
            t = np.cross(Y, o)
            c = m + o * 78
            w.part = "hut"
            for h in range(2):
                for z in (-1, 1):
                    w.plate(c + o * z * 34 + Y * (14 + 26 * h), o, t, (25, 9, 104), B if h else W.BLUE)
                    w.plate(c + t * z * 52 + Y * (14 + 26 * h), t, o, (25, 9, 60), B if h else W.BLUE)
            for z in (-1, 1):
                w.plate(c + o * z * 22 + Y * 68, W.unit(Y + o * z * 0.75), t, (58, 9, 124), A)


def on(k, i):
    """A place on the road, up, and the way on."""
    P = road(k)
    x, v = P[i]
    n, _ = lie(k, x, v)
    p = side(k, x, v) + n * 26 + Y * 5
    f = side(k, *P[i + 1]) - side(k, *P[i - 1])
    f = W.unit(f - Y * (f @ Y))
    return p, Y, f


def traffic(w):
    w.part = "bus"
    p, u, f = on(0, 6 * 22 + 18)                                  # half round a bend, with its back out
    s = np.cross(u, f)
    f = W.unit(f + s * 0.4)
    s = np.cross(u, f)
    for z in (-1, 1):
        w.plate(p + s * z * 19 + u * 22, s, f, (30, 7, 122), A)
        w.plate(p + s * z * 19 + u * 48, s, f, (16, 6, 114), W.BLUE)
        for g in (-1, 1):
            w.plate(p + s * z * 21 + f * g * 40 + u * 8, s, f, (18, 7, 18), B)
    w.plate(p + u * 61, u, f, (42, 8, 124), A)
    for g in (-1, 1):
        w.plate(p + f * g * 62 + u * 33, f, s, (46, 6, 34), A)
    w.part = "bike"
    for i, (k, j) in enumerate(((0, 4 * 22 + 5), (0, 4 * 22 + 8), (0, 4 * 22 + 12), (2, 8 * 22 + 6), (2, 8 * 22 + 9), (1, 3 * 22 + 6), (1, 5 * 22 + 9), (3, 7 * 22 + 6))):
        p, u, f = on(k, j)
        s = np.cross(u, f)
        for z in (-1, 1):
            for a in range(6):
                e = f * math.cos(a * math.tau / 6) + u * math.sin(a * math.tau / 6)
                w.plate(p + f * z * 19 + u * 14 + e * 11, e, np.cross(s, e), (5, 5, 11), W.BLUE)
        w.plate(p + u * 27, u, f, (6, 6, 32), (B, A)[i % 2])
        w.plate(p + u * 44 + f * 3, W.unit(u - f * 0.6), W.unit(f + u * 0.6), (14, 12, 31), (B, A)[i % 2])
        w.plate(p + u * 58 + f * 21, u, f, (13, 12, 14), C)
    w.part = "people"
    for i, (k, j) in enumerate(((0, 6 * 22 + 13), (1, 0 * 22 + 4), (3, 10 * 22 + 16))):
        p, u, f = on(k, j)
        person(w, p, u, f * (1 if i else 1), (B, A, B)[i], (A, B, W.BLUE)[i], ((2.6, 2.6), (0.4, 0.4), (1.3, 0.4))[i], 0.6)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(4 * q + 3 * lat) < 0.55 else (A, 0))


def build(w):
    traffic(w)
    roads(w)
    passes(w)
    rock(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="sheep")
    land.first(w, "people", "bus", "bike", "hut", "stone", "road", "wall", "rock", "peak", "core")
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
    "whole": look(eye(2.4, 640, 700), eye(5.5, 760, -120), 108, Y),
    "slope": look(eye(math.pi, 560, 330), side(0, 0, 0.42), 104, Y),
    "bus": look(on(0, 6 * 22 + 18)[0] + Y * 150 - W.unit(side(0, 0.8, 0.5)) * 170, on(0, 6 * 22 + 18)[0], 98, Y),
    "road": look(on(1, 4 * 22 + 1)[0] + Y * 125 - W.unit(on(1, 4 * 22 + 1)[0]) * 40, on(1, 4 * 22 + 13)[0] + Y * 20, 104, Y),
    "top": look(eye(0.35, 900, 640), side(1, 0, 0.5), 106, Y),
    "up": look(eye(2.2, 640, -330), side(2, 0.0, 0.62), 106, Y),
}
PARTS = {"nucleus": "Chairs", "membrane": "Bunting", "cytoplasm": ("Pappus", "even"), "sky": "Highwheelers"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gallus", "Mass", 4), ("Musca", "Charge", 4), ("Greyhound", "Space", 4), ("Mouse", "Time", 3), ("Corgi", "Charge", 4))]
HIVES = []
