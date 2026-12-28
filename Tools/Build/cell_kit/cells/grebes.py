"""Two grebes standing up on the water breast to breast, each with a beakful of weed, and the core between them.

They have been shaking their heads at each other for most of the morning. Now this.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "grebes"
SEED = 983
NAME = "May I Have the Pleasure"
DESCRIPTION = "Two grebes who like each other dive down, come up with a beakful of weed, and rush together until they are standing on the water chest to chest. It lasts a few seconds and settles everything. The core is between them. Fly under the arch of their necks, round one, round the other, and out low over the rings on the water."
PARTS = {"nucleus": "Hesqueaks", "membrane": "Bigjelly", "cytoplasm": ("Reedbed", "layers"), "sky": "Rushes"}
ORIGIN = {
    "maker": "two living grebes and the pond they live on",
    "today": "two creatures of one kind meet only to make another",
    "needs": "a dance: two creatures of one kind that find each other, copy each other move for move, and are a pair from then on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WEED, CROWN, BREAST = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def grebe(w, m):
    """Standing on its own feet's paddling, m = 1 at the left of the picture."""
    P = (at(560 * m, -700, 90), at(720 * m, -470, 60), at(660 * m, -60, 60), at(610 * m, 180, 60), at(560 * m, 330, 60))
    b = tube(w, P, [(0, 60), (0.25, 176), (0.55, 170), (0.85, 104), (1, 64)], [(0, 60), (0.25, 150), (0.55, 146), (0.85, 96), (1, 60)], 20, 46,
             lambda s, f, i, q: ("back", CROWN) if math.cos(f) < -0.15 else ("breast", W.BLUE if (3 * i + q) % 13 == 0 else BREAST), back=X * -m, lo=520, hi=1125, thick=22)
    N = (at(560 * m, 330, 60), at(640 * m, 480, 60), at(600 * m, 640, 60), at(430 * m, 700, 60))
    tube(w, N, [(0, 60), (0.5, 46), (1, 44)], [(0, 60), (0.5, 46), (1, 44)], 11, 34,
         lambda s, f, i, q: ("nape", CROWN) if (f % math.tau) and math.cos(f) > 0.25 else ("throat", BREAST), back=X * m, lo=520, hi=1125, thick=20)
    h = at(405 * m, 712, 60)
    g = W.unit(at(-1.0 * m, -0.05, 0.10))
    o = W.unit(Y - g * (Y @ g))
    s_ = np.cross(o, g)
    w.part = "head"
    ball(w, h, (s_, o, g), (66, 68, 88), 76, (32, 18, 32), lambda q, d: CROWN if d @ o > 0.25 else BREAST)
    for k in (-1, 1):
        w.part = "eye"
        e = h + s_ * k * 70 + g * 34 + o * 6
        w.plate(e, s_ * k, g, (28, 22, 28), WEED)
        w.ring(e, s_ * k, 32, 17, 15, 9, W.BLUE, face="axis")
        for i in range(9):                                                 # the ruff, and two horns
            a = -1.9 + 1.55 * i / 8
            d = W.unit(o * math.sin(a) - g * 0.75 * math.cos(a) + s_ * k * 0.55)
            w.part = "ruff"
            for L, wd, dom in ((98, 29, BREAST), (136, 38, BREAST), (176, 46, CROWN)):
                w.plate(h - g * 26 + d * L, W.unit(s_ * k + g * 0.35), d, (wd, 16, 33), dom)
        w.part = "horn"
        for i in range(4):
            d = W.unit(o * 0.85 - g * (0.35 + 0.24 * i) + s_ * k * 0.32)
            w.rod([h + d * L for L in (78, 116, 152, 184)], 27, 15, 35, CROWN, normal=s_, taper=lambda t: 1.1 - 0.4 * t)
    w.part = "bill"
    for k in (-1, 1):
        w.rod([h + g * L + o * k * 11 for L in (100, 136, 172, 206)], 30, 17, 33, CROWN, normal=o, taper=lambda t: 1.25 - 0.8 * t)
    c = h + g * 186                                                        # the weed
    for i in range(13):
        a = -1.25 + 2.5 * i / 12 + 0.12 * math.sin(i * 2.7)
        for k in (-1, 1):
            d = W.unit(s_ * k * (0.55 + 0.35 * math.cos(i * 1.9)) + o * 0.25 * math.sin(a * 2) - o * 0.30 + g * 0.18 * math.sin(a))
            L = 190 + 80 * math.sin(i * 1.3 + k) ** 2
            q = [hold(c + g * 20 * a + d * L * t - o * 120 * t * t, 470, 1110) for t in (0.2, 0.45, 0.7, 1.0)]
            w.part = "weed"
            w.rod(q, 28, 34, 46, WEED if i % 5 else W.BLUE, normal=g)
    s = 0.44                                                               # wings held in, feet going like paddles
    for k in (-1, 1):
        w.part = "wing"
        for i in range(6):
            for j in range(6):
                t = 0.70 - 0.090 * j - 0.012 * i
                f = math.pi - k * (0.55 + 0.17 * i)
                p = b.at(t, f, 34 + 5 * (i % 2))
                _c, z, _o, _s = b.frame(t)
                w.plate(p, b.out(t, f), -z, (32, 15, 58), CROWN if (i + j) % 5 else W.BLUE)
        f0 = at(500 * m, -720, 90 + 95 * k)
        w.part = "foot"
        for i in range(3):
            d = W.unit(at(-0.55 * m + 0.35 * m * i, -0.62, 0.35 * k))
            w.rod([hold(f0 + d * L, 540, 1120) for L in (20, 60, 100, 134)], 36, 14, 34, WEED, normal=Z, taper=lambda t: 0.8 + 0.5 * t)


def water(w):
    """Rings going out from the pair of them, and one from each."""
    for c, r0, n in ((at(600, -800, 90), 150, 3), (at(-600, -800, 90), 150, 3), (at(0, -800, 60), 150, 2)):
        for i in range(n):
            r = r0 + 92 * i
            k = max(10, int(math.tau * r / 66))
            for q in range(k):
                a = math.tau * q / k
                p = c + (X * math.cos(a) + Z * math.sin(a)) * r + Y * 10 * math.sin(3 * a + i)
                if np.linalg.norm(p) < 1140 and min(np.linalg.norm(p - e) for e in (at(600, -800, 90), at(-600, -800, 90), at(0, -800, 60)) if e is not c and np.linalg.norm(e - c) > 1) > r * 0.86:
                    w.part = "water"
                    w.plate(p, Y, -X * math.sin(a) + Z * math.cos(a), (36, 26, 58), W.BLUE if (q + i) % 3 else WEED)


def build(w):
    for m in (1, -1):
        grebe(w, m)
    water(w)
    B.first(w, "eye", "bill", "head", "horn", "ruff", "weed", "wing", "foot", "throat", "nape", "breast", "back", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-40, 60, 1165).tolist(), "target": at(0, 10, 0).tolist(), "fov": 118},
    "face": {"pos": at(120, 700, 860).tolist(), "target": at(180, 640, 60).tolist(), "fov": 92},
    "under": {"pos": at(-240, -300, 1000).tolist(), "target": at(200, 180, 0).tolist(), "fov": 108},
    "behind": {"pos": at(960, 420, -480).tolist(), "target": at(100, 60, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Space"), ("WaterStrider", "Time"), ("Backswimmer", "Mass"), ("Mayfly", "Charge"))]
HIVES = []
