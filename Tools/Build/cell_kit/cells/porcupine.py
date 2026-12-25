"""A porcupine with its back to you and every quill up, and the core in the middle of them where a hug would go.

It is looking over its shoulder to see whether you have understood.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "porcupine"
SEED = 607
NAME = "It Is a No"
DESCRIPTION = "A porcupine has turned its back and put up every quill it has, with the core in the middle of them. It is looking over its shoulder at you. Fly round between two rows of quills, out along a black one and in along a white one, and thread the rattles on its tail."
PARTS = {"nucleus": "Radiolarian", "membrane": "Roots", "cytoplasm": ("Spore", "even"), "sky": "Murk"}
ORIGIN = {
    "maker": "a living porcupine, asked for something",
    "today": "a creature that will not be touched carries one long danger prism",
    "needs": "a creature that is all edges when it is worried and all fur when it is not, whose quills come away in whatever flew into it and stay there",
}
Y = W.unit(np.array([0.10, 0.98, 0.16]))
Z = W.unit(np.array([-0.94, 0.0, -0.34]) - Y * (np.array([-0.94, 0.0, -0.34]) @ Y))
X = np.cross(Y, Z)
PALE, DARK, FUR = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def quills(w):
    """Six rows, every one leaning out and back. Each is banded, dark and pale, and the bands line up in rings."""
    rows = ((26, 486, 300, 1.30, 24), (32, 500, 360, 0.95, 24), (38, 530, 420, 0.62, 25), (44, 560, 470, 0.32, 26), (50, 600, 470, 0.04, 26), (54, 640, 420, -0.26, 26))
    for r, (n, r0, L, lean, wide) in enumerate(rows):
        z0 = 210 - 118 * r
        for j in range(n):
            f = 2 * math.pi * (j + 0.5 * (r % 2)) / n
            d = X * math.cos(f) + Y * math.sin(f)
            low = max(0.0, -math.sin(f))                                   # shorter at the bottom, where it sits
            if low > 0.90 and r < 5:
                continue
            base = d * math.sqrt(max(1, r0 * r0 - z0 * z0)) + Z * z0
            g = W.unit(d + Z * lean * 0.75)
            if r < 4 and abs(math.sin(f) - 1) < 0.10 and z0 > -160:       # the head comes up here
                continue
            LL = L * (1 - 0.35 * low) * (1 + 0.07 * math.sin(j * 2.4 + r))
            k = max(4, int(LL / 50))
            for i in range(k):
                t = (i + 0.5) / k
                p = base + g * LL * t - Y * 26 * t * t
                if np.linalg.norm(p) + 30 > 1150:
                    break
                band = int(t * 5.0 + 0.5 * (r % 2)) % 2
                dom = PALE if i == k - 1 else (DARK if band else PALE) if r % 2 == 0 else (DARK if band else W.BLUE)
                w.part = "quill"
                w.plate(p, W.unit(Z - g * (Z @ g)), g, (wide * (1.15 - 0.75 * t), 15 * (1.15 - 0.5 * t), LL / k * 0.93), dom)


def body(w):
    rump = B.Body(B.path([at(0, -330, -500), at(0, -60, -620), at(0, 300, -640), at(0, 520, -600)], 30), [(0, 300), (0.35, 400), (0.7, 350), (1, 230)], [(0, 90), (0.5, 110), (1, 100)], back=Z)
    w.part = "fur"
    B.tufts(w, rump, 18, 50, lambda s, f, i, q: W.BLUE if (3 * i + q) % 17 == 0 else FUR, along=-1, out=0.12, long=1.5, thick=16, seed=5)
    for m in (-1, 1):                                                      # sitting, on two flat feet
        hip = B.Body(B.path(B.bezier([at(m * 250, -440, -330), at(m * 470, -560, -160), at(m * 420, -760, 60), at(m * 300, -830, 180)], 24), 24), [(0, 130), (0.4, 128), (0.8, 74), (1, 58)], [(0, 120), (0.4, 116), (1, 50)], back=Z)
        w.part = "leg"
        B.tufts(w, hip, 13, 40, lambda s, f, i, q: W.BLUE if (3 * i + q) % 13 == 0 else FUR, along=1, out=0.10, long=1.4, thick=15, seed=6 + m)
        c = at(m * 290, -858, 215)
        for j in range(5):
            g = W.unit(Z * 0.9 + X * ((j - 2) * 0.26 + m * 0.12))
            w.part = "toe"
            w.rod([c + X * (j - 2) * 34 + g * e for e in (4, 44, 84)], 32, 30, 38, FUR, normal=Y)
            w.part = "claw"
            w.rod([c + X * (j - 2) * 34 + g * e - Y * (e - 100) * 0.35 for e in (112, 146, 176)], 14, 14, 32, PALE, normal=Y)


class Bigger:
    """Draws into a world at a larger size about one point."""
    def __init__(self, w, c, k):
        self.w, self.c, self.k = w, np.asarray(c, float), k

    def __getattr__(self, name):
        return getattr(self.w, name)

    def __setattr__(self, name, value):
        if name == "part":
            self.w.part = value
        else:
            object.__setattr__(self, name, value)

    def plate(self, p, n, g, size, dom):
        return self.w.plate(self.c + (np.asarray(p) - self.c) * self.k, n, g, tuple(s * self.k for s in size), dom)

    def rod(self, *a, **k):
        return type(self.w).rod(self, *a, **k)

    def ring(self, *a, **k):
        return type(self.w).ring(self, *a, **k)


HEAD = at(-30, 700, 330)


def head(w):
    """Looking back over the top of it all."""
    w = Bigger(w, HEAD, 1.45)
    c = HEAD
    look = W.unit(Z * 0.90 - Y * 0.42 + X * 0.22)
    up = W.unit(Y - look * (Y @ look))
    s_ = np.cross(up, look)
    def ball(o, rx, ry, rz, n, size, dom, keep=lambda d: True):
        for q, d in enumerate(W.fibonacci(n)):
            if keep(d):
                out = W.unit(s_ * (d @ X) / rx + up * (d @ Y) / ry + look * (d @ Z) / rz)
                w.plate(o + s_ * (d @ X) * rx + up * (d @ Y) * ry + look * (d @ Z) * rz, out, W.unit(up - out * (up @ out) + s_ * 1e-3), size, dom(q, d) if callable(dom) else dom)

    muzzle = c + look * 92 - up * 44
    for m in (-1, 1):
        e = W.unit(s_ * m * 0.50 + up * 0.26 + look * 0.80)
        p = c + s_ * (e @ s_) * 148 + up * (e @ up) * 126 + look * (e @ look) * 118
        w.part = "eye"
        w.plate(p + e * 22, e, up, (42, 14, 42), W.BLUE)
        w.ring(p + e * 14, e, 50, 24, 16, 11, PALE, face="axis")
        w.part = "lid"                                                     # half shut
        w.rod([p + e * 34 + up * 20 + np.cross(e, up) * a for a in (-48, -16, 16, 48)], 22, 14, 30, DARK, normal=e)
        w.part = "ear"
        w.ring(c + s_ * m * 146 + up * 74, W.unit(look + s_ * m * 0.3), 36, 26, 14, 8, FUR, face="axis")
    nose = muzzle + look * 84 + up * 26
    w.part = "nose"
    ball(nose, 32, 22, 20, 14, (21, 12, 19), DARK, lambda d: d @ Z > -0.2)
    w.part = "tooth"
    for m in (-1, 1):
        w.rod([muzzle + look * 74 - up * (34 + a) + s_ * m * 14 for a in (0, 30, 54)], 22, 13, 26, PALE, normal=look)
    w.part = "muzzle"
    ball(muzzle, 88, 66, 74, 62, (27, 13, 27), PALE, lambda d: d @ Z > -0.1)
    w.part = "whisker"
    for m in (-1, 1):
        for j in range(4):
            g = W.unit(s_ * m + up * 0.22 * (j - 1.5) + look * 0.2)
            w.rod([muzzle + look * 50 + s_ * m * 84 + g * e for e in (10, 70, 130, 186)], 8, 8, 52, W.BLUE, normal=look)
    w.part = "head"
    ball(c, 148, 126, 118, 210, (27, 14, 30), lambda q, d: W.BLUE if q % 13 == 0 else FUR)
    w.part = "crest"                                                       # and a crest of long soft ones
    for i in range(3):
        for j in range(9):
            f = (j - 4) * 0.20
            g = W.unit(up * 0.55 - look * (0.65 + 0.2 * i) + s_ * math.sin(f) * 1.3)
            q = c - look * (30 + 40 * i) + up * 116 * math.cos(f) + s_ * 130 * math.sin(f)
            P = [q + g * e for e in (6, 56, 106, 156)]
            P = [p for p in P if np.linalg.norm(c + (p - c) * 1.45) < 1120]
            if len(P) > 1:
                w.rod(P, 17, 12, 48, PALE if (i + j) % 2 else W.BLUE, normal=up, taper=lambda u: 1.2 - 0.7 * u)


def tail(w):
    """The rattle: hollow quills, cut off short, which it shakes before it does anything else."""
    root = at(0, -560, 60)
    for i in range(3):
        for j in range(7 - i):
            f = (j - (6 - i) / 2) * 0.24
            g = W.unit(Z * (0.75 + 0.12 * i) - Y * (0.55 - 0.22 * i) + X * math.sin(f) * 1.2)
            q = root + Y * 44 * i + X * 60 * math.sin(f) + g * 60
            w.part = "stem"
            w.rod([q + g * e for e in (0, 46, 92)], 13, 13, 44, DARK, normal=Y)
            for h in range(3):
                w.part = "rattle"
                w.ring(q + g * (126 + 42 * h), g, 22, 37, 11, 6, W.BLUE if h == 1 else PALE)


def dropped(w):
    """The ground, and the ones it has already lost."""
    rng = np.random.default_rng(8)
    rm = D.Room(w)
    n = 0
    for i in range(1500):
        a, r = i * W.GOLDEN, 760 * math.sqrt((i + 0.5) / 1500)
        p = at(r * math.cos(a), -905 + 0.00018 * r * r, r * math.sin(a))
        if not 600 < np.linalg.norm(p) < 1130 or not rm.free(p, 66, 4):
            continue
        g = W.unit(X * math.cos(i * 2.1) + Z * math.sin(i * 2.1))
        if n % 3 == 0:
            for j in range(4):
                w.part = "lost quill"
                w.plate(p + g * (j - 1.5) * 44, Y, g, (24 - 4 * j, 14, 40), PALE if j % 2 else DARK)
        else:
            w.part = "leaf"
            s_ = np.cross(Y, g)
            for j, wd in enumerate((24, 40, 30)):
                for m in (-1, 1):
                    w.plate(p + g * (j - 1) * 34 + s_ * m * (wd * 0.5 + 3), W.unit(Y - s_ * m * 0.3), g, (wd, 13, 31), DARK if n % 2 else W.BLUE)
        rm.see()
        n += 1
        if n >= 120:
            break


def build(w):
    head(w)
    tail(w)
    body(w)
    quills(w)
    dropped(w)
    B.first(w, "eye", "lid", "nose", "tooth", "muzzle", "ear", "whisker", "head", "crest", "rattle", "stem", "claw", "toe", "leg", "quill", "fur", "lost quill", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 60, 1160).tolist(), "target": at(0, 20, 0).tolist(), "fov": 112},
    "look": {"pos": at(120, 700, 980).tolist(), "target": at(-30, 700, 300).tolist(), "fov": 92},
    "between": {"pos": at(-1000, 260, 420).tolist(), "target": at(0, 160, -120).tolist(), "fov": 102},
    "rattle": {"pos": at(330, -560, 940).tolist(), "target": at(-40, -520, 100).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Earthstar", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Conifer", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Teasel", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Porcupine", "Mass"), ("Porcupine", "Charge"), ("BarnOwl", "Space"), ("Longhorn", "Time"))]
HIVES = []
