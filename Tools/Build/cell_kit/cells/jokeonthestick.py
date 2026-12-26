"""An ice lolly with a bite gone and the core frozen in the middle of it: clear ice in long needles, a stick with half a joke on it, and drips.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "jokeonthestick"
SEED = 2089
NAME = "There Is a Joke on the Stick"
DESCRIPTION = "You can only see the first half of it. It says why did the. The rest is still in the ice, and the only way to get to it is the way that everybody has always done it. The core is a strawberry, a real one, and it went in whole. Fly in where the bite is. That was one bite, with the front teeth, by a person who does not feel pain. The ice grew inwards from the mould, all at the same time, in long thin needles, and pushed the colour along in front of it, and that is why the middle is the best bit. It is a hot day. It has started to go down one side. There is a drip on the way to the elbow, and there is a wasp, and there are perhaps four minutes left. Why did the what."
ORIGIN = {
    "maker": "a van that has not turned its music off",
    "today": "it is the first of the summer, and it cost how much",
    "needs": "a wall of needles that all point at the middle, with one big smooth hole in it",
}
ICE, FRUIT, STICK = W.TEAMS
Y = W.unit([0.20, 0.97, 0.12])
Z = W.unit(np.array([-0.18, 0.0, 1.0]) - Y * float(np.array([-0.18, 0.0, 1.0]) @ Y))
X = np.cross(Y, Z)
UP = np.array([0.0, 1.0, 0.0])
TOP, FOOT = 560.0, -640.0
BITE = np.array([300.0, 520.0, 560.0])


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def side(f, k=1.0):
    """The outline of the lolly, a round-cornered oblong, at angle f: a point and the way out."""
    c, s = math.cos(f), math.sin(f)
    r = (abs(c / 690) ** 4 + abs(s / 560) ** 4) ** (-0.25)
    n = np.array([c * abs(c) ** 2 / 690, s * abs(s) ** 2 / 560])
    n /= np.linalg.norm(n)
    return r * c * k, r * s * k, n


def eaten(x, y, z):
    """Inside one of the three scallops of the bite."""
    return any(np.linalg.norm(np.array([x, y, z]) - BITE - o) < r for o, r in (
        (np.array([0.0, 0.0, 0.0]), 590), (np.array([-520.0, 90.0, 60.0]), 420), (np.array([190.0, -470.0, 40.0]), 400)))


def ice(w):
    """The outside in ribs, and behind it needles of ice, all pointing in."""
    n = 64
    for i in range(16):
        y = FOOT + 78 * (i + 0.5)
        k = 1.0 if y < 260 else math.sqrt(max(0.02, 1 - ((y - 260) / 420) ** 2))
        for j in range(n):
            f = math.tau * (j + 0.5) / n
            x, z, m = side(f, k)
            rib = 16 if j % 4 < 2 else 0
            if eaten(x, y, z) or k < 0.4:
                continue
            out = W.unit(X * m[0] + Z * m[1] + Y * max(0.0, (y - 260) / 420) * 0.9)
            p = at(x, y, z) + out * rib
            arc = math.hypot(*(np.array(side(f + 0.02, k)[:2]) - np.array(side(f - 0.02, k)[:2]))) / 0.04 * math.tau / n
            if ok(p):
                w.part = "outside"
                w.plate(p, out, Y, (arc * 0.92, 12, 73), W.BLUE if j % 4 == 0 else ICE)
    rng = np.random.default_rng(SEED)
    for d in W.fibonacci(230):
        d = W.unit(d + rng.normal(size=3) * 0.05)
        x, y, z = d @ X, d @ Y, d @ Z
        f = math.atan2(z, x)
        bx, bz, _m = side(f)
        flat = math.hypot(x, z)
        far = min(math.hypot(bx, bz) / max(flat, 1e-3), (TOP if y > 0 else -FOOT) / max(abs(y), 1e-3)) - 60
        a, b = 455 + rng.uniform(0, 90), far
        if b - a < 60:
            continue
        m = max(1, int((b - a) / 95))
        for i in range(m):
            t = a + (b - a) * (i + 0.5) / m
            q = d * t
            if ok(q) and not eaten(q @ X, q @ Y, q @ Z):
                w.part = "needle"
                w.plate(q, W.tangent_pair(d)[0], d, (13 + 16 * (i + 1) / m, 13, (b - a) / m * 0.93), FRUIT if i < m * 0.45 else ICE)


def bitten(w):
    """The floor of the bite: smooth, with the marks of the teeth in it, in the colour of the fruit."""
    for o, r in ((np.array([0.0, 0.0, 0.0]), 590), (np.array([-520.0, 90.0, 60.0]), 420), (np.array([190.0, -470.0, 40.0]), 400)):
        c = BITE + o
        for i, d in enumerate(W.fibonacci(int(r * r / 900))):
            q = c + d * (r + 6)
            f = math.atan2(q[2], q[0])
            bx, bz, _m = side(f)
            if math.hypot(q[0], q[2]) > math.hypot(bx, bz) * 0.97 or q[1] > TOP or eaten(*q):
                continue
            p = at(*q)
            if ok(p):
                w.part = "bite"
                w.plate(p, X * d[0] + Y * d[1] + Z * d[2], Y, (62, 11, 62), FRUIT if i % 6 else W.BLUE)


def stick(w):
    """The stick, with the joke, and the drips."""
    for i in range(-2, 3):
        for j in range(9):
            y = FOOT - 20 - 56 * j
            half = 2 if j < 7 else 1 if j < 8 else 0
            if abs(i) > half:
                continue
            for s in (-1, 1):
                p = at(i * 62, y, s * 26)
                if ok(p):
                    w.part = "stick"
                    w.plate(p, Z * s, Y, (59, 20, 53), STICK)
    word = ("#.#.#.#.#", "#.#.###.#", "###.#.#.#")
    for r, row in enumerate(word):
        for c, ch in enumerate(row):
            p = at(124 - 31 * c, FOOT - 120 - 36 * r, 48)
            if ch == "#" and ok(p):
                w.part = "joke"
                w.plate(p, Z, Y, (25, 12, 32), W.BLUE)
    rng = np.random.default_rng(SEED + 1)
    for f, long in ((2.2, 5), (2.75, 8), (1.2, 4), (4.0, 6), (5.2, 7), (0.2, 5)):
        x, z, m = side(f)
        out = X * m[0] + Z * m[1]
        for i in range(long):
            y = -260 - 62 * i
            p = at(x, y, z) + out * (44 + 5 * math.sin(i))
            if ok(p) and y > FOOT - 120:
                w.part = "drip"
                w.plate(p, out, Y, (46 + 5 * i, 34, 58), STICK)
        c = at(x, FOOT - 130 - 60 * rng.random(), z) + out * 30
        for d in W.fibonacci(14):
            if ok(c + d * 44):
                w.part = "drip"
                w.plate(c + d * 44, d, W.tangent_pair(d)[0], (38, 14, 38), STICK)


def build(w):
    bitten(w)
    stick(w)
    ice(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "joke", "bite", "stick", "drip", "outside", "needle")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(300, 560, 930), at(0, -90, 0), 112),
    "bite": eye(at(-330, 420, 860), at(260, -160, -60), 100),
    "stick": eye(at(-260, -760, 780), at(0, -330, 0), 106),
    "above": eye(at(-100, 1100, 160), [0, 0, 0], 108, Z * -1),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Scales", "cytoplasm": ("Snowflake", "layers"), "sky": "Marbling"}
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "PricklyPear", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Penguin", "Mass", 3), ("Tern", "Space", 3), ("Ladybird", "Charge", 4), ("Hummingbird", "Time", 3))]
HIVES = []
