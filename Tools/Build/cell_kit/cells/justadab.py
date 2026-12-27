"""A perfume bottle with the core for the scent: cut glass all round it in long facets, the gold collar, the rubber bulb in its silk net with a tassel, and the mist that has just come out.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "justadab"
SEED = 2257
NAME = "Just Behind the Ears"
DESCRIPTION = "Squeeze. The core has been in this bottle since before the war, there is about an inch of it left, and she only wears it to funerals and to things with dancing. The glass is cut so that it looks as though there is more of it than there is. There is a soft round bulb with a net on, and a tassel, because somebody thought that if you were going to squeeze a thing it ought to be dressed. Puff. It has gone everywhere. Go into it with your mouth shut. It is a rose, first, and that goes, and then it is somebody's coat, and right at the end when all the rest has left there is something that is not nice at all, that comes out of a whale, and that is the part that stays on the pillow. Not so much. Just behind the ears."
ORIGIN = {
    "maker": "forty thousand roses, picked before it got hot, and one thing that you would rather not know",
    "today": "the taxi is outside",
    "needs": "something in a bottle that badly wants to leave, and a small soft reason to let it",
}
GLASS, NET, GOLD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
Y = W.unit([0.10, 0.985, -0.06])
X = W.unit(np.array([0.92, 0.0, 0.39]) - Y * float(np.array([0.92, 0.0, 0.39]) @ Y))
Z = np.cross(X, Y)


def at(x, y, z):
    return X * x + Y * y + Z * z


def rd(f):
    return X * math.cos(f) + Z * math.sin(f)


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def bottle(w):
    """The glass, in twelve tall facets, each one cut into diamonds, with a window left out here and there; and a heavy star underneath."""
    prof = [(-600, 470), (-520, 590), (-420, 655), (-300, 690), (-170, 700), (-40, 685), (90, 640), (210, 565), (320, 470), (405, 350), (470, 235)]
    K = 12
    for i in range(len(prof) - 1):
        (y0, r0), (y1, r1) = prof[i], prof[i + 1]
        g2 = W.unit(np.array([r1 - r0, y1 - y0]))
        long = math.hypot(r1 - r0, y1 - y0)
        r, y = (r0 + r1) / 2, (y0 + y1) / 2
        for k in range(K):
            f = math.tau * (k + 0.5) / K
            d, u = rd(f), np.cross(rd(f), Y)
            half = r * math.tan(math.pi / K)
            along = d * g2[0] + Y * g2[1]
            n = d * g2[1] - Y * g2[0]
            m = max(1, int(round(2 * half / 88)))
            for j in range(m):
                x = (j - (m - 1) / 2) * 2 * half / m
                if i in (2, 3, 4, 5, 6) and k % 2 == 0 and abs(x) < half * 0.62:
                    continue                                                 # the windows
                p = d * r + u * x + Y * y
                cut = (i + j) % 2
                if ok(p):
                    w.part = "glass"
                    w.plate(p + n * (10 if cut else 0), n + u * (0.22 if cut else -0.22), along, (2 * half / m * 0.90, 13, long * 0.90), W.BLUE if cut and i % 2 else GLASS)
            e = rd(math.tau * k / K) * (r / math.cos(math.pi / K) + 10) + Y * y
            if ok(e):
                w.part = "edge"
                w.plate(e, rd(math.tau * k / K), rd(math.tau * k / K) * g2[0] + Y * g2[1], (22, 22, long * 0.92), W.BLUE)
    for k in range(24):                                                      # the star that is cut in the bottom
        for i in range(5):
            r = 90 + 84 * i
            if (k % 2 and i > 2) or (i == 0 and k % 3):
                continue
            p = rd(math.tau * k / 24) * r - Y * (640 - 14 * (k % 2))
            if ok(p):
                w.part = "star"
                w.plate(p, Y, rd(math.tau * k / 24), (min(70, math.tau * r / 24 * 0.86), 20, 76), GLASS if k % 2 else W.BLUE)


def top(w):
    """The collar, the little chimney, the nozzle, and the bent neck that the bulb hangs from."""
    for i, (y, r, h) in enumerate(((490, 220, 44), (540, 190, 44), (590, 150, 46), (645, 112, 52), (705, 92, 52), (765, 104, 52), (822, 70, 48))):
        m = max(8, int(math.tau * r / 60))
        for j in range(m):
            f = math.tau * j / m
            p = rd(f) * r + Y * y
            if ok(p):
                w.part = "collar"
                w.plate(p, rd(f), Y, (math.tau * r / m * 0.9, 20, h), W.BLUE if i in (2, 5) else GOLD)
    for i in range(4):
        for j in range(6):
            f = math.tau * j / 6
            r = 44 - 5 * i
            p = at(-(130 + 48 * i), 765, 0) + (Y * math.cos(f) + Z * math.sin(f)) * r
            if ok(p):
                w.part = "nozzle"
                w.plate(p, Y * math.cos(f) + Z * math.sin(f), X, (r, 15, 45), W.BLUE if i == 3 else GOLD)
    neck = [at(110, 765, 0) + (at(610, 640, 90) - at(110, 765, 0)) * t + Y * 60 * math.sin(math.pi * t) for t in np.linspace(0, 1, 12)]
    w.part = "neck"
    w.rod([p for p in neck if ok(p, 470, 1130)], 42, 42, 56, GOLD)


def bulb(w):
    """The bulb, squeezed in at the waist by a finger and thumb, under a net of diamonds, and its tassel."""
    c = at(760, 560, 130)
    ax = W.unit(at(0.72, -0.62, 0.25))
    a, b = W.tangent_pair(ax)

    def on(t, f, lift=0.0):
        r = 168 * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.75
        r *= 1 - 0.34 * math.exp(-((t - 0.5) / 0.16) ** 2) * abs(math.cos(f)) ** 3
        return c + ax * (t - 0.5) * 350 + (a * math.cos(f) + b * math.sin(f)) * (r + lift)
    for s in (-1, 1):
        for k in range(10):
            pts = [on(t, math.tau * k / 10 + s * 2.6 * t, 20 if s > 0 else 30) for t in np.linspace(0.02, 0.98, 13)]
            w.part = "net"
            w.rod([p for p in pts if ok(p, 470, 1140)], 14, 14, 34, NET)
    for i in range(8):
        t = (i + 0.5) / 8
        for j in range(12):
            f = math.tau * j / 12
            p, q = on(t, f), on(t + 0.03, f)
            if ok(p):
                w.part = "bulb"
                w.plate(p, a * math.cos(f) + b * math.sin(f), q - p, (max(16, np.linalg.norm(on(t, f) - c - ax * (t - 0.5) * 350) * 0.47), 12, 40), W.BLUE if i in (0, 7) else NET)
    k0 = on(1.0, 0) * 0 + c + ax * 200
    for i in range(2):
        for j in range(6):
            f = math.tau * j / 6
            p = k0 + ax * 34 * i + (a * math.cos(f) + b * math.sin(f)) * 30
            if ok(p):
                w.part = "tassel"
                w.plate(p, a * math.cos(f) + b * math.sin(f), ax, (30, 16, 30), GOLD)
    root = k0 + ax * 62
    for k in range(34):
        f, r = k * 2.39996, 11 * math.sqrt(k)
        g = W.unit(-UP + (a * math.cos(f) + b * math.sin(f)) * 0.004 * r)
        base = root + (a * math.cos(f) + b * math.sin(f)) * r * 0.55
        for i in range(5):
            p = base + g * (40 + 58 * i) + (a * math.cos(f) + b * math.sin(f)) * r * 0.16 * i
            if ok(p):
                w.part = "tassel"
                w.plate(p, W.tangent_pair(g)[0], g, (11, 11, 54), W.BLUE if k % 5 == 0 else GOLD)


def mist(w):
    """The mist: it leaves the nozzle in a tight cone and rolls over at the edges into three soft curls, thinner and thinner."""
    rng = np.random.default_rng(SEED)
    o = at(-330, 765, 0)
    d0 = W.unit(at(-1, -0.10, 0.10))
    a, b = W.tangent_pair(d0)
    for i in range(460):
        t = rng.uniform(0.02, 1) ** 0.75
        f = rng.uniform(0, math.tau)
        r = (18 + 330 * t ** 1.15) * math.sqrt(rng.uniform(0.25, 1))
        s = 640 * t
        curl = 3.4 * max(0, t - 0.45)
        d = a * math.cos(f) + b * math.sin(f)
        p = o + d0 * (s - 120 * curl * (r / 330) ** 2) + d * r * (1 + 0.25 * math.sin(curl * 2)) - Y * 330 * t * t
        g = d0 * math.cos(curl) + d * math.sin(curl)
        if ok(p, 600):
            size = 13 + 15 * t
            w.part = "mist"
            w.plate(p, W.unit(d + rng.normal(size=3) * 0.3), g, (size, size * 0.8, size * 2.2), W.BLUE if i % 4 == 0 else (GLASS if i % 4 == 1 else NET))


def build(w):
    top(w)
    bulb(w)
    bottle(w)
    mist(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "nozzle", "collar", "neck", "net", "bulb", "tassel", "edge", "glass", "star", "mist")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(60, 200, 1110), at(20, 110, 0), 116),
    "bulb": eye(at(700, 330, 860), at(560, 480, 60), 100),
    "mist": eye(at(-1010, 420, 380), at(-260, 560, 0), 108),
    "above": eye(at(-240, 1090, 300), at(60, 200, 0), 108),
}
PARTS = {"nucleus": "Genie", "membrane": "Departmentstore", "cytoplasm": ("Petal", "even"), "sky": "Pantry"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Firefly", "Charge", 4), ("Koi", "Time", 3), ("Hippo", "Mass", 1))]
HIVES = []
