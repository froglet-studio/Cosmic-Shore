"""A glass of beer from inside: ropes of bubbles growing as they rise from scratches in the glass, a head of foam packed into rooms, and the core half way up.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "cheers"
SEED = 2157
NAME = "The First One Always Goes Down Quickly"
DESCRIPTION = "Hold it up to the window a minute. The core is one bubble, about half way up a glass of beer at the end of a hot day, and it started as nothing, in a scratch, at the bottom. They all do. There is a scratch down there no longer than a word and it has let go of one every tenth of a second since the glass was filled, and each one gets fatter all the way up, and goes faster, so that they start in a crowd and arrive alone. Pick a string and climb it. At the top it is not up any more, it is rooms, thousands, all sharing walls, and the walls are running down very slowly on the inside, and every so often two rooms become one room. Come out through the head. There is a moustache up there. Somebody has said something about somebody's boat. Cheers."
ORIGIN = {
    "maker": "somebody in Mesopotamia who left some wet bread out, and drank it",
    "today": "the grass is cut",
    "needs": "strings of round things that grow as they climb, and a soft white ceiling to come up into",
}
BUBBLE, FOAM, GLASS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
Y = W.unit([0.13, 0.985, -0.10])
X = W.unit(np.array([1.0, 0.0, 0.0]) - Y * Y[0])
Z = np.cross(X, Y)


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def bubble(w, c, r, part, colour):
    """One bubble: a cage of hoops, with a bright cap where the window shines on it."""
    n = 14 if r < 45 else 24 if r < 72 else 38
    z = math.sqrt(4 * math.pi / n) * r * 0.80
    for d in W.fibonacci(n):
        p = c + d * r
        if ok(p):
            w.part = part
            w.plate(p, d, W.tangent_pair(d)[0], (z, 16, z), W.BLUE if float(d @ W.unit([0.5, 0.7, 0.5])) > 0.80 else colour)


def strings(w):
    """The strings: from a scratch on the floor, each bubble bigger than the last and further from it."""
    feet = [(620, 0.2), (660, 1.05), (560, 1.9), (690, 2.75), (610, 3.55), (650, 4.35), (580, 5.2), (330, 0.7), (300, 2.6), (340, 4.7)]
    for k, (r0, f) in enumerate(feet):
        y, r, i = -800.0 + 60 * (k % 3), 15.0, 0
        while y < 430:
            wob = 26 * math.sin(i * 1.3 + k)
            q = at((r0 + wob) * math.cos(f + 0.00012 * y), y, (r0 + wob) * math.sin(f + 0.00012 * y))
            if np.linalg.norm(q) > 470 + r and np.linalg.norm(q) < 1130 - r:
                bubble(w, q, r, "bubble", BUBBLE)
            gap = 2.1 * r + 26 + 5.5 * i
            y += gap
            r = min(82.0, r * 1.14 + 1.5)
            i += 1
        for j in range(3):                                                   # the scratch it comes out of
            p = at(r0 * math.cos(f) + 40 * (j - 1), -842 + 60 * (k % 3), r0 * math.sin(f))
            if ok(p):
                w.part = "scratch"
                w.plate(p, Y, X + Z * 0.4, (22, 18, 40), GLASS)


def head(w):
    """The head: rooms packed together, small underneath and large on top, sharing their walls, with a bite out of one side."""
    rng = np.random.default_rng(SEED)
    put = []
    for t in range(30000):
        if len(put) > 95:
            break
        u = rng.uniform(0, 1)
        y = 470 + 480 * u
        s = 74 + 62 * u
        r = math.sqrt(rng.uniform(0, 1)) * 800
        f = rng.uniform(0, math.tau)
        q = at(r * math.cos(f), y, r * math.sin(f))
        if not 470 + s < np.linalg.norm(q) < 1150 - 0.9 * s or math.hypot(r * math.cos(f) - 420, r * math.sin(f) - 700) < 430:
            continue
        if any(np.linalg.norm(q - p) < 0.80 * (s + z) for p, z in put):
            continue
        put.append((q, s))
    C = np.array([p for p, _ in put])
    R = np.array([z for _, z in put])
    for k, (c, s) in enumerate(put):
        n = max(20, int(s * s / 270))
        z = math.sqrt(4 * math.pi / n) * s * 0.84
        for d in W.fibonacci(n):
            p = c + d * s
            dd = np.linalg.norm(C - p, axis=1) / R
            dd[k] = 9
            if dd.min() < 0.97 or not ok(p) or float(d @ Y) < -0.86 and k % 2:
                continue
            w.part = "foam"
            w.plate(p, d, W.tangent_pair(d)[0], (z, 12, z), W.BLUE if float(d @ Y) > 0.72 else FOAM)


def glass(w):
    """The glass: tall flutes with gaps between, a thick foot and a rim."""
    for j in range(20):
        f = math.tau * j / 20
        d = X * math.cos(f) + Z * math.sin(f)
        if 0.72 < f < 1.95:
            continue
        for i in range(-10, 8):
            y = i * 80.0
            r = 830 + 0.10 * y
            if math.hypot(r, y) > 1140:
                continue
            p = d * r + Y * y
            if ok(p):
                w.part = "flute"
                w.plate(p, d, Y, (104, 12, 75), W.BLUE if i % 9 == 0 else GLASS)
    for r in range(1, 9):
        m = max(6, int(math.tau * r * 92 / 84))
        for j in range(m):
            f = math.tau * j / m
            p = (X * math.cos(f) + Z * math.sin(f)) * r * 92 - Y * 900
            if ok(p) and (r + j) % 3:
                w.part = "foot"
                w.plate(p, Y, X * math.cos(f) + Z * math.sin(f), (76, 14, 80), GLASS)


def build(w):
    strings(w)
    head(w)
    glass(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "scratch", "bubble", "foam", "flute", "foot")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(330, -120, 1080), at(0, 60, 0), 114),
    "string": eye(at(330, -640, 640), at(-200, 60, -100), 108),
    "head": eye(at(480, 360, 860), at(-60, 560, 0), 106),
    "far": eye(at(-560, 60, -960), at(0, 40, 0), 110),
}
PARTS = {"nucleus": "Threeyearsrunning", "membrane": "Bigtank", "cytoplasm": ("Uncorked", "beads"), "sky": "Drifters"}
FLORA = [
    {"species": "Mistletoe", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Time", 4), ("Hippo", "Mass", 1), ("Firefly", "Charge", 4), ("Tern", "Space", 3))]
HIVES = []
