"""You cannot get lost. That is the worst part.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "allofthem"
SEED = 3079
NAME = "One Way In, and It Goes Everywhere"
DESCRIPTION = "It looks like a maze, and it is not one. There are no wrong turns in it, because there are no turns that you can choose. There is one passage. It goes in here and comes out there, and on the way it visits every single place on the whole outside of the core, once, and never crosses itself. A person called Hilbert thought of it in bed. The walls change colour as you go, so you can tell how far you have come, which is never as far as you hoped. Somebody has been let in at the start with a sandwich. Somebody has been waiting for them at the end since the spring, and they are only one wall apart. Fly the whole of it, or go up over the walls and cheat."
ORIGIN = {
    "maker": "one line, folded in half, and in half, and in half again",
    "today": "a path here goes from one place to another and misses the rest",
    "needs": "a rule for folding, and a very patient wall",
}
G0 = 456.0
H = W.frame([0.28, 0.44, 0.85], [-0.26, 0.88, -0.40])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

N = 8
LOW, HIGH = 640.0, 830.0


def fold(n, i):
    """Where the i-th step of the folded line is, on an n by n square."""
    x = y = 0
    s = 1
    while s < n:
        rx = 1 & (i // 2)
        ry = 1 & (i ^ rx)
        if ry == 0:
            if rx == 1:
                x, y = s - 1 - x, s - 1 - y
            x, y = y, x
        x, y = x + s * rx, y + s * ry
        i //= 4
        s *= 2
    return x, y


FACES = [(Z, X, Y), (X, Y, Z), (Y, Z, X), (-Z, Y, X), (-X, Z, Y), (-Y, X, Z)]
ORDER = (0, 1, 3, 4, 2, 5)


def spot(face, x, y):
    """A direction, from a place on one side of a box. x and y run from 0 to N."""
    n, s, f = FACES[face]
    return W.unit(n + s * math.tan((x / N - 0.5) * math.pi / 2) + f * math.tan((y / N - 0.5) * math.pi / 2))


def turned(k, x, y):
    if k & 1:
        x = N - 1 - x
    if k & 2:
        y = N - 1 - y
    return (y, x) if k & 4 else (x, y)


def route():
    """One line over all six sides: each side is turned so that it starts next to where the last one stopped."""
    flat = [fold(N, i) for i in range(N * N)]
    ends = {}
    for face in range(6):
        for k in range(8):
            a, b = turned(k, *flat[0]), turned(k, *flat[-1])
            ends[face, k] = spot(face, a[0] + 0.5, a[1] + 0.5), spot(face, b[0] + 0.5, b[1] + 0.5)

    def grow(done):
        if len(done) == 6:
            return done
        for face in range(6):
            if face in [q[0] for q in done]:
                continue
            for k in range(8):
                if not done or ends[done[-1]][1] @ ends[face, k][0] > 0.965:
                    more = grow(done + [(face, k)])
                    if more:
                        return more
        return None
    path = []
    for face, k in grow([]):
        path += [(face,) + turned(k, *q) for q in flat]
    return path


PATH = route()
STEP = {q: i for i, q in enumerate(PATH)}


def walls(w):
    """A wall wherever two places touch and the line does not go from one to the other."""
    edges = {}
    for q, i in STEP.items():
        face, x, y = q
        corner = [spot(face, x + a, y + b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
        for g in range(4):
            p, r = corner[g], corner[(g + 1) % 4]
            key = tuple(sorted((tuple(np.round(p, 3) + 0.0), tuple(np.round(r, 3) + 0.0))))
            edges.setdefault(key, []).append((i, p, r))
    w.part = "wall"
    for both in edges.values():
        i, p, r = both[0]
        j = both[1][0] if len(both) > 1 else i
        if abs(i - j) == 1:
            continue
        t = min(i, j) / len(PATH)
        hue = (A, B, C, A, B, C)[int(t * 6)]
        m = W.unit(p + r)
        v = r - p
        side = W.unit(np.cross(v, m))
        for h in range(3):
            rad = LOW + (HIGH - LOW) * (h + 0.5) / 3
            w.plate(m * rad, side, v, ((HIGH - LOW) / 3 * 0.93, 10, np.linalg.norm(v) * rad * 0.93), W.BLUE if h == 1 else hue)


def posts(w):
    w.part = "post"
    seen = set()
    for face in range(6):
        for x in range(N + 1):
            for y in range(N + 1):
                d = spot(face, x, y)
                key = tuple(np.round(d, 3) + 0.0)
                if key in seen:
                    continue
                seen.add(key)
                s, f = W.tangent_pair(d)
                w.plate(d * (HIGH + 14), d, s, (21, 13, 21), W.BLUE)


def at(i):
    face, x, y = PATH[i]
    return spot(face, x + 0.5, y + 0.5)


def walkers(w):
    for i, ahead, hue, hat, arms in ((2, 1, C, B, (1.5, 0.4)), (len(PATH) - 3, -1, A, C, (0.9, 0.9)), (150, 1, B, A, (2.6, 2.6)), (260, 1, A, C, (0.3, 2.5))):
        d = at(i)
        g = at(i + ahead) - d
        g = W.unit(g - d * (g @ d))
        w.part = "people"
        c = d * (LOW + 22)
        person(w, c, d, g, hue, hat, arms, 1.0)
        w.part = "floor"
        s = np.cross(d, g)
        for z in (-1, 1):
            w.plate(c - d * 10 + s * z * 27, d, g, (50, 9, 96), W.BLUE)
    d = at(2)
    w.part = "string"                                             # a bit of string, all the way along behind
    for i in range(3, 149):
        p, q = at(i) * (LOW + 34), at(i + 1) * (LOW + 34)
        w.plate((p + q) / 2, W.unit(p), q - p, (7, 6, np.linalg.norm(q - p) * 0.9), C)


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
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    walkers(w)
    walls(w)
    posts(w)
    core(w)
    land.first(w, "people", "floor", "wall", "string", "post", "core")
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


def along(i, h=735.0):
    d = at(i)
    return look(d * h, at(i + 1) * h, 104, d)


SHOTS = {
    "whole": look(X * 640 + Y * 560 + Z * 720, X * 0, 100, Y),
    "in": along(6),
    "string": along(100, 790),
    "over": look(at(200) * 930, at(214) * 720, 98, at(200)),
    "far": along(300),
    "end": look(at(len(PATH) - 6) * 860, at(len(PATH) - 3) * 690, 94, at(len(PATH) - 6)),
}
PARTS = {"nucleus": "Masks", "membrane": "Pawprints", "cytoplasm": ("Splinter", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 5), ("Swallow", "Space", 4), ("Beetle", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
