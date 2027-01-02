"""A fire extinguisher cut open: the round-topped can, the dip tube, the squeezed handle with its pin just out, and a great cloud leaving by the horn.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "pullthepin"
SEED = 2143
NAME = "It Said to Read This First"
DESCRIPTION = "There are instructions. They are on the front, with a little drawing, and they were written by somebody very calm. Pull the pin. The pin is out, it is over there, spinning, on its ring. Aim at the bottom of the fire, not the top, everybody goes for the top. Squeeze. The core has been sitting in the dark in a can for eleven years with the weight of a small car leaning on it from every side, thinking about this, and it was not ready either. Go up the middle pipe, that is the only way out. Round the bend at the handle. Along the hose. And then it is enormous, and white, and extremely loud, and you cannot see the kitchen. It was a very small pan. It is all right. It has gone out. Open a window."
ORIGIN = {
    "maker": "a captain in Norwich who watched some firemen fail to reach the fourth floor",
    "today": "somebody rang to say they would be late, and the chips were on",
    "needs": "a tall can with a pipe up the middle of it, and something at the top that will not go back in",
}
CAN, CLOUD, BRASS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
A = W.unit([-0.22, 0.96, 0.10])
Z = W.unit(np.array([0.16, 0.0, 0.98]) - A * float(np.array([0.16, 0.0, 0.98]) @ A))
X = np.cross(A, Z)
R = 500.0


def at(x, a, z):
    return X * x + A * a + Z * z


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def band(w, a, r, m, size, tilt, part, colour, skip=lambda j: False, pale=lambda j: False):
    for j in range(m):
        if skip(j):
            continue
        f = math.tau * j / m
        d = X * math.sin(f) + Z * math.cos(f)
        p = A * a + d * r
        if ok(p):
            w.part = part
            w.plate(p, d * math.cos(tilt) + A * math.sin(tilt), A * math.cos(tilt) - d * math.sin(tilt), (math.tau * r / m * 0.93, size[0], size[1]), W.BLUE if pale(j) else colour)


def can(w):
    """The can, with a wide piece cut out of the front, a shoulder, a collar and a foot."""
    cut = lambda j: j < 9 or j > 33
    for i in range(-10, 5):
        a = i * 78.0
        ends = i in (-10, 4)
        band(w, a, R, 42, (12, 72), 0, "can", CAN, (lambda j: False) if ends else cut, lambda j: i in (-9, 3) or 18 <= j <= 24 and -5 <= i <= 0 and (i + j) % 2 == 0)
    for i in range(1, 6):
        t = i / 5 * math.pi / 2 * 0.86
        r = R * math.cos(t)
        band(w, 330 + 300 * math.sin(t), r, max(8, int(math.tau * r / 74)), (12, 82), t, "can", CAN, (lambda j: j < 4) if i < 4 else (lambda j: False))
    for r in (455, 380):
        band(w, -800, r, 36, (12, 66), math.pi / 2, "can", W.BLUE)


def pipe(w, pts, r, m, part, colour, step=62):
    pts = land.smooth(pts, step) if hasattr(land, "smooth") else W.resample(np.asarray(pts, float), step)
    g = np.gradient(pts, axis=0)
    a = W.tangent_pair(g[0])[0]
    for k, p in enumerate(pts):
        h = W.unit(g[k])
        a = W.unit(a - h * float(a @ h))
        b = np.cross(h, a)
        for j in range(m):
            f = math.tau * j / m
            d = a * math.cos(f) + b * math.sin(f)
            c = p + d * r
            if ok(c):
                w.part = part
                w.plate(c, d, h, (math.tau * r / m * 0.93, 14, step * 0.92), W.BLUE if k % 6 == 0 else colour)
    return pts[-1], W.unit(g[-1])


def curve(p, q, u, v, n=24):
    p, q, u, v = (np.asarray(x, float) for x in (p, q, u, v))
    t = np.linspace(0, 1, n)[:, None]
    return (2 * t ** 3 - 3 * t ** 2 + 1) * p + (t ** 3 - 2 * t ** 2 + t) * u + (3 * t ** 2 - 2 * t ** 3) * q + (t ** 3 - t ** 2) * v


def works(w):
    """The brass: the pipe down inside, the neck, two handles squeezed together, the dial, and the pin on its ring, out."""
    pipe(w, [at(-452, a, -150) for a in np.linspace(-740, 330, 18)], 40, 6, "tube", BRASS)
    band(w, 676, 118, 11, (24, 66), 0, "neck", BRASS)
    band(w, 742, 118, 11, (24, 66), 0, "neck", BRASS)
    for i in range(9):
        for y, lean in ((800, 0.05), (905, 0.20)):
            x = 60 + 58 * i
            for z in (-34, 34):
                p = at(x, y + lean * x - 0.0002 * x * x, z)
                if ok(p):
                    w.part = "handle"
                    w.plate(p, A, X, (62, 26, 54), BRASS)
    c = at(620, 1010 - 120, -230)
    ring = [c + X * 92 * math.cos(f) + A * 92 * math.sin(f) for f in np.linspace(0, math.tau, 40)]
    w.part = "pin"
    w.rod([p for p in ring if ok(p, 470, 1130)], 28, 28, 44, W.BLUE)
    w.rod([c + X * (-96 - 20 * k) - A * 6 * k for k in range(10)], 26, 26, 50, W.BLUE)
    c = at(0, 560, 330)
    for k in range(12):
        f = math.tau * k / 12
        p = c + (X * math.cos(f) + A * math.sin(f)) * 74 + Z * 40
        if ok(p):
            w.part = "dial"
            w.plate(p, Z, X * math.cos(f) + A * math.sin(f), (36, 20, 30), BRASS)


def going(w):
    """The hose, the horn, and what comes out of it: puffs that swell and roll as they go."""
    pts = curve(at(-120, 770, 0), at(-760, 120, 330), at(-1500, 420, 200), at(300, -1500, 300), 30)
    end, h = pipe(w, pts, 46, 7, "hose", BRASS, 60)
    aim = W.unit(at(0.10, -0.80, 0.58))
    a, b = W.tangent_pair(aim)
    for i in range(4):
        r = 58 + 32 * i
        m = 8 + 2 * i
        for j in range(m):
            f = math.tau * j / m
            d = a * math.cos(f) + b * math.sin(f)
            p = end + aim * (30 + 62 * i) + d * r
            if ok(p):
                w.part = "horn"
                w.plate(p, d - aim * 0.5, aim + d * 0.5, (math.tau * r / m * 0.92, 15, 64), BRASS)
    rng = np.random.default_rng(SEED)
    puffs = []
    o = end + aim * 250
    for t in range(4000):
        if len(puffs) > 25:
            break
        s = rng.uniform(0, 1) ** 0.8
        r = 58 + 95 * s
        c = o + aim * (640 * s) + X * 640 * s ** 1.6 + (a * rng.normal() + b * rng.normal()) * (50 + 190 * s) - UP * 90 * s
        if np.linalg.norm(c - at(120, 180, 1110)) < 560:                      # the way in stays clear
            continue
        if not 470 + r < np.linalg.norm(c) < 1150 - r * 0.8 or any(np.linalg.norm(c - q) < 0.78 * (r + z) for q, z in puffs):
            continue
        puffs.append((c, r))
    for c, r in puffs:
        for i, d in enumerate(W.fibonacci(max(16, int(r * r / 300)))):
            p = c + d * r
            if not ok(p) or any(np.linalg.norm(p - q) < z * 0.94 for q, z in puffs if q is not c):
                continue
            z = math.sqrt(4 * math.pi / max(16, int(r * r / 300))) * r * 0.86
            w.part = "cloud"
            w.plate(p, d, W.tangent_pair(d)[0], (z, 13, z), W.BLUE if float(d @ UP) > 0.62 else CLOUD)


def build(w):
    works(w)
    going(w)
    can(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "pin", "dial", "neck", "handle", "hose", "horn", "tube", "cloud", "can")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(120, 180, 1110), at(0, 60, 0), 114),
    "top": eye(at(820, 660, 560), at(60, 680, 0), 100),
    "cloud": eye(at(-1020, -80, 420), at(-200, -80, 560), 104),
    "back": eye(at(560, 260, -930), at(0, 40, 0), 108),
}
PARTS = {"nucleus": "Rockets", "membrane": "Thisoneisoverdue", "cytoplasm": ("Herebe", "streams"), "sky": "Nearlycalm"}
FLORA = [
    {"species": "PricklyPear", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banksia", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Penguin", "Mass", 2), ("Firefly", "Charge", 4), ("Hare", "Time", 3), ("Starling", "Space", 4))]
HIVES = []
