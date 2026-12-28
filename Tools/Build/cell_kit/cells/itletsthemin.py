"""Low walls in the sea in the shape of two hearts, that the fish can find the way into and not the way out of.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itletsthemin"
SEED = 3880
NAME = "It Lets Them In"
DESCRIPTION = "When the tide is in you would not know that there was anything here. The fish come over the top, a whole crowd of them, looking at the bottom, and nobody is thinking about the time. Then the tide goes out, and there is a wall. So they swim along beside it, as anybody would, and it goes round a corner, and round another corner, and they are in a room. There is a door in it. The door leads to a smaller room. If you draw it from the top, it is two hearts, one inside the way to the other, and they built it seven hundred years ago without a drawing, passing the stones along by hand. A fish does not like to turn round. That is all there is to it. The way out is exactly the same as the way in, and it is open."
ORIGIN = {
    "maker": "a tide that goes out",
    "today": "a fish does not like to turn round",
    "needs": "somebody coming with a net, in no hurry",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.28], [0.95, -0.17, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


BED, HIGH = 500.0, 96.0
SITES = [W.unit(np.asarray(d, float)) for d in W.fibonacci(7)]


def heart(n, size, x0, y0, gap):
    """Round from one side of the notch to the other. The notch is where the door is."""
    out = []
    for i in range(n + 1):
        a = gap + (math.tau - 2 * gap) * i / n
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        out.append((x0 + size * x / 16, y0 + size * y / 16))
    return out


def plan():
    """On the flat, with the way in at the bottom: two arms, a big heart, and a smaller one that you get to through it."""
    big = heart(34, 190, 0, 20, 0.36)
    # the big one is upside down, so that its notch is where they come in
    big = [(x, 40 - y) for x, y in big]
    small = [(x, 268 - y) for x, y in heart(24, 104, 0, 20, 0.50)]
    arm = [(-38 - 20 * math.sin(0.5 * i), -130 - 27 * i) for i in range(8)]
    return big, small, arm


def lay(u, a, x, y):
    """From the flat on to the ball."""
    e, n = W.tangent_pair(u)
    e, n = e * math.cos(a) + n * math.sin(a), n * math.cos(a) - e * math.sin(a)
    r = math.hypot(x, y)
    if r < 1e-6:
        return u
    d = (e * x + n * y) / r
    return u * math.cos(r / BED) + d * math.sin(r / BED)


def wall(w, u, a, P, hue, inn=None):
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        if inn and inn((x0 + x1) / 2, (y0 + y1) / 2):
            continue
        p, q = lay(u, a, x0, y0), lay(u, a, x1, y1)
        d = W.unit(p + q)
        f = W.unit(q - p)
        L = np.linalg.norm(q - p)
        s = np.cross(d, f)
        for h in range(3):
            r = BED + 14 + 29 * h
            w.part = "wall"
            w.plate(d * r, s, f, (27, 34 - 7 * h, L * r * 0.95), hue if h == 2 else W.BLUE)


def weirs(w):
    big, small, arm = plan()
    for k, u in enumerate(SITES):
        a = 1.3 * k
        hue = (C, B)[k % 2]
        wall(w, u, a, big, hue, lambda x, y: y > 0 and abs(x) < 27 and y > 60)
        wall(w, u, a, small, hue)
        for z in (-1, 1):
            wall(w, u, a, [(z * x, y) for x, y in arm], W.BLUE)
        fish(w, u, a, k)
        d = lay(u, a, 70 if k % 2 else -70, -240)                 # with a net, in no hurry
        g = W.unit(u - d * (u @ d))
        s = np.cross(d, g)
        w.part = "people"
        person(w, d * (BED + 8), d, g, (B, C)[k % 2], A, (1.3, 0.3), 0.9)
        w.part = "net"
        c = d * (BED + 72) + g * 30
        t = W.unit(g + d * 0.35)
        w.plate(c + t * 34, s, t, (7, 7, 92), W.BLUE)
        for j in range(8):
            q = math.tau * j / 8
            e = s * math.cos(q) + np.cross(t, s) * math.sin(q)
            w.plate(c + t * 88 + e * 25, W.unit(e + t * 0.3), t, (15, 5, 34), C)


def one(w, c, d, f, size, hue):
    """A fish."""
    s = np.cross(d, f)
    w.part = "fish"
    w.plate(c, s, f, (17 * size, 9 * size, 34 * size), hue)
    w.plate(c - f * 24 * size, s, W.unit(f + d * 0.8), (6 * size, 5, 20 * size), hue)
    w.plate(c - f * 24 * size, s, W.unit(f - d * 0.8), (6 * size, 5, 20 * size), hue)


def fish(w, u, a, k):
    """Round and round, all the same way."""
    for x0, y0, R, n, hue in ((0, 28, 98, 15, A), (0, 28, 56, 8, A), (0, 262, 44, 9, C if k % 2 else B)):
        for i in range(n):
            q = math.tau * i / n + 0.3 * math.sin(3 * i)
            r = R * (1 + 0.12 * math.sin(2.3 * i))
            p = lay(u, a, x0 + r * math.cos(q), y0 + r * math.sin(q))
            p2 = lay(u, a, x0 + r * math.cos(q + 0.1), y0 + r * math.sin(q + 0.1))
            one(w, p * (BED + 34 + 15 * math.sin(1.9 * i)), p, W.unit(p2 - p), 0.95, hue)
    for i in range(7):                                            # and more of them on the way in
        y = -330 + 34 * i
        p, p2 = lay(u, a, 17 * math.sin(1.7 * i), y), lay(u, a, 17 * math.sin(1.7 * i), y + 20)
        one(w, p * (BED + 36 + 10 * math.sin(2 * i)), p, W.unit(p2 - p), 0.95, A)


def sand(w):
    for i, d in enumerate(W.fibonacci(900)):
        d = np.asarray(d, float)
        k = 8 * math.sin(17 * (d @ X) + 3 * math.sin(4 * (d @ Z)))
        w.part = "sand"
        w.plate(d * (BED - 12 + 0.4 * k), d, W.tangent_pair(d)[0], (51, 10, 51), W.BLUE if k < 5 else B)
        if i % 23 == 7:
            w.sow(d * (BED - 4), d, (W.BED, W.CLIMB, W.LEDGE)[i // 23 % 3])


def tide(w):
    """The last of the water going out, up over your head: long thin edges, with foam on them."""
    w.part = "tide"
    for h in range(4):
        lat0 = (-0.95, -0.32, 0.32, 0.95)[h]
        n = round(math.tau * 830 * math.cos(lat0) / 66)
        for i in range(n):
            if (i + 5 * h) % 17 in (0, 1, 2, 3, 4):
                continue
            q = math.tau * i / n
            lat = lat0 + 0.11 * math.sin(3 * q + h) + 0.04 * math.sin(8 * q)
            lat2 = lat0 + 0.11 * math.sin(3 * q + 0.03 + h) + 0.04 * math.sin(8 * q + 0.08)
            a, b = at(q, 1, lat), at(q + 0.01, 1, lat2)
            r = 830 + 30 * math.sin(5 * q + h)
            f = W.unit(b - a)
            s = np.cross(a, f)
            w.plate(a * r, W.unit(a + s * 0.5), f, (44, 9, 62), A)
            w.plate(a * r + s * 34 + a * 6, W.unit(a - s * 0.6), f, (26, 9, 58), W.BLUE)
    w.part = "boat"
    for k in range(5):
        q, lat = 1.25 * k + 0.4, 0.62 * math.sin(2.2 * k)
        c = at(q, 850, lat)
        u, f = W.unit(c), frame(q)[1]
        s = np.cross(u, f)
        for z in (-1, 1):
            w.plate(c + s * z * 20 + u * 10, W.unit(s * z - u * 0.3), f, (26, 7, 82), C)
            w.plate(c + s * z * 9 + f * 54 + u * 12, W.unit(s * z + f * 0.8), W.unit(f - s * z * 0.8), (26, 7, 34), C)
        w.plate(c + u * 3, u, f, (30, 6, 92), W.BLUE)
        w.part = "people"
        person(w, c + u * 6 - f * 18, u, f, B, A, (1.4, 1.4), 0.7)
        w.part = "boat"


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(8 * lat + math.sin(4 * q)) < 0.5 else (C, 0))


def build(w):
    weirs(w)
    tide(w)
    sand(w)
    core(w)
    land.first(w, "people", "net", "fish", "boat", "wall", "tide", "sand", "core")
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




def by(i, r, x=0.0, y=0.0):
    return lay(SITES[i], 1.3 * i, x, y) * r


SHOTS = {
    "whole": look(eye(0.8, 860, 640), Y * 0, 108, Y),
    "hearts": look(by(3, 1000, 0, 110), by(3, 500, 0, 111), 92, by(3, 1, 0, 400) - by(3, 1, 0, 0)),
    "in": look(by(2, 590, 0, -330), by(2, 540, 0, 60), 100, by(2, 1, 0, -100)),
    "room": look(by(4, 640, 60, -60), by(4, 530, 0, 130), 104, by(4, 1, 0, 40)),
    "net": look(by(1, 720, -230, -330), by(1, 560, 20, -170), 96, by(1, 1, 0, -200)),
    "small": look(by(5, 760, 200, 190), by(5, 520, 0, 262), 96, by(5, 1, 0, 260)),
}
PARTS = {"nucleus": "Splash", "membrane": "Kelpforest", "cytoplasm": ("Lovestruck", "streams"), "sky": "Oasis"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "SeaHolly", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Remora", "Space", 4), ("Porpita", "Time", 4), ("CombJelly", "Mass", 4), ("Torpedo", "Charge", 4), ("BlanketOctopus", "Charge", 4))]
HIVES = []
