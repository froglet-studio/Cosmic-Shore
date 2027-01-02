"""You tickle a stone, and there is a lady singing in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ticklethestone"
SEED = 2876
NAME = "There Is Somebody Singing in This Stone"
DESCRIPTION = "You want a bit of stone. It has got to be the shiny grey sort, all in cubes, that they get lead out of. And you want a bit of wire as thin as a cat's whisker, and that is what they call it. And you want a lot more wire, to wind round something, he had a porridge box. And a long bit to go out of the window and up the apple tree, and a bit to go in the ground. That is all. There is not any battery. You do not plug it in. You put the things on your ears, and you go tickling about on the stone with the whisker, very gently, and it is no good there, and it is no good there. And then there is somebody singing. She is singing in another town. She has come all that way through the air, and through the wall, and down the apple tree, and there was just enough of her left to wobble a bit of tin. It is the stone that does it. It will only let her go one way. There has been somebody singing right through you all of the time, and you never knew, because you have not got a stone. Do not breathe. You will lose the place."
SUBJECT = "Crystal radio set, cat's whisker detector, galena crystal diode rectifier, tuning coil on an oatmeal box, headphones, aerial wire and earth, no battery"
ORIGIN = {
    "maker": "a stone, a porridge box, and a long bit of wire up the apple tree",
    "today": "somebody has found the place, and you are not to breathe",
    "needs": "a lady singing in another town",
}
WIRE, STONE, EARS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def line(w, pts, r, dom, part, step=30, sides=0, every=3):
    """A wire. With sides it is a round one that you can see the inside of."""
    pts = np.array(pts)
    s0 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    n = max(1, int(s0[-1] / step))
    for i in range(n):
        a, b = s0[-1] * i / n, s0[-1] * (i + 1) / n
        p, q = (np.array([np.interp(t, s0, pts[:, k]) for k in range(3)]) for t in (a, b))
        d = q - p
        L = np.linalg.norm(d)
        e1, e2 = W.tangent_pair(d / L)
        for j in range(max(1, sides)):
            g = math.tau * (j + 0.5 * (i % 2)) / max(1, sides)
            o = e1 * math.cos(g) + e2 * math.sin(g)
            c = (p + q) / 2 + (o * r if sides else 0)
            if fits(c, 425, 1172):
                w.part = part
                w.plate(c, o, d, (math.tau * r / sides * 0.9 if sides else r * 2, 11, L * 0.9), dom if i % every else W.BLUE)


def build(w):
    n = 64                                                                   # the things for your ears. It has got them on
    for i in range(n):
        g = -1.62 + 3.24 * (i + 0.5) / n
        o = np.array([math.sin(g), math.cos(g), 0])
        t = np.array([math.cos(g), -math.sin(g), 0])
        for z in (-1, 0, 1):
            p = o * 690 + Z * (50 * z - 40)
            w.part = "band"
            w.plate(p, o, t, (45, 17, 33), EARS if z else W.BLUE)
    for e in (-1, 1):
        c = np.array([655.0 * e, -70.0, -40.0])
        a = X * -e
        for m, (r, d) in enumerate(((172, 10), (182, 44), (172, 78), (128, 92), (84, 96), (40, 98), (150, -22), (100, -30), (50, -34))):
            k = max(6, round(math.tau * r / 44))
            for i in range(k):
                g = math.tau * i / k
                o = UP * math.cos(g) + Z * math.sin(g)
                p = c + a * d + o * r
                if fits(p, 425, 1172):
                    w.part = "ear"
                    side = m < 3
                    w.plate(p, o if side else a, np.cross(a, o), (31 if side else 40, 14, math.tau * r / k * 0.9), EARS if m in (1, 3, 5, 6) else W.BLUE)
    c = np.array([-60.0, -650.0, -470.0])                                    # the stone. It is all in cubes
    cubes = [((0, 0, 0), 150, 0.2), ((-125, 20, 40), 112, 0.7), ((118, -14, -20), 104, -0.4), ((-60, 104, -14), 84, 0.9), ((58, 96, 50), 92, 0.1), ((30, 24, -112), 88, 0.55), ((-104, -10, -92), 76, -0.2), ((150, 62, -88), 58, 0.4), ((-8, 168, 24), 56, 0.35)]
    for at, size, turn in cubes:
        a = W.unit(np.array([math.cos(turn), 0.22, math.sin(turn)]))
        u = W.unit(UP - a * (UP @ a) + 0.2 * Z)
        u = W.unit(u - a * (u @ a))
        b = np.cross(a, u)
        n = max(2, round(size / 38))
        s = size / n
        for d, e1, e2 in ((a, u, b), (u, a, b), (b, a, u)):
            for e in (-1, 1):
                for i in range(n):
                    for j in range(n):
                        p = c + np.array(at) + d * e * size / 2 + e1 * (i - (n - 1) / 2) * s + e2 * (j - (n - 1) / 2) * s
                        if fits(p, 425, 1172):
                            w.part = "stone"
                            w.plate(p, d, e1, (s * 0.92, 10, s * 0.92), STONE if (i + j) % 2 == 0 else W.BLUE)
    tip = c + np.array([-8.0, 206.0, 10.0])                                  # and the whisker, very gently
    hold = np.array([330.0, -300.0, -560.0])
    d = hold - tip
    L = np.linalg.norm(d)
    e1, e2 = W.tangent_pair(d / L)
    pts = []
    for i in range(130):
        t = i / 129
        r = 34 * min(1, 5 * t) * min(1, 6 * (1 - t)) * (t > 0.10)
        g = math.tau * 7 * t
        pts.append(tip + d * t + (e1 * math.cos(g) + e2 * math.sin(g)) * r)
    line(w, pts, 5.5, WIRE, "whisker", 22, every=99)
    line(w, [hold, hold + np.array([150.0, -30, -20])], 24, EARS, "arm", 34, 7)
    line(w, [hold + np.array([110.0, -30, -20]), np.array([440.0, -745, -560])], 19, STONE, "arm", 36, 7)
    c0 = np.array([0.0, -560.0, 420.0])                                      # and a lot more wire, round a porridge box
    for m in range(-9, 10):
        k = 34
        for i in range(k):
            g = math.tau * (i + 0.5 * (m % 2)) / k
            o = UP * math.cos(g) + Z * math.sin(g)
            p = c0 + X * (62 * m + 62 * (i / k - 0.5)) + o * 235
            if fits(p, 425, 1172):
                w.part = "coil"
                w.plate(p, o, np.cross(X, o) + X * 0.04, (27, 20, math.tau * 235 / k * 0.93), WIRE if m % 2 else W.BLUE)
        if m in (-9, 9):
            continue
    for x in range(-17, 18):                                                 # a slider on the top, to find the town
        p = c0 + np.array([36.0 * x, 290, 0])
        if fits(p, 425, 1172):
            w.part = "slider"
            w.plate(p, UP, X, (18, 18, 33), STONE)
    for x in range(-15, 16):                                                 # a board
        for z in range(-14, 12):
            p = np.array([60.0 * x, -768.0, 60.0 * z])
            if fits(p, 480, 1130) and abs(z) < 13:
                w.part = "board"
                w.plate(p, UP, X, (57, 19, 57), W.BLUE if (z + 40) % 5 else STONE)
    pts = [np.array([-655.0, -250, -40])] + [np.array([-655.0 + 26 * i + 30 * math.sin(i * 1.4), -250 - 19 * i - 60 * math.sin(math.pi * i / 24), -40 - 26 * i + 30 * math.cos(i * 1.4)]) for i in range(1, 25)]
    line(w, pts, 9, EARS, "cord", 28, every=4)
    pts = [np.array([655.0, -250, -40]) + np.array([-10.0 * i + 24 * math.sin(i * 1.4), -20.0 * i, -26 * i + 24 * math.cos(i * 1.4)]) for i in range(20)]
    line(w, pts, 9, EARS, "cord", 28, every=4)
    pts = [np.array([560.0, -500, 420]), np.array([720.0, -260, 400]), np.array([640.0, 200, 520]), np.array([420.0, 640, 520]), np.array([120.0, 900, 430])]
    line(w, pts, 8, WIRE, "aerial", 40, every=5)
    for i in range(9):                                                       # here she comes. There is just enough of her left
        r = 78 + 44 * i
        for j in range(int(5 + 2.0 * i)):
            g = -0.62 + 1.24 * (j + 0.5) / int(5 + 2.0 * i)
            p = np.array([120.0, 930, 430]) + np.array([-math.cos(g) * r * 0.9, -math.sin(g) * r - 0.25 * r, -r * 0.42])
            if fits(p, 700, 1165):
                w.part = "song"
                w.plate(p, [math.cos(g), math.sin(g), 0.4], [math.sin(g), -math.cos(g), 0], (17, 12, 1.24 * r / int(5 + 2.0 * i) * 0.86), WIRE if i % 2 else W.BLUE)
    man(w, np.array([-430.0, -752.0, -600.0]), UP, np.array([0.8, 0, 0.3]), EARS, 1.3, ((0.7, 1.0), (0.2, 0.9)), part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "whisker", "arm", "stone", "ear", "band", "slider", "coil", "man", "cord", "aerial", "song", "board")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 20, -1172], [0, -90, 0], 120),
    "stone": eye([-260, -330, -1090], [40, -560, -480], 86),
    "ear": eye([-1080, 120, -420], [-560, -80, -40], 100),
    "coil": eye([420, 120, 1100], [0, -360, 300], 104),
}
PARTS = {"nucleus": "Stonehead", "membrane": "Nothingtowear", "cytoplasm": ("Seventyeight", "streams"), "sky": "Cellos"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
