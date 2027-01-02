"""Giant stone figures on a green island, some standing in rows, some half way out of the rock, and one being walked along on ropes.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theywalked"
SEED = 3917
NAME = "They Walked, If You Must Know"
DESCRIPTION = "Everybody wants to know how they moved them. They are as heavy as twenty elephants, and the hill where they were cut is right over there, and there was not a tree, or a wheel, or a cow. Rollers, said one professor. Sledges, said another. Somebody said something about space. So at last they asked, and an old lady on the island said that they had walked. She said it as if it was rather a silly question. And nobody wrote it down for years, until somebody tried it. You tie three ropes round its head. You pull on the left, and it leans, and it takes a step. Then you pull on the right. Along it comes, down the road, rocking a bit, like your uncle. Some of them fell over, and they are still there. They were all looking the wrong way for the sea on purpose."
ORIGIN = {
    "maker": "a hill made of soft stone, and a lot of cousins",
    "today": "a crowd with its back to the sea",
    "needs": "three ropes",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.27], [0.95, -0.30, 0.08])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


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


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def edge(d):
    q = math.atan2(d @ Z, d @ X)
    return float(d @ Y) + 0.42 + 0.10 * math.sin(3 * q + 1) + 0.05 * math.sin(5 * q)


HILL = W.unit(Y * 0.86 + X * 0.51)


def rise(d):
    s = edge(d)
    if s < 0:
        return 464 + 5 * math.sin(22 * s)
    r = 472 + 26 * smooth(0, 0.25, s)
    a = math.acos(max(-1, min(1, d @ HILL)))
    r += 118 * smooth(0.52, 0.20, a) - 92 * smooth(0.21, 0.05, a) if a < 0.52 else 0
    return r


def island(w):
    def paint(d, i, h):
        s = edge(d)
        if s < 0:
            return ("sea", W.BLUE if math.sin(22 * s) < 0.4 else A, False, 0)
        a = math.acos(max(-1, min(1, d @ HILL)))
        if a < 0.23:
            return ("crater", C, False, 0)
        if a < 0.42:
            return ("hill", B if h % 2 else W.BLUE, False, 0)
        return ("grass", A if math.sin(5 * (d @ X) + 4 * (d @ Z)) > 0.1 else W.BLUE, (i + 2 * h) % 5 == 0, 0)
    ground(w, rise, 36, paint)


def figure(w, c, u, f, K, hat=False, deep=0.0, hue=B):
    """All chin. deep is how much of it is still in the ground."""
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    c = c - u * deep * K
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.part = "figure"
    for z, hw, hd in ((22, 33, 21), (62, 36, 22), (98, 31, 19)):
        if z < deep - 10:
            continue
        for g in (-1, 1):
            w.plate(P(0, g * hd, z), f, u, (hw * 1.9 * K, 8 * K, 38 * K), hue)
            w.plate(P(g * hw, 0, z), s, u, (hd * 1.7 * K, 8 * K, 38 * K), hue)
    for g in (-1, 1):                                             # arms, very straight, as if for a photograph
        w.part = "arm"
        w.plate(P(g * 42, 3, 66), s, u, (15 * K, 9 * K, 84 * K), W.BLUE)
        w.plate(P(g * 15, 28, 22), f, s, (10 * K, 7 * K, 24 * K), W.BLUE)
    w.part = "figure"
    w.plate(P(0, 7, 124), W.unit(f - u * 0.35), s, (19 * K, 24 * K, 52 * K), hue)                     # the chin
    for z, hw in ((146, 26), (184, 25)):
        w.plate(P(0, 17, z), f, u, (hw * 1.85 * K, 7 * K, 36 * K), W.BLUE if z == 184 and False else hue)
        w.plate(P(0, -15, z), f, u, (hw * 1.85 * K, 7 * K, 36 * K), hue)
        for g in (-1, 1):
            w.plate(P(g * hw, 1, z), s, u, (27 * K, 7 * K, 36 * K), hue)
    w.part = "face"
    w.plate(P(0, 27, 193), W.unit(f + u * 0.35), s, (17 * K, 17 * K, 58 * K), W.BLUE)
    w.plate(P(0, 28, 166), W.unit(f + u * 0.30), u, (14 * K, 17 * K, 42 * K), W.BLUE)
    w.plate(P(0, 24, 136), f, s, (8 * K, 9 * K, 30 * K), W.BLUE)
    for g in (-1, 1):
        w.plate(P(g * 16, 22, 179), f, s, (9 * K, 5 * K, 17 * K), C)
        w.plate(P(g * 32, -1, 166), s, u, (13 * K, 7 * K, 58 * K), W.BLUE)
    w.part = "figure"
    w.plate(P(0, 1, 206), u, s, (36 * K, 8 * K, 50 * K), hue)
    if hat:
        w.part = "hat"
        for h, r in ((222, 29), (244, 27)):
            for j in range(8):
                a = math.tau * (j + 0.5) / 8
                e = s * math.cos(a) + f * math.sin(a)
                w.plate(P(0, 0, h) + e * r * K, e, np.cross(u, e), (22 * K, 7 * K, math.tau * r / 8 * K * 0.98), C)
        w.plate(P(0, 0, 257), u, s, (38 * K, 8 * K, 38 * K), C)


ROWS = [(0.55, 6), (2.35, 7), (4.2, 6), (5.4, 4)]


def shoreline(q):
    """The latitude where the grass stops."""
    s = -0.42 - 0.10 * math.sin(3 * q + 1) - 0.05 * math.sin(5 * q)
    return math.asin(max(-0.95, min(0.95, s)))


def rows(w):
    for r, (q0, n) in enumerate(ROWS):
        for i in range(n):
            q = q0 + 0.205 * (i - (n - 1) / 2)
            d = dirn(q, shoreline(q) + 0.30)
            f = W.unit(Y - d * (Y @ d))
            top = rise(d) + 30
            K = 0.92 + 0.16 * math.sin(2.2 * i + r)
            figure(w, d * top, d, f, K, hat=(i + r) % 3 != 1)
            s = np.cross(d, f)
            w.part = "platform"
            for z in (-1, 1):
                w.plate(d * (top - 15) + f * z * 34, f, s, (34, 11, 0.205 * 480 * 0.86), C if z > 0 else W.BLUE)
            w.plate(d * (top - 4), d, s, (74, 8, 0.205 * 480 * 0.86), W.BLUE)


def quarry(w):
    """Some of them are not finished. Nobody has said why everybody stopped."""
    x, y = W.tangent_pair(HILL)
    for i in range(11):
        a = math.tau * i / 11
        d = W.unit(HILL + (x * math.cos(a) + y * math.sin(a)) * math.tan(0.36 + 0.07 * (i % 2)))
        o = W.unit(d - HILL * (d @ HILL))
        tilt = 0.20 * math.sin(3 * i)
        u = W.unit(d + W.unit(np.cross(d, o)) * tilt)
        figure(w, d * (rise(d) + 4), u, o, 0.86 + 0.2 * (i % 3), deep=84, hue=B)
    for i in range(4):
        a = math.tau * i / 4 + 0.5
        o = x * math.cos(a) + y * math.sin(a)
        figure(w, HILL * (rise(HILL) + 26) + o * 6, W.unit(o + HILL * 0.12), HILL, 0.50, hue=W.BLUE)


def walking(w):
    """Left. Right. Left. Mind your foot, Tane."""
    for n, (q, t) in enumerate(((1.55, 0.02), (4.85, 0.18))):
        d = dirn(q, t)
        f = W.unit(W.unit(np.cross(Y, d)) * (1 if n else -1) - Y * 0.25)
        f = W.unit(f - d * (f @ d))
        s = np.cross(d, f)
        lean = 0.17 if n else -0.17
        u = W.unit(d + s * lean)
        K = 1.75
        c = d * (rise(d) + 12)
        figure(w, c, u, f, K, hue=B)
        head = c + u * 196 * K
        for a in (-1.15, 1.15, math.pi):
            e = f * math.cos(a) + s * math.sin(a)
            g = W.unit(d + e * 0.78)
            foot = g * (rise(g) + 50)
            w.part = "rope"
            m = 7
            for i in range(m):
                w.plate(head + (foot - head) * (i + 0.7) / (m + 0.4), np.cross(d, e), W.unit(foot - head), (7, 7, np.linalg.norm(foot - head) / m * 0.94), C)
            for i in range(5):
                g = W.unit(d + e * (0.70 + 0.075 * i))
                w.part = "people"
                person(w, g * (rise(g) + 8) + np.cross(d, e) * 13 * (-1) ** i, g, -e, (A, C)[(i + n) % 2], (C, B, A)[i % 3], (1.5, 1.7), 0.92)


def fallen(w):
    for i, (q, t) in enumerate(((0.2, 0.25), (3.2, 0.05), (3.5, 0.42), (5.9, 0.12), (2.6, 0.55))):
        d = dirn(q, t)
        x, y = W.tangent_pair(d)
        v = W.unit(x * math.cos(2 * i) + y * math.sin(2 * i))
        figure(w, d * (rise(d) + 26) - v * 90, W.unit(v + d * 0.04), d if i % 2 else -d, 0.95, hue=B)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    walking(w)
    quarry(w)
    rows(w)
    fallen(w)
    island(w)
    core(w)
    air.fill(w, "gulls", "rope", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="hat")
    land.first(w, "people", "hill", "crater", "face", "hat", "rope", "arm", "figure", "platform", "grass", "sea", "core")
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
    "whole": look(eye(0.9, 960, 300), Y * 30, 106, Y),
    "walk": look(dirn(1.02, 0.06) * 860, dirn(1.55, 0.05) * 690, 98, dirn(1.3, 0.05)),
    "row": look(dirn(ROWS[1][0] + 0.55, shoreline(ROWS[1][0]) + 0.62) * 640, dirn(ROWS[1][0], shoreline(ROWS[1][0]) + 0.30) * 640, 98, dirn(ROWS[1][0], shoreline(ROWS[1][0]) + 0.4)),
    "backs": look(dirn(ROWS[2][0] - 0.1, shoreline(ROWS[2][0]) - 0.05) * 720, dirn(ROWS[2][0], shoreline(ROWS[2][0]) + 0.34) * 640, 100, dirn(ROWS[2][0], shoreline(ROWS[2][0]) + 0.1)),
    "quarry": look(HILL * 900 + W.tangent_pair(HILL)[0] * 420, HILL * 600, 98, HILL),
    "far": look(eye(4.4, 920, 420), Y * 20, 106, Y),
}
PARTS = {"nucleus": "Palms", "membrane": "Shipyard", "cytoplasm": ("Tropical", "streams"), "sky": "Moonrise"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "MossCampion", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("EagleRay", "Space", 2), ("BlanketOctopus", "Mass", 4), ("Haliclystus", "Charge", 4), ("Delphinapterus", "Time", 2), ("Harlequin", "Mass", 4))]
HIVES = []
