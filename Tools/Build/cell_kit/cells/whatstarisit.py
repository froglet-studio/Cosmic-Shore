"""An astrolabe taken apart along its axis: the plate with its curves, the pierced star map with flame-shaped pointers, the toothed rim, the ruler and the ring to hang it by.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "whatstarisit"
SEED = 2197
NAME = "It Depends What You Mean by Now"
DESCRIPTION = "You hold it up by the ring and let it hang, and you find one star. That is all you have to do. The core is the pin through the middle, that everything turns on. In front of it there is the sky, the whole sky, cut out of one sheet of brass with nearly all of the brass taken away, so that there is just enough left to hold up thirty little flames, and the tip of each flame is a star with a name. Behind it is the ground, and that does not move. Fly between them. Then somebody turns the sky with one finger until the flame touches the line, and it can tell you what time it is, and when the sun will be up, and which way to pray, and how deep the well is. A thousand years ago a woman in Aleppo made them for the emir. It has never needed a battery. It depends what you mean by now."
ORIGIN = {
    "maker": "al-Ijliyya, daughter of a maker of astrolabes, in Aleppo, for the court",
    "today": "a clear night, after a week of cloud",
    "needs": "round plates, one behind another, with most of each cut away, and all of them on one pin",
}
PLATE, SKY, RIM = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
A = W.unit([0.46, 0.10, 0.88])                                               # along the pin
Y = W.unit(UP - A * float(UP @ A))
X = np.cross(Y, A)


def at(x, y, a):
    return X * x + Y * y + A * a


def ok(p, lo=450, hi=1155):
    return lo < np.linalg.norm(p) < hi


def loop(w, x, y, r, a, wide, thick, part, colour, f0=0.0, f1=math.tau, keep=None, pale=0, step=64):
    """A flat band round a circle anywhere on a plate, kept to what lies inside the plate."""
    m = max(3, int(abs(f1 - f0) * r / step))
    for j in range(m):
        f = f0 + (f1 - f0) * (j + 0.5) / m
        px, py = x + r * math.cos(f), y + r * math.sin(f)
        if keep and not keep(math.hypot(px, py)):
            continue
        p = at(px, py, a)
        if ok(p):
            w.part = part
            w.plate(p, A, -X * math.sin(f) + Y * math.cos(f), (wide, thick, abs(f1 - f0) * r / m * 0.93), W.BLUE if pale and j % pale == 0 else colour)


def rim(w):
    """The rim: a deep band with the hours cut round it, and the throne and ring that it hangs by."""
    n = 72
    for j in range(n):
        f = math.tau * j / n
        d = X * math.cos(f) + Y * math.sin(f)
        for i in range(3):
            p = d * 960 + A * (-290 + 76 * i)
            if ok(p):
                w.part = "rim"
                w.plate(p, d, A, (math.tau * 960 / n * 0.92, 16, 70), W.BLUE if i == 1 and j % 3 == 0 else RIM)
        if j % 3 == 0:
            p = d * 905 - A * 128
            if ok(p):
                w.part = "hour"
                w.plate(p, A, d, (24, 20, 74), RIM)
    for r, x, y in ((70, 0, 1040),):
        loop(w, x, y, r, -210, 36, 34, "rim", RIM)
    for s in (-1, 1):
        for i in range(3):
            p = at(s * (70 + 60 * i), 1006 - 18 * i * i * 0.6, -210)
            if ok(p):
                w.part = "rim"
                w.plate(p, Y + X * s * 0.4, X, (90, 24, 56), RIM)


def plate(w):
    """The ground: the still plate behind, with its nested curves for how high a star is, and its straight lines."""
    a = -330
    keep = lambda r: r < 860
    for r in (860, 700, 560):
        loop(w, 0, 0, r, a, 40, 14, "plate", PLATE, pale=9)
    for k in range(9):                                                       # circles of height: each smaller, and sliding up to one point
        r = 1080 * (1 - k / 9.5) ** 1.35
        y = 330 - 0.62 * r + 90
        loop(w, 0, y, r, a, 34, 14, "plate", PLATE if k % 2 else W.BLUE, keep=keep)
    for k in range(10):                                                      # and the lines of direction that fan from it
        f = -math.pi * (0.04 + 0.92 * k / 9)
        for i in range(16):
            r = 60 + 66 * i
            px, py = r * math.cos(f) * 1.05, 420 + r * math.sin(f)
            if math.hypot(px, py) < 850 and i % 2 == 0:
                p = at(px, py, a - 26)
                if ok(p):
                    w.part = "line"
                    w.plate(p, A, X * math.cos(f) + Y * math.sin(f), (18, 14, 60), PLATE)


def sky(w):
    """The sky: the pierced map in front, turned a little, a ring off its middle for the sun's road, scrolls, and thirty flames."""
    a, turn = 300.0, 0.5
    cx, cy = 250 * math.cos(turn), 250 * math.sin(turn)
    loop(w, 0, 0, 850, a, 56, 22, "sky", SKY, f0=turn + 0.75, f1=turn + math.tau - 0.75, pale=10)
    loop(w, cx, cy, 590, a, 60, 24, "sky", SKY, pale=6)
    loop(w, cx, cy, 505, a, 22, 20, "sky", W.BLUE)
    loop(w, 0, 0, 380, a + 0, 48, 22, "sky", SKY)
    for f in (turn, turn + math.pi / 2, turn + math.pi, turn - math.pi / 2):  # the cross bar
        d = X * math.cos(f) + Y * math.sin(f)
        for i in range(10):
            r = 330 + 58 * i
            if r > 850:
                continue
            p = d * r + A * a
            if ok(p):
                w.part = "sky"
                w.plate(p, A, d, (46 + 12 * math.sin(i * 1.6), 24, 55), SKY)
    rng = np.random.default_rng(SEED)
    for k in range(30):                                                      # the flames: a root, a curl and a point
        f = math.tau * k / 30 + rng.uniform(-0.06, 0.06)
        r = (870, 640, 420)[k % 3] - 30
        s = -1 if k % 3 == 0 else 1
        q = np.array([r * math.cos(f), r * math.sin(f)])
        h = f + (math.pi if s < 0 else 0) + 0.7
        for i in range(4):
            h -= 0.42 * (1 if k % 2 else -1)
            g = np.array([math.cos(h), math.sin(h)])
            c = q + g * 24
            p = at(c[0], c[1], a + 30 + 7 * i)
            if ok(p):
                w.part = "flame"
                w.plate(p, A, X * g[0] + Y * g[1], (46 - 11 * i, 20, 47), RIM)
            q = q + g * 48


def ruler(w):
    """The ruler across the front, with a sight at each end, the pin, and the wedge that is shaped like a horse's head."""
    f = -0.42
    d = X * math.cos(f) + Y * math.sin(f)
    n = np.cross(A, d)
    for s in (-1, 1):
        for i in range(12):
            r = 90 + 68 * i
            p = d * s * r + A * 505 + n * s * 16
            if ok(p):
                w.part = "ruler"
                w.plate(p, A, d, (74 - 3 * i, 20, 63), W.BLUE if i % 4 == 3 else PLATE)
        for z in (0, 1, 2):
            p = d * s * 800 + A * (545 + 60 * z)
            if ok(p) and z != 1:
                w.part = "ruler"
                w.plate(p, d, A, (76, 18, 54), PLATE)
    for i in range(7):
        for j in range(6):
            g = math.tau * j / 6
            e = X * math.cos(g) + Y * math.sin(g)
            for s in (-1, 1):
                p = A * s * (490 + 62 * i) + e * 44
                if ok(p) and (s > 0 or i < 4):
                    w.part = "pin"
                    w.plate(p, e, A, (44, 18, 57), RIM if i % 2 else W.BLUE)


def build(w):
    ruler(w)
    sky(w)
    rim(w)
    plate(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "flame", "ruler", "pin", "sky", "hour", "rim", "plate", "line")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(-420, 120, 1060), at(0, 0, 0), 114),
    "between": eye(at(-1010, 160, 60), at(100, 0, 0), 106),
    "sky": eye(at(300, 420, 960), at(260, 160, 200), 100),
    "back": eye(at(260, -160, -1080), at(0, 0, 0), 110),
}
PARTS = {"nucleus": "Bigtelescope", "membrane": "Observatory", "cytoplasm": ("Decrees", "streams"), "sky": "Wizards"}
FLORA = [
    {"species": "Mistletoe", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "PricklyPear", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Moth", "Space", 4), ("Gecko", "Mass", 3), ("Firefly", "Charge", 4))]
HIVES = []
