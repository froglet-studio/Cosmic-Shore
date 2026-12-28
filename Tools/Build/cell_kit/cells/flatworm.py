"""A flatworm that has been cut up by a student, and has made the best of it.

Every piece grew what it was short of. They were all short of a head.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "flatworm"
SEED = 1134
NAME = "Cut It in Half If You Like"
DESCRIPTION = "You can cut it in two and there are two of it. You can cut it in two hundred. The piece with the tail grows a head and the piece with the head grows a tail, and if you only slit it part of the way you get both, side by side, and they do not always agree. It has crossed eyes and means no harm. The core is where the student left it. Fly in between two heads, round under the skirts, and say good morning to each."
PARTS = {"nucleus": "Straightdownhesaid", "membrane": "Germs", "cytoplasm": ("Spore", "even"), "sky": "Allfrill"}
ORIGIN = {
    "maker": "a living flatworm under a stone in a clean stream",
    "today": "a creature that loses a piece has lost it",
    "needs": "a creature that can be made again, whole, from any part of itself",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WORM, FRILL, GUT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


N = 5
G_ = W.unit(at(0.16, 0.12, 0.98))
E1 = W.unit(X - G_ * (X @ G_)); E2 = np.cross(G_, E1)


def lobe(k):
    a = math.pi / 2 + k / N * math.tau + 0.10 * math.sin(k * 2.2)
    o = E1 * math.cos(a) + E2 * math.sin(a)
    return a, o, np.cross(G_, o), 1.0 + 0.09 * math.sin(k * 3.1 + 1)


def lie(o, s, r, v, k):
    """A place on the worm: r along the neck, v across it. It never lies quite flat."""
    lift = 24 * math.sin(r * 0.0085 + k * 1.7) + 0.00125 * (r - 480) ** 2 - 0.0006 * v * v
    return o * r + s * (v + 26 * math.sin(r * 0.009 + k * 2.6) * (r - 540) / 700) + G_ * lift


# half the width of a neck and a head at each distance out: shoulders, neck, the two ears, a blunt nose
WIDE = [(560, 350), (640, 235), (720, 172), (790, 165), (840, 200), (884, 318), (930, 272), (985, 190), (1035, 104), (1062, 34)]


def worm(w):
    for k in range(N):
        a, o, s, z = lobe(k)
        rs = np.arange(500, 1056, 40)
        for r in rs:
            h = float(np.interp(r, [q[0] for q in WIDE], [q[1] for q in WIDE]))
            h = min(h, r * math.tan(math.pi / N) * 0.97)
            n = max(1, int(round(2 * h / 44)))
            for q in range(n):
                v = ((q + 0.5) / n * 2 - 1) * h
                p = lie(o, s, r * (0.97 + 0.03 * z), v, k)
                g = W.unit(lie(o, s, r + 6, v, k) - lie(o, s, r - 6, v, k)); c = W.unit(lie(o, s, r, v + 6, k) - lie(o, s, r, v - 6, k))
                w.part = "worm"
                w.plate(hold(p, 480, 1130), W.unit(np.cross(c, g)), g, (2 * h / n * 0.88, 14, 35), W.BLUE if (int(r) // 40 * 3 + q * 5 + k) % 11 == 0 else WORM)
        for m in (-1, 1):                                                  # and its eyes are crossed
            e = lie(o, s, 915, m * 98, k) + G_ * 30
            w.part = "eye"
            ball(w, hold(e, 480, 1120), (s, o, G_), (92, 100, 50), 60, (34, 34, 34), GUT, keep=lambda d: d[2] > 0)
            w.part = "pupil"
            w.plate(hold(e - s * m * 30 + o * 8 + G_ * 54, 480, 1130), G_, o, (62, 24, 74), W.BLUE)
        for r in range(520, 800, 38):                                      # its supper goes three ways
            for m in (0,):
                if m and r > 760:
                    continue
                v = m * float(np.interp(r, [520, 600, 760], [190, 130, 76]))
                w.part = "gut"
                w.plate(hold(lie(o, s, r, v, k) + G_ * 30, 480, 1130), G_, o, (46, 40, 35), GUT)
                if m and r % 76 == 64:
                    w.plate(hold(lie(o, s, r, v + m * 44, k) + G_ * 30, 480, 1130), G_, s, (15, 22, 54), GUT)


def frill(w):
    """The edge of it does the swimming."""
    for k in range(N):
        a, o, s, z = lobe(k)
        for m in (-1, 1):
            pts = [lie(o, s, r, m * (min(h, r * math.tan(math.pi / N) * 0.97) + 14), k) for r, h in ((r, float(np.interp(r, [q[0] for q in WIDE], [q[1] for q in WIDE]))) for r in np.linspace(585, 1062, 60))]
            R = W.resample(np.array([hold(p, 500, 1120) for p in pts]), 40)
            for i in range(1, len(R)):
                g = W.unit(R[i] - R[i - 1])
                w.part = "frill"
                w.plate(hold(R[i] + G_ * 26 * (-1) ** i + s * m * 22, 480, 1136), W.unit(G_ + s * m * 0.7), g, (60, 34, 42), W.BLUE if i % 5 == 4 else FRILL)


def pieces(w):
    """Two bits that have only just started."""
    for c, d, L in ((at(-760, -560, -420), at(0.5, 0.7, 0.2), 1.0), (at(700, 420, -620), at(-0.6, 0.6, -0.3), 0.85), (at(120, -860, -420), at(1, 0.15, 0.2), 0.7)):
        c = hold(c, 900, 1040); n_ = W.unit(c); d = W.unit(d - n_ * (d @ n_)); s = np.cross(n_, d)
        for i in range(12):
            t = i / 11
            h = L * 130 * math.sin(math.pi * (0.10 + 0.84 * t)) ** 0.7
            for q in range(4):
                v = (q - 1.5) / 2
                w.part = "piece"
                w.plate(hold(c + d * (t - 0.5) * 460 * L + s * v * h - n_ * 40 * v * v, 500, 1130), W.unit(n_ + s * v * 0.4), d, (h * 0.44, 24, 36 * L), FRILL if i < 9 else W.BLUE)
        for m in (-1, 1):
            w.part = "piece eye"
            w.plate(hold(c + d * 150 * L + s * m * 40 * L + n_ * 30, 500, 1136), n_, d, (30, 20, 36), GUT)


def build(w):
    worm(w)
    frill(w)
    pieces(w)
    B.first(w, "pupil", "eye", "gut", "worm", "frill", "piece eye", "piece")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(60, 1000, 820).tolist(), "target": at(20, 820, 60).tolist(), "fov": 96},
    "side": {"pos": at(1040, 180, 480).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
    "under": {"pos": at(-420, 300, -1040).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clubmoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Diatom", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Hydra", "Charge"), ("Mayfly", "Time"), ("Minnow", "Space"))]
HIVES = []
