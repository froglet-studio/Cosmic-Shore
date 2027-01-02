"""A frozen lake with a whole village of tiny huts on it, each one round a hole, with a stove, a chair and a line going down.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "notforthefish"
SEED = 3927
NAME = "They Are Not Really There for the Fish"
DESCRIPTION = "As soon as the ice is thick enough to hold a car, out comes a town. It has got streets, and the streets have got names. Every house is one room, and in every room there is a stove, and a chair, and a man, and a hole. There is a string going down the hole. It is very quiet. He has got a flask. If you ask him what he is doing he says fishing, and he has said that every winter since he was a boy, and nobody has ever seen a fish. Mrs Olsen has got curtains. There is a church, on skis. Underneath, it is all dark green with a hundred round lights in the roof, and a very old pike is going along from one to the next, looking up at the boots. Then one day in March somebody hears a noise like a door, and they all go home, rather fast, with their houses."
ORIGIN = {
    "maker": "a cold week",
    "today": "a town with no upstairs, only a downstairs",
    "needs": "a flask",
}
G0 = 456.0
H = W.frame([-0.12, 0.97, 0.21], [0.96, 0.17, 0.21])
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


ICE = 735.0
HOLES = [W.unit(X * v[0] + Y * v[1] + Z * v[2]) for v in W.fibonacci(38)]


def ice(w):
    """It is thick enough to hold a car. The holes are where the houses are."""
    rows = 24
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * ICE / 96))
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            d = dirn(q, t)
            if any(d @ p > math.cos(112 / ICE) for p in HOLES):
                continue
            street = abs(math.sin(2 * q)) < 0.22 or abs(d @ Y) < 0.05
            w.part = "street" if street else "ice"
            w.plate(d * ICE, d, frame(q)[1], (math.pi * ICE / rows * 0.94, 12, math.tau * ICE * math.cos(t) / n * 0.95), C if street else W.BLUE)
            if (i * 3 + h * 5) % 23 == 0:
                w.sow(d * (ICE + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])
            elif (i * 3 + h * 5) % 23 == 9:
                w.sow(d * (ICE - 9), -d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def huts(w):
    for k, u in enumerate(HOLES):
        x, y = W.tangent_pair(u)
        a = 1.1 * k
        f = x * math.cos(a) + y * math.sin(a)
        s = np.cross(u, f)
        g = ICE + 15
        n = 10
        for j in range(n):                                        # the hole. mind your foot
            b = math.tau * j / n
            e = f * math.cos(b) + s * math.sin(b)
            w.part = "rim"
            w.plate(u * ICE + e * 80, u, np.cross(u, e), (46, 15, math.tau * 66 / n * 0.96), A)
        hue = (A, C, B)[k % 3]
        church = k == 6
        H = 78 if not church else 120
        for z in (-1, 1):
            w.part = "hut"
            for h in range(2 if not church else 3):
                m = 2 if not church else 3
                w.plate(u * (g + H * (h + 0.5) / m) + s * z * 50, s, f, (H / m * 0.94, 8, 126), hue if h == 0 else W.BLUE)
            w.plate(u * (g + H / 2) - f * z * 64 + s * (0 if z > 0 else 29), f, s, (H * 0.96, 8, 92 if z > 0 else 34), hue)
            w.part = "roof"
            w.plate(u * (g + H + 21) + s * z * 27, W.unit(s * z * 0.8 + u), f, (72, 8, 140), (C, B, A)[k % 3])
            w.part = "ski"
            w.plate(u * (g - 1) + s * z * 52 + f * 0, u, f, (12, 5, 158), W.BLUE)
        w.part = "chimney"
        for h in range(3):
            w.plate(u * (g + H + 40 + 21 * h) + f * 38 + s * 30 + f * 8 * h * h * (h > 1), f, u, (13 + 6 * (h > 0) * h, 13, 18), C if h == 0 else W.BLUE)
        if church:
            for h in range(4):
                w.part = "roof"
                w.plate(u * (g + H + 58 + 34 * h) - f * 45, f, u, (32 - 8 * h, 32 - 8 * h, 33), B)
        w.part = "people"                                         # he has got a flask
        person(w, u * (g + 2) - f * 40, u, f, (C, A, C)[k % 3], (B, C, A)[k % 3], (1.35, 1.5), 0.78)
        deep = 90 + 70 * ((k * 0.381966) % 1)
        w.part = "line"
        for h in range(4):
            w.plate(u * (g + 40 - (deep + 40) * (h + 0.5) / 4) - f * 6, f, u, (4, 4, (deep + 40) / 4 * 0.92), W.BLUE)
        w.part = "hook"
        w.plate(u * (g - deep - 9) - f * 6, s, W.unit(f + u * 0.4), (10, 9, 20), C)
        if k % 6 == 2:
            fish(w, u * (g - deep - 24) + f * 26, W.unit(-f + u * 0.5), u, 0.55, B)


def fish(w, c, f, u, K, hue, stripe=False):
    f = W.unit(f)
    s = W.unit(np.cross(u, f))
    u = np.cross(f, s)
    w.part = "fish"
    sec = ((74, 7), (48, 15), (20, 20), (-10, 21), (-40, 17), (-68, 10))
    for q, (x, r) in enumerate(sec):
        for j in range(6):
            a = math.tau * (j + 0.5) / 6
            e = s * math.cos(a) * 0.7 + u * math.sin(a)
            n = W.unit(s * math.cos(a) + u * math.sin(a) * 0.7)
            w.plate(c + (f * x + e * r + s * 5 * math.sin(0.05 * x)) * K, n, f, (r * 1.0 * K, 5 * K, 29 * K), (W.BLUE if stripe and q % 2 else hue) if j not in (3, 4) else W.BLUE)
    for z in (-1, 1):
        w.plate(c + (-f * 98 + u * z * 16) * K, s, W.unit(-f + u * z * 0.8), (22 * K, 4 * K, 42 * K), hue)
        w.plate(c + (-f * 50 + u * z * 28) * K, s, W.unit(u * z - f * 0.5), (26 * K, 4 * K, 26 * K), hue)
        w.part = "eye"
        w.plate(c + (f * 56 + s * z * 12 + u * 8) * K, s, f, (9 * K, 5 * K, 9 * K), C if hue != C else A)
        w.part = "fish"


def pike(w):
    """Very old. She goes from one light to the next, looking at the boots."""
    for i, (q, t, K) in enumerate(((0.5, 0.12, 2.1), (2.7, -0.35, 1.7), (4.6, 0.4, 1.8))):
        d = dirn(q, t)
        fish(w, d * 600, frame(q)[1] * (1 if i != 1 else -1) + d * 0.12, d, K, (B, C, B)[i], True)
    for i in range(34):                                           # everybody else keeps to the bottom
        d = dirn(2.39996 * i, math.asin(1 - 2 * (i + 0.5) / 34))
        x, y = W.tangent_pair(d)
        a = 2.6 * (d @ Y) + 1.2
        fish(w, d * (516 + 24 * (i % 3)), x * math.cos(a) + y * math.sin(a), d, 0.42, (C, A)[i % 2])


def rise(d):
    return 470 + 9 * math.sin(6 * (d @ X) + 2) * math.sin(5 * (d @ Z)) + 5 * math.sin(9 * (d @ Y))


def bottom(w):
    ground(w, rise, 27, lambda d, i, h: ("bed", W.BLUE if rise(d) < 472 else B, (i + h) % 5 == 0, 0))


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    huts(w)
    pike(w)
    ice(w)
    bottom(w)
    core(w)
    land.first(w, "people", "eye", "hook", "fish", "line", "chimney", "ski", "roof", "hut", "rim", "street", "ice", "bed", "core")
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
    "whole": look(eye(0.9, 1040, 330), Y * 0, 102, Y),
    "street": look(HOLES[12] * 830 + W.tangent_pair(HOLES[12])[0] * 330, HOLES[12] * 780, 104, HOLES[12]),
    "down": look(HOLES[20] * 800 + W.tangent_pair(HOLES[20])[1] * 6, HOLES[20] * 470, 110, W.tangent_pair(HOLES[20])[0]),
    "under": look(dirn(1.05, 0.02) * 580, dirn(0.45, 0.14) * 620, 106, dirn(0.8, 0.1)),
    "light": look(HOLES[25] * 560 + W.tangent_pair(HOLES[25])[0] * 40, HOLES[25] * 740, 112, W.tangent_pair(HOLES[25])[0]),
    "church": look(HOLES[6] * 1010 + W.tangent_pair(HOLES[6])[0] * 260, HOLES[6] * 820, 98, HOLES[6]),
}
PARTS = {"nucleus": "Village", "membrane": "Kelp", "cytoplasm": ("Rink", "layers"), "sky": "Harbour"}
FLORA = [
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapirus", "Space", 2), ("Wolf", "Mass", 2), ("Octopus", "Time", 4), ("BlanketOctopus", "Charge", 4), ("Torpedo", "Time", 4))]
HIVES = []
