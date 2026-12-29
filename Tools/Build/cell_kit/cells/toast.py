"""They have all been very nice about it.
"""
import math

import numpy as np

import land
import world as W

KEY = "toast"
SEED = 2131
NAME = "It Was Only Toast"
DESCRIPTION = "Six tall houses stand round the core with fire coming out of the top windows, and every fire engine in town has turned out. The ladders are up, the hoses are running, and somebody on the fourth floor has been told to jump. Fly under the arches of water, in at a window, down past every landing and out of the front door. The sixth house is not on fire at all. That is where it started."
ORIGIN = {
    "maker": "a toaster, turned up to seven",
    "today": "nothing here has ever burned, and nobody has ever had to be fetched down",
    "needs": "a ladder that is longer than the thing it is folded on",
}
G0 = 456.0
H = W.frame([0.26, 0.90, 0.34], [0.93, -0.30, 0.06])
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((0, 1, 0), (1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1), (0, -1, 0))]
B = 92.0                                                         # half the width of a house
FLOOR, FLOORS = 84.0, 5


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 0.7 * k + 0.4
    return d, a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)


def rod(w, p, q, thick, hue, n=1, side=None, hue2=None):
    v = W.unit(q - p)
    L = np.linalg.norm(q - p)
    m = W.tangent_pair(v)[0] if side is None else side
    for i in range(n):
        w.plate(p + v * L * (i + 0.5) / n, m, v, (thick, thick, L / n * 0.94), hue if hue2 is None or i % 2 == 0 else hue2)


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (22 * K, 14 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (29 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (17 * K, 17 * K, 18 * K), W.BLUE)
    w.plate(P(0, -3, 94), u, f, (23 * K, 9 * K, 29 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 18, 0, 64) + v * 17 * K, s, v, (9 * K, 9 * K, 32 * K), hue)


def house(w, k):
    d, x, y = axes(k)
    P = lambda i, j, h: d * (G0 + h) + x * i + y * j
    for s in range(FLOORS):
        lo = s * FLOOR
        for q, (m, t) in enumerate(((x, y), (y, -x), (-x, -y), (-y, x))):
            w.part = "wall"
            for i in (-1, 0, 1):                                 # brick either side of a window, and a band over it
                if i == 0:
                    if s == 0 and q == 0:
                        continue                                 # the front door is open
                    w.plate(P(0, 0, lo + 11) + m * B, m, t, (22, 9, 58), W.TEAMS[1])
                else:
                    w.plate(P(0, 0, lo + 40) + m * B + t * i * 61, m, d, (59, 9, 74), W.TEAMS[1])
            w.plate(P(0, 0, lo + 80) + m * (B + 4), m, t, (9, 16, 2 * B * 0.98), W.BLUE)
            w.part = "sash"
            if s or q:
                for i in (-1, 1):
                    w.plate(P(0, 0, lo + 48) + m * (B + 3) + t * i * 30, m, d, (6, 9, 52), W.BLUE)
        w.part = "landing"
        for i in range(4):                                       # a landing round the stairwell, so there is a way down
            m, t = ((x, y), (y, -x), (-x, -y), (-y, x))[i]
            w.plate(P(0, 0, lo + 78) + m * 66, d, t, (34, 7, 92), W.BLUE)
    w.part = "roof"
    top = FLOORS * FLOOR
    for m, t in ((x, y), (-x, -y)):
        for i in range(3):
            for j in range(4):
                if (i + j) % 5 == 4 and k != 5:
                    continue                                     # gone
                w.plate(P(0, 0, top + 14 + 26 * i) + m * (B - 14 - 27 * i) + t * (j - 1.5) * 46, W.unit(m + d), W.unit(d - m), (43, 8, 35), W.TEAMS[1] if (i + j) % 2 else W.BLUE)
    w.part = "chimney"
    for h in range(3):
        w.plate(P(-44, 60, top + 60 + 26 * h), x, d, (34, 34, 24), W.TEAMS[1])


def fire(w, c, m, d, size, k):
    """A flame out of a window, licking up the front of the house."""
    w.part = "flame"
    t = np.cross(d, m)
    for j in range(7):
        z = (j - 3) / 3
        p = c + t * z * 24 * size - m * 6
        n = 6
        for i in range(n):
            a = (i + 0.5) / n
            v = W.unit(m * (1.0 - a) * 1.2 + d * (0.35 + 1.3 * a) + t * 0.45 * math.sin(4.2 * a + 2 * j + k))
            L = (31 - 9 * abs(z)) * size
            p = p + v * L
            w.plate(p - v * L / 2, W.unit(np.cross(v, t)), v, (23 * size * (1 - a) ** 0.6 + 3, 7, L * 0.96), W.TEAMS[2])


def smoke(w, c, d, x, y, size, k, n=5):
    w.part = "smoke"
    for i in range(n):
        r = (19 + 11 * i) * size
        p = c + d * (40 + 48 * i) * size + x * 22 * i * size * math.sin(k + 0.8 * i) + y * 16 * i * size
        for q in range(7):
            e = math.tau * q / 7 + 0.4 * i
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(p + o * r, W.unit(o + d * 0.5), np.cross(d, o), (r * 0.8, 7, r * 0.80), W.BLUE)


def engine(w, k, turn, high, target):
    """Parked, with the ladder up and somebody on the end of it."""
    d0, x, y = axes(k)
    o = x * math.cos(turn) + y * math.sin(turn)
    ang = 0.62
    u = W.unit(d0 * math.cos(ang) + o * math.sin(ang))
    f = W.unit(-o + u * (o @ u))                                 # toward the house
    s = np.cross(u, f)
    c = u * (G0 + 6)
    P = lambda i, j, h: c + s * i + f * j + u * h
    A = W.TEAMS[0]
    w.part = "engine"
    for z in (-1, 1):
        for j in range(3):
            w.plate(P(z * 37, -46 + 46 * j, 48), s, f, (48, 8, 43), A if j != 1 else W.BLUE)
        w.plate(P(z * 38, 76, 57), s, f, (70, 8, 42), A)
        for j in (-52, 70):
            for q in range(6):
                e = math.tau * (q + 0.5) / 6
                g = f * math.cos(e) + u * math.sin(e)
                w.plate(P(z * 46, j, 16) + g * 17, g, s, (17, 7, 14), W.BLUE)
    w.plate(P(0, -22, 74), u, f, (72, 8, 134), W.BLUE)
    w.plate(P(0, 76, 96), u, f, (74, 8, 44), A)
    w.plate(P(0, 101, 45), f, s, (40, 8, 72), A)
    w.plate(P(0, 99, 80), W.unit(f + u * 0.3), s, (24, 6, 66), W.BLUE)
    for z in (-1, 1):
        w.plate(P(z * 20, 76, 108), u, f, (22, 15, 15), W.TEAMS[2])
        w.plate(P(z * 26, 106, 34), f, u, (15, 7, 15), W.TEAMS[2])
    foot = P(0, -40, 86)
    head = d0 * (G0 + high) + o * (B + 150)
    v = W.unit(head - foot)
    L = np.linalg.norm(head - foot)
    w.part = "ladder"
    n = 9
    for z in (-1, 1):
        for i in range(n):
            wide = 21 - 7 * (i // 3)
            w.plate(foot + v * L * (i + 0.5) / n + s * z * wide, s, v, (13, 6, L / n * 0.95), W.TEAMS[2] if (i // 3) % 2 == 0 else W.BLUE)
    for i in range(20):
        a = (i + 0.5) / 20
        w.plate(foot + v * L * a, v, s, (6, 6, 36 - 12 * int(a * 3)), W.BLUE)
    up = W.unit(d0 - v * 0.0)
    w.part = "crew"
    person(w, head + up * 4, up, target - head, A, W.TEAMS[2], (1.3, 1.5), 0.95)
    person(w, P(-88, 40, -4), u, f, A, W.TEAMS[2], (0.4, 2.7), 1.0)
    w.part = "water"                                             # up, over and in
    p0 = head + up * 62 + W.unit(target - head) * 34
    reach = np.linalg.norm(target - p0)
    mid = (p0 + target) / 2 + up * reach * 0.75
    n = max(9, round(reach / 20))
    pts = [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * mid + t * t * target for t in np.linspace(0, 1, n + 1)]
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        g = W.unit(b - a)
        m, q = W.tangent_pair(g)
        fat = 10 + 11 * i / n
        for z in range(3):
            e = math.tau * z / 3 + 0.4 * i
            w.plate((a + b) / 2 + (m * math.cos(e) + q * math.sin(e)) * fat, W.unit(m * math.cos(e) + q * math.sin(e)), g, (fat * 1.5, 6, np.linalg.norm(b - a) * 0.95), A)
    for i, g in enumerate(W.fibonacci(12)):
        if g @ W.unit(target - pts[-2]) < 0.4:
            w.plate(target + g * 32, W.tangent_pair(g)[0], g, (7, 7, 32), A)


#        house, where round it, how high the ladder goes, which corner of the roof or window it is aimed at
ENGINES = ((0, 0.8, 395), (0, 3.6, 340), (1, 1.0, 420), (1, 4.2, 350), (2, 2.2, 400), (2, 5.3, 330), (3, 0.6, 360), (3, 3.3, 420), (4, 1.6, 410), (4, 4.6, 330))


def jump(w, k, turn):
    """A blanket, eight people to hold it, and somebody who has let go of the sill."""
    d0, x, y = axes(k)
    o = x * math.cos(turn) + y * math.sin(turn)
    u = W.unit(d0 * math.cos(0.46) + o * math.sin(0.46))
    a, b = W.tangent_pair(u)
    c = u * (G0 + 2)
    w.part = "crew"
    for i in range(8):
        e = math.tau * (i + 0.5) / 8
        g = a * math.cos(e) + b * math.sin(e)
        person(w, c + g * 92, u, -g, W.TEAMS[0], W.TEAMS[2], (1.35, 1.35), 0.8)
    w.part = "blanket"
    for r in range(3):
        n = (4, 8, 12)[r]
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            g = a * math.cos(e) + b * math.sin(e)
            w.plate(c + g * (12 + 21 * r) + u * (40 + 5 * r), W.unit(u - g * 0.25), np.cross(u, g), (19, 6, math.tau * (12 + 21 * r) / n * 0.9), W.TEAMS[2] if r % 2 == 0 else W.BLUE)
    w.part = "jumper"
    v = W.unit(u * 0.5 + a)
    person(w, c + u * 185 - v * 45, v, u, W.TEAMS[1], W.TEAMS[2], (2.4, 2.7), 1.25)


def kitchen(w):
    """Number six. Somebody at the window with the toaster."""
    d, x, y = axes(5)
    c = d * (G0 + 2 * FLOOR + 2) + x * (B + 34)
    w.part = "cook"
    person(w, c, d, x, W.TEAMS[2], W.TEAMS[0], (1.4, 1.4), 1.15)
    w.plate(c + x * 44 + d * 62, d, y, (32, 28, 50), W.TEAMS[0])
    for z in (-1, 1):
        w.plate(c + x * (44 + z * 8) + d * 92, x, d, (34, 6, 34), W.TEAMS[2])
    smoke(w, c + x * 44 + d * 80, d, x, y, 0.6, 2, 6)


def street(w):
    w.part = "street"
    m = 42
    Y = H[:, 1]
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(4, round(math.tau * r / 44))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (H[:, 0] * math.cos(q) + H[:, 2] * math.sin(q)) * math.cos(lat)
            if max(float(d @ c) for c in SPOTS) > math.cos(0.13):
                continue
            g = H[:, 2] * math.cos(q) - H[:, 0] * math.sin(q)
            w.plate(d * (G0 - 14), d, g, (math.pi * G0 / m * 0.88, 8, math.tau * r / n * 0.88), W.BLUE)
            if (3 * i + 5 * j) % 13 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k in range(6):
        house(w, k)
        if k == 5:
            continue
        d, x, y = axes(k)
        for i, (m, s) in enumerate(((x, 4), (y, 4), (-x, 3), (-y, 4))):
            fire(w, d * (G0 + s * FLOOR + 40) + m * B, m, d, 1.0 + 0.25 * (i % 2), i + 3 * k)
        fire(w, d * (G0 + FLOORS * FLOOR + 40), x * 0.2 + d * 0.01, d, 1.6, k)
        smoke(w, d * (G0 + FLOORS * FLOOR + 80), d, x, y, 0.8, k, 3)
    for k, turn, high in ENGINES:
        d, x, y = axes(k)
        o = x * math.cos(turn) + y * math.sin(turn)
        engine(w, k, turn, high + 25, d * (G0 + FLOORS * FLOOR + 24) + o * 20)
    jump(w, 1, 2.6)
    jump(w, 3, 5.0)
    kitchen(w)
    street(w)
    land.first(w, "crew", "jumper", "cook", "water", "ladder", "flame", "engine", "blanket", "sash", "wall", "roof", "landing", "chimney", "smoke", "street")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def near(k, turn, away, h, th, fov=86):
    d, x, y = axes(k)
    return look(d * (G0 + h) + (x * math.cos(turn) + y * math.sin(turn)) * away, d * (G0 + th), fov, d)


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 1000, "distance": 0.98, "centreOrigin": True, "fov": 66},
    "house": near(0, 2.2, 470, 330, 270),
    "water": near(2, 3.75, 430, 540, 420),
    "jump": near(1, 2.6, 480, 260, 150),
    "toast": near(5, 0.5, 330, 270, 230),
    "over": near(4, 3.1, 430, 560, 320),
}
PARTS = {"nucleus": "Toolbox", "membrane": "Setittofour", "cytoplasm": ("Bakery", "streams"), "sky": "Beacon"}
FLORA = [
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Foxglove", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 7), ("Swallow", "Time", 5), ("Beetle", "Mass", 4), ("Crane", "Space", 2))]
HIVES = []
