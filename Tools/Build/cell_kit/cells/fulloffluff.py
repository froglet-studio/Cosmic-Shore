"""An old computer mouse, from inside: the core is the rubber ball, two rollers lean on it, and everything that was ever on the desk is wound round them.

The ball goes the way that the hand goes. One roller turns for side to side and one for up and down, and each has a slotted wheel that a light looks through.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "fulloffluff"
SEED = 1723
NAME = "Have You Cleaned the Ball"
DESCRIPTION = "It only goes up. It will go up, and it will go left, but it will not go right unless you lift it and bang it, and you have been lifting it and banging it since about 1998. Somebody will come along and ask if you have cleaned the ball. There is a ball? There is a ball. It is the core. Two rollers lean on it to find out which way you went, and there is a small light that looks through a wheel and counts. And round all of it, wound on very neatly, is a felt of dust and crisps and cat. Go in and have a look. It is oddly satisfying."
ORIGIN = {
    "maker": "a desk, a decade, and somebody's lunch",
    "today": "the little door underneath has just been twisted off",
    "needs": "a ball that tells two rollers where it has been",
}
WHEEL, FLUFF, PLASTIC = W.TEAMS
UP = W.unit([0.10, 0.62, -0.78])                                             # the mouse is lying on its back, showing us its door
X = W.unit(np.cross([0.0, 1.0, 0.0], UP))
Y = np.cross(UP, X)


def roller(w, side, along, third=False):
    """A shaft with a collar where it leans on the ball, and a slotted disc at its far end."""
    c = side * 520 - UP * 40
    ln = 470 if not third else 150
    n = int(2 * ln / 52)
    for i in range(n):
        h = -ln + 52 * (i + 0.5)
        p = c + along * h
        near = abs(h) < 130
        if 440 < np.linalg.norm(p) < 1115:
            w.part = "shaft"
            w.ring(p, along, 44 if not near else 58, 16, 47, 9, W.BLUE if i % 3 == 1 else WHEEL)
    if third:
        return
    d = c + along * (ln + 45)
    for r, m in ((92, 12), (142, 18), (192, 24)):                            # the disc, whole near the hub
        for j in range(m):
            a = math.tau * j / m
            o = side * math.cos(a) + np.cross(along, side) * math.sin(a)
            w.part = "disc"
            w.plate(d + o * r, along, np.cross(along, o), (46, 18, math.tau * r / m * 0.92), WHEEL)
    for j in range(28):                                                      # and its slots
        a = math.tau * j / 28
        o = side * math.cos(a) + np.cross(along, side) * math.sin(a)
        p = d + o * 250
        if np.linalg.norm(p) < 1130:
            w.part = "tooth"
            w.plate(p, along, o, (30, 18, 66), WHEEL if j % 7 else W.BLUE)
    for q in (-1, 1):                                                        # the eye and the lamp, either side of it
        e = d + UP * 235 + along * 92 * q
        if np.linalg.norm(e) < 1100:
            w.part = "eye"
            w.plate(e, along, UP, (84, 60, 100), PLASTIC)
            w.ring(e - along * 40 * q, along, 28, 10, 14, 8, W.BLUE)


def fluff(w):
    """What has wound itself round each shaft: a fat felt cuff on either side of where the ball touches, with tails."""
    rng = np.random.default_rng(SEED)
    for side, along in ((X, Y), (Y, X)):
        c = side * 520 - UP * 40
        v = np.cross(along, side)
        for s in (-1, 1):
            for k in range(26):
                h = s * rng.uniform(170, 330)
                R = 88 + 74 * (1 - abs(abs(h) - 250) / 90) * rng.uniform(0.5, 1.0)
                n = W.unit(along + (side * rng.normal() + v * rng.normal()) * 0.30)
                a, b = W.tangent_pair(n)
                m = max(8, int(math.tau * R / 46))
                f0 = rng.uniform(0, math.tau)
                for j in range(int(m * rng.uniform(0.6, 1.0))):
                    f = f0 + math.tau * j / m
                    o = a * math.cos(f) + b * math.sin(f)
                    p = c + along * h + o * R
                    if 450 < np.linalg.norm(p) < 1130:
                        w.part = "fluff"
                        w.plate(p, o, np.cross(n, o), (24, 15, math.tau * R / m * 0.9), W.BLUE if k % 6 == 0 else FLUFF)
    for k in range(40):                                                      # loose hairs, the cat's and yours
        c = W.unit(rng.normal(size=3)) * rng.uniform(560, 960)
        u = W.unit(rng.normal(size=3))
        v = W.tangent_pair(u)[0]
        t = np.cross(u, v)
        P = [c + u * 150 * q + v * 95 * math.sin(2.6 * q + k) + t * 60 * math.cos(3.1 * q) for q in np.linspace(-1, 1, 26)]
        P = [p for p in P if 470 < np.linalg.norm(p) < 1110]
        if len(P) > 6:
            w.part = "hair"
            w.rod(P, 15, 11, 44, FLUFF if k % 3 else W.BLUE)


def case(w):
    """The case: a long low shell behind, open towards us, two buttons at one end, and the round door just off."""
    for i in range(-7, 8):
        for j in range(-8, 9):
            x, y = i * 104.0, j * 104.0
            q = (x / 800) ** 2 + (y / 960) ** 2
            if q > 1.0:
                continue
            z = -620 - 330 * math.sqrt(max(0.0, 1 - q * 0.86)) + 210
            p = X * x + Y * y + UP * z
            if not 480 < np.linalg.norm(p) < 1125:
                continue
            dn = W.unit(UP + X * x / 900 + Y * y / 1100) * -1
            seam = j == 3 or (j > 3 and i == 0)
            w.part = "case"
            w.plate(p, dn, W.unit(Y - dn * float(Y @ dn)), (97, 11, 97), W.BLUE if seam else PLASTIC)
    c = UP * 640 - X * 520 + Y * 380                                         # the door, with its two arrows
    n = W.unit(UP * 0.8 - X * 0.5 + Y * 0.2)
    for r, m in ((96, 10), (166, 18), (232, 24)):
        w.part = "door"
        w.ring(c, n, r, 62, 15, m, PLASTIC if r != 166 else W.BLUE, face="axis")


def crumbs(w):
    rng = np.random.default_rng(SEED + 1)
    e = setting.Empty(w, UP, 260)
    for k, p in enumerate(e.places(50, 34, 70, low=520)):
        n = W.unit(rng.normal(size=3))
        w.part = "crumb"
        w.plate(p, n, W.tangent_pair(n)[0], (24 + 26 * rng.random(), 16, 30 + 22 * rng.random()), FLUFF if k % 2 else W.BLUE)


def build(w):
    roller(w, X, Y)
    roller(w, Y, X)
    roller(w, W.unit(-X - Y), W.unit(X - Y), third=True)
    fluff(w)
    case(w)
    crumbs(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 940), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "shaft", "disc", "tooth", "eye", "door", "case", "fluff", "hair", "crumb")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 1, 0)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(X * 1080 - Y * 420 + UP * 240, UP * 0, 110, UP),
    "fluff": eye(X * 860 + UP * 520 - Y * 700, X * 480 - UP * 40 - Y * 160, 100, UP),
    "disc": eye(X * 480 + Y * 1020 + UP * 330, X * 460 + Y * 420, 104, UP),
    "side": eye(UP * 1130 + X * 160 + Y * 100, X * 60 + Y * 60, 112, Y),
}
PARTS = {"nucleus": "Hamsterwheel", "membrane": "Bigdipper", "cytoplasm": ("Workbench", "streams"), "sky": "Allinone"}
FLORA = [
    {"species": "Thistle", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Muguet", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Jerboa", "Time", 3), ("Kitten", "Mass", 2), ("Weevil", "Charge", 4), ("Gecko", "Space", 3))]
HIVES = []
