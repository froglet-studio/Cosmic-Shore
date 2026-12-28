"""Windmills standing in the sea in rows, each one in what the last one left.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thebackrow"
SEED = 3650
NAME = "The Back Row Gets What Is Left"
DESCRIPTION = "You cannot see wind, but this is what it does. It comes in off the sea quite straight, and the first windmill takes some of it, and what comes out behind is slower, and it is all twisted up like a corkscrew, one twist from the end of each arm. It takes a mile to sort itself out. Before it has done that, it gets to the next windmill. So the ones at the front do very well, and the ones in the back row stand there and get second-hand wind, and they have never said anything about it, and they still make enough for eleven kettles each. There is a man who goes up them with a sandwich. Fly in through the arms and down the middle of a twist, where there is hardly any wind at all."
ORIGIN = {
    "maker": "a flat sea and a steady wind",
    "today": "one arm, and one arm, and one arm",
    "needs": "eleven kettles",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.27], [0.95, -0.16, -0.27])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


SEA = 500.0
HUB = 300.0                       # how high the middle of the arms is
ARM = 128.0
ROWS = 5                          # one behind another, round the world
LANES = (-0.62, 0.0, 0.62)


def stand(i, k):
    """Where one stands: up, down the wind, and across."""
    q = math.tau * (i + (0.5 if k % 2 else 0.0)) / ROWS + 0.2
    c = at(q, 1.0, LANES[k])
    u = W.unit(c)
    f = frame(q)[1]
    return u, f, np.cross(u, f), q


def mill(w, i, k):
    u, f, s, q = stand(i, k)
    w.part = "tower"
    for h in range(7):
        g = (h + 0.5) / 7
        r = 19 - 8 * g
        for j in range(5):
            a = math.tau * j / 5
            e = f * math.cos(a) + s * math.sin(a)
            w.plate(u * (SEA + HUB * g) + e * r, e, u, (math.tau * r / 5 * 1.0, 8, HUB / 7 * 0.96), W.BLUE if h % 2 else B)
    c = u * (SEA + HUB)
    w.part = "head"
    w.plate(c + f * 18 + u * 14, u, f, (34, 32, 82), B)
    w.plate(c - f * 32 + u * 14, f, s, (30, 14, 30), C)
    w.part = "arm"
    turn = 0.7 * i + 1.1 * k
    for j in range(3):
        a = turn + math.tau * j / 3
        e = u * math.cos(a) + s * math.sin(a)
        t = s * math.cos(a) - u * math.sin(a)
        for g in range(5):
            r = 16 + (ARM - 16) * (g + 0.5) / 5
            twist = 0.9 - 0.75 * g / 4
            w.plate(c - f * 34 + u * 14 + e * r + t * (4 - 2 * g), W.unit(f * math.cos(twist) + t * math.sin(twist)), e, (30 - 4.6 * g, 8, (ARM - 16) / 5 * 0.98), C)
    return turn


def wake(w, i, k):
    """The corkscrew. It comes off the end of each arm, gets wider, and comes to pieces before it gets to the next."""
    _, _, _, q0 = stand(i, k)
    n = 47
    turn = 0.7 * i + 1.1 * k
    first = i == 0
    for j in range(3):
        P = []
        for m in range(n + 1):
            g = m / n
            q = q0 + (0.03 + 0.88 * math.tau / ROWS * g)
            u = W.unit(at(q, 1.0, LANES[k]))
            s = np.cross(u, frame(q)[1])
            r = ARM * (1.0 + 0.24 * math.sqrt(g)) + 11 * max(0, g - 0.55) * math.sin(9 * g + 2.4 * j + i) * 2
            a = turn + math.tau * j / 3 - 15.5 * g
            P.append(u * (SEA + HUB + 14) + (u * math.cos(a) + s * math.sin(a)) * r)
        w.part = "wake%d" % j
        for m, (a, b) in enumerate(zip(P, P[1:])):
            g = m / n
            if g > 0.62 and (m + j) % 4 == 0 or g > 0.82 and (m + j) % 2:
                continue
            c = (a + b) / 2
            mid_ = at(q0 + 0.03 + 0.88 * math.tau / ROWS * (g + 0.5 / n), SEA + HUB + 14, LANES[k])
            w.plate(c, W.unit(c - mid_), b - a, (24 - 9 * g, 8, np.linalg.norm(b - a) * 1.0), (A, W.BLUE, A)[j] if not first else (A, C, A)[j])


def straight(w):
    """The wind before anybody has touched it, in the lanes between."""
    w.part = "wind"
    for lat in (-0.31, 0.31):
        for z in (-1, 0, 1):
            n = 84
            for i in range(n):
                if (i + 3 * z) % 14 > 9:
                    continue
                q = math.tau * (i + 0.5) / n
                p = at(q, SEA + HUB + 20 + 34 * (z % 2), lat + 0.055 * z)
                w.plate(p, W.unit(p), frame(q)[1], (13, 7, math.tau * 800 * math.cos(lat) / n * 0.95), W.BLUE if z else A)


def sea(w):
    w.part = "sea"
    for i, d in enumerate(W.fibonacci(620)):
        d = np.asarray(d, float)
        q = math.atan2(d @ Z, d @ X)
        lat = math.asin(max(-1, min(1, d @ Y)))
        roll = 7 * math.sin(16 * q * math.cos(lat) + 3 * lat)
        w.plate(d * (SEA - 20 + roll), d, frame(q)[1], (66, 9, 56), W.BLUE if math.sin(9 * lat + 0.8 * math.sin(2 * q)) < 0.55 else B)
        if i % 37 == 5:
            w.sow(d * (SEA - 10), d, (W.BED, W.CLIMB, W.LEDGE)[i // 37 % 3])


def folk(w):
    u, f, s, q = stand(1, 1)                                      # the man with the sandwich, sitting on the top
    w.part = "people"
    person(w, u * (SEA + HUB + 31) + f * 32, u, f, A, C, (1.4, 0.3), 0.75)
    w.part = "boat"
    for i, (q, lat) in enumerate(((0.9, 0.24), (3.0, -0.28), (4.9, 0.33))):
        c = at(q, SEA - 4, lat)
        u, f = W.unit(c), frame(q)[1]
        s = np.cross(u, f)
        for z in (-1, 1):
            w.plate(c + s * z * 19 + u * 10, W.unit(s * z - u * 0.3), f, (24, 7, 70), C)
            w.plate(c + s * z * 9 + f * 48 + u * 11, W.unit(s * z + f * 0.8), W.unit(f - s * z * 0.8), (24, 7, 32), C)
        w.plate(c + u * 14, u, f, (32, 6, 78), W.BLUE)
        w.plate(c + u * 31 - f * 12, u, f, (24, 28, 26), A)
        w.part = "people"
        person(w, c + u * 18 + f * 20, u, f, B, W.BLUE, (0.3, 2.8), 0.6)
        w.part = "boat"
    w.part = "gull"
    for i in range(16):
        q = 2.4 * i
        c = at(q, SEA + 120 + 40 * math.sin(3 * i), 0.31 * (1 if i % 2 else -1) + 0.12 * math.sin(5 * i))
        u, f = W.unit(c), frame(q)[1] * -1
        s = np.cross(u, f)
        w.plate(c, u, f, (8, 8, 28), W.BLUE)
        for z in (-1, 1):
            w.plate(c + s * z * 19 + u * 7, W.unit(u - s * z * 0.5), W.unit(s * z - f * 0.3), (11, 5, 32), W.BLUE)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(6 * q) * math.cos(4 * lat) < 0.55 else (C, 0))


def build(w):
    folk(w)
    for k in range(3):
        for i in range(ROWS):
            mill(w, i, k)
    for k in range(3):
        for i in range(ROWS):
            wake(w, i, k)
    straight(w)
    sea(w)
    core(w)
    land.first(w, "people", "arm", "head", "tower", "boat", "gull", "wake0", "wake1", "wake2", "wind", "sea", "core")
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




def by(i, k, up, on, side=0.0):
    u, f, s, q = stand(i, k)
    c = at(q + on / (SEA + HUB), SEA + HUB + up, LANES[k])
    return c + np.cross(W.unit(c), frame(q + on / (SEA + HUB))[1]) * side


SHOTS = {
    "whole": look(eye(0.9, 1080, 330), Y * 0, 106, Y),
    "front": look(by(0, 1, 90, -330, 150), by(0, 1, 0, 120), 104, by(0, 1, 0, 0)),
    "inside": look(by(2, 1, 6, 90), by(2, 1, 0, 560), 108, by(2, 1, 0, 200)),
    "row": look(by(3, 0, 190, -260, -200), by(3, 1, 0, 260), 106, by(3, 1, 0, 0)),
    "arms": look(by(1, 1, -20, -230, 40), by(1, 1, 10, 40), 100, by(1, 1, 0, 0)),
    "top": look(eye(2.4, 260, 1090), Y * 100, 108, Z),
}
PARTS = {"nucleus": "Hats", "membrane": "Viaduct", "cytoplasm": ("Seabreeze", "streams"), "sky": "Moonroad"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Teasel", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Mass", 4), ("Tipula", "Space", 4), ("Yi", "Charge", 4), ("Owlfly", "Time", 4), ("Sagittarius", "Charge", 4))]
HIVES = []
