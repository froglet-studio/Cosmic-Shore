"""A long train climbing a mountain in loops, so that the front goes over the top of the back.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itsowntail"
SEED = 3680
NAME = "It Goes Over Its Own Tail"
DESCRIPTION = "A train cannot climb. It can go up a very little, if it is given a long time. So when the men came to the mountain with their railway, they could not go up it and they could not go round it, and one of them drew a pig's tail on a bit of paper. The line goes round in a circle, and comes back over the top of itself, and it is one bridge higher than it was. Then it does that again. If the train is a long one, the driver can look straight down out of the window and see the guard, who is still going the other way, and has not started yet. They wave. It is the only place in the world where they ever meet. Take the line up, three times round, and then three times round to come down."
ORIGIN = {
    "maker": "a mountain, and a train that cannot climb",
    "today": "a circle that comes back over the top of itself",
    "needs": "a pig, who does not know anything about it",
}
G0 = 456.0
H = W.frame([0.20, 0.94, 0.28], [0.95, -0.14, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


LOOPS = 6
WIDE = 190.0


def line(s):
    """Where the line is. s goes from 0 to 1 all the way round the world: three loops up and three down."""
    a = math.tau * LOOPS * s
    climb = 1 - abs(2 * s - 1)
    r = 575 + 430 * climb
    along = math.tau * s + WIDE * 1.12 / (0.62 * r + 270) * math.sin(a)
    lat = WIDE / (0.62 * r + 270) * (1 - math.cos(a) * 1.0) - 0.22
    return at(along, r, lat)


def even(n):
    P = np.stack([line(s) for s in np.linspace(0, 1, 6001)])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    e = np.linspace(0, d[-1], n, endpoint=False)
    Q = np.stack([np.interp(e, d, P[:, i]) for i in range(3)], 1)
    T = np.roll(Q, -1, 0) - np.roll(Q, 1, 0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    U = Q / np.linalg.norm(Q, axis=1)[:, None]
    U = U - T * (U * T).sum(1)[:, None]
    U /= np.linalg.norm(U, axis=1)[:, None]
    return Q, T, U, d[-1]


def track(w):
    n = 236
    Q, T, U, L = even(n)
    for i in range(n):
        p, f, u = Q[i], T[i], U[i]
        s = np.cross(u, f)
        w.part = "bed"
        w.plate(p - u * 13, u, f, (56, 13, L / n * 1.0), C)
        w.part = "rail"
        for z in (-1, 1):
            w.plate(p + s * z * 15 + u * 1, u, f, (7, 9, L / n * 1.0), W.BLUE)
        r = np.linalg.norm(p)
        w.part = "leg"
        if i % 5 == 2:                                            # legs, down to the ground, or to nothing if there is line underneath
            o = p / r
            under = Q - o * (Q @ o)[:, None]
            low = [np.linalg.norm(Q[j]) for j in range(n) if Q[j] @ o > 0 and np.linalg.norm(under[j]) < 66 and np.linalg.norm(Q[j]) < r - 40]
            foot = max(low) + 74 if low else GROUND(o) - 6
            if not low:
                m = max(1, round((r - 24 - foot) / 62))
                for h in range(m):
                    w.plate(o * (foot + (r - 24 - foot) * (h + 0.5) / m), f, o, (26, 20, (r - 24 - foot) / m * 0.97), W.BLUE if h % 2 else B)
        if i % 23 == 7:
            w.sow(p + s * 44 - u * 6, u, (W.BED, W.CLIMB, W.LEDGE)[i // 23 % 3])


def GROUND(d):
    """The mountain. It is high on the side where the line is high."""
    q = math.atan2(d @ Z, d @ X) % math.tau
    lat = math.asin(max(-1, min(1, d @ Y)))
    climb = 1 - abs(q / math.pi - 1)
    return 462 + 350 * climb ** 1.1 * math.exp(-(lat / 0.62) ** 2) + 16 * math.sin(6 * d[0] + 5 * d[2]) * math.cos(4 * lat)


def mountain(w):
    w.part = "rock"
    for i, d in enumerate(W.fibonacci(760)):
        d = np.asarray(d, float)
        r = GROUND(d)
        x, y = W.tangent_pair(d)
        g = np.array([(GROUND(W.unit(d + v * 0.03)) - GROUND(W.unit(d - v * 0.03))) / (0.06 * r) for v in (x, y)])
        n = W.unit(d - x * g[0] - y * g[1])
        w.plate(d * r, n, x, (0.112 * r, 12, 0.112 * r), W.BLUE if r > 700 else A if int(r / 46) % 2 else W.BLUE)
    w.part = "tree"
    for i, d in enumerate(W.fibonacci(118)):
        d = np.asarray(d, float)
        r = GROUND(d)
        if r > 690 or i % 4 == 0:
            continue
        x, y = W.tangent_pair(d)
        x, y = W.tangent_pair(W.unit(d))
        for j in range(3):                                        # three boards, leaning on each other
            a = math.tau * j / 3 + i
            e = x * math.cos(a) + y * math.sin(a)
            u = W.unit(d - e * 0.30)
            w.plate(d * (r + 46) + e * 17, W.unit(np.cross(np.cross(d, e), u)), u, (20, 7, 66), A)


def train(w):
    """So long that the front of it is over the back of it."""
    n = 1200
    Q, T, U, L = even(n)
    gap = 56.0
    cars = 27
    head_ = int(0.452 * n)
    for c in range(cars):
        i = int(head_ - c * gap / L * n) % n
        p, f, u = Q[i] + U[i] * 10, T[i], U[i]
        s = np.cross(u, f)
        w.part = "train"
        if c == 0:
            for j in range(6):                                    # the engine, with a round front and a funnel
                a = math.tau * j / 6
                e = s * math.cos(a) + u * math.sin(a)
                w.plate(p + u * 31 + f * 8 + e * 14, e, f, (15, 7, 44), A)
            w.plate(p + u * 34 - f * 21, u, f, (36, 44, 17), A)
            w.plate(p + u * 60 - f * 21, u, f, (44, 6, 25), B)
            w.plate(p + u * 58 + f * 21, f, u, (12, 12, 24), B)
            w.plate(p + u * 72 + f * 21, u, f, (20, 9, 20), C)
            w.part = "smoke"
            for j in range(13):
                g = j / 12
                k = Q[(i - int((6 + 15 * j) / L * n)) % n]
                w.plate(k + u * (92 + 74 * g + 9 * math.sin(2 * j)) + s * 14 * math.sin(1.4 * j), W.unit(u + s * math.sin(j)), f, (22 + 26 * g, 13, 22 + 22 * g), W.BLUE)
            continue
        hue = B if c < cars - 1 else A
        for z in (-1, 1):
            w.plate(p + s * z * 20 + u * 28, s, f, (33, 7, 49), hue)
        w.plate(p + u * 47, u, f, (46, 7, 51), W.BLUE if c < cars - 1 else B)
        w.plate(p + u * 10, u, f, (36, 7, 50), W.BLUE)
    for c, z in ((0, 1), (cars - 1, -1)):                         # the driver, and the guard
        i = int(head_ - c * gap / L * n) % n
        p, f, u = Q[i], T[i], U[i]
        s = np.cross(u, f)
        w.part = "people"
        person(w, p + u * (52 if c else 30) - f * (0 if c else 24) + s * z * 4, u, s * z, B, C, (2.8, 0.3), 0.6)


def town(w):
    w.part = "hall"
    for q, lat in ((0.0, 0.02), (0.28, -0.42), (-0.32, 0.30)):
        d = W.unit(at(q, 1, lat))
        f = frame(q)[1]
        f = W.unit(f - d * (f @ d))
        s = np.cross(d, f)
        c = d * (GROUND(d) + 4)
        for z in (-1, 1):
            for j in (-1, 1):
                w.plate(c + s * z * 27 + f * j * 25 + d * 24, s, f, (46, 8, 48), C)
            w.plate(c + f * z * 51 + d * 24, f, s, (46, 8, 48), W.BLUE)
            w.plate(c + s * z * 16 + d * 60, W.unit(d + s * z * 0.9), f, (45, 8, 112), B)
    d = W.unit(at(0.62, 1, -0.05))                                # the pig
    f = frame(0.62)[1]
    s = np.cross(d, f)
    c = d * GROUND(d)
    w.part = "pig"
    w.plate(c + d * 33, d, f, (34, 32, 56), C)
    w.plate(c + d * 38 + f * 36, f, s, (26, 20, 28), C)
    w.plate(c + d * 34 + f * 48, f, s, (12, 8, 15), B)
    for x in (-1, 1):
        w.plate(c + d * 55 + f * 34 + s * x * 9, f, d, (9, 5, 13), B)
        for y in (-1, 1):
            w.plate(c + f * x * 19 + s * y * 11 + d * 9, s, d, (9, 9, 18), C)
    for j in range(9):
        a = 1.4 * j
        w.plate(c + d * (42 + 8 * math.sin(a)) + s * 8 * math.cos(a) - f * (30 + 3.6 * j), W.unit(d * math.sin(a) + s * math.cos(a)), W.unit(d * math.cos(a) - s * math.sin(a) - f * 0.4), (5, 5, 11), B)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int((lat + 1.6) * 10) % 4 else (B, 0))


def build(w):
    train(w)
    town(w)
    track(w)
    mountain(w)
    core(w)
    air.fill(w, "lamp", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="post")
    land.first(w, "people", "train", "smoke", "pig", "hall", "rail", "bed", "leg", "tree", "rock", "core")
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




def by(s, up, side=0.0):
    p, q = line(s % 1), line((s + 0.002) % 1)
    u = W.unit(p)
    return p + u * up + np.cross(u, W.unit(q - p)) * side


SHOTS = {
    "whole": look(eye(2.3, 1000, 520), eye(3.14, 420, 0), 108, Y),
    "train": look(by(0.42, 300, 330), by(0.42, 0), 104, by(0.42, 0)),
    "line": look(by(0.18, 70), by(0.23, 25), 106, by(0.2, 0)),
    "under": look(by(0.25, 60, 170), by(0.33, 20), 106, by(0.3, 0)),
    "cab": look(by(0.47, 130, 150), by(0.43, 10), 104, by(0.45, 0)),
    "down": look(by(0.70, 260, -120), by(0.76, 0), 104, by(0.72, 0)),
}
PARTS = {"nucleus": "Peaks", "membrane": "Bigcoaster", "cytoplasm": ("Fare", "even"), "sky": "Longviaduct"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rosette", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Badger", "Charge", 4), ("Weta", "Space", 4), ("Llama", "Mass", 2), ("Diplodocus", "Charge", 2))]
HIVES = []
