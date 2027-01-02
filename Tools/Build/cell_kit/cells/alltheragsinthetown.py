"""A mill by a river that turns old shirts into paper, with hammers, vats, and sheets hung up to dry under the roof like washing.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "alltheragsinthetown"
SEED = 3934
NAME = "This Used to Be Somebody's Shirt"
DESCRIPTION = "The rag man brings everything. Shirts, sails, a tablecloth with gravy on. The girls cut off the buttons. Then the river turns the wheel, and the wheel lifts the hammers, and the hammers go bump on the rags all day and all night until there is no shirt left, and it is only a sort of porridge. He puts a sieve in the porridge and lifts it out and gives it a shake, one way and then the other, and it is a sheet of paper. Nobody has ever been able to say what the shake is. He has got a name in the sieve, made of wire, and if you hold the paper up to the window you can see it. Then it all goes upstairs to dry, hung over ropes, thousands and thousands. The first thing that anybody wrote on this one was, thank you for the shirt."
ORIGIN = {
    "maker": "a river and a lot of old shirts",
    "today": "a shirt that you can write on",
    "needs": "a good shake",
}
G0 = 456.0
H = W.frame([-0.15, 0.97, 0.18], [0.96, 0.10, 0.26])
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


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)


def place(q, y=0.0):
    """u away from the middle, f along the hall, s across it."""
    u, f = frame(q)
    return u, f, np.cross(u, f)


def wheel(w):
    """The river turns it, and it turns everything else."""
    u, f, s = place(0.0)
    c = u * 640
    R = 158
    n = 24
    for j in range(n):
        a = math.tau * j / n
        e = u * math.cos(a) + s * math.sin(a)
        t = -u * math.sin(a) + s * math.cos(a)
        for z in (-1, 1):
            w.part = "wheel"
            w.plate(c + e * R + f * z * 46, f, t, (20, 9, math.tau * R / n * 0.95), C)
        w.part = "paddle"
        w.plate(c + e * (R + 6), t, f, (40, 7, 80), B)
        if j % 3 == 0:
            for z in (-1, 1):
                w.part = "wheel"
                w.plate(c + e * R * 0.52 + f * z * 46, f, e, (13, 9, R * 0.80), W.BLUE)
    for g in range(6):
        w.part = "axle"
        w.plate(c + f * (-90 + 36 * g), u, f, (27, 27, 34), B)
    for z in (-1, 1):
        for h in range(4):
            w.part = "frame"
            w.plate(u * (490 + 38 * h) + f * z * 84, f, u, (54 - 8 * h, 13, 36), W.BLUE)
    for i in range(7):                                            # the water comes in along here
        p = c + s * (24 + 46 * i) + u * (188 + 5 * i)
        w.part = "chute"
        w.plate(p, u, s, (68, 7, 44), A)
        for z in (-1, 1):
            w.plate(p + f * z * 38 + u * 10, f, s, (26, 7, 44), B)
        if i % 2:
            w.plate(p - u * 100, f, u, (11, 11, 180), W.BLUE) if i > 4 else None


def hammers(w):
    """Bump, all day and all night."""
    for k in range(10):
        q = 0.52 + 0.155 * k
        u, f, s = place(q)
        up = k % 2
        t = 0.42 if up else 0.03
        P0 = u * 540 - s * 118
        v = W.unit(s + u * math.tan(t))
        o = np.cross(v, f)
        o = o if o @ u > 0 else -o
        w.part = "hammer"
        for i in range(3):
            w.plate(P0 + v * 40 * i, f, v, (15, 15, 38), W.BLUE)
        c = P0 + v * 134
        w.plate(c - o * 6, f, o, (40, 38, 70), C)
        w.part = "post"
        for z in (-1, 1):
            w.plate(u * 510 - s * 118 + f * z * 21, f, u, (18, 11, 92), B)
        w.part = "cam"
        d = u * 560 - s * 190
        for j in range(8):
            a = math.tau * j / 8
            e = u * math.cos(a) + s * math.sin(a)
            w.plate(d + e * 27, e, f, (21, 9, 72), B if j % 2 else W.BLUE)
            if j % 4 == up * 3:
                w.plate(d + e * 46, f, e, (16, 13, 28), C)
        w.part = "trough"                                         # a sort of porridge
        b = u * 474 + s * 22
        for z in (-1, 1):
            w.plate(b + f * z * 33 + u * 16, f, s, (36, 7, 92), B)
            w.plate(b + s * z * 46 + u * 16, s, f, (36, 7, 60), B)
        w.plate(b + u * 14, u, s, (56, 9, 82), A)
        if k % 3 == 1:
            w.part = "people"
            person(w, u * 470 + s * 98, u, -s, (C, A)[k % 2], W.BLUE, (1.6, 0.6), 0.85)


def vats(w):
    """One way, and then the other."""
    for k in range(6):
        q = 2.35 + 0.30 * k
        u, f, s = place(q)
        c = u * 470 + s * 20
        for j in range(10):
            a = math.tau * j / 10
            e = f * math.cos(a) + s * math.sin(a)
            w.part = "vat"
            w.plate(c + e * 52 + u * 34, W.unit(e + u * 0.1), u, (31, 8, 66), B if j % 2 else W.BLUE)
        w.part = "porridge"
        for j in (-1, 0, 1):
            w.plate(c + f * j * 27 + u * 54, u, s, (25, 8, 80 if j == 0 else 48), A)
        w.part = "people"
        person(w, u * 470 - s * 66, u, s, (C, B)[k % 2], W.BLUE, (1.5, 1.5), 1.0)
        m = c + u * (92 + 9 * (k % 3)) - s * 14
        g = W.unit(u + s * 0.5 * (-1) ** k)
        h = W.unit(s - g * (s @ g))
        for z in (-1, 1):                                         # the sieve
            w.part = "sieve"
            w.plate(m + f * z * 38, g, h, (8, 8, 60), C)
            w.plate(m + h * z * 28, g, f, (8, 8, 68), C)
        w.part = "sheet"
        w.plate(m, g, f, (46, 4, 66), W.BLUE)
        for i in range(5):                                        # and a pile of them, with a blanket between each
            w.part = "pile"
            w.plate(u * (476 + 13 * i) + s * 128, u, f, (60, 10, 82), (W.BLUE, A)[i % 2])


def press(w):
    u, f, s = place(4.35)
    c = u * 470
    w.part = "press"
    for z in (-1, 1):
        for h in range(4):
            w.plate(c + f * z * 78 + u * (24 + 47 * h), f, u, (32, 25, 45), B)
    for y in (12, 196):
        w.plate(c + u * y, u, f, (52, 26, 190), B)
    for i in range(6):
        w.part = "pile"
        w.plate(c + u * (33 + 11 * i), u, f, (76, 9, 108), (W.BLUE, A)[i % 2])
    w.part = "press"
    w.plate(c + u * 106, u, f, (84, 18, 120), C)
    for h in range(6):
        w.plate(c + u * (124 + 21 * h), W.unit(f * math.cos(h) + s * math.sin(h)), u, (25, 25, 18), W.BLUE)
    w.plate(c + u * 136, u, s, (13, 13, 250), C)
    w.part = "people"
    for z in (-1, 1):
        person(w, c + s * z * 112 - f * z * 24, u, f * z, (A, C)[z > 0], W.BLUE, (2.0, 2.0), 1.0)


def rags(w):
    """Shirts, sails, a tablecloth with gravy on."""
    u, f, s = place(5.25)
    for i in range(70):
        z = 1 - (i + 0.5) / 70
        a = 2.39996 * i
        e = f * math.cos(a) + s * math.sin(a)
        g = W.unit(e * math.sqrt(1 - z * z) + u * z * 1.1)
        w.part = "rag"
        w.plate(u * (474 + 112 * z) + e * 122 * math.sqrt(1 - z * z), g, W.unit(np.cross(g, e * 0.4 + f * math.sin(3 * i) + s * math.cos(3 * i))), (24, 7, 33), (A, C, B, W.BLUE)[i % 4])
    for i, q in enumerate((4.86, 5.68, 5.80)):
        x, g, t = place(q)
        w.part = "people"
        person(w, x * 470 + t * (20 - 60 * i), x, (g, -g, -g)[i], (C, A, C)[i], W.BLUE, (1.7, 1.1), 0.95)
        c = x * 590 + t * (100 - 140 * i)                          # this used to be somebody's
        w.part = "shirt"
        w.plate(c, g, x, (46, 6, 66), (A, C, A)[i])
        for z in (-1, 1):
            w.plate(c + t * z * 34 + x * 18, g, W.unit(t * z - x * 0.6), (20, 6, 40), (A, C, A)[i])


def loft(w):
    """Thousands and thousands, over ropes."""
    n = 54
    for i in range(n):
        q = math.tau * (i + 0.5) / n
        if abs((q + math.pi) % math.tau - math.pi) < 0.36:
            continue
        u, f, s = place(q)
        for k in range(5):
            y = -196 + 98 * k
            r = 792 - 0.0007 * y * y
            c = u * r + Y * y
            w.part = "sheet"
            for z in (-1, 1):
                w.plate(c - u * 27 + Y * z * 9, W.unit(Y * z + u * 0.26), f, (54, 4, 66), W.BLUE if (i + k) % 3 else (A if k % 2 else C))
            w.part = "rope"
            if i % 2 == 0:
                w.plate(c + u * 6, u, f, (5, 5, 178), C)
        if i % 6 == 2:
            for z in (-1, 1):
                for h in range(8):
                    w.part = "post"
                    w.plate(u * (486 + 48 * h) + Y * z * 252, f, u, (17, 17, 46), B)
            w.part = "beam"
            for j in range(5):
                w.plate(u * 838 + Y * (-204 + 102 * j), u, Y, (17, 13, 98), B)
        if i % 3 != 1:                                            # a roof, with the slats open
            for z in (-1, 1):
                for h in range(3):
                    w.part = "roof"
                    w.plate(u * (868 + 34 * h) + Y * z * (228 - 74 * h), W.unit(Y * z * 0.5 + u), f, (62, 8, 90), (C, W.BLUE, B)[h])
    for i in range(8):                                            # up here you can have a look at the name in it
        u, f, s = place(0.75 + 0.7 * i)
        w.part = "floor"
        w.plate(u * 686, u, f, (56, 8, 150), W.BLUE)
        if i % 2:
            w.part = "people"
            person(w, u * 691, u, f, (B, C)[i // 2 % 2], W.BLUE, (2.9, 0.4), 0.8)


def rise(d):
    s = frame(0.0)[1]
    return 462 + (12 * smooth(0.13, 0.22, abs(d @ s)) if abs(d @ Y) > 0.5 else 0) + 4 * math.sin(8 * (d @ X)) * math.sin(7 * (d @ Y))


def floors(w):
    e, s = frame(0.0)

    def paint(d, i, h):
        if abs(d @ s) < 0.17 and d @ e > -0.75:
            return ("river", A if (i + 2 * h) % 3 else W.BLUE, False, 0)
        if abs(d @ Y) < 0.50:
            return ("floor", C if (i // 2 + h) % 4 == 0 else W.BLUE, False, 0)
        return ("grass", B if (i + h) % 2 else W.BLUE, (i + h) % 4 == 0, 0)
    ground(w, rise, 28, paint)
    for i in range(16):
        d = dirn(2.39996 * i + 0.4, (1 if i % 2 else -1) * (0.95 + 0.05 * (i % 7)))
        if abs(d @ s) > 0.24:
            round_tree(w, d * (rise(d) + 6), d, 1.0 + 0.35 * ((i * 0.618) % 1), (A, B, C)[i % 3])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    wheel(w)
    hammers(w)
    vats(w)
    press(w)
    rags(w)
    loft(w)
    floors(w)
    core(w)
    air.fill(w, "page", "washing", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="book")
    land.first(w, "people", "sieve", "sheet", "porridge", "vat", "pile", "press", "shirt", "rag", "hammer", "cam", "trough", "post", "paddle", "wheel", "axle", "frame", "chute", "rope", "beam", "roof", "house", "trunk", "leaf", "floor", "river", "grass", "core")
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
    "whole": look(eye(-0.45, 1080, 520), frame(0.0)[0] * 150, 100, Y),
    "hammers": look(frame(0.35)[0] * 590 + Y * 120, frame(1.15)[0] * 510, 106, frame(0.7)[0]),
    "vat": look(frame(2.15)[0] * 610 + Y * 60, frame(2.85)[0] * 530, 104, frame(2.5)[0]),
    "loft": look(frame(2.0)[0] * 745 + Y * 45, frame(2.7)[0] * 770 + Y * 40, 104, frame(2.3)[0]),
    "rags": look(frame(4.75)[0] * 620 - Y * 230, frame(5.2)[0] * 530, 104, frame(5.0)[0]),
    "far": look(eye(3.3, 1090, 380), Y * 0, 106, Y),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Weathercocks", "cytoplasm": ("Folding", "layers"), "sky": "Nottired"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Caprella", "Mass", 4), ("Shoebill", "Charge", 4), ("Heron", "Time", 4), ("Carassius", "Space", 4), ("Hydrochoerus", "Space", 4))]
HIVES = []
