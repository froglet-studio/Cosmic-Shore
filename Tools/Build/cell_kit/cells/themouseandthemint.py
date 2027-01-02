"""It is still going, and it has got a leaf in with it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "themouseandthemint"
SEED = 2942
NAME = "He Put Some Mint In With It"
DESCRIPTION = "If you put a candle under a glass it goes out. And if you put a mouse under a glass it goes out as well, sort of. The air gets used up. He knew that, because he had done it. And then he put some mint in, only to see. It was just a bit of mint, out of the garden, in a cup. And he thought that would go off as well, but it did not, it grew. And ten days after he put the candle back in, and it lit. And he put the mouse in, and it sat there, and it had a wash. So something was coming out of the mint. He did not know what it was, but he wrote to everybody. It is why you are all right."
SUBJECT = "Joseph Priestley, 1771: a mouse, a candle and a sprig of mint under bell jars, plants restoring the air, the discovery of oxygen and photosynthesis"
ORIGIN = {
    "maker": "a man who liked to see what would happen, and his garden",
    "today": "it is the tenth day, and the mouse is having a wash",
    "needs": "a window, so that the mint can see out",
}
MINT, MOUSE, WAX = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def leaf(w, a, d, up, long, wide):
    """A leaf of mint. It has got teeth round the edge, and it is folded down the middle."""
    d = W.unit(d)
    s = W.unit(np.cross(d, up))
    n = W.unit(np.cross(s, d))
    m = max(3, round(long / 40))
    for i in range(m):
        t = (i + 0.5) / m
        half = wide * math.sin(math.pi * (0.08 + 0.88 * t)) ** 0.75
        c = a + d * long * t - n * 60 * t * t * long / 260
        fill(w, c, n, d, (13, 15, long / m * 0.88), W.BLUE, "vein")
        for e in (-1, 1):
            q = max(1, round((half - 8) / 44))
            for j in range(q):
                x = 9 + (half - 9) * (j + 0.5) / q
                fill(w, c + s * e * x + n * 0.30 * x + d * 9 * (j % 2), n - s * e * 0.30, d + s * e * 0.25, ((half - 9) / q * 0.88, 13, long / m * 0.84), MINT, "mint")


def jar(w, c, r, h, dom, part, n, near=455.0, ribs=2, thin=0.42):
    """A glass, upside down over something, with a knob on to lift it by."""
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        o = np.array([math.cos(g), 0, math.sin(g)])
        up = max(2, round(h / 62))
        for m in range(up + 1):
            if m in (0, up) or i % ribs == 0:
                fill(w, c + o * r + UP * h * m / up, o, UP, (math.tau * r / n * (0.86 if m in (0, up) else thin), 11, h / up * 0.88), dom, part, near)
        for m in range(1, 6):
            a = 1.5708 * m / 6.4
            if (i % ribs == 0 or m == 3) and (m < 4 or i % (2 * ribs) == 0):
                q = o * math.cos(a) + UP * math.sin(a)
                fill(w, c + UP * h + q * r + UP * 8, q, UP * math.cos(a) - o * math.sin(a), (math.tau * r * math.cos(a) / n * (0.86 if m == 3 else thin), 11, 1.5708 * r / 6.4 * 0.86), dom, part, near)
    for i in range(3):
        ring(w, c + UP * (h + r + 26 + 26 * i), UP, (20, 32, 20)[i] * max(0.8, r / 420), 7, (11, 23), dom, part)


def build(w):
    for k in range(9):                                                       # it has grown all the way round
        for m in range(4):
            g = math.tau * k / 9 + 0.35 * m
            la = -0.72 + 0.50 * m
            o = np.array([math.cos(la) * math.cos(g), math.sin(la), math.cos(la) * math.sin(g)])
            out = W.unit(o * 0.5 + UP * 0.55 + np.cross(UP, o) * 0.35 * (-1) ** m)
            if (k + 2 * m) % 3 == 0 and o[2] < -0.45 and m < 3:
                continue
            leaf(w, o * 462, out, o, 262, 98)
    for i in range(26):                                                      # the stalk goes round and round it
        t = i / 25
        g = 7.4 * t
        la = -1.15 + 2.2 * t
        o = np.array([math.cos(la) * math.cos(g), math.sin(la), math.cos(la) * math.sin(g)])
        d = np.array([-math.cos(la) * math.sin(g) * 7.4 - math.sin(la) * math.cos(g) * 2.2, math.cos(la) * 2.2, math.cos(la) * math.cos(g) * 7.4 - math.sin(la) * math.sin(g) * 2.2])
        fill(w, o * 446, o, d, (26, 22, 64), MINT, "stalk", 430)
    for m in range(5):                                                       # the cup it was in
        ring(w, UP * (-500 - 42 * m), UP, 250 - 13 * m + (22 if m == 0 else 0), 22, (17, 38), WAX if m % 4 else W.BLUE, "cup")
    jar(w, UP * -690, 760, 800, W.BLUE, "glass", 40, ribs=5, thin=0.2)
    c = np.array([-430.0, -560, -600])                                       # the mouse. It is all right
    f = W.unit(np.array([0.35, 0, -0.9]))
    s = np.cross(UP, f)
    for q in W.fibonacci(120):
        p = f * q[2] * 92 + UP * q[1] * 122 + s * q[0] * 98
        fill(w, c + p, f * q[2] / 92 + UP * q[1] / 122 + s * q[0] / 98, W.tangent_pair(q)[0], (31, 14, 31), W.BLUE if q[2] > 0.6 and q[1] < 0.3 else MOUSE, "mouse")
    h = c + UP * 158 + f * 34
    for q in W.fibonacci(70):
        k = 1 + 0.45 * max(0.0, q[2]) ** 2
        fill(w, h + f * q[2] * 70 * k + UP * q[1] * 60 + s * q[0] * 64, f * q[2] + UP * q[1] + s * q[0], W.tangent_pair(q)[0], (25, 13, 25), MOUSE, "face")
    for e in (-1, 1):
        for i in range(-2, 3):
            for j in range(-2, 3):
                if i * i + j * j < 7:
                    fill(w, h - f * 12 + UP * (88 + 26 * j) + s * (e * 78 + 26 * i), f, UP, (24, 12, 24), MOUSE if i * i + j * j > 2 else WAX, "ear")
        fill(w, h + f * 70 + UP * 24 + s * e * 36, f + s * e * 0.7, UP, (17, 14, 19), WAX, "eye")
        T.limb(w, [c + UP * 60 + s * e * 92 + f * 40, c + UP * 74 + s * e * 78 + f * 116, h - UP * 18 + s * e * 38 + f * 112], 13, MOUSE, 30)
        for i in range(4):
            fill(w, h + f * 104 - UP * (4 + 12 * (i % 2)) + s * e * (30 + 26 * i), f, s * e + UP * 0.2 * (1 - 2 * (i % 2)), (7, 7, 24), W.BLUE, "whisker")
    fill(w, h + f * 116, f, UP, (20, 14, 16), WAX, "eye")
    T.limb(w, [c - UP * 90 - f * 70, c - UP * 96 - f * 60 - s * 130, c - UP * 98 + f * 90 - s * 215, c - UP * 98 + f * 170 - s * 90], 12, MOUSE, 36, lambda t: 1.2 - 0.7 * t)
    c = np.array([470.0, -640, -560])                                        # the candle, and it has lit
    for m in range(6):
        ring(w, c + UP * 46 * m, UP, 62 - (0 if m else -34), 12, (15, 42), WAX, "candle")
    for i in range(5):
        a = i * 1.3
        fill(w, c + np.array([math.cos(a), 0, math.sin(a)]) * 76 + UP * (250 - 26 * (i % 3)), np.array([math.cos(a), 0, math.sin(a)]), UP, (22, 14, 70), WAX, "candle")
    for m in range(7):
        r = (18, 36, 46, 42, 30, 18, 8)[m]
        ring(w, c + UP * (306 + 31 * m) + X * 5 * m, UP, r, 8, (12, 28), MOUSE if m in (1, 2, 3) else WAX, "flame")
    for i in range(-16, 17):                                                 # his table, and the squares on it are where the window is
        for j in range(-16, 17):
            x, z = 60.0 * i, 60.0 * j
            if x * x + z * z < 900 ** 2 and fits(np.array([x, -735.0, z]), 470, 1150):
                lit = 180 < abs(x - 0.35 * z + 80) % 420 < 400 and 60 < (z + 900) % 330 < 300
                fill(w, np.array([x, -735.0, z]), UP, X, (56, 18, 56), WAX if lit else MOUSE, "table")
    jar(w, np.array([-660.0, -690, 470]), 150, 210, W.BLUE, "small glass", 16)
    jar(w, np.array([670.0, -690, 450]), 150, 210, W.BLUE, "small glass", 16)
    for q in W.fibonacci(26):
        fill(w, np.array([-660.0, -650, 470]) + q * np.array([92, 52, 58.0]), q, W.tangent_pair(q)[0], (30, 12, 30), MOUSE, "asleep")
    for m in range(4):
        ring(w, np.array([670.0, -670 + 42.0 * m, 450]), UP, 44, 9, (13, 38), WAX, "candle")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "face", "mouse", "ear", "whisker", "limb", "asleep", "flame", "candle", "stalk", "vein", "mint", "cup", "glass", "small glass", "table")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -80, -1172], [0, -60, 0], 116),
    "mouse": eye([-300, -360, -1060], [-430, -470, -560], 84),
    "candle": eye([240, -300, -1080], [460, -440, -520], 84),
    "leaves": eye([660, 460, -760], [0, 60, 0], 100),
}
PARTS = {"nucleus": "Lefthandsideup", "membrane": "Ivy", "cytoplasm": ("Sprig", "even"), "sky": "Sayinggrace"}
FLORA = [
    {"species": "Acacia", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Ladybird", "Mass", 3), ("Butterfly", "Time", 3), ("Moth", "Space", 3), ("Beetle", "Time", 2))]
HIVES = []
