"""It is all in the wrist.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "caughtthetree"
SEED = 2677
NAME = "He Has Caught the Tree Again"
DESCRIPTION = "Ten people are standing up to their knees in the core, which is a pond, and every one of them has just cast. Each line has gone back and over in one long loop and is on its way out across the sky, very slowly. One has caught the tree. One has caught a boot, one has caught somebody else, and one has caught a hat with the person still in it. Right in the middle of them all a very large fish has jumped out of the water to have a look. Fly in through the open end of a loop and out along the line."
ORIGIN = {
    "maker": "a very quiet club that meets on Sundays",
    "today": "things here eat and are eaten, and nobody writes down how long they were",
    "needs": "a rod, a line, a hat with feathers on it, and a tree",
}
G0 = 456.0
H = W.frame([-0.52, 0.22, 0.82], [0.30, 0.95, -0.06])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
FISH = X
SPOTS = [d for d in (X * p[0] + Y * p[1] + Z * p[2] for p in W.fibonacci(13)) if d @ FISH < 0.86][:10]
CATCH = {2: "tree", 4: "boot", 6: "other", 8: "hat"}


def way(k):
    """Up, forward and side for number k: everybody casts round the core, not at each other."""
    d = SPOTS[k]
    a = W.unit(np.cross(Y + X * 0.15 * k, d)) * (-1 if k % 3 == 1 else 1)
    f = W.unit(a - d * (a @ d))
    return d, f, np.cross(d, f)


def cast(k):
    """The line: from the tip of the rod, back over, and out in front, as a list of points."""
    d, f, s = way(k)
    c = d * G0
    tip = c + d * 300 + f * 96
    high = (300, 350, 260)[k % 3]
    out = []
    for i in range(26):                                          # the bottom of the loop, going out
        t = i / 25
        out.append(tip + f * 330 * t + d * (10 * t - 60 * t * (1 - t)))
    r = high * 0.34
    e = out[-1] + d * r
    for i in range(1, 19):                                       # round the end of it
        b = math.pi * i / 18
        out.append(e + f * r * 1.35 * math.sin(b) - d * r * math.cos(b))
    e = out[-1]
    for i in range(1, 32):                                       # and all the rest, still coming from behind
        t = i / 31
        out.append(e - f * 640 * t + d * (22 * math.sin(math.pi * 1.4 * t) - 105 * t * t) + s * 50 * math.sin(2.2 * t))
    out = [p if np.linalg.norm(p) < 1085 else p * 1085 / np.linalg.norm(p) for p in out]
    return np.array(out)


def lines(w):
    for k in range(len(SPOTS)):
        d, f, s = way(k)
        q = cast(k)
        x = np.concatenate([[0], np.cumsum(np.linalg.norm(q[1:] - q[:-1], axis=1))])
        n = int(x[-1] / 40)
        at = lambda e: np.array([np.interp(e, x, q[:, i]) for i in range(3)])
        w.part = "line"
        for i in range(n):
            p0, p1 = at(x[-1] * i / n), at(x[-1] * (i + 0.95) / n)
            w.plate((p0 + p1) / 2, s, p1 - p0, (17 - 7 * i / n, 13, np.linalg.norm(p1 - p0)), (C, B, C, A, C)[k % 5])
        end = at(x[-1])
        v = W.unit(end - at(x[-1] - 20))
        catch(w, k, end, v, d, f, s)


def catch(w, k, p, v, d, f, s):
    what = CATCH.get(k)
    w.part = "catch"
    if what is None:                                             # a fly, tied by hand
        for i in range(8):
            b = math.tau * i / 8
            q = d * math.cos(b) + s * math.sin(b)
            w.plate(p + v * 24 + q * 17, q, W.unit(v + q * 0.9), (9, 5, 32), (A, B)[i % 2])
        w.plate(p + v * 20, d, v, (13, 13, 30), C)
    elif what == "tree":
        g = W.unit(p)
        low, high = G0, np.linalg.norm(p) - 40
        for i in range(int((high - low) / 34)):
            r = 34 - 1.6 * i
            for j in range(5):
                b = math.tau * j / 5 + i
                q = f * math.cos(b) + s * math.sin(b)
                q = W.unit(q - g * (q @ g))
                w.plate(g * (low + 17 + 34 * i) + q * r * 0.8, q, g, (r * 0.9, 9, 32), B)
        for i, o in enumerate(W.fibonacci(130)):
            if i % 9 != 4:
                w.plate(p + o * 128 * (1 + 0.10 * math.sin(5 * i)), W.unit(o + d * 0.3), W.unit(np.cross(o, v + d)), (30, 9, 36), A)
    elif what == "boot":
        c = p + v * 60
        for i in range(5):
            w.plate(c + d * (62 - 26 * i), f, d, (46, 40, 24), B)
        for i in range(4):
            w.plate(c - d * 68 + f * (8 + 24 * i), d, f, (42, 28 - 3 * i, 22), B)
            w.plate(c - d * 92 + f * (8 + 24 * i), d, f, (50, 9, 22), A)
        w.plate(c + d * 82, d, f, (54, 9, 48), C)
    elif what == "hat":
        u = d
        person(w, p - u * 128 * 1.75 - v * 4, u, f, A, W.BLUE, (2.6, 2.6), 1.75)
        for i in range(9):
            b = math.tau * i / 9
            q = f * math.cos(b) + s * math.sin(b)
            w.plate(p + q * 34 - u * 2, u, W.unit(np.cross(u, q)), (28, 7, 23), C)
    elif what == "other":                                        # by the trousers
        u = W.unit(f - d * 0.5)
        person(w, p - u * 62, u, W.unit(-d - u * (-d @ u)), B, A, (2.3, 1.7), 1.6)


def anglers(w):
    K = 1.85
    for k in range(len(SPOTS)):
        d, f, s = way(k)
        c = d * (G0 - 44)                                        # in up to the knees
        person(w, c, d, f, (A, B)[k % 2], (B, A)[k % 2], (0.3, 1.7), K)
        w.part = "rod"
        hand = c + (d * 96 + f * 27 + s * 12) * K
        tip = d * (G0 + 300) + f * 96
        for i in range(7):
            bend = lambda t: hand + (tip - hand) * t - f * 38 * math.sin(math.pi * t)
            a, b = bend(i / 7), bend((i + 0.95) / 7)
            w.plate((a + b) / 2, s, b - a, (13 - i, 13 - i, np.linalg.norm(b - a)), B)
        w.part = "ring"
        for r in (52, 88, 128):                                  # the water round their legs
            n = int(r / 5)
            for j in range(n):
                b = math.tau * j / n
                q = f * math.cos(b) + s * math.sin(b)
                e = W.unit(d * G0 + q * r)
                w.plate(e * (G0 + 8), e, f * math.cos(b) - s * math.sin(b), (9, 6, math.tau * r / n * 0.72), A)


def fish(w):
    """Bent, coming out, looking."""
    w.part = "fish"
    u = FISH
    f, s = Y, np.cross(FISH, Y)
    def mid(t):
        a = 0.15 + 1.45 * t
        return u * (G0 + 90 + 285 * math.sin(a * 1.02)) + f * (300 * math.cos(a) - 90)
    n = 19
    for i in range(n):
        t = i / (n - 1)
        p, v = mid(t), W.unit(mid(t + 0.01) - mid(t - 0.01))
        o = np.cross(s, v)
        r = 88 * math.sin(math.pi * (0.10 + 0.84 * t)) ** 0.7
        m = max(7, int(math.tau * r / 38))
        for j in range(m):
            b = math.tau * (j + 0.5 * (i % 2)) / m
            q = o * math.cos(b) * 1.18 + s * math.sin(b) * 0.72
            w.plate(p + q * r, W.unit(o * math.cos(b) + s * math.sin(b) * 1.6), v, (math.tau * r / m * 0.78, 9, 25), A if (i + j) % 5 == 0 else C if abs(math.sin(b)) < 0.94 else B)
    p, v = mid(0), W.unit(mid(0.01) - mid(-0.01))
    o = np.cross(s, v)
    for z in (-1, 1):                                            # the tail, the fins and the eyes
        for i in range(5):
            w.plate(p - v * (30 + 22 * i) + o * z * (12 + 17 * i), s, W.unit(-v + o * z * 0.8), (24, 8, 31), B)
        e = mid(0.86)
        h = W.unit(mid(0.87) - mid(0.85))
        k = np.cross(s, h)
        w.plate(e + s * z * 70, s, h, (46, 12, 46), A)
        w.plate(e + s * z * 84, s, h, (22, 10, 22), B)
    for i in range(6):
        t = 0.32 + 0.075 * i
        q, h = mid(t), W.unit(mid(t + 0.01) - mid(t - 0.01))
        k = np.cross(s, h)
        k = k if k @ q > 0 else -k
        w.plate(q + k * (118 + 14 * math.sin(math.pi * i / 5)), s, W.unit(k - h * 0.4), (27, 8, 48), B)
    p, h = mid(1.0), W.unit(mid(1.0) - mid(0.99))
    k = np.cross(s, h)
    for z in (-1, 1):                                            # its mouth, open
        for i in (-1, 0, 1):
            w.plate(p + h * 26 + k * z * (24 - 4 * abs(i)) + s * i * 20, W.unit(k - h * z * 0.3), h, (18, 9, 36), B)
    w.part = "splash"
    for z, c in ((0, mid(0)),):
        g = W.unit(c)
        a, b = W.tangent_pair(g)
        for i in range(16):
            x = math.tau * i / 16
            q = a * math.cos(x) + b * math.sin(x)
            for j in range(4):
                w.plate(g * (G0 + 16 + 40 * j - 5 * j * j) + q * (92 + 21 * j), q, W.unit(g + q * 0.28 * (j + 1)), (17 - 2 * j, 8, 32), A)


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
    """The pond, with rings going out over it."""
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    anglers(w)
    lines(w)
    fish(w)
    core(w)
    land.first(w, "people", "rod", "fish", "catch", "line", "splash", "ring", "core")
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


def by(k, a, b, h, ta, th, fov=92):
    d, f, s = way(k)
    return look(d * (G0 + h) + f * a + s * b, d * (G0 + th) + f * ta, fov, d)


END = lambda k: cast(k)[-1]
SHOTS = {
    "whole": look(W.unit(FISH + Y * 0.45) * 1110, FISH * 120, 94, Y),
    "fish": look(FISH * 860 + np.cross(FISH, Y) * 300 - Y * 160, FISH * 740 - Y * 40, 94, FISH),
    "loop": by(1, 260, 420, 300, 260, 330),
    "tree": look(END(2) * 1.02 + way(2)[2] * 400 + way(2)[0] * 90, END(2) * 0.90 + way(2)[1] * 120, 94, way(2)[0]),
    "boot": look(END(4) + way(4)[2] * 260 + way(4)[1] * 160, END(4), 86, way(4)[0]),
    "hat": look(END(8) + way(8)[2] * 300 - way(8)[1] * 130, END(8) - way(8)[0] * 90, 88, way(8)[0]),
}
PARTS = {"nucleus": "Balloons", "membrane": "Itgoesonlikethat", "cytoplasm": ("Fairground", "streams"), "sky": "Readyornotthen"}
FLORA = [
    {"species": "Cattail", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Willow", "element": "Space", "count": 3, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Space", 6), ("Crane", "Time", 3), ("Firefly", "Charge", 4), ("Spoonbill", "Mass", 3))]
HIVES = []
