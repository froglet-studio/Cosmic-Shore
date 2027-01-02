"""Three great concrete dishes on a beach, built to hear aeroplanes before anybody could see them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "heardthemcoming"
SEED = 3891
NAME = "It Heard Them Coming, Once"
DESCRIPTION = "There are three of them, and each one is as big as a house and points out to sea. You could stand in front of it with a stethoscope and hear an aeroplane fifteen minutes before it got to you, which was long enough to put the lights out and find your other boot. The men who stood there said that you could also hear a boat cough, and somebody frying an egg in France. It worked very well. Then the aeroplanes got faster, so it was ten minutes, and then six, and then it was four, and by that time you could see them. Nobody took the ears down. They are still listening. If you stand in the middle and whisper something, it comes back to you, only better."
ORIGIN = {
    "maker": "men with a lot of concrete and not much time",
    "today": "ears that nobody asks any more",
    "needs": "something to come over the sea",
}
G0 = 456.0
H = W.frame([0.16, 0.95, -0.27], [0.97, -0.12, 0.21])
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


SEA = 1.9                                                         # the sea lies this way, and all three ears look at it
EARS = ((0.10, 0.02, 205, C), (-0.52, 0.46, 150, B), (-0.52, -0.46, 118, A))


def rise(d):
    q = math.atan2(d @ Z, d @ X)
    out = math.cos(q - SEA) * math.sqrt(max(0, 1 - (d @ Y) ** 2))
    return 474 + 74 * smooth(0.25, -0.55, out) + (5 * math.sin(9 * q + 7 * (d @ Y)) if out < 0.2 else 7 * math.sin(26 * out))


def shore(w):
    toward = X * math.cos(SEA) + Z * math.sin(SEA)

    def paint(d, i, h):
        out = d @ toward
        if out > 0.22:
            return ("sea", A if h % 3 == 0 else W.BLUE, 0, 0)
        if out > 0.10:
            return ("sand", C, 0, 0)
        return ("grass", B if h % 4 == 0 else W.BLUE, i % 4 == 0, 0)
    ground(w, rise, 38, paint, toward)


def ear(q, t, R):
    """The middle of the dish, which way it looks, right, and up."""
    d = dirn(q, t)
    toward = X * math.cos(SEA) + Z * math.sin(SEA)
    c, u, f, s = set_up(d, rise(d), toward)
    g = W.unit(f + u * 0.24)
    return c + u * (R * 0.86), g, s, np.cross(g, s), u


def ears(w):
    for q, t, R, hue in EARS:
        c, g, s, v, u = ear(q, t, R)
        v = v if v @ u > 0 else -v
        rings = max(5, round(R / 23))
        for k in range(rings):                                    # a shallow bowl, in rings, and every other ring is painted
            x = (k + 0.5) / rings
            n = max(5, round(math.tau * x * R / 34))
            for i in range(n):
                a = math.tau * (i + 0.5 * (k % 2)) / n
                e = s * math.cos(a) + v * math.sin(a)
                p = c + e * R * x + g * (0.36 * R * (x * x - 1))
                if (p - c) @ u < -R * 0.80:
                    continue
                along = W.unit(-s * math.sin(a) + v * math.cos(a))
                w.part = "ear"
                w.plate(p, W.unit(g - e * 0.72 * x), along, (R / rings * 1.02, 13, math.tau * x * R / n * 0.95), hue if k % 2 == 0 else W.BLUE)
        n = round(math.tau * R / 40)
        for i in range(n):                                        # and it is thick, because it is concrete
            a = math.tau * i / n
            e = s * math.cos(a) + v * math.sin(a)
            if e @ u < -0.74:
                continue
            w.part = "rim"
            w.plate(c + e * (R + 13) - g * R * 0.10, e, W.unit(-s * math.sin(a) + v * math.cos(a)), (R * 0.34, 17, math.tau * R / n * 0.96), W.BLUE)
        w.part = "back"
        for z in (-1, 0, 1):                                      # what holds it up
            w.plate(c + s * z * R * 0.5 - g * R * 0.66 - u * R * 0.42, s, W.unit(u + g * 0.45), (R * 0.42, 17, R * 0.80), hue)
        p = c + g * R * 0.52 - u * R * 0.80
        p = W.unit(p) * (rise(W.unit(p)) + 8)
        w.part = "people"                                         # he is listening
        person(w, p, W.unit(p), -g, (A, C, B)[int(R) % 3], C, (2.5, 2.5), 0.95)
        w.part = "horn"
        hp = c + g * R * 0.40
        w.plate((hp + p + W.unit(p) * 80) / 2, s, W.unit(hp - p - W.unit(p) * 80), (8, 8, np.linalg.norm(hp - p - W.unit(p) * 80) * 0.9), hue)
        for i in range(8):
            a = math.tau * i / 8
            e = s * math.cos(a) + v * math.sin(a)
            w.plate(hp + e * 17, W.unit(e - g * 0.5), W.unit(-s * math.sin(a) + v * math.cos(a)), (24, 6, 13), hue)


def wall(w):
    """The long one: two hundred feet of it, bent, so that you could walk along it and hear where they were."""
    toward = X * math.cos(SEA) + Z * math.sin(SEA)
    n = 34
    for i in range(n):
        t = -0.92 + 1.84 * (i + 0.5) / n
        q = SEA + math.pi - 0.02 + 0.16 * math.cos(t * 1.6)
        d = dirn(q, t)
        c, u, f, s = set_up(d, rise(d), X * math.cos(q + 1) + Z * math.sin(q + 1))
        a = W.unit(dirn(q, t + 0.02) - dirn(q, t - 0.02))
        a = W.unit(a - u * (a @ u))
        g = np.cross(a, u)
        for k in range(5):
            w.part = "wall"
            y = 22 + 38 * k
            w.plate(c + u * y + g * (0.0016 * (y - 98) ** 2), W.unit(g - u * 0.0032 * (y - 98)), a, (36, 13, 0.0541 * 545 * 1.12), B if k in (1, 3) else W.BLUE)


def planes(w):
    """And here they come: one to an ear, with the noise spreading out in front of it."""
    for k, (q, t, R, hue) in enumerate(EARS):
        c, g, s, v, u = ear(q, t, R)
        far = W.unit(g + u * (0.55, 0.75, 0.75)[k])
        p = c + far * (640, 520, 470)[k]
        if np.linalg.norm(p) > 1010:
            p = p * 1010 / np.linalg.norm(p)
        f = W.unit(c - p)
        x = W.unit(np.cross(f, W.unit(p)))
        y = np.cross(x, f)
        y = y if y @ p > 0 else -y
        K = 1.35
        w.part = "plane"
        for j in range(5):
            w.plate(p - f * (j * 27 - 40) * K, y, f, ((22, 26, 22, 16, 10)[j] * K, (22, 26, 22, 16, 11)[j] * K, 26 * K), hue)
        for z in (-1, 1):
            for yy in (-15, 28):
                w.plate(p + x * z * 52 * K + y * yy * K + f * 14 * K, y, x, (34 * K, 6, 82 * K), hue)
            w.plate(p + x * z * 66 * K + y * 6 * K + f * 14 * K, x, y, (8, 6, 34 * K), W.BLUE)
            w.plate(p + x * z * 22 * K - f * 72 * K, y, x, (18 * K, 5, 30 * K), hue)
        w.plate(p + y * 24 * K - f * 72 * K, x, y, (20 * K, 5, 32 * K), hue)
        w.part = "prop"
        w.plate(p + f * 58 * K, f, W.unit(x + y), (8, 5, 62 * K), W.BLUE)
        D = np.linalg.norm(c - p)
        for j in range(7):                                        # the noise
            L = 110 + (D - 150) * j / 7
            if L > D - R * 0.5:
                break
            m = 5 + j
            for i in range(-m, m + 1):
                a = 0.36 * i / m
                e = W.unit(f * math.cos(a) + x * math.sin(a))
                w.part = "noise"
                w.plate(p + e * L, e, W.unit(x * math.cos(a) - f * math.sin(a)), (30 - 2 * j, 6, 0.36 / m * L * 0.90), hue)


def boats(w):
    toward = X * math.cos(SEA) + Z * math.sin(SEA)
    for k, (q, t) in enumerate(((SEA + 0.5, 0.35), (SEA - 0.55, -0.2), (SEA + 0.15, -0.62))):
        d = dirn(q, t)
        c, u, f, s = set_up(d, rise(d) + 14, frame(q)[1] + Y * 0.4)
        w.part = "boat"
        for z in (-1, 1):
            w.plate(c + s * z * 20 + u * 9, W.unit(s * z - u * 0.4), f, (28, 7, 100), (C, A, B)[k])
        w.plate(c + u * 86, s, u, (7, 7, 130), W.BLUE)
        w.plate(c + u * 88 + f * 30, W.unit(s + f * 0.2), u, (50, 5, 96), (C, A, B)[k])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    ears(w)
    planes(w)
    wall(w)
    boats(w)
    shore(w)
    core(w)
    air.fill(w, "plane", "rope", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="sheep")
    land.first(w, "people", "horn", "plane", "prop", "ear", "rim", "back", "wall", "boat", "noise", "sea", "sand", "grass", "core")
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
    "whole": look(eye(0.75, 900, 380), eye(-0.3, 420, 0), 104, Y),
    "ear": look(at(0.85, 760, 0.1), at(0.0, 690, 0.0), 104, at(0.4, 1, 0)),
    "inside": look(ear(*EARS[0][:3])[0] + ear(*EARS[0][:3])[1] * 250, ear(*EARS[0][:3])[0], 100, ear(*EARS[0][:3])[4]),
    "out": look(ear(*EARS[0][:3])[0] + ear(*EARS[0][:3])[1] * 120 + ear(*EARS[0][:3])[2] * 120, ear(*EARS[0][:3])[0] + ear(*EARS[0][:3])[1] * 420 + ear(*EARS[0][:3])[4] * 170, 106, ear(*EARS[0][:3])[4]),
    "wall": look(at(SEA + math.pi + 0.55, 760, -0.75), at(SEA + math.pi, 610, 0.1), 104, at(SEA + math.pi, 1, 0)),
    "two": look(at(-0.05, 820, 0.1), at(-0.55, 640, 0.1), 108, at(-0.3, 1, 0)),
}
PARTS = {"nucleus": "Lamp", "membrane": "Kingofthecity", "cytoplasm": ("Airshow", "streams"), "sky": "Listeners"}
FLORA = [
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "GooseBarnacle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Aurelia", "Mass", 4), ("Myrmecobius", "Space", 4), ("Chimaera", "Charge", 4), ("BlanketOctopus", "Time", 4), ("AngelShark", "Mass", 4))]
HIVES = []
