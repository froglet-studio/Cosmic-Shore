"""A metronome: the tall narrow pyramid with its front off, the core for the works, the rod caught at five places in one swing with the sliding weight on it, the ladder of numbers, and the key at the side.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "youarerushing"
SEED = 2297
NAME = "You Are Rushing"
DESCRIPTION = "Tock. The core has never once been late. It has a spring and a wheel with teeth, and a rod with a little sliding weight on it, and that is the clever part, push the weight up and the whole of time slows down, and there are numbers behind to tell you by how much. Tick. In between the tick and the tock is a place exactly wide enough to fly through. You have got that. No. It has come back. Go with it and not after it. There used to be a door on the front. It sits on the end of the piano, and she hates it more than anything in the house, more than sprouts, because it is always, always right, and it does not mind. Tock. A man called Beethoven wrote to say how good it was, and then he threw it across the room. You are rushing."
ORIGIN = {
    "maker": "a man who made a machine that could play the trumpet, and pinched this from somebody else",
    "today": "bar nine again, from the beginning",
    "needs": "a weight at the bottom, a weight at the top, and an argument between them that neither one will win",
}
WOOD, ROD, BRASS = (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2])
UP = np.array([0.0, 1.0, 0.0])
F = W.unit([0.36, 0.0, 0.93])                                                # the open front
X = np.cross(UP, F)


def at(x, y, z):
    return X * x + UP * y + F * z


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def side(y):
    """Half the width of the case at a height."""
    return 640 - 0.262 * (y + 720)


def case(w):
    """Three walls of a tall pyramid, in long veneered boards, with a pale line inlaid, on a stepped foot; and the front quite open."""
    for q, n, u in (("l", -X, F), ("r", X, F), ("b", -F, X)):
        for i in range(21):
            y = -690 + 80 * i
            h = side(y)
            m = max(1, int(round(2 * h / 92)))
            for j in range(m):
                t = (j - (m - 1) / 2) * 2 * h / m
                p = n * (h + 8) + u * t + UP * y
                lined = abs(abs(t) - (h - 92)) < 46 or i in (1, 19)
                hole = q != "b" and ((t / 200) ** 2 + ((y + 120) / 330) ** 2 < 1)  # an oval window in each side
                if ok(p) and not hole:
                    w.part = "case"
                    w.plate(p, n + UP * 0.262, UP - n * 0.262, (2 * h / m * 0.93, 7, 77), W.BLUE if lined and i % 20 else WOOD)
    for s in (-1, 1):                                                        # the front posts
        for i in range(21):
            y = -690 + 80 * i
            p = X * s * (side(y) + 4) + F * (side(y) + 4) + UP * y
            if ok(p):
                w.part = "post"
                w.plate(p, X * s + F, UP - (X * s + F) * 0.262, (52, 34, 76), W.BLUE)
    for k in range(2):
        h = 690 + 50 * k
        for q, u in ((-X, F), (X, F), (F, X), (-F, X)):
            for j in range(-8, 9):
                p = q * h + u * j * h / 8.2 - UP * (752 + 50 * k)
                if ok(p, 446, 1165):
                    w.part = "foot"
                    w.plate(p, q, u, (46, 22, h / 8.2 * 0.92), W.BLUE if k else WOOD)


def swing(w):
    """The rod, in five places of one swing, faint, faint, faint, faint and now; the weight on it, higher than it was a moment ago."""
    root = at(0, -520, 520)
    for n, a in enumerate((-0.44, -0.24, -0.02, 0.20, 0.42)):
        g = UP * math.cos(a) + X * math.sin(a)
        now = n == 4
        for i in range(24):
            p = root + g * (40 + 62 * i)
            if ok(p) and (now or i % 2 == 0):
                w.part = "rod"
                w.plate(p, F, g, (28 if now else 12, 24, 58 if now else 44), ROD if now else W.BLUE)
        c = root + g * 940
        cr = np.cross(F, g)
        for i in range(4):                                                   # the weight, a wedge of brass
            for j in (-1, 0, 1):
                wide = 62 - 9 * i
                p = c + g * (i - 1.5) * 42 + cr * j * wide * 0.72 + F * 26
                if ok(p):
                    w.part = "weight" if now else "ghost"
                    w.plate(p, F, g, (wide * 0.66, 40 if now else 10, 38), (BRASS if now else W.BLUE) if j or now else BRASS)
    for i in range(17):                                                      # the ladder of numbers, behind the rod
        y = -260 + 76 * i
        for j in range(-2 if i % 4 else -3, 3 if i % 4 else 4):
            p = at(j * 34, y, 452 + 0 * i)
            if ok(p, 470):
                w.part = "scale"
                w.plate(p, F, X, (20, 11, 31), W.BLUE if i % 4 else ROD)


def works(w):
    """The wheel with its teeth, the drum and its spring, the big weight below, and the key in the side."""
    c = at(0, -500, 380)
    for r, m, col in ((250, 30, BRASS), (178, 22, W.BLUE), (100, 12, BRASS)):
        for j in range(m):
            f = math.tau * j / m
            d = X * math.cos(f) + UP * math.sin(f)
            p = c + d * r
            if ok(p):
                w.part = "wheel"
                w.plate(p, F, d, (math.tau * r / m * 0.90, 34, 62), col)
            if r == 250:
                p = c + d * 306 + np.cross(F, d) * 10
                if ok(p):
                    w.part = "wheel"
                    w.plate(p, F, d - np.cross(F, d) * 0.5, (24, 34, 42), BRASS)
    pts = [at(0, -560, -430) + (X * math.cos(t) + UP * math.sin(t)) * (40 + 11.0 * t) for t in np.linspace(0, 6.3 * math.pi, 120)]
    w.part = "spring"
    w.rod([p for p in pts if ok(p, 470, 1130)], 62, 22, 38, BRASS, normal=lambda p, c0=at(0, -560, -430): W.unit(p - c0))
    b = at(0, -640, 520)
    for d in W.fibonacci(34):
        p = b + d * 92
        if ok(p):
            w.part = "bob"
            w.plate(p, d, W.tangent_pair(d)[0], (44, 15, 44), ROD)
    k = X * (side(-300) + 20) - UP * 300
    for i in range(4):
        p = k + X * 48 * i
        if ok(p):
            w.part = "key"
            w.plate(p, F, X, (34, 34, 44), BRASS)
    for s in (-1, 1):
        for j in range(10):
            f = math.tau * j / 10
            p = k + X * 236 + F * s * 78 + (F * math.cos(f) + X * math.sin(f)) * 56
            if ok(p):
                w.part = "key"
                w.plate(p, F * math.cos(f) + X * math.sin(f), F * -math.sin(f) + X * math.cos(f), (40, 15, 33), W.BLUE if j % 5 == 0 else BRASS)


def beats(w):
    """The beats, going off to both sides as neat fans of three, all the same distance apart, always."""
    for s in (-1, 1):
        for k in range(4):
            r = 560 + 125 * k
            for i in range(-7, 8):
                a = i * 0.078
                p = at(0, 330, 420) + (X * s * math.cos(a) + UP * math.sin(a)) * r + F * (60 - 50 * k)
                if ok(p):
                    w.part = "beat"
                    w.plate(p, X * s * math.cos(a) + UP * math.sin(a), UP * math.cos(a) - X * s * math.sin(a), (38 - 5 * k, 26, r * 0.078 * 0.86), W.BLUE if k % 2 else ROD)


def build(w):
    swing(w)
    works(w)
    case(w)
    beats(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "weight", "rod", "ghost", "bob", "wheel", "spring", "scale", "key", "post", "foot", "case", "beat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(-160, -30, 1130), at(20, 60, 0), 116),
    "swing": eye(at(-660, 260, 860), at(200, 60, 480), 104),
    "works": eye(at(300, -330, 1040), at(0, -420, 200), 104),
    "back": eye(at(1040, 60, -330), at(0, -60, 60), 110),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Pendulums", "cytoplasm": ("Horology", "layers"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Starling", "Time", 4), ("Penguin", "Mass", 2), ("Beetle", "Charge", 4), ("Moth", "Space", 4))]
HIVES = []
