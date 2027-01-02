"""Orange gates, one behind another, so close that they make a tunnel.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "somebodygave"
SEED = 3450
NAME = "Somebody Gave Every One of Them"
DESCRIPTION = "Each of the gates was given by somebody who had a wish, and then had it come true, and came back to say thank you. There are two posts and two bars, and it is orange, and it is just a bit wider than a person with an umbrella. The next one was put up right behind it, and then there was a queue. By now they go up and over the hill and down the other side and round, and you walk along inside, and it is all stripes. On the way up you see nothing but orange. On the way down you see that every post has the name of somebody written down the back of it. There are foxes. They are only stone, but they do seem to have moved."
ORIGIN = {
    "maker": "one wish, and somebody who came back",
    "today": "gates all the way round, and a queue to give the next",
    "needs": "somebody with something to be thankful for",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.27], [0.95, -0.15, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


def road(k, s):
    """Three ways over the hill. s goes from 0 to 1 once round, and each comes back to where it began."""
    q = math.tau * s
    if k == 0:
        return at(q, 560 + 150 * math.sin(1.5 * q) ** 2, 0.42 * math.sin(2 * q))
    if k == 1:
        return at(q + 0.4, 770 + 90 * math.cos(3 * q), 0.55 * math.cos(q) + 0.24 * math.sin(3 * q) - 0.1)
    return at(-q + 1.0, 960 + 34 * math.sin(4 * q), -0.62 * math.cos(q + 0.5))


def line(k, gap):
    """Even places along a way, with the way on and the way up."""
    P = np.stack([road(k, s) for s in np.linspace(0, 1, 2401)])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = round(d[-1] / gap)
    e = np.linspace(0, d[-1], n, endpoint=False)
    Q = np.stack([np.interp(e, d, P[:, i]) for i in range(3)], 1)
    T = np.roll(Q, -1, 0) - np.roll(Q, 1, 0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    U = Q / np.linalg.norm(Q, axis=1)[:, None]
    U = U - T * (U * T).sum(1)[:, None]
    U /= np.linalg.norm(U, axis=1)[:, None]
    return Q, T, U


def gates(w):
    for k in range(3):
        Q, T, U = line(k, (44, 47, 50)[k])
        wide, tall = (62, 66, 58)[k], (128, 134, 118)[k]
        for i, (p, f, u) in enumerate(zip(Q, T, U)):
            s = np.cross(u, f)
            if (i + 17 * k) % 68 < 7:                             # here and there a gate has not been given yet
                if (i + 17 * k) % 68 in (1, 5):
                    w.part = "lamp"
                    for z in (-1, 1):
                        w.plate(p + s * z * wide + u * 22, u, f, (17, 40, 17), W.BLUE)
                        w.plate(p + s * z * wide + u * 53, u, f, (27, 20, 27), A)
                        w.plate(p + s * z * wide + u * 68, u, f, (38, 8, 38), B)
                continue
            w.part = "gate%d" % k
            for z in (-1, 1):
                w.plate(p + s * z * wide + u * 9, s, u, (17, 17, 18), B)
                w.plate(p + s * z * wide + u * (18 + (tall - 26) / 2), s, u, (13, 13, tall - 28), C)
            w.plate(p + u * (tall - 22), u, s, (12, 9, 2 * wide - 14), C)
            for z in (-1, 1):
                w.plate(p + s * z * wide * 0.62 + u * (tall + 2 + 2), W.unit(u - s * z * 0.10), s, (16, 13, wide * 1.24), B)
        w.part = "path"
        n = len(Q)
        for i in range(n):
            a, b = Q[i], Q[(i + 1) % n]
            w.plate((a + b) / 2 - U[i] * 6, U[i], b - a, (2 * wide - 26, 8, np.linalg.norm(b - a) * 0.96), W.BLUE if i % 4 else A)


def fox(w, c, u, f, hue):
    """A stone fox, sitting up very straight, with something in its mouth."""
    s = np.cross(u, f)
    w.part = "fox"
    w.plate(c + u * 9, u, f, (54, 18, 66), W.BLUE)
    w.plate(c + u * 40 - f * 8, W.unit(f + u * 0.4), W.unit(u - f * 0.4), (32, 28, 48), hue)
    w.plate(c + u * 36 + f * 17, f, u, (24, 10, 36), hue)
    w.plate(c + u * 77 + f * 7, u, f, (27, 24, 34), hue)
    w.plate(c + u * 73 + f * 31, u, f, (11, 11, 16), C)
    for z in (-1, 1):
        w.plate(c + u * 98 + s * z * 9 + f * 1, f, u, (9, 6, 19), hue)
    for g in range(4):
        w.plate(c - f * (34 + 5 * math.sin(g)) + u * (26 + 21 * g), f, u, (17 + 4 * (g == 2) - 5 * (g == 3), 13, 20), hue if g < 3 else W.BLUE)


def cast(w):
    for i in range(8):
        q, lat = 0.5 + math.tau * i / 8, 0.55 * (1 if i % 2 else -1)
        c = at(q, G0 + 1, lat)
        fox(w, c, W.unit(c), frame(q)[1] * (1 if i % 4 < 2 else -1), (A, B)[i // 2 % 2])
    w.part = "people"
    for j, (k, f, arms) in enumerate(((0, 0.12, (0.3, 0.3)), (0, 0.61, (0.3, 2.4)), (1, 0.33, (1.4, 1.4)), (2, 0.71, (0.3, 0.3)))):
        Q, T, U = line(k, 40)
        i = int(f * len(Q))
        person(w, Q[i] + U[i] * 1, U[i], T[i] * (1 if j % 2 else -1), (A, B, A, B)[j], (B, A, B, A)[j], arms, 0.85)
    w.part = "tree"                                               # the wood on the hill
    for i, d in enumerate(W.fibonacci(70)):
        d = np.asarray(d, float)
        lat = math.asin(max(-1, min(1, d @ Y)))
        if abs(lat) < 0.62 or i % 7 == 3:
            continue
        x, y = W.tangent_pair(d)
        w.plate(d * (G0 + 20), x, d, (11, 11, 40), W.BLUE)
        for g in range(3):
            n = 5
            r = 34 - 9 * g
            for j in range(n):
                s = math.tau * (j + 0.5 * (g % 2)) / n
                e = x * math.cos(s) + y * math.sin(s)
                w.plate(d * (G0 + 48 + 24 * g) + e * r * 0.6, W.unit(e + d * 0.6), y * math.cos(s) - x * math.sin(s), (30, 6, math.tau * r / n * 0.72), A)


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
    ball(w, 32, 12, lambda lat, q: (A, 0) if math.sin(5 * lat + 1.8 * math.sin(3 * q)) > 0.45 else (W.BLUE, 0))


def build(w):
    cast(w)
    gates(w)
    core(w)
    land.first(w, "people", "fox", "lamp", "gate0", "gate1", "gate2", "path", "tree", "core")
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




def walk(k, s, up=62.0):
    """Somewhere on one of the ways, at the height of somebody's head."""
    p = road(k, s % 1)
    return p + W.unit(p) * up


SHOTS = {
    "whole": look(eye(0.5, 1040, 520), Y * 0, 108, Y),
    "inside": look(walk(0, 0.30), walk(0, 0.335), 104, road(0, 0.31)),
    "hill": look(at(1.6, 760, 0.5), at(2.3, 640, 0.1), 104, at(2.0, 1, 0)),
    "over": look(walk(1, 0.55, 260), walk(1, 0.64), 102, road(1, 0.6)),
    "high": look(walk(2, 0.20), walk(2, 0.23), 104, road(2, 0.21)),
    "foxes": look(at(0.15, 640, -0.85), at(0.5, 490, -0.55), 96, at(0.5, 1, -0.5)),
}
PARTS = {"nucleus": "Books", "membrane": "Prisonbreak", "cytoplasm": ("Petal", "even"), "sky": "Lanterns"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Charge", 4), ("Rootvole", "Time", 3), ("Hobby", "Time", 3), ("Kestrel", "Charge", 2), ("Squirrel", "Space", 2))]
HIVES = []
