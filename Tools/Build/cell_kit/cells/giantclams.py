"""Giant clams, thrown open to the light. Each shell is five deep folds meeting in a zigzag lip, and out of it spills the mantle, a
soft broad border in its own colour with eyes all along its edge.

You fly into them. A gape is wide enough for a vessel, the hall inside is deeper than it looks, and there is a pearl at the bottom
of the largest.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "giantclams"
SEED = 102
NAME = "Giant Clams"
DESCRIPTION = "Great folded shells gape open all over the core, each with a glowing lip. Drop into one, round the pearl, and be out again before it remembers to shut."
PARTS = {"nucleus": "Druse", "membrane": "Foam", "cytoplasm": ("Drop", "even"), "sky": "Nursery"}
ORIGIN = {
    "maker": "a living garden: each one farms the light in its own lip and has grown for as long as the core has shone",
    "today": "a plant opens once and stays open",
    "needs": "a shell that shuts slowly when something is inside it, so that the pearl is worth the most to whoever waits longest",
}


class Clam:
    """Two folded valves on one hinge. p(m, x, t): a point of valve m, x from -1 to 1 along the hinge, t from the hinge to the lip."""

    def __init__(self, d, turn, size, gape):
        self.d, self.size, self.gape = d, size, gape
        u, v = W.tangent_pair(d)
        self.b = u * math.cos(turn) + v * math.sin(turn)
        self.n = np.cross(d, self.b)
        self.base = d * (436 + size * 0.06)

    def p(self, m, x, t, out=0.0):
        S = self.size
        fold = math.cos(2.5 * math.tau * x)
        rise = S * 1.12 * t * (1 - 0.42 * abs(x) ** 2.4) + S * 0.085 * fold * t * t * -1
        away = S * (0.62 * math.sin(math.pi * 0.62 * t) * (1 - 0.45 * x * x) + self.gape * t * t) + S * 0.095 * fold * t * m
        long = S * 0.92 * x * (0.42 + 0.58 * math.sin(math.pi * 0.5 * min(1, t * 1.25)))
        c = self.base + self.d * rise + self.n * m * (away + out) + self.b * long
        return c

    def frame(self, m, x, t):
        h = 0.02
        a = self.p(m, x + h, t) - self.p(m, x - h, t)
        c = self.p(m, x, min(1, t + h)) - self.p(m, x, max(0, t - h))
        nn = W.unit(np.cross(a, c))
        return (nn if nn @ self.n * m > 0 else -nn), W.unit(c), np.linalg.norm(a) / (2 * h), np.linalg.norm(c) / (min(1, t + h) - max(0, t - h))


def clam(w, c, team, soft, pearl):
    S = c.size
    rows, cols = max(4, int(S * 1.25 / 42)), max(10, 5 * int(round(S * 2.1 / 5 / 36)))
    w.part = "shell"
    for m in (-1, 1):
        w.part = "shell"
        for i in range(rows):
            t = (i + 0.6) / rows
            for k in range(cols):
                x = ((k + 0.5) / cols * 2 - 1) * 0.985
                q = c.p(m, x, t)
                if np.linalg.norm(q) < 452:
                    q = W.unit(q) * 452
                nn, al, wide, tall = c.frame(m, x, t)
                w.plate(q, nn, al, (wide * 2 / cols * 0.97 * 0.86, 11, tall / rows * 0.88), W.BLUE if i == rows - 1 else team)
        if S > 105:                                          # flutes: scoops of shell standing off the folds
            w.part = "scute"
            for f in (-0.8, -0.4, 0.0, 0.4, 0.8):
                for i in range(1, rows - 1, 2):
                    t = (i + 0.6) / rows
                    nn, al, wide, _t = c.frame(m, f, t)
                    w.plate(c.p(m, f, t) + nn * m * m * 17 + al * 9, W.unit(nn - al * 0.8), al + nn * 0.8, (S * 0.15 * (0.5 + t), 7, S * 0.12), team)
            w.part = "shell"
        # the mantle: smooth broad bands that follow the lip's own folds, one lying out over it and one down inside
        w.part = "mantle"
        n = max(10, int(S * 3.0 / 30))
        for layer in ((0, 1) if S > 105 else (0,)):
            wide = S * (0.17 if layer == 0 else 0.13)
            m_ = 5 * max(2, int(round(S * 2.6 / 5 / (30 if S > 105 else 22))))
            for k in range(m_):
                x = ((k + 0.5) / m_ * 2 - 1) * 0.97
                nn, al, _a, _c = c.frame(m, x, 0.96)
                run = c.p(m, x + 0.01, 1) - c.p(m, x - 0.01, 1)
                if layer == 0:                               # over the lip, turned outward like a cuff
                    q, face = c.p(m, x, 1.0) + al * S * 0.05 + nn * S * 0.05, al + nn * 0.35
                else:
                    q, face = c.p(m, x, 0.86) - nn * S * 0.055, -nn
                w.plate(q, face, np.cross(face, run), (np.linalg.norm(run) * 100 * 0.97 / m_ * 0.92, 9, wide), soft)
        if S > 105:
            w.part = "eye"
            for k in range(2, n, 7):
                x = ((k + 0.5) / n * 2 - 1) * 0.94
                q = c.p(m, x, 0.985) - c.n * m * S * 0.10 + c.d * (S * 0.055 + 24)
                w.add(q, W.frame(c.d, c.b), (9, 9, 9), W.TEAMS[(W.TEAMS.index(soft) + 1) % 3])
    if pearl:
        w.part = "pearl"
        o = c.base + c.d * S * 0.40
        R = S * 0.15
        for g in W.fibonacci(38):
            w.plate(o + g * R, g, W.tangent_pair(g)[0], (R * 0.50, 5, R * 0.50), W.BLUE if g @ c.d > 0.55 else W.TEAMS[(W.TEAMS.index(soft) + 1) % 3])
    elif S > 105:
        w.sow(c.base + c.d * S * 0.22, c.d, W.BASKET)
    w.sow(c.p(1, 0.2, 0.5, 26), c.n, W.LEDGE)


def beds(w):
    rng = np.random.default_rng(SEED)
    spots = []
    for want, size in ((7, 325), (11, 205), (18, 118), (30, 64)):
        got = 0
        for _ in range(9000):
            d = W.unit(rng.normal(size=3))
            a = size * 1.02 / (436 + size * 0.75)
            if all(math.acos(float(np.clip(d @ e, -1, 1))) > (a + q) * 0.93 for e, q, _s in spots):
                spots.append((d, a, size))
                got += 1
                if got == want:
                    break
    flow = D.wander(8, 0.9)
    for k, (d, _a, size) in enumerate(spots):
        u, v = W.tangent_pair(d)
        g = flow(d)
        c = Clam(d, math.atan2(g @ v, g @ u) + rng.normal(0, 0.35), size * rng.uniform(0.92, 1.04), 0.16 if k % 3 else 0.30)
        clam(w, c, W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], size > 300 and k % 2 == 0)
    return spots


def rubble(w, spots):
    """The ground: branched coral fingers lying where they broke, every one a little fork."""
    rng = np.random.default_rng(SEED + 1)
    w.part = "rubble"
    foot = np.array([d for d, _a, _s in spots])
    size = np.array([s for _d, _a, s in spots])
    n = 0
    for d in D.scatter(rng, 260, 0.088, ok=lambda d: (np.arccos(np.clip(foot @ d, -1, 1)) * 440 > size * 0.52 + 24).all(), tries=9000):
        u, v = W.tangent_pair(d)
        a = rng.uniform(0, math.tau)
        g = u * math.cos(a) + v * math.sin(a)
        s = np.cross(d, g)
        t = W.TEAMS[int(3 + 2.2 * math.sin(4 * d[0] - 3 * d[1])) % 3]
        w.add(W.unit(d * 440 - g * 9) * 437, W.frame(g, d), (12, 11, 27), t)
        for m in (-1, 1):
            f = W.unit(g + s * m * 0.7 + d * 0.35)
            w.add(W.unit(d * 440 + g * 14 + s * m * 9) * 441, W.frame(f, d), (9, 9, 24), W.BLUE if m > 0 and n % 3 == 0 else t)
        n += 1
        if n % 5 == 0:
            q = W.unit(d + s * 0.05)
            w.sow(q * 424, q, (W.BED, W.CLIMB)[n // 5 % 2])


def glass(w):
    """Over the clams, shoals of glass fish hanging in the same light, all turned one way in each shoal."""
    rng = np.random.default_rng(SEED + 2)
    rm = D.Room(w)
    w.part = "glass fish"
    for k, c in enumerate(D.scatter(rng, 26, 0.62)):
        r = rng.uniform(860, 1040)
        z = W.unit(np.cross(c, W.unit(rng.normal(size=3))))
        b = np.cross(c, z)
        t = W.TEAMS[k % 3]
        for i in range(13):
            f, q = i * 2.4, 27 * math.sqrt(i)
            p = c * (r + 32 * math.sin(1.9 * i)) + z * q * 1.5 * math.cos(f) + b * q * 1.2 * math.sin(f)
            if not rm.free(p, 34, 24):
                continue
            y = W.unit(z + b * 0.18 * math.sin(i))
            o = W.unit(p)
            w.plate(p, np.cross(y, o), y, (19, 6, 33), t)
            for m in (-1, 1):
                w.add(p - y * 24 + o * m * 7, W.frame(-y + o * m * 0.8, np.cross(y, o)), (7, 4, 17), W.BLUE if m > 0 else t)


def build(w):
    spots = beds(w)
    rubble(w, spots)
    glass(w)
    B.plots(w, W.BASKET, 9, air=(700, 900))
    B.plots(w, W.WATER, 9, air=(760, 1090))
    room.open_starts(w)


_c = W.unit(np.random.default_rng(SEED).normal(size=3))
_p, _q = W.tangent_pair(_c)
SHOTS = {
    "whole": {"pos": (W.unit(_c + _p * 0.5) * 1240).tolist(), "target": [0, 0, 0], "fov": 84},
    "gape": {"pos": (_c * 1120 + _p * 160).tolist(), "target": (_c * 560).tolist(), "fov": 74},
    "between": {"pos": (W.unit(_c + _q * 0.85) * 700).tolist(), "target": (W.unit(_c * 0.6 + _q * 0.2 + _p) * 620).tolist(), "fov": 92},
    "far side": {"pos": (W.unit(-_c + _q * 0.4) * 1080).tolist(), "target": (-_c * 420).tolist(), "fov": 86},
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "TubeWorm", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Ivy", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Turtle", "Time"), ("Turtle", "Space"), ("Ray", "Mass"), ("Seahorse", "Time"), ("Tadpole", "Charge"), ("Wisp", "Time"))]
HIVES = []
