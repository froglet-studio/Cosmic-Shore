"""A redwood does not die where it stands. It steps back, and its children step forward.

Two thousand years, then a fire. The next spring there was a ring of shoots round the burnt wall, all of them her.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "daughters"
SEED = 1259
NAME = "Daughters"
DESCRIPTION = "The mother burnt down to a black wall a thousand years ago, and the core lies in the room she left. Round her in a ring stand eleven daughters, sprung from the same roots, every one as tall as she was. Fly in by the scar where the fire went, up the hollow of her, and out over the edge into their branches."
ORIGIN = {
    "maker": "one redwood, twice",
    "today": "a flora that withers is gone, and what was under it goes too",
    "needs": "a flora whose root outlives it, and puts up a ring of itself round the place where it stood",
}
U = W.unit(np.array([0.14, 0.97, -0.20]))
G = W.unit(np.array([0.30, 0.15, 0.94]) - U * (np.array([0.30, 0.15, 0.94]) @ U))
S = np.cross(U, G)
FOOT = -660.0
N = 60
COUNT = 11


def P(s, v, g):
    return S * s + U * v + G * g


def out(a):
    return G * math.cos(a) + S * math.sin(a)


def rim(a):
    """How high the burnt wall still stands."""
    return 260 + 190 * math.sin(a * 2 + 0.8) + 110 * math.sin(5 * a + 1.0) + 60 * math.sin(11 * a)


def scar(a, v):
    """The two doors the fire left: tall, and narrow at the top."""
    for a0, h, wide in ((0.0, 330, 0.50), (2.75, 60, 0.36)):
        d = abs((a - a0 + math.pi) % math.tau - math.pi)
        t = (v - FOOT) / (h - FOOT)
        if t < 1 and d < wide * (1 - t ** 1.6):
            return True
    return False


def shell(a, v):
    t = (v - FOOT) / 1000
    r = 520 + 150 * math.exp(-t * 5.5) - 24 * t
    f = 1 + (0.030 + 0.05 * math.exp(-t * 4)) * math.cos(12 * a) + 0.015 * math.sin(5 * a + 3 * t)
    return out(a) * r * f + U * v


def redwood(w, k, a, r, top, bark, green, crown):
    base = out(a) * r
    lean = out(a + 1.2 * math.sin(k * 2.1)) * 26
    H = top - FOOT
    at = lambda t: base * (1 - 0.05 * t) + U * (FOOT + H * t) + lean * math.sin(2.2 * t + k)
    rad = lambda t: 74 * (1 - t) ** 0.75 + 34 * math.exp(-t * 16) + 7
    w.part = "trunk"
    T.stem(w, [at(t) for t in np.linspace(0, 0.97, 24)], rad, 9, 74, bark, thick=14, fill=0.93, furrow=0.09, twist=0.5 * (1 if k % 2 else -1))
    n = 27
    for j in range(n):                                          # boughs: level low down, lifted at the top
        t = 0.47 + 0.51 * (j / (n - 1)) ** 0.92
        L = 205 * (1 - ((t - 0.47) / 0.54)) ** 0.75 + 34
        o = T.round_about(U, j * W.GOLDEN + k)
        g = W.unit(o + U * (-0.28 + 0.9 * max(0, t - 0.55)))
        p = at(t) + o * (rad(t) + 8)
        if np.linalg.norm(p + g * L) > 1165:
            L = max(0, 1160 - np.linalg.norm(p)) * 0.9
            if L < 40:
                continue
        x = np.cross(U, o)
        up = np.cross(g, x)
        up = up if up @ U > 0 else -up
        w.part = "bough"
        w.plate(p + g * L * 0.42, up, g, (13, 11, L * 0.82), bark)
        w.part = "needle"
        m = max(2, int(L / 46))
        for q in range(m):
            u = (q + 0.7) / m
            for z in (-1, 1):
                d = W.unit(x * z + g * 0.75)
                l = (62 + 34 * math.sin(math.pi * u)) * min(1, L / 120 + 0.2)
                w.plate(p + g * L * u + d * (l * 0.5 + 8) - up * 6 * u, W.unit(up + x * z * 0.25), d, (20, 9, l), crown if q == m - 1 else green)


def build(w):
    green, char, bark = W.TEAMS
    ang = [i * math.tau / N for i in range(N + 1)]
    rows = 19
    hi = [rim(a) + 30 * ((i * 7) % 3) for i, a in enumerate(ang)]

    def f(a, t):
        return shell(a, FOOT + (rim(a) - FOOT) * t)
    ts = np.linspace(0, 1, rows + 1)

    def cut(i, j):
        a = (ang[i] + ang[i + 1]) / 2
        t = (ts[j] + ts[j + 1]) / 2
        if scar(a, FOOT + (rim(a) - FOOT) * t):
            return True
        return j >= rows - 3 and (i * 7 + 3) % 4 > rows - 1 - j   # splinters
    w.part = "wall"
    T.sheet(w, f, ang, ts, lambda i, j: char, skip=cut, thick=22, fill=0.92)
    w.part = "lip"                                              # new bark rolling in over the edges of the burn
    for a0, h, wide in ((0.0, 330, 0.50), (2.75, 60, 0.36)):
        for z in (-1, 1):
            path = [shell(a0 + z * (wide * (1 - t ** 1.6) + 0.035), FOOT + (h - FOOT) * t) + out(a0 + z * wide * (1 - t ** 1.6)) * 30 for t in np.linspace(0.0, 0.985, 30)]
            w.rod(W.resample(path, 54), 54, 40, 54, bark, normal=lambda p: W.unit(p - U * (p @ U)), taper=lambda t: 1.25 - 0.5 * t)
    # the roots they all still share
    w.part = "root"
    for k in range(COUNT):
        a = math.tau * (k + 1) / (COUNT + 1)
        for q in (-1, 0, 1):
            b = lambda t, q=q: out(a + q * 0.10 * (1 - t) + 0.05 * math.sin(5 * t + k + q)) * (668 + 130 * t + 40 * abs(q) * t) + U * (FOOT - 14 - 26 * math.sin(math.pi * t) + 18 * q * t)
            w.rod([b(t) for t in np.linspace(0, 1, 6)], 40, 32, 36, bark, normal=lambda p: U)
    w.part = "duff"                                             # the floor: her own needles, a thousand years deep
    fa = [i * math.tau / 54 for i in range(55)]
    T.sheet(w, lambda a, r: out(a) * r + U * (FOOT - 60 - 46 * math.sin(r / 95 + 2 * math.sin(3 * a)) * 0.4), fa, np.linspace(120, 930, 11),
            lambda i, j: green if (i * 3 + j * 5) % 7 < 3 else char, thick=14, skip=lambda i, j: (j < 2 and i % 2) or (i * 11 + j * 7) % 13 == 0)
    tops = [800, 610, 770, 690, 800, 480, 790, 730, 640, 800, 720]
    for k in range(COUNT):
        a = math.tau * (k + 1) / (COUNT + 1) + 0.04 * math.sin(k * 2.7)
        redwood(w, k, a, 815 + 22 * math.sin(k * 1.9), tops[k], bark, green, green)
    # and in the hollow of her, their daughters
    w.part = "shoot"
    for k in range(15):
        a = 0.75 + 0.36 * k
        if scar(a, FOOT + 40):
            continue
        h = 150 + 70 * math.sin(k * 1.7)
        p = shell(a, rim(a) - 40)
        q = p - U * 20 + out(a) * 34
        w.rod([q + U * h * t for t in np.linspace(0, 1, 5)], 13, 13, h / 4, bark)
        for j in range(12):
            o = T.round_about(U, j * W.GOLDEN)
            g = W.unit(o + U * 0.35)
            t = 0.25 + 0.065 * j
            w.plate(q + U * h * t + g * 38 * (1.3 - t), W.unit(U - g * (U @ g)), g, (22, 7, 62 * (1.3 - t)), green)
    for i in range(30):
        a = i * W.GOLDEN
        r = 700 + 190 * ((i * 0.37) % 1)
        w.sow(out(a) * r + U * (FOOT - 34), U, W.BED)
    for d in T.spread(16, 80, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-140, -330, 1090).tolist(), "target": P(0, 30, 0).tolist(), "fov": 108},
    "scar": {"pos": P(60, -430, 1000).tolist(), "target": P(-20, -250, 0).tolist(), "fov": 98},
    "above": {"pos": P(330, 960, 330).tolist(), "target": P(-60, -100, -40).tolist(), "fov": 104},
    "ring": {"pos": (out(1.42) * 650 + U * -330).tolist(), "target": (out(2.5) * 760 + U * -60).tolist(), "fov": 98},
}
PARTS = {"nucleus": "Grove", "membrane": "Dragonsiege", "cytoplasm": ("Spore", "pillars"), "sky": "Pinpricks"}
FLORA = [
    {"species": "FallFern", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.6},
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 6, "sites": W.WATER, "scale": 0.6},
    {"species": "LanternCap", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Charge"), ("TreeFrog", "Mass"), ("Beetle", "Time"), ("Hummingbird", "Space"), ("Gecko", "Mass"), ("Butterfly", "Charge"))]
HIVES = []
