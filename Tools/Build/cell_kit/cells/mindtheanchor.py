"""A beach where great ships are taken apart by hand, a slice at a time.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "mindtheanchor"
SEED = 3590
NAME = "Mind the Anchor"
DESCRIPTION = "This is where they go. Somebody waits for the highest tide there is, and points the ship at the beach, and goes as fast as it will go. Then they let the water out from under it. After that, some people come along with torches and cut it up, by hand, like a loaf. They start at the front. You can see all the floors, and the stairs that stop, and a bathroom. Everything gets used. The steel goes for houses, and the chairs go to a shop up the road where they have four hundred lifeboats and one piano. The last one has only its ribs left, and the children play football inside. Go in at the front of the first one and come out at the back. You could not do that when it was a ship."
ORIGIN = {
    "maker": "a high tide, and a captain who has never been told to aim for the land before",
    "today": "a ship cut like a loaf, from the front",
    "needs": "the next high tide",
}
G0 = 456.0
H = W.frame([0.26, 0.92, 0.28], [0.94, -0.18, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


# which way each ship lies on the beach, how much of it has gone, and its colour
SHIPS = ((0.15, 0.10, 0.0, B), (1.72, -0.08, 0.36, C), (3.25, 0.12, 0.55, A), (4.75, -0.10, 1.0, B))
KEEL = 548.0
LONG = 560.0
FLOORS = (40.0, 96.0, 152.0, 208.0)


def berth(k):
    q, lat, gone, hue = SHIPS[k]
    u = W.unit(at(q, 1, lat))
    o, t = frame(q)
    f = W.unit(t + Y * (0.28 if k % 2 else -0.24))
    f = W.unit(f - u * (f @ u))
    return u * KEEL, u, f, np.cross(u, f), gone, hue


def beam(x):
    """How wide the ship is there. x goes from -1 at the back to 1 at the front."""
    return 108 * (1 - max(0, x - 0.25) ** 2 / 0.60) if x > 0 else 108 * (1 - 0.32 * x ** 4)


def section(x):
    """Half of the outline, from the keel up to the rail, as places (across, up)."""
    b = max(9.0, beam(x))
    full = 1 - 0.55 * max(0, x - 0.2)
    P = []
    for i in range(8):
        g = i / 7
        if g < 0.28:
            P.append((b * full * (g / 0.28) * 0.90, 0 + 5 * g))
        else:
            h = (g - 0.28) / 0.72
            P.append((b * (full * 0.90 + (1 - full * 0.90) * h ** 0.8), 8 + (232 + 34 * max(0, x) ** 2) * h))
    return P


def hull(w, k):
    c, u, f, s, gone, hue = berth(k)
    m = 17
    cut = 1 - 2 * gone                                            # it is cut from the front
    for i in range(m):
        x = -1 + 2 * (i + 0.5) / m
        bare = gone >= 1
        off = 0.0
        if x > cut and not bare:
            if gone > 0.5 or (i % 2 == 1):
                continue
            off = 46.0 * (x - cut) / (1 - cut) + 30               # the slices have been pulled away
        S = section(x)
        L = LONG / m
        at_ = c + f * (x * LONG / 2 + off)
        for z in (-1, 1):
            for j, ((a0, h0), (a1, h1)) in enumerate(zip(S, S[1:])):
                p = at_ + s * z * (a0 + a1) / 2 + u * (h0 + h1) / 2
                d = s * z * (a1 - a0) + u * (h1 - h0)
                n = W.unit(np.cross(d, f)) * z
                if bare:
                    w.part = "rib"
                    w.plate(p, f, d, (13, 13, np.linalg.norm(d) * 1.02), hue if i % 2 else W.BLUE)
                else:
                    w.part = "hull"
                    w.plate(p, n, f, (np.linalg.norm(d) * 0.95, 9, L * 0.97), hue if j != 3 else W.BLUE)
        if bare:
            w.part = "rib"
            w.plate(at_ - u * 4, u, f, (22, 14, L * 0.98), C)
            continue
        w.part = "floor"
        for g, h in enumerate(FLOORS):
            if h > 200 and x > 0.7:
                continue
            b = np.interp(h, [y for _, y in S], [a for a, _ in S]) - 8
            hole = (i % 5 == 2 and g < 3)
            for z in (-1, 1):
                wide = b * (0.55 if hole else 0.95)
                w.plate(at_ + s * z * (b - wide / 2) + u * h, u, f, (wide, 7, L * 0.94), W.BLUE if g % 2 else (C if hue != C else B))
        if i % 4 == 0 or x + 2 / m > cut - 0.01 and x < cut:      # walls across, with a door in each
            w.part = "wall"
            for g in range(3):
                h = FLOORS[g]
                b = np.interp(h + 20, [y for _, y in S], [a for a, _ in S]) - 10
                for z in (-1, 1):
                    w.plate(at_ + s * z * (b * 0.5 + 16) + u * (h + 28), f, s, (44, 7, max(14, b - 32)), (A if hue != A else C) if g == 1 else W.BLUE)
    if gone < 1:                                                  # the house at the back, where the captain was
        w.part = "bridge"
        for h in range(4):
            a, b = 78 - 9 * h, 62 - 7 * h
            q = c - f * LONG * 0.33 + u * (262 + 36 * h)
            for z in (-1, 1):
                w.plate(q + s * z * a, s, f, (31, 8, 2 * b), W.BLUE if h % 2 else hue)
                w.plate(q + f * z * b, f, s, (31, 8, 2 * a), W.BLUE if h % 2 else hue)
            w.plate(q + u * 18, u, f, (2 * a + 20, 6, 2 * b + 14), C if hue != C else A)
        q = c - f * LONG * 0.33 + u * 440
        for j in range(8):
            a = math.tau * j / 8
            e = f * math.cos(a) + s * math.sin(a)
            for h in range(2):
                w.plate(q + e * 24 + u * 34 * h, e, u, (19, 7, 32), hue if h == 0 else (C if hue != C else B))


def anchor(w, p, u, f, s, size, hue):
    w.part = "anchor"
    for h in range(3):
        w.plate(p + u * (20 + 40 * h) * size, s, u, (15 * size, 13 * size, 38 * size), hue)
    w.plate(p + u * 112 * size, u, f, (13 * size, 13 * size, 72 * size), hue)
    for z in (-1, 1):
        for i in range(4):
            a = -math.pi / 2 + z * (0.20 + 0.36 * i)
            b = a + z * 0.36
            P0 = s * math.cos(a) * 62 + u * (62 + 62 * math.sin(a))
            P1 = s * math.cos(b) * 62 + u * (62 + 62 * math.sin(b))
            w.plate(p + (P0 + P1) / 2 * size, f, P1 - P0, (14 * size, 14 * size, np.linalg.norm(P1 - P0) * size), hue)
        w.plate(p + (s * z * 60 + u * 82) * size, W.unit(s * z + u * 0.4), u, (30 * size, 9 * size, 34 * size), hue)
    for j in range(8):
        a = math.tau * j / 8
        e = s * math.cos(a) + u * math.sin(a)
        w.plate(p + u * 142 * size + e * 15 * size, e, s * -math.sin(a) + u * math.cos(a), (8 * size, 7 * size, 12 * size), hue)


def beach(w):
    """Sand, with the tide a long way out of it on one side."""
    w.part = "beach"
    for i, d in enumerate(W.fibonacci(760)):
        d = np.asarray(d, float)
        edge = d @ Y + 0.10 * math.sin(5 * math.atan2(d @ Z, d @ X))
        if abs(edge) > 0.62:
            if math.sin(26 * abs(edge)) < -0.15:
                continue
            q = math.atan2(d @ Z, d @ X)
            w.plate(d * 512, d, frame(q)[1], (40, 9, 74), A)
            continue
        q = math.atan2(d @ Z, d @ X)
        w.plate(d * 524, d, frame(q)[1], (56, 9, 58), C if math.sin(24 * abs(edge)) > 0.72 else W.BLUE)
        if i % 29 == 3:
            w.sow(d * 531, d, (W.BED, W.CLIMB, W.LEDGE)[i // 29 % 3])


def pieces(w):
    """What has been cut off, in rows, and the people who cut it."""
    for k in (1, 2):
        c, u, f, s, gone, hue = berth(k)
        w.part = "plate"
        for i in range(15):
            p = c + f * (170 + 44 * (i % 5)) + s * (170 + 58 * (i // 5)) * (1 if k == 1 else -1)
            d = W.unit(p)
            w.plate(d * (KEEL + 5 + 6 * (i % 3)), d, f, (48, 8, 36), hue if i % 2 else W.BLUE)
    for i, (k, x, y, h, turn, arms) in enumerate(((1, 0.40, -0.7, 0, 1, (1.4, 1.4)), (1, 0.9, 1.7, 0, -1, (0.3, 0.3)), (2, -0.02, 0.4, 0, -1, (1.5, 1.5)), (3, 0.2, 0.1, 0, 1, (0.4, 2.8)), (3, -0.3, -0.3, 0, 1, (0.4, 0.4)), (3, -0.05, 0.4, 0, -1, (2.6, 2.6)), (2, -0.55, 0.2, 158, 1, (0.3, 0.3)))):
        c, u, f, s, gone, hue = berth(k)
        p = c + f * x * LONG / 2 + s * y * 108
        if h == 0:
            p = W.unit(p) * (KEEL - 12)
        else:
            p = p + u * h
        w.part = "people"
        person(w, p, W.unit(p) if h == 0 else u, f * turn, (A, C, B)[i % 3] if hue != (A, C, B)[i % 3] else W.BLUE, (C, B, A)[i % 3], arms, 0.55)
        if k < 3 and h == 0 and y < 1:                            # a torch, and what comes off it
            w.part = "spark"
            for j in range(9):
                a = 2.4 * j
                w.plate(p + f * turn * (38 + 5 * j) + u * (34 + 13 * math.sin(a)) + s * 13 * math.cos(a), u, f + s * math.sin(a) + u * math.cos(a), (5, 5, 17), C)
    c, u, f, s, _, _ = berth(3)
    p = W.unit(c + s * 20 + f * 20) * (KEEL + 12)
    w.part = "football"
    x, y = W.tangent_pair(u)
    for d in W.fibonacci(14):
        d = np.asarray(d, float)
        w.plate(p + d * 12, d, W.tangent_pair(d)[0], (10, 4, 10), W.BLUE if d[0] > 0 else A)


def anchors(w):
    c, u, f, s, _, _ = berth(0)
    p = W.unit(c + f * 330 - s * 60) * (KEEL - 8)
    anchor(w, p, W.unit(p), W.unit(np.cross(s, W.unit(p))), W.unit(s - W.unit(p) * (s @ W.unit(p))), 1.5, C)
    p = W.unit(berth(2)[0] + berth(2)[3] * 260) * (KEEL - 8)
    v = W.unit(p)
    x, y = W.tangent_pair(v)
    anchor(w, p, v, x, y, 1.1, B)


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
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(lat) > 0.75 else (W.BLUE, 0))


def build(w):
    pieces(w)
    anchors(w)
    for k in range(4):
        hull(w, k)
    beach(w)
    core(w)
    air.fill(w, "anchor", "rope", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "people", "spark", "football", "anchor", "rib", "hull", "bridge", "wall", "floor", "plate", "beach", "core")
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
    "whole": look(eye(1.0, 1120, 460), Y * 20, 106, Y),
    "ship": look(berth(0)[0] + berth(0)[2] * 520 + berth(0)[1] * 190 - berth(0)[3] * 90, berth(0)[0] + berth(0)[1] * 150, 100, berth(0)[1]),
    "sliced": look(berth(1)[0] + berth(1)[2] * 380 + berth(1)[1] * 300 + berth(1)[3] * 330, berth(1)[0] + berth(1)[1] * 120, 100, berth(1)[1]),
    "inside": look(berth(2)[0] - berth(2)[2] * 30 + berth(2)[1] * 124, berth(2)[0] - berth(2)[2] * 240 + berth(2)[1] * 118, 108, berth(2)[1]),
    "ribs": look(berth(3)[0] + berth(3)[2] * 270 + berth(3)[1] * 90, berth(3)[0] + berth(3)[1] * 80, 106, berth(3)[1]),
    "face": look(berth(2)[0] + berth(2)[2] * 330 + berth(2)[1] * 130, berth(2)[0] + berth(2)[1] * 120, 100, berth(2)[1]),
}
PARTS = {"nucleus": "Luggage", "membrane": "Onlysomuch", "cytoplasm": ("Moorings", "even"), "sky": "Mostofhim"}
FLORA = [
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Halimeda", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pagurus", "Charge", 4), ("EagleRay", "Time", 2), ("Cyanea", "Mass", 4), ("SpinyLobster", "Space", 4), ("Solaster", "Space", 4))]
HIVES = []
