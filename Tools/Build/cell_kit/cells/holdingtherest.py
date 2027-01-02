"""A river stopped up with ten thousand logs, and the one log that is holding all of them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "holdingtherest"
SEED = 3390
NAME = "One of Them Is Holding All the Rest"
DESCRIPTION = "They cut trees all winter and leave them on the ice, and in the spring the ice goes, and all the trees go down the river together. It works very well until one of them stops. Then the one behind it stops, and after that it is a matter of how long anybody takes to notice. This has been three days. It is higher than a church and it is still coming, all the way round from behind. There is one log at the bottom that is holding all the rest. They have found it. It is the orange one. Somebody has to walk out there with a pole and give it a push, and then walk back, quickly. Go along the river to the front, and look for him."
ORIGIN = {
    "maker": "a winter of cutting, and one warm week",
    "today": "a wall of logs with one in the wrong place",
    "needs": "one push, and somewhere to run",
}
G0 = 456.0
H = W.frame([0.18, 0.95, 0.26], [0.95, -0.10, -0.29])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


THICK = 19.0


def heap(q):
    """How high the logs have got to, going back from the front at 0."""
    q = q % math.tau
    return 470 * math.exp(-(q / 0.62) ** 1.5) + 84 * math.exp(-(q / 2.4) ** 2) + 26


def bank(q):
    return 0.40 + 0.05 * math.sin(3 * q + 0.6)


def apart(p, u, L, P, U, M):
    """How far one log is from each of the others, middle line to middle line."""
    ts = np.linspace(-1, 1, 9)
    a = p + u * ts[:, None] * L / 2                               # 9 places on this one
    d = a[:, None, :] - P[None, :, :]
    s = np.clip((d * U[None]).sum(2), -M[None] / 2, M[None] / 2)
    return np.linalg.norm(d - U[None] * s[:, :, None], axis=2).min()


def pile():
    """Logs, laid one at a time, each as low as it will go."""
    rng = np.random.default_rng(3390)
    key = at(0.05, G0 + 34, 0.0)
    P, U, M = [key], [W.unit(frame(0.05)[1] * 0.75 + W.unit(key) * 0.55 + Y * 0.2)], [250.0]
    for go in range(2600):
        q = (rng.random() ** 1.9) * 5.5 + 0.02
        h = heap(q)
        t = (2 * rng.random() - 1) * (bank(q) - 0.08)
        L = 130 + 110 * rng.random()
        mess = min(1.0, 0.16 + 1.1 * math.exp(-q / 0.7))
        u0, along = W.unit(at(q, 1, t)), frame(q)[1]
        u = W.unit(along + (Y * (2 * rng.random() - 1) + u0 * 0.62 * (2 * rng.random() - 1)) * 1.5 * mess)
        AP, AU, AM = np.array(P), np.array(U), np.array(M)
        for up in np.arange(24 + 60 * mess * abs(u @ u0), h, 14.0):
            c = u0 * (G0 + up)
            low = min(np.linalg.norm(c + u * L / 2), np.linalg.norm(c - u * L / 2))
            if low < G0 + 18 or max(np.linalg.norm(c + u * L / 2), np.linalg.norm(c - u * L / 2)) > 1075:
                continue
            if apart(c, u, L, AP, AU, AM) > 2 * THICK + 4:
                P.append(c), U.append(u), M.append(L)
                break
        if len(P) >= 205:
            break
    return P, U, M


def logs(w):
    P, U, M = pile()
    for i, (c, u, L) in enumerate(zip(P, U, M)):
        x, y = W.tangent_pair(u)
        n = max(2, round(L / 62))
        w.part = "key" if i == 0 else "log"
        hue = C if i == 0 else (B, A, W.BLUE, B, W.BLUE)[i % 5]
        for g in range(n):
            for j in range(5):
                q = math.tau * (j + 0.5) / 5
                o = x * math.cos(q) + y * math.sin(q)
                w.plate(c + u * L * ((g + 0.5) / n - 0.5) + o * (THICK - 4), o, u, (22, 8, L / n * 0.98), hue if j != i % 5 else W.BLUE)
        w.part = "end"
        for z in (-1, 1):                                         # the sawn ends
            w.plate(c + u * z * (L / 2 + 3), u, x, (26, 6, 26), C)
    return P, U, M


def river(w):
    w.part = "water"
    n = 74
    for i in range(n):
        q = math.tau * (i + 0.5) / n
        for j in range(9):
            t = bank(q) * (2 * (j + 0.5) / 9 - 1)
            c = at(q, G0 + 7 + 4 * math.sin(3 * j + 1.1 * i), t)
            w.plate(c, W.unit(c), frame(q)[1], (2 * bank(q) * G0 / 9 * 0.93, 8, math.tau * G0 / n * 0.95), A if (i + 2 * j) % 4 else W.BLUE)


def trees(w):
    """The wood that it all came from, what is left of it, on both banks."""
    w.part = "tree"
    for i in range(46):
        q = math.tau * i / 46 + 0.05 * math.sin(5 * i)
        t = (bank(q) + 0.20 + 0.30 * ((i * 0.618) % 1)) * (1 if i % 2 else -1)
        p = at(q, G0, t)
        u = W.unit(p)
        a, b = W.tangent_pair(u)
        if i % 4 == 0:
            for j in range(6):
                s = math.tau * j / 6
                o = a * math.cos(s) + b * math.sin(s)
                w.plate(p + u * 12 + o * 14, o, u, (15, 6, 24), W.BLUE)
            w.plate(p + u * 27, u, a, (24, 5, 24), C)
            continue
        w.plate(p + u * 22, a, u, (12, 12, 44), W.BLUE)
        for g in range(4):
            r = 40 - 9 * g
            for j in range(5):
                s = math.tau * (j + 0.5 * (g % 2)) / 5
                o = a * math.cos(s) + b * math.sin(s)
                w.plate(p + u * (50 + 25 * g) + o * r * 0.55, W.unit(o + u * 0.55), W.unit(b * math.cos(s) - a * math.sin(s)), (33, 6, math.tau * r / 5 * 0.72), C)


def folk(w):
    w.part = "people"
    for k, (q, lat, up, arms, big) in enumerate(((-0.17, 0.05, 12, (1.5, 1.5), 1.25), (-0.42, 0.52, 2, (2.9, 2.9), 1.2), (-0.5, -0.54, 2, (0.3, 2.7), 1.2), (3.0, 0.56, 2, (0.3, 0.3), 1.2))):
        c = at(q, G0 + up, lat)
        person(w, c, W.unit(c), frame(q)[1] * (1 if q < 1 else -1), (B, A, B, A)[k], C, arms, big)
    c = at(-0.17, G0 + 12, 0.05)                                  # his pole
    u, f = W.unit(c), frame(-0.17)[1]
    w.part = "pole"
    v = W.unit(f - u * 0.35)
    for g in range(3):
        w.plate(c + u * 74 + np.cross(u, f) * 26 + v * (6 + 44 * g), u, v, (7, 7, 42), W.BLUE if g else C)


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
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0) if int((lat + 1.6) * 10 + 0.6 * math.sin(3 * q)) % 3 else (C, 0))


def build(w):
    folk(w)
    trees(w)
    logs(w)
    river(w)
    core(w)
    air.fill(w, "boat", "river", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "pole", "key", "log", "end", "tree", "water", "core")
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
    "whole": look(at(-0.75, 1140, 0.45), at(0.35, 420, 0.0), 104, Y),
    "front": look(at(-0.55, 700, 0.10), at(0.15, 640, 0.0), 104, at(-0.2, 1, 0)),
    "key": look(at(-0.38, 545, 0.16), at(0.1, 520, 0.0), 98, at(-0.2, 1, 0)),
    "top": look(at(0.9, 1010, 0.55), at(0.25, 720, 0.0), 100, at(0.5, 1, 0)),
    "back": look(at(2.6, 640, 0.12), at(1.7, 520, 0.0), 102, at(2.2, 1, 0)),
    "river": look(at(4.6, 760, -0.30), at(3.7, 500, 0.0), 102, at(4.2, 1, 0)),
}
PARTS = {"nucleus": "Firs", "membrane": "Cataract", "cytoplasm": ("Splinter", "even"), "sky": "Fjord"}
FLORA = [
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Sunflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Catfish", "Charge", 4), ("Heron", "Mass", 4), ("Cygnus", "Space", 4), ("Macrochelys", "Time", 4), ("Sturgeon", "Time", 4))]
HIVES = []
