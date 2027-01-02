"""She is as high as the houses, and this morning she woke up in the square.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "sheisawake"
SEED = 4126
NAME = "She Is Looking In at the Windows"
DESCRIPTION = "A giant girl made out of wood walking down a street, with thirty people in red coats jumping off a scaffold on ropes to lift up her feet, one and then the other."
ORIGIN = {
    "maker": "a very big wooden box, that came in the night",
    "today": "ropes, and somebody heavy on the other end of each one",
    "needs": "quiet, please. She has only just got up",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.90, 0.02, 0.44])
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


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


UP = Y
F, S = X, Z                                                       # she is walking towards F
R = 462.0
HIP = UP * 728
SH = UP * 902
LEAN = W.unit(UP + F * 0.05)


def tube(w, p, q, r0, r1, n, m, team, part, long=48):
    """a limb, turned out of wood, in staves"""
    v = q - p
    L = np.linalg.norm(v)
    v = v / L
    a = turned(v, F if abs(v @ F) < 0.8 else UP)
    b = np.cross(v, a)
    k = max(1, round(L / long))
    for i in range(k):
        r = r0 + (r1 - r0) * (i + 0.5) / k
        for j in range(m):
            g = math.tau * (j + 0.5 * (i % 2)) / m
            o = a * math.cos(g) + b * math.sin(g)
            w.part = part
            w.plate(p + v * L * (i + 0.5) / k + o * r, W.unit(o + v * (r0 - r1) / L), v, (math.tau * r / m * 0.93, 9, L / k * 0.93), team)


def girl(w):
    for m, x, up_ in ((-1, 96, 0), (1, -78, 26)):                 # one foot has been put down, and one is just coming up
        hip = HIP + S * m * 35
        foot = F * x + S * m * 48
        foot = foot + UP * (math.sqrt(R * R - foot @ foot) + 16 + up_)
        knee = hip * 0.47 + foot * 0.53 + F * (25 if m < 0 else 48)
        tube(w, hip, knee, 25, 20, 1, 6, W.BLUE, "leg", 40)
        tube(w, knee, foot + UP * 30, 19, 14, 1, 6, W.BLUE, "leg", 40)
        d = W.unit(UP + F * (0 if m < 0 else 0.35))
        g = W.unit(F - d * (F @ d))
        w.part = "shoe"
        for i in range(3):
            w.plate(foot + g * (28 * i - 18) + d * 12, d, g, (42 - 5 * abs(i - 1), 26 - 3 * i, 27), C)
    for h in range(5):                                            # the green dress
        r = 98 - 11 * h
        y = 705 + 34 * h
        n = 12
        for j in range(n):
            g = math.tau * (j + 0.5 * (h % 2)) / n
            o = F * math.cos(g) * 0.82 + S * math.sin(g)
            w.part = "dress"
            w.plate(UP * y + F * 2 + o * r, W.unit(o + UP * 0.33), np.cross(UP, W.unit(o)), (35, 8, math.tau * r / n * 0.88), A if h else B)
    tube(w, UP * 868, UP * 918, 45, 33, 1, 8, A, "dress", 50)
    tube(w, UP * 921, UP * 947, 15, 14, 1, 5, W.BLUE, "neck", 40)
    for m in (-1, 1):
        sh = UP * 905 + S * m * 55
        el = sh - UP * 94 + S * m * 30 + F * (-26 if m < 0 else 14)
        ha = el - UP * (72 if m < 0 else -36) + F * (32 if m < 0 else 74) + S * m * 4
        tube(w, sh, el, 19, 14, 1, 6, A, "arm", 48)
        tube(w, el, ha, 13, 10, 1, 5, W.BLUE, "arm", 48)
        w.part = "hand"
        v = W.unit(ha - el)
        w.plate(ha + v * 13, np.cross(v, S), v, (24, 9, 25), W.BLUE)
        for j in range(4):
            w.plate(ha + v * 36 + S * (j - 1.5) * 7, np.cross(v, S), v, (5, 6, 21), W.BLUE)
    c = UP * 1006 + F * 6                                         # her face, which is as wide as a front door is high
    for h in range(6):
        t = (h - 2.5) / 3
        r = 58 * math.sqrt(1 - t * t * 0.86)
        for j in range(12):
            g = math.tau * (j + 0.5) / 12
            o = F * math.cos(g) + S * math.sin(g)
            hair = o @ F < 0.42 or h == 5 or (h == 4 and o @ F < 0.99)
            w.part = "hair" if hair else "face"
            w.plate(c + UP * 57 * t + o * r * (1.09 if hair else 1.0), W.unit(o + UP * t * 0.8), np.cross(UP, o), (20, 10, math.tau * r / 12 * 0.94), B if hair else W.BLUE)
    for m in (-1, 1):
        e = c + F * 57 + S * m * 23 + UP * 9
        w.part = "eye"
        w.plate(e + F * 5, F, UP, (17, 6, 17), A)
        w.plate(e + F * 11, F, UP, (8, 6, 9), B)
        w.plate(e + F * 6 + UP * 14, F, S, (5, 7, 21), B)         # and she can blink
        w.plate(c + S * m * 66 + UP * -40 + F * 8, S, UP, (24, 11, 44), B)
    w.plate(c + F * 65 - UP * 7, F, UP, (9, 14, 17), W.BLUE)
    w.plate(c + F * 58 - UP * 27, F, S, (6, 7, 23), C)


def gantry(w):
    for e in (-1, 1):
        for m in (-1, 1):
            x, z = F * e * 172, S * m * 208
            base = math.sqrt(R * R - 172 ** 2 - 208 ** 2)
            for h in range(15):
                y0, y1 = base + (1124 - base) * h / 15, base + (1124 - base) * (h + 1) / 15
                w.part = "gantry"
                w.plate(x + z + UP * (y0 + y1) / 2, F, UP, (15, 15, (y1 - y0) * 0.95), C)
        for h in range(5):
            y = 640 + 121 * h
            for i in range(7):
                w.part = "gantry"
                w.plate(F * e * 172 + S * (i - 3) * 58 + UP * y, UP, S, (13, 9, 55), C if h == 4 else B) if h == 4 or h == 0 else None
    for m in (-1, 1):
        for h in range(5):
            y = 640 + 121 * h
            for i in range(6):
                w.part = "gantry"
                w.plate(S * m * 208 + F * (i - 2.5) * 57 + UP * y, UP, F, (31, 8, 54), B)
        for i in range(6):
            w.part = "gantry"
            w.plate(S * m * 60 + F * (i - 2.5) * 57 + UP * 1130, UP, F, (15, 15, 54), C)
    ropes = (HIP + S * -35 + F * 60 - UP * 80, HIP + S * 35 + F * 20 - UP * 90, UP * 830 + S * 92, UP * 830 - S * 92, UP * 1066 + S * 20, UP * 1066 - S * 20)
    for k in range(20):                                           # they jump, and up goes a foot
        m = 1 if k % 2 else -1
        x = (k // 2 - 4.5) * 31
        fall = (0.12, 0.55, 0.30, 0.78, 0.44)[(k // 2) % 5]
        top = S * m * 206 + F * x + UP * 1118
        man = S * m * (258 + 12 * (k % 3)) + F * x + UP * (1070 - 400 * fall)
        n = max(1, round((top[1] * 0 + np.linalg.norm(top - man - UP * 60)) / 60))
        a = man + UP * 74
        for j in range(n):
            w.part = "rope"
            w.plate(a + (top - a) * (j + 0.5) / n, F, W.unit(top - a), (4.5, 4.5, np.linalg.norm(top - a) / n * 0.95), A)
        w.part = "jumper"
        person(w, man, W.unit(UP + S * m * 0.25), -S * m, C, B, (2.75, 2.75), 0.74)
        z = ropes[k % 6]
        q = S * m * 60 + F * x * 0.7 + UP * 1118
        for j in range(5):
            w.part = "rope"
            w.plate(q + (z - q) * (j + 0.5) / 5, F, W.unit(z - q), (4, 4, np.linalg.norm(z - q) / 5 * 0.92), W.BLUE)
    for k in range(12):
        m = 1 if k % 2 else -1
        w.part = "jumper"
        person(w, S * m * 208 + F * (k // 2 - 2.5) * 50 + UP * (645 + 121 * (k % 4)), UP, -S * m, C, B, ((2.7, 0.6), (1.4, 1.4), (2.8, 2.8))[k % 3], 0.62)


HOUSES = []


def city(w):
    HOUSES.clear()
    for k in range(300):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = F * z + (S * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z)
        if d @ UP > 0.70 or abs(d @ S) < 0.33 or any(d @ e > math.cos(0.225) for e in HOUSES):
            continue
        HOUSES.append(d)
        n = len(HOUSES)
        f = turned(d, -S * np.sign(d @ S))
        s = np.cross(d, f)
        c = d * (R + 1)
        H = 3 + n % 3
        col = (W.BLUE, B, W.BLUE, C)[n % 4]
        for h in range(H):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 34 + d * (24 + 47 * h), f, s, (45, 7, 92), col)
                w.plate(c + s * m * 49 + d * (24 + 47 * h), s, f, (45, 7, 60), col)
                w.part = "window"
                w.plate(c + f * 41 + s * m * 23 + d * (25 + 47 * h), f, d, (19, 5, 29), A)
        for m in (-1, 1):
            w.part = "roof"
            w.plate(c + f * m * 21 + d * (47 * H + 17), W.unit(d + f * m * 0.9), s, (52, 7, 106), B if col is not B else W.BLUE)
        w.part = "person"                                         # somebody at the top window, who has gone very quiet
        person(w, c + f * 48 + s * (0 if n % 2 else 0) + d * (47 * (H - 1) + 4), d, f, C if col is not C else A, B, (2.8, 0.5), 0.46)
    for k in range(70):
        t = (0.42 + 0.034 * (k // 2)) * (1 if k % 2 else -1)
        y = 0.17 * (1 if (k // 2) % 2 else -1) + 0.05 * math.sin(3 * k)
        d = W.unit((UP * math.cos(t) + F * math.sin(t)) * math.cos(y) + S * math.sin(y))
        w.part = "person"
        person(w, d * (R + 2), W.unit(d + UP * 0.1), turned(d, UP), (A, B, C, W.BLUE)[k % 4], (B, C, A)[k % 3], ((2.7, 0.6), (0.4, 0.5), (2.5, 2.6))[k % 3], 0.62 - 0.18 * (k % 5 == 0))

    def paint(d, i, h):
        if abs(d @ S) < 0.27:
            return ("street", W.BLUE if (i + h) % 3 else A, False, 0)
        return ("yard", (B, W.BLUE, A, W.BLUE)[(i // 2 + h) % 4], (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 2, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    girl(w)
    gantry(w)
    city(w)
    core(w)
    air.fill(w, "wheel", "washing", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="house")
    land.first(w, "eye", "face", "hair", "hand", "neck", "shoe", "jumper", "arm", "leg", "dress", "rope", "gantry", "person", "window", "house", "roof", "street", "yard", "core")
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
    "whole": look(F * 760 + UP * 900 + S * 520, UP * 760, 104, UP),
    "face": look(F * 270 + UP * 985 + S * 70, UP * 1000, 104, UP),
    "feet": look(F * 330 + UP * 520 + S * 90, UP * 640, 104, UP),
    "ropes": look(S * 372 + UP * 960 - F * 190, S * 190 + UP * 860 + F * 60, 104, UP),
    "behind": look(F * -560 + UP * 700 - S * 190, UP * 800, 104, UP),
    "far": look(F * 640 + UP * 640 - S * 900, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Drums", "membrane": "Puzzle", "cytoplasm": ("Splashing", "streams"), "sky": "Heardaboutyou"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dachshund", "Space", 4), ("Tapirus", "Mass", 2), ("Harvestman", "Charge", 4), ("WeaverBird", "Time", 4), ("Earwig", "Charge", 4))]
HIVES = []
