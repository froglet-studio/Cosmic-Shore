"""A roller coaster going upside down round the core: two rails and their sleepers in a great loop and a long bend, on a forest of crossed posts, with a train of cars at the very top and everybody's arms up and one shoe coming off.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "handsintheair"
SEED = 2503
NAME = "And Then There Was No Hill"
DESCRIPTION = "There was a queue for this. The sign said forty minutes from here. The core is in the middle of the loop, and the rails go down and under and up and over it, and there is a bit at the very top where nobody weighs anything at all, and that is where the shoe came off. Ride the rails. They lean before you need them to. The bar came down on everybody's knees with a clunk, and somebody asked if it was meant to do that, and then there was the long hill with the chain going tick, tick, tick, and then there was no hill. It says to hold on. Look at them. The man in the last car has his eyes shut and has paid nine pounds. There is a camera on the bend and there he will be, for ever, on a key ring. Mind the shoe."
ORIGIN = {
    "maker": "somebody who built a railway and then wondered what would happen",
    "today": "a hot Saturday, the second go, straight after lunch",
    "needs": "one loop, one long lean, and a shoe that was done up in a hurry",
}
RAIL, POST, CAR = (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0])
UP = np.array([0.0, 1.0, 0.0])


def ok(p, lo=446, hi=1160):
    return lo < np.linalg.norm(p) < hi


def track():
    """The line and the way that is up for the cars, all the way round and joined to itself, a place every 22."""
    P, U = [], []
    for t in np.linspace(0, 1, 25):                                          # the loop: in at the bottom, over the top, out beside itself
        f = -math.pi / 2 + math.tau * t
        r = 700 - 45 * math.cos(f + math.pi / 2)
        P.append([r * math.cos(f), r * math.sin(f), -250 + 500 * t])
        U.append([-math.cos(f), -math.sin(f), 0])
    for p, u in (((520, -640, 420), (-0.2, 1, -0.2)), ((880, -300, 480), (-0.7, 0.8, -0.3)), ((830, 130, 690), (-0.8, 0.8, -0.5)), ((380, 430, 900), (-0.2, 1, -0.6)),
                 ((-220, 620, 850), (0, 1, -0.2)), ((-650, 560, 680), (0.4, 1, -0.3)), ((-960, 180, 360), (0.9, 0.7, -0.3)), ((-960, -260, -60), (0.8, 0.8, 0.2)), ((-600, -610, -270), (0.1, 1, 0.1))):
        P.append(p)
        U.append(u)
    P, U = np.array(P, float), np.array(U, float)
    n = len(P)
    out, ups = [], []
    for i in range(n):                                                       # a smooth line through all of them
        a, b, c, d = (P[(i + k) % n] for k in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, 40, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
            ups.append(U[i] * (1 - t) + U[(i + 1) % n] * t)
    out, ups = np.array(out), np.array(ups)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([out, out[:1]]), axis=0), axis=1))])
    m = int(L[-1] / 22)
    at = np.linspace(0, L[-1], m, endpoint=False)
    line = np.stack([np.interp(at, L, np.append(out[:, k], out[0, k])) for k in range(3)], axis=1)
    lean = np.stack([np.interp(at, L, np.append(ups[:, k], ups[0, k])) for k in range(3)], axis=1)
    go = np.roll(line, -1, axis=0) - np.roll(line, 1, axis=0)
    go /= np.linalg.norm(go, axis=1)[:, None]
    lean -= go * (lean * go).sum(axis=1)[:, None]
    lean /= np.linalg.norm(lean, axis=1)[:, None]
    return line, go, lean


def rails(w, line, go, up):
    n = len(line)
    for i in range(0, n, 2):
        p, g, u = line[i], go[i], up[i]
        s = np.cross(g, u)
        far = np.linalg.norm(line[(i + 2) % n] - line[i])
        for k in (-1, 1):
            w.part = "rail"
            w.plate(p + s * 58 * k, u, g, (24, 24, far * 0.97), W.BLUE if i % 16 == 0 else RAIL)
        w.part = "spine"
        w.plate(p - u * 62, u, g, (44, 40, far * 0.96), RAIL if i % 6 else W.BLUE)
        if i % 4 == 0:
            for k in (-1, 1):                                                # the sleeper, bent down to the spine like a wishbone
                w.part = "sleeper"
                w.plate(p + s * 36 * k - u * 32, u * 0.6 + s * 0.8 * -k, g, (54, 12, 17), W.BLUE)


def posts(w, line, go, up):
    """White posts wherever the line is the right way up, each pair crossed to the next."""
    tops = []
    for i in range(0, len(line), 13):
        p = line[i] - up[i] * 90
        if up[i][1] < 0.25 or math.hypot(p[0], p[2]) < 380 and p[1] > 0:
            continue
        s = W.unit(np.cross(go[i], UP))
        ends = []
        for k in (-1, 1):
            a = p + s * 34 * k
            y0 = -math.sqrt(max(0, 1120 ** 2 - (a[0] + s[0] * 80 * k) ** 2 - (a[2] + s[2] * 80 * k) ** 2))
            if a[1] - y0 < 150:
                continue
            b = np.array([a[0] + s[0] * 80 * k, y0, a[2] + s[2] * 80 * k])
            m = max(3, int((a[1] - y0) / 84))
            pts = [a + (b - a) * t for t in np.linspace(0, 1, m)]
            if all(ok(q, 470) for q in pts):
                w.part = "post"
                w.rod(pts, 25, 25, 80, POST)
                ends.append((a, b))
        tops.append((i, ends))
    for (i, one), (j, two) in zip(tops, tops[1:]):
        if j - i != 13 or not one or not two:
            continue
        (a, b), (c, d) = one[0], two[0]
        deep = min(a[1] - b[1], c[1] - d[1])
        for h in range(int(deep / 230)):
            t0, t1 = h * 230 / (a[1] - b[1]), (h + 1) * 230 / (c[1] - d[1])
            p, q = a + (b - a) * t0, c + (d - c) * t1
            w.part = "brace"
            pts = [p + (q - p) * t for t in np.linspace(0.06, 0.94, 5)]
            if all(ok(x, 470) for x in pts):
                w.rod(pts, 13, 13, 56, W.BLUE if h % 2 else POST)


def train(w, line, go, up):
    """Six cars over the top of the loop, two in each, with the heads toward the core."""
    top = int(np.argmin(np.abs(np.arange(len(line)) - int(len(line) * 0)) + 0.0))
    high = [i for i in range(len(line)) if up[i][1] < -0.97 and abs(line[i][0]) < 120]
    top = high[len(high) // 2]
    heads = []
    for c in range(6):
        i = (top - 21 + 8 * c) % len(line)
        p, g, u = line[i] + up[i] * 20, go[i], up[i]
        s = np.cross(g, u)
        for k in (-1, 1):
            for a in (-1, 1):
                w.part = "car"
                w.plate(p + u * 48 + s * 74 * k + g * 38 * a, s, g, (74, 15, 73), W.BLUE if a * k > 0 and c % 2 else CAR)
        for a in (-1, 1):
            w.part = "car"
            w.plate(p + u * (60 if a < 0 else 42) + g * 78 * a, g, s, (92 if a < 0 else 62, 14, 132), CAR)
        w.plate(p + u * 14, u, g, (124, 14, 134), W.BLUE)
        if c == 5:                                                           # the front has a nose, and a face painted on it
            for d in W.fibonacci(26):
                if d @ g > 0.05:
                    q = p + u * 44 + g * 88 + d * 62
                    w.part = "car"
                    w.plate(q, d, W.tangent_pair(d)[0], (42, 11, 42), RAIL if d @ g > 0.8 else CAR)
        for k in (-1, 1):
            b = p + s * 34 * k - g * 14
            w.part = "rider"
            w.plate(b + u * 88, g, u, (46, 32, 64), RAIL if (c + k) % 3 else W.BLUE)
            h = b + u * 152 + g * 4
            for d in W.fibonacci(12):
                w.plate(h + d * 27, d, W.tangent_pair(d)[0], (28, 9, 28), RAIL if d @ -g < 0.35 else W.BLUE)
            heads.append((h, g, u, s, k, c))
            if c != 0:                                                       # arms not inside
                for e in (-1, 1):
                    sh = b + u * 112 + s * 26 * e
                    w.part = "arm"
                    w.rod([sh, sh + u * 48 + s * 16 * e - g * 10, sh + u * 112 + s * 22 * e - g * 26], 14, 14, 38, RAIL)
            for q in range(4):                                               # and hair, which has not got the message yet
                w.part = "hair"
                a = h + (s * math.cos(q * 1.5) + u * math.sin(q * 1.5)) * 18
                w.rod([a - g * 28, a - g * 58 + s * 6 * (q - 1.5), a - g * 92 - u * 10], 9, 7, 30, W.BLUE if q % 2 else POST)
    h, g, u, s, k, c = heads[5]
    q = h + u * 40 - s * 215 - g * 60                                        # the shoe
    a = W.unit(g * 0.6 - UP * 0.6 + s * 0.4)
    n = W.unit(np.cross(a, s))
    w.part = "shoe"
    for i in range(4):
        w.plate(q + a * (36 * i - 54), n, a, ((44, 46, 52, 44)[i], (62, 50, 32, 24)[i], 34), CAR if i else W.BLUE)
        w.plate(q + a * (36 * i - 54) - n * 40, n, a, (54, 12, 35), RAIL)
    w.part = "lace"
    for e in (-1, 1):
        w.rod([q + n * 30, q + n * 66 + a * 26 * e, q + n * 112 + a * 38 * e + s * 14], 9, 7, 28, W.BLUE)


def camera(w, line, go, up):
    """The camera on its pole at the bend, with its flash."""
    i = int(len(line) * 0.63)
    p = line[i] + np.cross(go[i], UP) * 0 + up[i] * 230
    p = p * min(1, 1040 / np.linalg.norm(p))
    look = W.unit(line[i] - p)
    x = W.unit(np.cross(look, UP))
    y = np.cross(x, look)
    for a, b in ((x, y), (y, x)):
        for k in (-1, 1):
            w.part = "camera"
            w.plate(p + a * 42 * k, a, look, (74 if a is y else 58, 13, 100), POST)
    for r in (22, 38):
        for j in range(10):
            f = math.tau * j / 10
            d = x * math.cos(f) + y * math.sin(f)
            w.part = "camera"
            w.plate(p + look * 62 + d * r, look, d, (math.tau * r / 10 * 0.9, 14, 14), W.BLUE if r < 30 else CAR)
    for d in W.fibonacci(22):
        if d @ look > 0.1:
            c = p + look * 70 + y * 66
            w.part = "flash"
            w.rod([c + d * t for t in (24, 60, 96)], 10, 10, 34, W.BLUE)


def ground(w):
    """The queue: a rope maze a long way down, and the tops of the people who are in it."""
    for i in range(-5, 6):
        for j in range(-5, 6):
            p = np.array([i * 104.0, -1050 + 2.6 * (i * i + j * j), j * 104.0])
            if ok(p) and math.hypot(i, j) < 5.4:
                w.part = "ground"
                w.plate(p, UP, [1, 0, 0], (97, 13, 97), CAR if (i + j) % 2 else W.BLUE)
                if (i * 7 + j * 5) % 4 == 0 and abs(i) < 4 and abs(j) < 4:
                    for q, z in ((36, (34, 60, 24)), (82, (28, 28, 28))):
                        w.part = "queue"
                        w.plate(p + UP * q, UP, [1, 0, 0], z, POST if q < 50 else RAIL)


def build(w):
    line, go, up = track()
    train(w, line, go, up)
    rails(w, line, go, up)
    posts(w, line, go, up)
    camera(w, line, go, up)
    ground(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "rail", "spine", "car", "rider", "arm", "shoe", "lace", "hair", "sleeper", "camera", "post", "ground", "queue", "brace", "flash")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([300, 120, -1060], [0, 40, 0], 84),
    "train": eye([-420, 480, -330], [60, 640, 40], 104),
    "ride": eye([-1010, 330, 330], [-420, -420, -160], 108),
    "below": eye([480, -900, 330], [-60, 60, 0], 112),
}
PARTS = {"nucleus": "Dodgems", "membrane": "Musicfestival", "cytoplasm": ("Matinee", "streams"), "sky": "Bigwheel"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Starling", "Space", 5), ("Tern", "Time", 3), ("Moth", "Charge", 4), ("Raccoon", "Mass", 2))]
HIVES = []
