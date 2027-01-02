"""There is a car behind one of them, and he knows which.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "twogoatsandacar"
SEED = 2802
NAME = "He Knows Where the Goats Are"
DESCRIPTION = "There are three doors. There is a car behind one of them and there is a goat behind each of the others, and you have picked this one. He does not open it. He goes to a different one, and opens that, and there is a goat, and it is eating the curtain. Now, he says. Would you like to change your mind? Everybody says that it makes no odds. There are two doors, so it is one or the other. But it does. You ought to change, every time, and you will get the car twice as often. A lady put it in a magazine, and ten thousand people wrote in to tell her that she was wrong, and a lot of them were professors. She was right. It is because he knows. He was never going to open the one with the car. Nobody has ever asked what the goats think. The goats would like the car."
SUBJECT = "The Monty Hall problem, three doors, goat and car, game show host, switch or stay, probability puzzle, Marilyn vos Savant, Let's Make a Deal, conditional probability"
ORIGIN = {
    "maker": "a man in a shiny jacket, who has always known",
    "today": "one door is open, and it is a goat, and he is asking whether you are sure",
    "needs": "you to change your mind",
}
ONE, TWO, THREE = W.TEAMS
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

GOLD = THREE


def door(w, c, face, UP, dom, number, open_=0.0):
    """A door in a frame, with its number in lamps, and a curtain. c is the middle of the sill."""
    f = W.unit(face)
    s = W.unit(np.cross(UP, f))
    for e in (-1, 1):
        for m in range(11):
            w.part = "frame"
            w.plate(c + s * 158 * e + UP * (24 + 46 * m), f, UP, (44, 30, 42), dom if m % 2 else W.BLUE)
    for i in range(-4, 5):
        w.part = "frame"
        w.plate(c + s * 42 * i + UP * (528 + 26 * math.cos(i * 0.36)), f, s, (46, 32, 39), dom if i % 2 else W.BLUE)
    for i in range(number):                                                  # one, two or three lamps
        q0 = c + s * 78 * (i - (number - 1) / 2) + UP * 628
        for q in W.fibonacci(20):
            if fits(q0 + q * 31, 440, 1170):
                w.part = "lamp"
                w.plate(q0 + q * 31, q, W.tangent_pair(q)[0], (22, 10, 22), dom)
    hinge = c - s * 134
    a = s * math.cos(open_) + f * math.sin(open_)                            # the leaf swings out on its left
    n = np.cross(a, UP)
    for i in range(6):
        for m in range(10):
            panel = i in (1, 4) and m not in (0, 4, 5, 9) or i in (2, 3) and m not in (0, 4, 5, 9)
            w.part = "leaf"
            w.plate(hinge + a * (22 + 44.5 * i) + UP * (28 + 48 * m) - n * (9 if panel else 0), n, UP, (41, 12, 45), W.BLUE if panel and (i in (1, 4)) else dom)
    w.part = "knob"
    for q in W.fibonacci(12):
        w.plate(hinge + a * 236 + UP * 232 + n * (-30 if open_ else -30) * (1 if n @ f < 0 else -1) + q * 15, q, W.tangent_pair(q)[0], (14, 8, 14), W.BLUE)


def goat(w, c, go, UP, dom, k=1.0, down=0.0):
    """A goat. It has not been told anything."""
    f = W.unit(go - UP * (go @ UP))
    s = np.cross(UP, f)
    h = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * k
    w.part = "goat"
    T.limb(w, [h(-88, 118), h(-30, 124), h(30, 120), h(78, 128)], 48 * k, W.BLUE, 27 * k)
    T.limb(w, [h(92, 146), h(118, 182), h(132, 204 - 40 * down)], 23 * k, W.BLUE, 24 * k)
    T.limb(w, [h(128, 222 - 40 * down), h(158, 212 - 48 * down), h(190, 192 - 56 * down)], 25 * k, dom, 21 * k, lambda t: 1.1 - 0.45 * t)
    for e in (-1, 1):
        horn = [h(122, 246 - 40 * down, 13 * e), h(108, 286 - 40 * down, 20 * e), h(78, 314 - 40 * down, 28 * e), h(42, 318 - 40 * down, 36 * e)]
        w.part = "horn"
        for m in range(3):
            d = horn[m + 1] - horn[m]
            for j in (0.27, 0.77):
                w.plate(horn[m] + d * j, s, d, ((19 - 4 * m) * k, (17 - 4 * m) * k, np.linalg.norm(d) * 0.47), dom)
        w.part = "goat"
        w.plate(h(118, 226 - 40 * down, 46 * e), UP, s * e + UP * -0.3, (17 * k, 9 * k, 40 * k), dom)
        for x in (-84, 74):
            T.limb(w, [h(x, 78, 26 * e), h(x + 5, 42, 27 * e), h(x, 8, 27 * e)], 12 * k, W.BLUE, 24 * k)
    for m in range(3):
        w.plate(h(172, 160 - 56 * down - 20 * m), f, UP, ((17 - 4 * m) * k, 12 * k, 18 * k), dom)
        w.plate(h(-140 - 8 * m, 146 + 19 * m), f, UP, (16 * k, 12 * k, 18 * k), dom)


def car(w, c, go, UP, dom, k=1.0):
    """The car. It is quite a small one."""
    f = W.unit(go)
    s = np.cross(UP, f)
    h = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * k
    outline = [(-190, 60), (-196, 105), (-150, 122), (-100, 128), (-62, 186), (0, 200), (58, 188), (96, 130), (160, 118), (196, 98), (190, 60)]
    for (x0, y0), (x1, y1) in zip(outline, outline[1:]):
        long = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(long / 40))
        d = f * (x1 - x0) + UP * (y1 - y0)
        for j in range(n):
            t = (j + 0.5) / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            glass = y > 134 and abs(x) > 52
            for z in (-60, -20, 20, 60):
                w.part = "car"
                w.plate(h(x, y, z), np.cross(s, d), d, (37 * k, 12 * k, long / n * 0.92 * k), W.BLUE if glass else dom)
    for e in (-1, 1):
        for x in range(-5, 6):
            w.part = "car"
            w.plate(h(35 * x, 88, 88 * e), s, f, (32 * k, 12 * k, 32 * k), dom)
        for x in (-118, 118):
            for j in range(11):
                g = math.tau * j / 11
                d = f * math.cos(g) + UP * math.sin(g)
                w.part = "wheel"
                w.plate(h(x, 42, 92 * e) + d * 36 * k, d, np.cross(s, d), (24 * k, 13 * k, 18 * k), W.BLUE)
        w.part = "wheel"
        for q in W.fibonacci(9):
            w.plate(h(202, 92, 48 * e) + q * 13 * k, q, W.tangent_pair(q)[0], (13 * k, 8 * k, 13 * k), W.BLUE)


def curtain(w, c, face, UP, dom, wide=150, eaten=False):
    f = W.unit(face)
    s = W.unit(np.cross(UP, f))
    for i in range(-5, 6):
        fold = 17 * (-1) ** i
        for m in range(9):
            if eaten and i > 0 and m < 3 + (i % 2):
                continue
            p = c + s * wide / 5 * i + f * fold + UP * (500 - 50 * m)
            if fits(p, 440, 1140):
                w.part = "curtain"
                w.plate(p, f + s * 0.6 * (-1) ** i, UP, (wide / 5 * 1.04, 9, 46), dom)


def stage(w):
    """The stage goes right round, so that it is the right way up for all of them."""
    for m in range(-4, 8):
        n = 52
        for k in range(n):
            g = math.tau * (k + 0.5 * (m % 2)) / n
            d = np.array([math.cos(g), math.sin(g), 0])
            w.part = "stage"
            third = int(((g - math.pi / 6) / math.tau % 1) * 3)
            w.plate(d * 505 + np.array([0, 0, 54.0 * m]), d, [0, 0, 1], (math.tau * 505 / n * 0.9, 8, 49), W.TEAMS[third] if (k + m) % 2 else W.BLUE)
    for k in range(36):
        g = math.tau * k / 36
        d = np.array([math.cos(g), math.sin(g), 0])
        w.part = "lamp"
        w.plate(d * 512 + np.array([0, 0, -290.0]), d, [0, 0, 1], (36, 34, 34), W.TEAMS[k % 3] if k % 2 else W.BLUE)


def build(w):
    stage(w)
    out = np.array([0.0, 0.0, -1.0])
    ups = [np.array([math.cos(g), math.sin(g), 0]) for g in (math.radians(210), math.radians(330), math.radians(90))]
    for i, u in enumerate(ups):
        dom = W.TEAMS[i]
        c = u * 520 + np.array([0, 0, -300.0])
        s = np.cross(u, out)
        door(w, c, out, u, dom, i + 1, 1.95 if i == 1 else 0.0)
        curtain(w, c - out * 62, out, u, dom, eaten=i == 1)
        if i == 0:
            goat(w, c - out * 190 - s * 10, s, u, dom, 0.98, 0.7)
        elif i == 1:
            goat(w, c + out * 120 + s * 20, out * 0.8 + s * 0.55, u, dom, 1.12)
        else:
            car(w, c - out * 215, s, u, dom, 0.92)
    u = np.array([0.0, -1.0, 0.0])                                           # him, between the doors
    c = u * 520 + np.array([20.0, 0, -330.0])
    man(w, c, u, out + np.array([0.5, 0, 0]), THREE, 1.75, ((0.35, 1.2), (0.7, 0.5)), part="host")
    s = np.cross(u, out)
    for m in range(5):                                                       # his microphone
        w.part = "host"
        w.plate(c + out * 150 + u * (205 + 22 * m) + s * 60, out, u, (16 if m < 4 else 38, 16 if m < 4 else 38, 20), W.BLUE if m < 4 else THREE)
    g = math.radians(150)                                                    # and you
    u = np.array([math.cos(g), math.sin(g), 0])
    man(w, u * 520 + np.array([0, 0, -350.0]), u, np.array([0.4, 0.3, -0.8]), ONE, 1.5, ((0.4, 1.1), (0.4, 1.1)), part="you")
    g = math.radians(30)                                                     # a lady with a magazine, who is right
    u = np.array([math.cos(g), math.sin(g), 0])
    c = u * 520 + np.array([0, 0, -350.0])
    man(w, c, u, out, TWO, 1.5, ((0.8, 0.25), (0.8, 0.25)), part="lady")
    s = np.cross(u, out)
    for e in (-1, 1):
        for m in range(3):
            w.part = "lady"
            w.plate(c + out * 128 + s * 33 * e + u * (212 + 34 * m), out + s * 0.4 * e, u, (56, 11, 31), W.BLUE if m != 1 else THREE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "horn", "goat", "host", "you", "lady", "lamp", "knob", "car", "wheel", "leaf", "frame", "curtain", "stage")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1174], [0, 0, 0], 118),
    "goat": eye([300, -330, -900], [600, -400, 0], 92),
    "behind": eye([-420, 420, 1060], [100, 60, 500], 100),
    "side": eye([-1000, 260, -520], [0, 60, 0], 108),
}
PARTS = {"nucleus": "Iris", "membrane": "Hehasgotthebottom", "cytoplasm": ("Key", "layers"), "sky": "Sierra"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
