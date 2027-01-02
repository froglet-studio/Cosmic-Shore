"""A honeypot ant hanging from the roof of the nest, so full of honey that the core is her tail end.

She was fed when there was plenty, and will feed the others when there is not. She does not come down.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "honeypot"
SEED = 857
NAME = "Do Not Make Her Laugh"
DESCRIPTION = "A honeypot ant is hanging by her feet from the roof, and all of that is her. When there was plenty, the others filled her up, and when there is none they will come and ask for it back. The dark plates on the core used to meet. Fly round her, up between her feet, and off along the roof past her sisters, who are doing the same thing."
PARTS = {"nucleus": "Hesstillinit", "membrane": "Beehivecut", "cytoplasm": ("Foragers", "even"), "sky": "Saguaro"}
ORIGIN = {
    "maker": "a living honeypot ant and a good year",
    "today": "what is eaten is used up by whoever ate it",
    "needs": "a larder: a creature that swells with what it is given, hangs in one place, and gives it back to its own kind when they come and ask",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROOF, HONEY, ANT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


def little_ant(w, c, g, o, k, dom, feet=None, spread=1.0):
    """An ant: c its waist, g the way it looks, o the way its back faces, k its size."""
    s_ = np.cross(o, g)
    for part, x, r, L, n in (("ant chest", 40, 46, 74, 44), ("ant head", 158, 60, 58, 54), ("ant tail", -128, 66, 92, 70)):
        w.part = part
        ball(w, c + g * x * k, (s_, o, g), (r * k, r * k, L * k), n, (29 * k, 24 * k, 29 * k), lambda q, d: W.BLUE if q % 7 == 0 else dom)
    for m in (-1, 1):
        for j, x in enumerate((86, 40, -4)):
            r = c + g * x * k + s_ * m * 36 * k
            f = feet(m, j) if feet else r + (s_ * m * 170 * spread + g * (110 - 115 * j) - o * 80) * k
            P = B.bezier([r, r + (s_ * m * 80 + o * 80) * k, f + o * 60 * k, f], 14)
            w.part = "ant leg"
            w.rod(W.resample(np.array([hold(q, 480, 1130) for q in P]), 34), 19 * k, 17 * k, 33, dom, normal=g)
        w.part = "ant feeler"
        r = c + (g * 206 + s_ * m * 26) * k
        w.rod(W.resample(np.array([hold(q, 480, 1130) for q in B.bezier([r, r + (s_ * m * 64 + o * 60) * k, r + (s_ * m * 80 + g * 110 + o * 10) * k], 10)]), 30), 14 * k, 13 * k, 28, W.BLUE, normal=o)



def roof(w):
    for q, d in enumerate(W.fibonacci(420)):
        if d @ Y < 0.62:
            continue
        r = 1085 + 26 * math.sin(6 * (d @ X) + 2 * (d @ Z))
        w.part = "roof"
        g = W.unit(np.cross(d, Z + X * 0.4 * math.sin(q * 1.3)))
        w.plate(d * r, d, g, (118, 40, 118), W.BLUE if q % 5 == 0 else ROOF)


def globe(w, c, R, n, k, open_front=False):
    """A tail blown up like a balloon, with the old plates adrift on it."""
    for q, d in enumerate(W.fibonacci(n)):
        w.part = "honey"
        w.plate(c + d * R, d, W.unit(Y - d * (Y @ d) + X * 1e-3), (R * 0.27, 14, R * 0.27), HONEY if q % 6 else W.BLUE)


def queen_size(w):
    """The one in the middle. The plates are islands now."""
    for i, (e, wd, dom) in enumerate(((0.42, 150, ANT), (0.86, 190, ANT), (1.36, 210, ANT), (1.88, 190, ANT), (2.38, 140, ANT))):
        for back in (0, 1):
            f0 = 0.0 if back == 0 else math.pi
            for a in range(-3, 4):
                for b in range(-1, 2):
                    if abs(a) == 3 and b:
                        continue
                    f = f0 + a * wd * 0.29 / (500 * max(0.35, math.sin(e)))
                    e_ = e + b * 0.085
                    d = Y * math.cos(e_) + (Z * math.cos(f) + X * math.sin(f)) * math.sin(e_)
                    w.part = "island"
                    w.plate(d * 505, d, W.unit(np.cross(d, np.cross(Y, d))), (wd * 0.25, 22, 38), dom)
    for i, e in enumerate((0.64, 1.11, 1.62, 2.13, 2.62)):                 # the stretched skin between: thin threads
        n = max(10, int(math.tau * 490 * math.sin(e) / 62))
        for j in range(n):
            f = math.tau * (j + 0.5 * (i % 2)) / n
            d = Y * math.cos(e) + (Z * math.cos(f) + X * math.sin(f)) * math.sin(e)
            w.part = "skin"
            w.plate(d * 492, d, W.unit(np.cross(Y, d)), (17, 12, 52), HONEY)
    for j in range(12):
        f = math.tau * (j + 0.5) / 12
        P = np.array([(Y * math.cos(e) + (Z * math.cos(f) + X * math.sin(f)) * math.sin(e)) * 494 for e in np.linspace(0.30, 2.80, 30)])
        w.part = "skin"
        w.rod(W.resample(P, 46), 15, 12, 46, HONEY, normal=lambda q: q)


def hanger(w, c, k, look):
    """The front half of her: chest, head and six feet in the roof."""
    g = W.unit(look)
    o = W.unit(-Y + g * (Y @ g))
    s_ = np.cross(o, g)
    w.part = "chest"
    ball(w, c, (s_, o, g), (92 * k, 84 * k, 132 * k), 100, (34 * k, 20, 34 * k), lambda q, d: W.BLUE if q % 8 == 0 else ANT)
    h = c + g * 268 * k - Y * 34 * k
    w.part = "head"
    ball(w, h, (s_, o, g), (150 * k, 128 * k, 140 * k), 150, (40 * k, 20, 40 * k), lambda q, d: W.BLUE if q % 9 == 0 else ANT)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + s_ * m * 126 * k + g * 56 * k + o * 24 * k, (s_, o, g), (46 * k, 58 * k, 58 * k), 30, (32 * k, 15, 32 * k), HONEY)
        w.part = "jaw"
        w.rod([hold(h + (g * e + s_ * m * (74 - 0.0045 * (e - 130) ** 2)) * k + o * 20 * k, 480, 1130) for e in (146, 178, 210, 242)], 36 * k, 26 * k, 30 * k, ANT, normal=o, taper=lambda t: 1.15 - 0.6 * t)
        w.part = "feeler"
        r = h + (g * 122 + s_ * m * 50) * k
        w.rod(W.resample(np.array([hold(q, 500, 1120) for q in B.bezier([r, r + (s_ * m * 150 + g * 60 + o * 30) * k, r + (s_ * m * 190 + g * 260 + o * 90) * k], 16)]), 36), 20 * k, 18 * k, 35, W.BLUE, normal=o)
        for j, x in enumerate((90, 0, -90)):
            r = c + (g * x + s_ * m * 70) * k
            f = hold(r + (s_ * m * (270 - 30 * j) + g * (170 - 170 * j)) * k + Y * 400, 1000, 1052)
            K = (r + f) / 2 + s_ * m * 120 * k - Y * 90 * k
            tube(w, (r, K, f), [(0, 34 * k), (0.5, 25 * k), (1, 14 * k)], [(0, 34 * k), (0.5, 25 * k), (1, 14 * k)], 14, 28, lambda s, a, i, q: ("leg", W.BLUE if i % 7 > 4 else ANT), hi=1060, thick=14)


def others(w):
    for k, (x, y, z, R) in enumerate(((-850, -60, -40, 200), (830, 60, -60, 215), (-60, 60, -870, 190))):
        c = hold(at(x, y, z), 480 + R, 1100 - R)
        globe(w, c, R, 96, k)
        hanger(w, c + Y * (R + 84), 0.52, at(-x * 0.5 + 200, -40, 330))
    # one who has come to ask
    little_ant(w, at(-700, 640, -160), W.unit(X * 0.80 - Y * 0.20 + Z * 0.5), W.unit(-Y * 0.9 - X * 0.42), 1.05, ANT)


def build(w):
    hanger(w, at(150, 650, 170), 1.32, at(-0.90, -0.06, 0.42))
    queen_size(w)
    others(w)
    roof(w)
    B.first(w, "eye", "jaw", "feeler", "head", "chest", "leg", "island", "skin", "ant head", "ant chest", "ant tail", "ant leg", "ant feeler", "honey", "roof")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-60, -120, 1160).tolist(), "target": at(0, 60, 0).tolist(), "fov": 114},
    "face": {"pos": at(-760, 330, 760).tolist(), "target": at(-120, 600, 200).tolist(), "fov": 88},
    "below": {"pos": at(-420, -960, 500).tolist(), "target": at(0, 60, 0).tolist(), "fov": 108},
    "sisters": {"pos": at(-1010, -240, 470).tolist(), "target": at(-300, 160, -240).tolist(), "fov": 104},
}
FLORA = [
    {"species": "RootCurtain", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "DesertRose", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GlowThreads", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Mass"), ("Ant", "Time"), ("Silverfish", "Space"), ("Beetle", "Charge"))]
HIVES = []
