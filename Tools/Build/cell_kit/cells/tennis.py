"""Quiet, please. Thank you.
"""
import math

import numpy as np

import land
import world as W

KEY = "tennis"
SEED = 1787
NAME = "New Balls, Please"
DESCRIPTION = "One net goes right round the middle of the world, and twelve rallies are going back and forth across it at once, every ball drawn at each moment of its flight. The players stretch for them, the umpires sit up on their ladders, and at either end of the world a round grandstand turns all its heads together. Follow a ball over the net and out along its arc."
ORIGIN = {
    "maker": "two people with a net who could not agree when to stop",
    "today": "things thrown here come down once (Round the Rim, That One Was the Wind)",
    "needs": "a line across the world, and a reason to keep crossing it",
}
H = W.frame([0.46, 0.70, 0.55], [0.86, -0.48, -0.16])
G0 = 456.0
A = H[:, 1]
N = 12
BASE = 0.60                                                     # how far from the net the players stand, in radians


def at(e, lat, h=0.0):
    """(point, up, toward the north stand, along the net)"""
    o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
    d = o * math.cos(lat) + A * math.sin(lat)
    return d * (G0 + h), d, A * math.cos(lat) - o * math.sin(lat), H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)


def person(w, base, u, f, tall, hue, trim, stride=0.3, reach=(0.2, 0.2)):
    """Somebody, standing at base and facing f. `reach` is how far forward each arm is held, in radians from hanging down."""
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.plate(P(0, 0, 60), f, u, (23 * q, 12 * q, 27 * q), hue)
    w.plate(P(0, 0, 88), f, u, (13 * q, 13 * q, 15 * q), trim)
    for x, sign in ((6.5, 1), (-6.5, -1)):
        a = stride * sign
        v = u * math.cos(a) - f * math.sin(a)
        w.plate(P(x, 0, 45) - v * 22 * q, np.cross(v, s), v, (10 * q, 10 * q, 42 * q), trim)
    for x, a in ((17, reach[0]), (-17, reach[1])):
        v = -u * math.cos(a) + f * math.sin(a)
        w.plate(P(x, 0, 73) + v * 17 * q, np.cross(v, s), v, (8 * q, 8 * q, 33 * q), hue)
    return P


def net(w):
    n = 96
    for i in range(n):
        e = math.tau * (i + 0.5) / n
        sag = 5 * math.cos(math.tau * i / 8) + 5
        long = math.tau * (G0 + 40) / n
        w.part = "tape"
        p, u, k, g = at(e, 0, 76 + sag)
        w.plate(p, k, g, (11, 7, long * 0.96), W.TEAMS[1])
        w.part = "net"
        for h in (2, 21, 40, 59):
            p, u, k, g = at(e, 0, h + sag * h / 80)
            w.plate(p, k, g, (3.4, 3.4, long * 0.94), W.BLUE)
        for x in (-0.25, 0.25):
            p, u, k, g = at(e + x * math.tau / n, 0, 33 + sag / 2)
            w.plate(p + k * 4, k, u, (3.4, 3.4, 74), W.BLUE)
        if i % 8 == 4:
            w.part = "post"
            for h in range(2):
                p, u, k, g = at(math.tau * i / n, 0, 13 + 46 * h)
                w.plate(p + k * 11, k, u, (10, 10, 44), W.TEAMS[2])


def racket(w, p, v, f, hue, trim):
    """Handle at p, out along v, strings facing f."""
    start = len(w.c)
    s = np.cross(v, f)
    w.part = "racket"
    w.plate(p + v * 13, f, v, (7, 7, 28), trim)
    for z in (-1, 1):
        w.plate(p + v * 38 + s * 7 * z, f, W.unit(v + s * 0.42 * z), (5, 5, 24), hue)
    c = p + v * 76
    for i in range(12):
        q = math.tau * (i + 0.5) / 12
        o = v * math.cos(q) * 31 + s * math.sin(q) * 25
        t = -v * math.sin(q) * 31 + s * math.cos(q) * 25
        w.plate(c + o, f, W.unit(t), (6, 7, np.linalg.norm(t) * math.tau / 12 * 0.93), hue)
    for x in (-13, 0, 13):
        w.plate(c + s * x, f, v, (2, 2, 52 - abs(x) * 0.7), W.BLUE)
        w.plate(c + v * x * 1.25 + f * 3, f, s, (2, 2, 42 - abs(x) * 0.6), W.BLUE)
    land.grow(w, start, p, 1.3)


def ball(w, c, R, hue, trim, spin, whole):
    t = np.linalg.qr(np.random.default_rng(int(spin * 100)).normal(size=(3, 3)))[0]
    w.part = "ball"
    for v in W.fibonacci(14 if whole else 8):
        d = t @ v
        s, _ = W.tangent_pair(d)
        k = R * (0.98 if whole else 1.16)
        w.plate(c + d * R * 0.86, d, s, (k * 0.86, 5, k * 0.86), trim if abs(v[1] - 0.45 * v[0]) < 0.2 else hue)


def shot(k):
    """The two ends of a rally and how high it goes between them."""
    e = math.tau * k / N
    w0 = 0.12 * math.sin(2.3 * k)
    return e - w0, -BASE + 0.10 * math.sin(1.9 * k), e + w0, BASE - 0.09 * math.cos(2.7 * k), 190 + 60 * (k % 4)


def rallies(w):
    for k in range(N):
        e0, l0, e1, l1, top = shot(k)
        hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        P = lambda f: at(e0 + (e1 - e0) * f, l0 + (l1 - l0) * f, 96 + 4 * top * f * (1 - f))[0]
        m = 15
        now = 3 + (5 * k) % 9                                    # which of them is really there
        for i in range(m):
            f = 0.05 + 0.90 * (i + 0.5) / m
            ball(w, P(f), 25 if i == now else 13, W.TEAMS[2] if i == now else hue, W.TEAMS[1] if i == now else W.BLUE, 1 + i + 20 * k, i == now)
        for z, (e, l, other) in enumerate(((e0, l0, P(0.10)), (e1, l1, P(0.90)))):
            to = 1 if z == 0 else -1
            p, u, n, g = at(e, l - 0.05 * to, -5)
            f = n * to
            side = 1 if (k + z) % 2 else -1
            r = np.cross(f, u)
            stand = p - r * 58 * side
            striking = (now < 7) == (z == 0)
            low = 0.0 if (k + z) % 3 else 1.0
            w.part = "player"
            v = W.unit(u + r * side * (0.42 if low else 0.16) + f * 0.12)
            fv = W.unit(f - v * (f @ v))
            person(w, stand, v, fv, 165, W.TEAMS[(k + z) % 3], W.BLUE if z else W.TEAMS[(k + z + 1) % 3], 0.55 if striking else 0.35, (0.5, 0.5))
            hand = stand + v * 98 + r * side * 44 + f * 25
            w.part = "player"
            aim = W.unit(other - hand)
            v2 = W.unit(r * side * 0.75 + u * (0.55 if not low else 0.05) + f * 0.25)
            w.plate(hand - v2 * 4, f, v2, (12, 12, 42), W.TEAMS[(k + z) % 3])
            face = W.unit(f - v2 * (f @ v2))
            racket(w, hand + v2 * 18, v2, face, W.TEAMS[(k + z + 2) % 3], W.TEAMS[(k + z) % 3])


def umpires(w):
    """In charge."""
    for k in range(6):
        e = math.tau * (k + 0.5) / 6
        hue = W.TEAMS[k % 3]
        p, u, n, g = at(e, 0.085, -8)
        w.part = "chair"
        for x in (-1, 1):
            for z in (-1, 1):
                a, b = p + g * 27 * x + n * 24 * z, p + g * 15 * x + n * 13 * z + u * 128
                for h in range(3):
                    w.plate(a + (b - a) * (h + 0.5) / 3, n, b - a, (6, 6, 41), hue)
        for h in range(4):
            y = 22 + 27 * h
            w.plate(p + u * y + n * (24 - 0.085 * y), n, g, (6, 5, 46 - 0.18 * y), W.BLUE)
        w.plate(p + u * 131, u, g, (38, 6, 42), hue)
        w.plate(p + u * 159 + n * 17, n, g, (46, 5, 42), hue)
        w.part = "player"
        s = p + u * 134
        w.plate(s + u * 21, n, u, (24, 13, 32), W.TEAMS[(k + 1) % 3])
        w.plate(s + u * 45, n, u, (14, 14, 14), W.BLUE)
        w.plate(s + u * 54, u, n, (19, 4, 22), W.TEAMS[(k + 1) % 3])
        for x in (-1, 1):
            w.plate(s + u * 7 + g * 7 * x - n * 17, u, n, (10, 10, 30), W.TEAMS[(k + 2) % 3])
            w.plate(s - u * 14 + g * 7 * x - n * 31, n, u, (9, 9, 29), W.TEAMS[(k + 2) % 3])
        w.part = "shade"
        w.plate(p + u * 178 + n * 24, n, u, (5, 5, 86), W.BLUE)
        for i in range(6):
            q = math.tau * (i + 0.5) / 6
            o = g * math.cos(q) + n * math.sin(q)
            w.plate(p + u * 224 + n * 24 + o * 36, W.unit(u + o * 0.4), W.unit(np.cross(u, o)), (44, 4, 30), W.TEAMS[(k + i) % 3] if i % 2 else W.BLUE)


def stands(w):
    """Everybody turns to look. Then everybody turns back."""
    for z in (-1, 1):
        for j in range(6):
            lat = 1.06 + 0.072 * j
            high = 26 * j
            r = G0 * math.cos(lat)
            n = max(8, round(math.tau * r / 40))
            for i in range(n):
                e = math.tau * (i + 0.5 * (j % 2)) / n
                p, u, k, g = at(e, lat * z, high - 10)
                inn = -k * z
                w.part = "step"
                y = W.unit(A * z)
                o = W.unit(p - A * (p @ A))
                w.plate(p, y, g, (33, 8, math.tau * r / n * 0.95), W.TEAMS[(j + (z > 0)) % 3] if j % 2 == 0 else W.BLUE)
                w.plate(p + o * 15 - y * 15, o, g, (25, 5, math.tau * r / n * 0.95), W.BLUE)
                if (i * 7 + j) % 9 == 0:
                    continue                                     # gone for strawberries
                w.part = "crowd"
                look_ = W.unit(o + g * 1.1)                      # all the same way
                hue = W.TEAMS[(i + 2 * j) % 3]
                w.plate(p + y * 17, o, y, (17, 11, 24), hue)
                w.plate(p + y * 37 + look_ * 2, look_, y, (11, 12, 12), W.BLUE if i % 2 else hue)
        for q in range(4):                                       # flags on the roof
            t = math.tau * q / 4
            o = H[:, 0] * math.cos(t) + H[:, 2] * math.sin(t)
            y = A * z
            b = y * (G0 + 128) + o * 44
            w.part = "post"
            w.plate(b, o, y, (12, 12, 40), W.BLUE)
            for h in range(3):
                w.plate(b + y * (42 + 38 * h), o, y, (6, 6, 36), W.BLUE)
            for h in range(3):
                w.plate(b + y * 124 + np.cross(y, o) * (20 + 25 * h) + o * 5 * math.sin(2 * h), W.unit(o + np.cross(y, o) * 0.4 * math.cos(2 * h)), np.cross(y, o), (42, 4, 25), W.TEAMS[(q + h) % 3])


def kids(w):
    """The ones who do all the running."""
    for k in range(N):
        for z in (-1, 1):
            p, u, n, g = at(math.tau * (k + 0.5) / N + 0.02 * z, 0.93 * z, -8)
            w.part = "player"
            if k % 2:
                person(w, p, u, -n * z, 66, W.TEAMS[k % 3], W.BLUE, 0.05, (0.1, 2.9))
            else:
                p, u, n, g = at(math.tau * (k + 0.5) / N, 0.10 * z, -8)
                f = g if k % 4 else -g
                w.plate(p + u * 25, W.unit(u - f * 0.6), W.unit(f + u * 0.6), (16, 12, 28), W.TEAMS[(k + 1) % 3])
                w.plate(p + u * 41 + f * 14, u, f, (12, 12, 12), W.BLUE)
                w.plate(p + u * 9 + f * 8, u, f, (14, 12, 24), W.TEAMS[k % 3])
                w.plate(p + u * 14 + f * 25, f, u, (6, 6, 26), W.TEAMS[(k + 1) % 3])


def ground(w):
    m = 48
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(4, 24 * max(1, round(math.tau * r / 38 / 24)) if r > 120 else round(math.tau * r / 38))
        base = j in (12, 35)
        serve = j in (18, 29)
        out = abs(lat) > 1.0
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            p, u, k, g = at(e, lat, 0)
            line = base or serve
            w.part = "line" if line else "court"
            hue = W.TEAMS[1] if line else W.TEAMS[0] if not out and abs(lat) < 0.80 and (j // 2) % 2 == 0 and (i * 24 // n) % 2 == 0 else W.BLUE
            w.plate(u * (G0 - (14 if line else 19)), u, g, (28, 8 if line else 6, math.tau * r / n * 0.95), hue)
            if 0.86 < abs(lat) < 1.02 and (i + 3 * j) % 3 == 0:
                w.sow(u * (G0 - 12), u, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    rallies(w)
    umpires(w)
    kids(w)
    net(w)
    stands(w)
    ground(w)
    land.first(w, "ball", "racket", "player", "tape", "chair", "shade", "crowd", "post", "net", "step", "line", "court")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def seat(k, e, lat, h, e2, lat2, h2, fov=82):
    c = math.tau * k / N
    return look(at(c + e, lat, h)[0], at(c + e2, lat2, h2)[0], fov, at(c + e, lat)[1])


SHOTS = {
    "whole": {"azimuth": 32, "elevation": 24, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "rally": seat(1, -0.42, -0.72, 190, 0.05, 0.1, 210, 84),
    "player": seat(4, 0.24, -0.22, 120, -0.02, -0.62, 120, 78),
    "net": seat(6, 0.02, 0.16, 210, 0.75, 0.0, 70, 86),
    "umpire": seat(3, 0.72, 0.02, 190, 0.26, 0.085, 140, 80),
    "stand": seat(9, 0.0, 0.72, 330, 0.3, 1.45, 60, 86),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Bunting", "cytoplasm": ("Endgame", "streams"), "sky": "Horizon"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.45},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Hare", "Space", 4), ("Beetle", "Mass", 4), ("Firefly", "Charge", 5))]
HIVES = []
