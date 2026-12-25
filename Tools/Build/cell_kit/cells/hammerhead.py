"""A hammerhead going round the core over sand, listening. There are seven rays under the sand, keeping very still.

Keeping still is not enough. It can hear them think.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "hammerhead"
SEED = 617
NAME = "I Know You Are Under There"
DESCRIPTION = "A hammerhead is going round the core with its head held low, sweeping it from side to side over the sand. Seven rays are buried down there and all you can see of each is an outline and two eyes. Fly the length of the shark, off the end of the hammer, and down along the lines to the ray it has found."
PARTS = {"nucleus": "Druse", "membrane": "Foam", "cytoplasm": ("Minnow", "streams"), "sky": "River"}
ORIGIN = {
    "maker": "a living hammerhead, and seven living rays that would rather not be mentioned",
    "today": "a hunter goes for what it can see",
    "needs": "a sense: a hunter that feels where living things are through whatever they hide under, and a hider that lies flat and shows only its outline",
}
Y = W.unit(np.array([-0.10, 0.94, 0.32]))
Z = W.unit(np.array([0.95, 0.0, 0.30]) - Y * (np.array([0.95, 0.0, 0.30]) @ Y))
X = np.cross(Y, Z)
SHARK, SAND, RAY = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def skin(w, body, n, pane, thick, look):
    """One plate deep, laid as hoops. `look(s, f, i, q)` gives a plate's part and colour, or None to leave it out."""
    for i in range(n):
        s = (i + 0.5) / n
        m = max(5, int(math.tau * math.sqrt((body.wide(s) ** 2 + body.tall(s) ** 2) / 2) / pane))
        L = np.linalg.norm(body.path(min(1, s + 0.5 / n)) - body.path(max(0, s - 0.5 / n)))
        g = W.unit(body.path(min(1, s + 0.01)) - body.path(max(0, s - 0.01)))
        for q in range(m):
            f = ((q + 0.5) / m * math.tau + math.pi) % math.tau - math.pi
            got = look(s, f, i, q)
            p = body.at(s, f, 0)
            if got is None or not 470 < np.linalg.norm(p) < 1140:
                continue
            w.part = got[0]
            w.plate(p, body.out(s, f), g, (np.linalg.norm(body.at(s, f + math.pi / m) - body.at(s, f - math.pi / m)) * 0.90, thick, L * 0.90), got[1])


def way(s):
    a = -0.62 + 3.55 * s                                                   # tail first, anticlockwise, the head last
    r = 720 + 26 * math.sin(s * 7.5)
    return X * math.cos(a) * r + Y * math.sin(a) * r + Z * (60 + 270 * s ** 2.2)


def shark(w):
    body = B.Body(way, [(0, 16), (0.10, 30), (0.45, 122), (0.68, 158), (0.88, 118), (1, 88)], [(0, 16), (0.10, 34), (0.45, 100), (0.68, 124), (0.88, 80), (1, 48)], back=Z)
    def look(s, f, i, q):
        gill = 0.80 < s < 0.90 and i % 2 == 0 and 1.0 < abs(f) < 1.9
        return ("gill", RAY) if gill else ("hide", W.BLUE if abs(f) > 1.75 else SHARK)
    skin(w, body, 60, 44, 17, look)
    c, z, up, b = body.frame(1.0)
    g = z
    out = W.unit(way(1.0) * at(1, 1, 1) - g * (way(1.0) @ g))
    b = W.unit(np.cross(up, g))
    half = 304.0
    for m in (-1, 1):                                                      # the hammer: two wings and an eye on the end of each
        n = 8
        for i in range(n):
            t = (i + 0.5) / n
            chord = 176 * (1 - 0.36 * t) * (1 + 0.05 * math.cos(t * 19))
            mid = c + g * (74 - 92 * t * t + 10 * math.cos(t * 19)) + b * m * half * t
            for s_ in (1, -1):
                for q in range(4):
                    u = (q + 0.5) / 4 * 2 - 1
                    p = mid + g * u * chord / 2 + up * s_ * (44 - 16 * t) * math.sqrt(1 - 0.7 * u * u)
                    w.part = "hammer"
                    w.plate(p, W.unit(up * s_ + g * u * 0.55), b, (chord / 4 * 0.88, 15, half / n * 0.90), (W.BLUE if q == 3 else SHARK) if s_ > 0 else W.BLUE)
        e = c + g * (74 - 92) + b * m * (half + 30)
        w.part = "eye"
        w.plate(e + b * m * 24, b * m, g, (46, 16, 46), W.BLUE)
        w.ring(e + b * m * 8, b * m, 58, 30, 18, 11, RAY, face="axis")
    def blade(root, along, tip, n, chord, dom, name, thin):
        """A fin, swept back: rows from root to tip, each shorter than the last."""
        nn = W.unit(np.cross(along, tip))
        for i in range(n):
            t = (i + 0.5) / n
            cd = chord * (1 - 0.68 * t)
            k = max(1, int(cd / 40))
            for q in range(k):
                p = root + tip * t - along * (0.42 * np.linalg.norm(tip) * t * t) + along * ((q + 0.5) / k - 0.5) * cd
                if 470 < np.linalg.norm(p) < 1140:
                    w.part = name
                    w.plate(p, nn, W.unit(tip), (cd / k * 0.88, thin, np.linalg.norm(tip) / n * 0.90), W.BLUE if i == n - 1 else dom)
    c, z, up, _b = body.frame(0.60)
    blade(c + up * 110, z, up * 340, 8, 270, SHARK, "fin", 18)              # the tall one
    c, z, up, _b = body.frame(0.74)
    b = W.unit(np.cross(up, z))
    for m in (-1, 1):
        blade(c + b * m * 138 - up * 30, z, b * m * (300 if (b * m) @ c > 0 else 170) - up * 20 + (up * 120 if (b * m) @ c < 0 else 0), 7, 260, SHARK, "side fin", 16)
    c, z, up, _b = body.frame(0.20)
    blade(c + up * 48, z, up * 90, 3, 80, SHARK, "fin", 14)
    c, z, up, _b = body.frame(0.0)
    b = W.unit(np.cross(up, z))
    o = b if b @ c > 0 else -b
    blade(c - z * 20, z, o * 290 + up * 60 - z * 120, 7, 150, SHARK, "tail", 16)
    blade(c - z * 20, z, -o * 150 - z * 90, 4, 120, SHARK, "tail", 16)
    return c


RAYS = ((330, -470, 1.3, 1.0), (-470, 420, 1.2, 2.6), (560, 210, 1.0, 4.0), (-80, 620, 1.0, 5.4), (-620, -180, 0.95, 0.4), (-180, -640, 1.05, 2.0), (640, 560, 0.7, 3.2))


def floor(x, y):
    return -640 + 16 * math.sin(0.021 * (x * 0.8 + y * 0.6) + 1.5 * math.sin(0.006 * (y - x)))


def sand(w):
    """Ripples, and the rays: an outline, two eyes, and a tail somebody forgot to cover."""
    for (x0, y0, k, a) in RAYS:
        c, s = math.cos(a), math.sin(a)
        n = 40
        P = []
        for j in range(n):
            f = 2 * math.pi * j / n
            u, v = 190 * k * math.copysign(abs(math.cos(f)) ** 1.35, math.cos(f)), 150 * k * math.copysign(abs(math.sin(f)) ** 1.35, math.sin(f))
            P.append((x0 + u * c - v * s, y0 + u * s + v * c))
        for j in range(n):
            (x, y), (x2, y2) = P[j], P[(j + 1) % n]
            L = math.hypot(x2 - x, y2 - y)
            p = at((x + x2) / 2, (y + y2) / 2, floor(x, y) + 34)
            if np.linalg.norm(p) < 1135:
                w.part = "outline"
                w.plate(p, Z, at(x2 - x, y2 - y, 0), (28, 20, L * 0.88), RAY)
        for m in (-1, 1):
            u, v = m * 34 * k, 70 * k
            p = at(x0 + u * c - v * s, y0 + u * s + v * c, floor(x0, y0) + 52)
            w.part = "ray eye"
            w.plate(p, Z, X, (26, 34, 26), W.BLUE)
            w.ring(p - Z * 6, Z, 34, 20, 18, 8, RAY, face="axis")
        w.part = "ray tail"
        T = []
        for e in range(8):
            u, v = 22 * math.sin(e * 0.9), -(150 * k + 20 + 34 * e)
            T.append(at(x0 + u * c - v * s, y0 + u * s + v * c, floor(x0, y0) + 40))
        T = [p for p in T if np.linalg.norm(p) < 1130]
        if len(T) > 1:
            w.rod(T, 18, 14, 33, RAY, normal=Z)
    st = 50.0
    for i in range(-20, 21):
        for j in range(-20, 21):
            x, y = (i + 0.5 * (j % 2)) * st, j * st
            z = floor(x, y)
            p = at(x, y, z)
            if np.linalg.norm(p) < 1140:
                gx, gy = (floor(x + 5, y) - z) / 5, (floor(x, y + 5) - z) / 5
                w.part = "sand"
                w.plate(p, W.unit(at(-gx, -gy, 1)), at(0.6, -0.8, 0), (43, 15, 43), W.BLUE if z > -631 else SAND)


def sense(w):
    """What it feels: rings going down from the hammer to the one that breathed."""
    a = way(1.0) + W.unit(way(1.0) - way(0.99)) * 200 - Z * 60
    b = at(330, -470, -560)
    for j in range(9):
        t = (j + 0.4) / 9
        p = a + (b - a) * t + (X * 0.2 - Y) * 150 * math.sin(math.pi * t)
        p = hold(p, 540, 1080)
        g = W.unit(b - a)
        w.part = "sense"
        w.ring(p, g, 34 + 74 * t, 15, 13, 10 + int(8 * t), W.BLUE if j % 2 else RAY, face="axis")


def build(w):
    shark(w)
    sense(w)
    sand(w)
    B.first(w, "eye", "gill", "hammer", "fin", "side fin", "tail", "ray eye", "outline", "ray tail", "hide", "sense", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 0, 1160).tolist(), "target": at(0, 0, 0).tolist(), "fov": 108},
    "hammer": {"pos": at(-420, -330, 1010).tolist(), "target": at(-640, 60, 300).tolist(), "fov": 88},
    "along": {"pos": at(740, 700, 480).tolist(), "target": at(-200, 640, 120).tolist(), "fov": 98},
    "ray": {"pos": at(520, -760, 160).tolist(), "target": at(260, -420, -600).tolist(), "fov": 98},
}
FLORA = [
    {"species": "SeaPen", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stingray", "Mass"), ("Shark", "Time"), ("Crab", "Charge"), ("Minnow", "Space"))]
HIVES = []
