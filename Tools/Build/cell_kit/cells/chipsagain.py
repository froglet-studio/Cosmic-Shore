"""A gallbladder with one side cut away: a pear-shaped bag round the core with a velvet lining folded into a honeycomb, squeezing, its bile going up through a corkscrew neck and round a bend, and where it comes out, three chips and the round drops of fat it is breaking into smaller and smaller drops.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "chipsagain"
SEED = 2569
NAME = "It Is Chips Again"
DESCRIPTION = "It is a small green bag and it hangs under the liver and it waits. All day long the liver drips a thin bitter juice into it, and the bag takes the water out, a bit at a time, until what is left is so strong that nobody else will hold it. Then somebody has chips. Word comes along the blood that there is fat on the way, and the whole bag squeezes. Fly up the neck with it. The neck is a corkscrew so that the bag cannot be emptied by bending over to do your shoes. Up at the end are the chips. Fat will not mix with water, it goes about in big round drops with its back to everybody, and all the juice does is get in between, the way washing up liquid does, until the big drops are small ones and the small ones are nothing much. Then it goes home and waits. It is usually Friday."
ORIGIN = {
    "maker": "an animal that did not use to know when it would next eat something greasy",
    "today": "Friday, twenty minutes after the paper was opened",
    "needs": "a bag, a long wait, and salt and vinegar",
}
BAG, LINING, CHIP = (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2])
UP = np.array([0.0, 1.0, 0.0])


def girth(u):
    """The bag's half width from its round bottom (u=0) to its neck (u=1)."""
    return 640 * math.sin(math.pi * min(1, 0.03 + u * 0.80)) ** 0.62 * (1 - 0.10 * math.sin(u * 14)) * (1 - 0.42 * u ** 2.4)


def bag_at(u, a, r=0.0):
    y = -720 + 1230 * u
    x = 120 * math.sin(u * 2.2) - 60
    g = girth(u) + r
    return np.array([x + g * math.cos(a), y, g * math.sin(a)])


def bag(w):
    nu, na = 25, 46
    for i in range(nu):
        u = (i + 0.5) / nu
        for j in range(na):
            a = math.tau * (j + 0.5 * (i % 2)) / na
            cut = math.sin(a) < -0.36 + 0.34 * math.sin(3 * u + 0.4) * 0.6       # the side toward the way in is open
            p = bag_at(u, a)
            if cut or not 452 < np.linalg.norm(p) < 1130:
                continue
            du = bag_at(u + 0.01, a) - bag_at(u - 0.01, a)
            da = bag_at(u, a + 0.02) - bag_at(u, a - 0.02)
            n = W.unit(np.cross(da, du))
            wide = np.linalg.norm(da) / 0.04 * math.tau / na
            w.part = "bag"
            w.plate(p, n, du, (wide * 0.94, 11, np.linalg.norm(du) / 0.02 / nu * 0.94), W.BLUE if (i % 6 == 5 and wide > 30) else BAG)
            if i % 6 == 2 and wide > 34:                                      # the bands of muscle that squeeze
                w.part = "muscle"
                w.plate(bag_at(u, a, 26), n, da, (30, 26, wide * 0.95), CHIP)
    for i in range(24):                                                      # the cut edge, rolled over
        u = (i + 0.5) / 24
        for side in (0, 1):
            t = math.asin(max(-1, min(1, -0.36 + 0.204 * math.sin(3 * u + 0.4))))
            a = t if side == 0 else math.pi - t
            p, q = bag_at(u, a), bag_at(u + 0.03, a)
            if 455 < np.linalg.norm(p) < 1120:
                w.part = "edge"
                w.plate(p, [math.cos(a), 0, math.sin(a)], q - p, (34, 34, np.linalg.norm(q - p) * 1.2), W.BLUE)


def velvet(w):
    """The lining: tall thin folds that meet in a honeycomb, each with a paler lip."""
    na, nu = 13, 9
    for i in range(nu):
        for j in range(na):
            u0, a0 = (i + 0.7) / (nu + 0.6), math.tau * (j + 0.5 * (i % 2)) / na
            hexa = []
            for k in range(7):
                f = math.tau * (k + 0.5) / 6
                hexa.append((u0 + 0.0672 * math.sin(f), a0 + math.tau / na * 0.577 * math.cos(f)))
            for (u1, a1), (u2, a2) in ((hexa[k], hexa[k + 1]) for k in (0, 1, 2)):
                if min(math.sin(a1), math.sin(a2)) < -0.14 or not 0.02 < min(u1, u2) or max(u1, u2) > 0.93:
                    continue
                for h, col, wide in ((-26, LINING, 40), (-60, W.BLUE, 26)):
                    p, q = bag_at(u1, a1, h), bag_at(u2, a2, h)
                    c = (p + q) / 2
                    far = np.linalg.norm(q - p)
                    if far < 16 or np.linalg.norm(c) < 452:
                        continue
                    out = W.unit(np.array([math.cos((a1 + a2) / 2), 0, math.sin((a1 + a2) / 2)]))
                    g = (q - p) / far
                    out = W.unit(out - g * (out @ g))
                    w.part = "fold" if h == -26 else "lip"
                    m = 2 if far > 90 else 1
                    for v in range(m):
                        w.plate(p + (q - p) * (v + 0.5) / m, np.cross(g, out), g, (wide, 11, far / m * 0.93), col)


NECK = [(-10, 505, 0), (40, 600, -10), (130, 690, -40), (270, 760, -100), (430, 770, -190), (590, 700, -280), (720, 560, -360), (800, 370, -420), (820, 170, -440)]


def curve(P, step=26):
    P = np.array(P, float)
    n = len(P)
    out = []
    for i in range(n - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]
        for t in np.linspace(0, 1, 30, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.array(out + [P[-1]])
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))])
    at = np.linspace(0, L[-1], int(L[-1] / step) + 1)
    return np.stack([np.interp(at, L, out[:, k]) for k in range(3)], axis=1)


def neck(w):
    """The way out: a corkscrew ledge inside a pipe that is open along one side, and the bile going up it."""
    line = curve(NECK)
    n = len(line)
    x = np.array([0.0, 0, -1.0])
    for i in range(n):
        g = W.unit(line[min(n - 1, i + 1)] - line[max(0, i - 1)])
        x = W.unit(x - g * (x @ g))
        y = np.cross(g, x)
        r = 92 - 20 * i / n
        for j in range(14):
            f = math.tau * (j + 0.5 * (i % 2)) / 14
            if math.cos(f) > 0.52:
                continue
            d = x * math.cos(f) + y * math.sin(f)
            w.part = "neck"
            w.plate(line[i] + d * r, d, g, (math.tau * r / 14 * 0.92, 11, 24), W.BLUE if i % 7 == 0 else BAG)
        for k in range(4):                                                   # the screw
            f = i * 0.42 + k * 0.105
            d = x * math.cos(f) + y * math.sin(f)
            if k % 2 == 0:
                w.part = "screw"
                w.plate(line[i] + d * r * 0.52 + g * k * 6.5, g + np.cross(g, d) * 0.4, d, (30, 10, r * 0.70), LINING)
        if i % 3 == 0:
            w.part = "bile"
            w.plate(line[i] + x * 14, W.unit(g + y * 0.4), x, (19, 19, 19), W.BLUE)
    return line


def ball(w, c, r, part, col, k=20, thick=11):
    for d in W.fibonacci(k):
        w.part = part
        w.plate(c + d * r, d, W.tangent_pair(d)[0], (r * 3.35 / math.sqrt(k), thick, r * 3.35 / math.sqrt(k)), col if d[1] < 0.62 else W.BLUE)


def chips(w, end):
    """What it has all been about."""
    for c, d, long in ((np.array([400, -620, -520]), (0.80, 0.52, 0.10), 430), (np.array([500, -640, -330]), (-0.88, 0.34, -0.20), 430), (np.array([250, -790, -350]), (0.86, 0.10, 0.50), 380)):
        g = W.unit(d)
        c = c * min(1, 920 / np.linalg.norm(c))
        x = W.unit(np.cross(g, [0.2, 0.3, -1]))
        y = np.cross(g, x)
        m = 8
        for i in range(m):
            for e, s in ((x, y), (y, x), (-x, y), (-y, x)):
                p = c + g * (i - (m - 1) / 2) * long / m + e * 42
                if 455 < np.linalg.norm(p) < 1130:
                    w.part = "chip"
                    w.plate(p, e, g, (78, 13, long / m * 0.93), W.BLUE if (i * 5 + int(e[0] * 9)) % 13 == 3 else CHIP)
        for e in (-1, 1):
            w.part = "chip"
            w.plate(c + g * e * long / 2, g, x, (76, 13, 76), W.BLUE)
    for i in range(26):                                                      # the fat, big near the chips, small near the juice
        t = i / 25
        r = 58 * (1 - t) ** 1.1 + 11
        a = i * W.GOLDEN
        c = end + np.array([-60 * (1 - t) + 92 * math.cos(a) - 20, -500 * (1 - t) ** 0.9 - 40, 105 * math.sin(a) + 20])
        if 470 + r < np.linalg.norm(c) < 1090 - r:
            ball(w, c, r, "fat", CHIP, 20 if r > 40 else 12 if r > 20 else 6)
            if t > 0.4:                                                      # with its skin of juice
                for v in W.fibonacci(7):
                    w.part = "soap"
                    w.rod([c + v * (r + 14), c + v * (r + 40)], 8, 8, 24, LINING)


def liver(w):
    """The underside of the liver over the top of it, in six-sided blocks, with the drip that fills the bag."""
    for q in range(-7, 8):
        for s in range(-7, 8):
            x, z = 104 * (q + s / 2), 90 * s
            y = 905 - 0.00036 * (x * x + z * z) + 24 * math.sin(q * 1.7 + s)
            p = np.array([x, y, z + 60])
            if not 700 < np.linalg.norm(p) < 1120 or (x > 20 and z < 60) or math.hypot(x, z) > 680:
                continue
            for k in range(6):
                f = math.tau * k / 6
                e = np.array([math.cos(f), 0, math.sin(f)])
                w.part = "liver"
                w.plate(p + e * 44, e, UP, (47, 11, 44), LINING if (q + s) % 3 else W.BLUE)


def build(w):
    bag(w)
    velvet(w)
    line = neck(w)
    chips(w, line[-1])
    liver(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "edge", "fold", "lip", "bag", "muscle", "screw", "neck", "chip", "bile", "fat", "soap", "liver")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([200, 90, -1130], [70, 20, 0], 104),
    "velvet": eye([150, -300, -760], [-160, -330, 420], 98),
    "neck": eye([140, 520, -860], [420, 660, -120], 92),
    "chips": eye([250, -380, -1010], [560, -430, -420], 92),
}
PARTS = {"nucleus": "Bakes", "membrane": "Giantskitchen", "cytoplasm": ("Perry", "layers"), "sky": "Gullet"}
FLORA = [
    {"species": "Mistletoe", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Time", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hippo", "Mass", 2), ("Gecko", "Charge", 3), ("Koi", "Space", 4), ("Beetle", "Time", 4))]
HIVES = []
