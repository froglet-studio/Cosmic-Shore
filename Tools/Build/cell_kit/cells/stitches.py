"""It said it was a kit for beginners.
"""
import math

import numpy as np

import land
import world as W

KEY = "stitches"
SEED = 1901
NAME = "Unpick It and Start Again"
DESCRIPTION = "Six embroidery hoops as wide as fields hang round a patchwork cushion, and every stitch in them is a little cross you can fly right up to. A heart, a house, a bird, a flower, a boat and a cat, one of them not finished. Follow the thread as it dives through the cloth and out the other side, past the needle, the cotton reels and the scissors."
ORIGIN = {
    "maker": "somebody patient, with a pattern, in the evenings",
    "today": "threads here are spun by something that means to catch you (Orb Webs) or knitted in rows (Ball of Yarn)",
    "needs": "a cloth of threads with a hole at every corner to go through",
}
G0 = 456.0
R0 = 815.0
HOOP = 212.0
N = 21
STEP = 2 * HOOP * 0.905 / N
PICTURES = {
    "heart": ("....................." , ".....................", "....###.....###......", "...#####...#####.....", "..#######.#######....", "..#ooo###########....",
              "..#ooo###########....", "..###############....", "...#############.....", "....###########......", ".....#########.......", "......#######........",
              ".......#####.........", "........###..........", ".........#...........", ".....................", "..o..o..o..o..o..o...", "...oo.oo.oo.oo.oo....", ".....................", ".....................", "....................."),
    "house": (".....................", ".....................", "..............##.....", ".........#....##.....", "........###...##.....", ".......#####..##.....", "......#######.##.....",
              ".....###########.....", "....#############....", "...###############...", "....ooooooooooooo....", "....o..oo...oo..o....", "....o..oo...oo..o....", "....ooooo...ooooo....",
              "....ooooo#.#ooooo....", "....o..oo...oo..o....", "....o..oo...oo..o....", "....ooooo...ooooo....", "..#################..", ".....................", "....................."),
    "bird": (".....................", ".....................", ".....................", "...........####......", "..........######.....", "..........###.##ooo..", "..........######.....", ".#.......######......",
             ".##.....#######......", ".#############.......", "..###oooooo###.......", "...##ooooooo##.......", "....##ooooo###.......", ".....#########.......", ".......#####.........", "........o.o..........",
             "........o.o..........", "..#################..", "......o.....o........", ".....................", "....................."),
    "flower": (".....................", ".........###.........", "....###.#####.###....", "...#####.###.#####...", "...######.#.######...", "....#####ooo#####....", ".......#ooooo#.......", "..#####.ooooo.#####..",
               "..#####.ooooo.#####..", ".......#ooooo#.......", "....#####ooo#####....", "...######.o.######...", "...#####..o..#####...", "....###...o...###....", "..........o..........", "......oo..o..oo......",
               ".......oo.o.oo.......", "........ooooo........", "..........o..........", "..........o..........", "....................."),
    "boat": (".....................", "..........o..........", "..........o#.........", "..........o##........", ".........#o###.......", "........##o####......", ".......###o#####.....", "......####o######....",
             ".....#####o#######...", "....######o########..", "..........o..........", "..ooooooooooooooooo..", "...ooooooooooooooo...", "....ooooooooooooo....", ".....................", ".##..##..##..##..##..",
             "#..##..##..##..##..#.", ".....................", "...##..##..##..##....", ".....................", "....................."),
    "cat": (".....................", ".....................", "....#.......#........", "....##.....##........", "....#########........", "....#oo###oo#........", "....#########........", "....####o####........", ".....#######.........",
            "......#####.......#..", ".....#######......##.", "....#########......#.", "....##########.....#.", "...############....#.", "...############...##.", "...#####.######..##..", "...#####.##########..", "...oo.oo.oo.oo.......",
            ".....................", ".....................", "....................."),
}
DIRS = [W.unit(v) for v in ((0.72, 0.42, 0.55), (-0.78, 0.36, 0.50), (0.08, -0.62, 0.78), (0.66, -0.34, -0.67), (-0.70, -0.42, -0.58), (0.02, 0.76, -0.65))]


def hoop(k):
    """(middle, facing, right, up): right is right for somebody looking at the front of the work."""
    d = DIRS[k]
    a, b = W.tangent_pair(d)
    y = W.unit(np.array([0.12 * math.sin(3 * k), 1.0, 0.1]) - d * d[1])
    n = W.unit(d + 0.42 * (a * math.cos(2.1 * k) + b * math.sin(2.1 * k)))
    y = W.unit(y - n * (y @ n))
    return d * R0, n, np.cross(n, y), y


def works(w):
    for k, (name, rows) in enumerate(PICTURES.items()):
        c, n, x, y = hoop(k)
        main, second = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        done = 13 if name == "cat" else N                        # and this is as far as anybody got
        w.part = "stitch"
        for j, row in enumerate(rows):
            for i, ch in enumerate(row[:N]):
                px, py = (i - N // 2) * STEP, (N // 2 - j) * STEP
                if ch == "." or math.hypot(px, py) > HOOP * 0.94 or j >= done:
                    continue
                p = c + x * px + y * py
                hue = main if ch == "#" else second
                for z in (-1, 1):
                    v = W.unit(x + y * z)
                    w.plate(p + n * (5 + 2.4 * z), n, v, (6.2, 3.4, STEP * 1.18), hue)
        w.part = "cloth"
        for j in range(N + 1):
            q = (j - N / 2) * STEP
            half = math.sqrt(max(HOOP ** 2 - q * q, 0)) * 0.97
            m = max(1, round(2 * half / 74))
            for i in range(m):
                s = (2 * (i + 0.5) / m - 1) * half
                w.plate(c + x * s + y * q - n * 3, n, x, (2.6, 2.2, 2 * half / m * 0.96), W.BLUE)
                w.plate(c + y * s + x * q - n * 6, n, y, (2.6, 2.2, 2 * half / m * 0.96), W.BLUE)
        for ring, (r, thick, deep, hue) in enumerate(((HOOP + 6, 8, 26, W.BLUE), (HOOP + 19, 10, 32, W.TEAMS[(k + 2) % 3]))):
            w.part = "hoop"
            m = 40
            for i in range(m):
                a = math.tau * (i + 0.5) / m
                o = x * math.cos(a) + y * math.sin(a)
                if ring and abs(a - math.pi / 2) < 0.08:
                    continue                                     # the gap the screw pulls shut
                w.plate(c + o * r - n * 3, o, np.cross(n, o), (deep, thick, math.tau * r / m * 0.95), hue)
                if ring and i % 5 == 0:
                    w.sow(c + o * (r + 7) - n * 3, o, (W.LEDGE, W.CLIMB, W.BED)[(i // 5 + k) % 3])
        w.part = "screw"
        for z in (-1, 1):
            w.plate(c + y * (HOOP + 44) + x * 17 * z, x, y, (26, 12, 36), W.TEAMS[(k + 2) % 3])
        w.plate(c + y * (HOOP + 48) + x * 36, y, x, (11, 11, 26), W.BLUE)
        w.plate(c + y * (HOOP + 48) + x * 58, x, y, (24, 14, 24), main)


def curve(points, n):
    """A smooth line through the points."""
    P = np.array(points, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = Q[i - 1:i + 3]
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])


def thread(w):
    """One thread, in and out of the unfinished one, and then the needle."""
    c, n, x, y = hoop(5)
    w.part = "thread"
    pts = [c + x * 70 * math.cos(0.1) - y * 8 - n * 30]
    for i, (a, b) in enumerate(((60, -30), (20, -45), (-25, -30), (-60, -62), (-20, -88), (30, -78))):
        pts.append(c + x * a + y * b + n * (44 if i % 2 == 0 else -44))
    tail = c + x * 180 - y * 150 + n * 190
    pts += [c + x * 90 - y * 120 + n * 110, tail]
    line = W.resample(curve(pts, 14), 20)
    for a, b in zip(line[:-1], line[1:]):
        v = b - a
        w.plate((a + b) / 2, W.tangent_pair(W.unit(v))[0], v, (8, 8, np.linalg.norm(v) * 0.94), W.TEAMS[2])
    v = W.unit(-x * 0.55 + y * 0.45 + n * 0.15)                    # the needle, 300 long, eye first
    s = W.unit(np.cross(v, n))
    f = np.cross(s, v)
    w.part = "needle"
    for z in (-1, 1):
        w.plate(tail + s * 9 * z, f, v, (6, 9, 46), W.TEAMS[1])
    w.plate(tail - v * 28, f, v, (19, 9, 12), W.TEAMS[1])
    for i in range(7):
        t = 13 * (1 - i / 7.6)
        w.plate(tail + v * (45 + 38 * i), f, v, (t, t, 37), W.TEAMS[1] if i % 3 else W.BLUE)


def reel(w, c, v, r, tall, hue, end, seed):
    """Cotton, wound on a slant, with the end hanging out."""
    x, _ = W.tangent_pair(v)
    y = np.cross(v, x)
    for z in (-1, 1):
        w.part = "reel"
        for i in range(12):
            a = math.tau * (i + 0.5) / 12
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(c + v * z * tall / 2 + o * r * 1.12, v, np.cross(v, o), (r * 0.62, 10, math.tau * r * 1.2 / 12 * 0.94), end)
        w.part = "reel"
        for i in range(6):
            a = math.tau * (i + 0.5) / 6
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(c + v * z * (tall / 2 + 5) + o * r * 0.42, o, np.cross(v, o), (12, 6, r * 0.42), W.BLUE)
    w.part = "cotton"
    m = round(tall / 11) - 1
    for j in range(m):
        h = (j + 0.5) / m - 0.5
        rr = r * (0.98 - 0.35 * abs(h) ** 2)
        for i in range(11):
            a = math.tau * (i + 0.5 * (j % 2)) / 11
            o = x * math.cos(a) + y * math.sin(a)
            g = W.unit(np.cross(v, o) + v * 0.10)
            w.plate(c + v * h * (tall - 14) + o * rr, o, g, (9.4, 6, math.tau * rr / 11 * 0.95), hue)
    w.part = "thread"
    line = [c + x * r + v * 12 * seed]
    for i in range(1, 5):
        line.append(line[0] + x * 46 * i + y * 34 * math.sin(1.4 * i + seed) - v * 28 * math.sin(0.8 * i))
    line = W.resample(curve(line, 8), 21)
    for a, b in zip(line[:-1], line[1:]):
        w.plate((a + b) / 2, W.tangent_pair(W.unit(b - a))[0], b - a, (5, 5, np.linalg.norm(b - a) * 0.94), hue)


def scissors(w, c, v, n, hue):
    s = np.cross(v, n)
    w.part = "scissors"
    for z in (-1, 1):
        g = W.unit(v + s * 0.26 * z)
        t = np.cross(g, n)
        for i in range(5):
            w.plate(c + g * (22 + 36 * i) + n * 5 * z, n, g, (23 - 3.6 * i, 6, 35), hue)
        w.plate(c - g * 28 + n * 5 * z, n, g, (15, 8, 50), hue)
        m = c - g * 98 - t * 12 * z
        for i in range(10):
            a = math.tau * (i + 0.5) / 10
            o = g * math.cos(a) * 45 + t * math.sin(a) * 31
            h = -g * math.sin(a) * 45 + t * math.cos(a) * 31
            w.plate(m + o + n * 5 * z, n, h, (11, 10, np.linalg.norm(h) * math.tau / 10 * 0.95), W.TEAMS[1])
    w.plate(c, n, v, (12, 26, 12), W.BLUE)


def basket(w):
    """Everything that ought to be in the basket."""
    gaps = [W.unit(v) for v in ((0.02, 0.95, 0.30), (0.98, -0.05, -0.15), (-0.98, 0.02, -0.12), (0.02, -0.98, -0.12), (0.0, 0.10, 1.0), (0.04, -0.12, -1.0))]
    for i, d in enumerate(gaps):
        a, b = W.tangent_pair(d)
        if i % 3 == 2:
            scissors(w, d * 730, W.unit(a + 0.5 * b), d, W.TEAMS[0])
        else:
            for j in range(2):
                o = a * math.cos(2.2 * i + math.pi * j) + b * math.sin(2.2 * i + math.pi * j)
                v = W.unit(d * 0.6 + o * (0.8 if j else -0.7) + a * 0.3)
                reel(w, d * (690 + 170 * j) + o * 105, v, 50, 112, W.TEAMS[(i + j) % 3], W.TEAMS[(i + j + 1) % 3], 1 if j else -1)


def pins(w):
    """The cushion was full of pins. Nobody has counted them back in."""
    for i, d in enumerate(W.fibonacci(46)):
        if max(d @ q for q in DIRS) > 0.93 and i % 2:
            continue
        a, b = W.tangent_pair(d)
        v = W.unit(d + a * 0.35 * math.sin(5 * i) + b * 0.35 * math.cos(3 * i))
        long = 70 + 26 * (i % 3)
        p = d * (G0 - 6)
        w.part = "pin"
        for h in range(2):
            w.plate(p + v * long * (h + 0.5) / 2, W.tangent_pair(v)[0], v, (4.5, 4.5, long / 2 * 0.95), W.BLUE)
        for z in (0, 1, 2):
            o = a * math.cos(math.pi * z / 3) + b * math.sin(math.pi * z / 3)
            w.plate(p + v * (long + 8), np.cross(v, W.unit(o - v * (o @ v))), v, (17, 7, 17), W.TEAMS[i % 3])


def ground(w):
    """A patchwork cushion, with running stitch along every seam."""
    H = W.frame([0.3, 0.8, 0.5], [0.8, -0.5, 0.2])
    m = 40
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        patches = max(3, round(math.tau * r / 215)) if abs(lat) < 1.35 else 3
        n = patches * max(1, round(math.tau * r / 40 / patches))
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            d = H[:, 1] * math.sin(lat) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(lat)
            g = H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)
            k = np.cross(d, g)
            row, col = j // 5, i * patches // n
            u, v = j % 5, i % (n // patches)
            edge = u == 0
            w.part = "patch"
            kind = (row * 2 + col) % 4
            mark = (kind == 0 and (u + v) % 2 == 0) or (kind == 1 and u % 2 == 0) or (kind == 2 and u in (2, 3) and v in (1, 2, 3))
            hue = W.TEAMS[(row + 2 * col) % 3] if mark and not edge else W.BLUE
            puff = 5 * math.sin(math.pi * (u + 0.5) / 5)
            w.plate(d * (G0 - 18 + puff), d, g, (33, 7, math.tau * r / n * 0.95), hue)
            if edge:
                w.part = "running"
                w.plate(d * (G0 - 8 + puff), d, g, (6, 5, math.tau * r / n * 0.6), W.TEAMS[(row + 1) % 3])
            if u == 2 and v == 1 and (row + col) % 2:
                w.sow(d * (G0 - 8 + puff), d, (W.BED, W.CLIMB, W.LEDGE)[(row + col // 2) % 3])


def build(w):
    works(w)
    thread(w)
    basket(w)
    pins(w)
    ground(w)
    land.first(w, "thread", "needle", "stitch", "hoop", "screw", "cloth", "scissors", "cotton", "reel", "pin", "running", "patch")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def front(k, away, right=0.0, high=0.0, fov=84):
    c, n, x, y = hoop(k)
    return look(c + n * away + x * right + y * high, c, fov, y)


SHOTS = {
    "whole": {"azimuth": 36, "elevation": 22, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "heart": front(0, 270, -90, -20),
    "house": front(1, 260, 90, 10),
    "bird": front(2, 270, 60, 40),
    "flower": front(3, 260, -60, 20),
    "needle": front(5, 280, 60, -60, 88),
}
PARTS = {"nucleus": "Windings", "membrane": "Butterflies", "cytoplasm": ("Button", "streams"), "sky": "Patchwork"}
FLORA = [
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Foxglove", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.45},
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 6), ("Hummingbird", "Space", 5), ("Beetle", "Mass", 4), ("Firefly", "Charge", 5))]
HIVES = []
