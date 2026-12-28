"""It was only ever going to be a very short queue.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "firstcomeonly"
SEED = 2818
NAME = "One Grain on the First Square"
DESCRIPTION = "He had invented chess, and the king was so pleased that he said he could have whatever he liked. He said that he would like some rice. One grain on the first square of the board, please, and two on the next, and four on the one after that, and go on doubling it until you come to the end. The king was quite hurt. It did not seem very much. They brought it in a cup. At the end of the first row it was a spoonful, and they had to send out for a bag before they got to the middle, and somebody went to fetch the treasurer. By the last square it is a heap as big as a mountain, and there is not that much rice, and there never has been. They say that the king laughed. They also say that he had the man's head off. It depends who is telling you."
SUBJECT = "The wheat and chessboard problem, rice grains doubled on each square, exponential growth, geometric series, two to the sixty-fourth minus one, Sissa ibn Dahir, inventor of chess, king of India"
ORIGIN = {
    "maker": "the man who thought of chess, who was asked what he would like",
    "today": "the treasurer has been sent for",
    "needs": "more rice than there has ever been",
}
PEOPLE, BOARD, RICE = W.TEAMS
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
SIDE = 158.0
FLOOR = -500.0


def square(n):
    """Where the n-th one is, going along and back like a plough."""
    row, col = divmod(n, 8)
    col = col if row % 2 == 0 else 7 - col
    return np.array([(col - 3.5) * SIDE, FLOOR, (row - 3.5) * SIDE])


def heap(w, c, tall, wide, rng):
    """Rice. The grains lie down the slope, as they do."""
    layers = max(1, round(tall / 40))
    for m in range(layers):
        y = tall * (m + 0.4) / layers
        r = wide * (1 - (m + 0.3) / layers) ** 0.92
        n = max(1, int(math.tau * r / 40))
        for k in range(n):
            g = math.tau * (k + 0.5 * (m % 2)) / n + 0.3 * m
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = c + UP * (y + 10) + o * r * (n > 1)
            if not fits(p, 455, 1165):
                continue
            t = np.cross(UP, o) * math.cos(1.1 + 0.5 * rng.normal()) + (UP * tall - o * wide) / math.hypot(tall, wide) * math.sin(1.1)
            w.part = "rice"
            w.plate(p, W.unit(o * tall + UP * wide), t, (20, 6, min(46, 14 + r)), RICE if (k + m) % 3 else W.BLUE)


def board(w):
    for n in range(64):
        c = square(n)
        dark = (int(round(c[0] / SIDE - 0.5)) + int(round(c[2] / SIDE - 0.5))) % 2
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                p = c + np.array([51.0 * a, -14, 51.0 * b])
                if fits(p, 460, 1160):
                    w.part = "board"
                    w.plate(p, UP, [1, 0, 0], (49, 7, 49), BOARD if dark else W.BLUE)
    for k in range(-13, 14):
        for e in (-1, 1):
            for p, d in ((np.array([49.0 * k, FLOOR - 26, 664 * e]), [1, 0, 0]), (np.array([664 * e, FLOOR - 26, 49.0 * k]), [0, 0, 1])):
                if fits(p, 460, 1160):
                    w.part = "rim"
                    w.plate(p, UP, d, (34, 24, 46), BOARD if k % 2 else W.BLUE)


def court(w):
    """The king, who was so pleased; the man; and the treasurer, who has got a bag."""
    c = np.array([-520.0, FLOOR + 40, -640.0])
    f = W.unit(np.array([0.55, 0, -0.5]))
    man(w, c, UP, f, PEOPLE, 1.95, ((0.9, 0.6), (0.4, -0.2)), part="king")
    h = c + UP * 218 * 1.95
    for k in range(12):                                                      # his crown
        g = math.tau * k / 12
        o = np.array([math.cos(g), 0, math.sin(g)])
        for m in range(2 + (k % 2 == 0)):
            if fits(h + o * 44 + UP * (26 * m), 455, 1165):
                w.part = "king"
                w.plate(h + o * 44 + UP * 26 * m, o, UP, (22 - 5 * m, 11, 25), RICE if m else W.BLUE)
    s = np.cross(UP, f)
    for m in range(6):                                                       # and his train
        for i in (-1, 0, 1):
            p = c - f * (60 + 30 * m) + s * 48 * i * (1 + 0.12 * m) + UP * max(6, 190 - 66 * m)
            if fits(p, 455, 1165):
                w.part = "king"
                w.plate(p, UP - f * (1.6 if m < 3 else 0.1), -f - UP * (1.4 if m < 3 else 0), (45, 17, 48), PEOPLE if i else BOARD)
    c = np.array([-120.0, FLOOR + 14, -770.0])
    man(w, c, UP, np.array([-0.8, 0, 0.55]), BOARD, 1.6, ((0.7, 0.2), (0.4, 1.0)), part="man")
    c = np.array([420.0, FLOOR + 14, -700.0])
    f = W.unit(np.array([0.5, 0, 0.8]))
    man(w, c, UP, f, PEOPLE, 1.6, ((0.6, 1.1), (0.6, 1.1)), stride=1.2, part="man")
    for q in W.fibonacci(48):
        p = c + UP * 330 + f * 40 + q * np.array([88, 66, 88])
        w.part = "bag"
        w.plate(p, q, W.tangent_pair(q)[0], (38, 18, 38), PEOPLE if q[1] < 0.75 else RICE)


def build(w):
    rng = np.random.default_rng(64)
    court(w)
    for n in range(64):                                                      # it really is one and a bit times the last, every time
        size = 1.0745 ** n
        if size < 2.2:
            c = square(n) + UP * 12
            for k in range(1 + n // 4):
                g = k * W.GOLDEN
                w.part = "rice"
                w.plate(c + np.array([math.cos(g), 0, math.sin(g)]) * 11 * math.sqrt(k) * 1.6, UP, [math.cos(g * 2), 0, math.sin(g * 2)], (13, 13, 27), RICE)
            continue
        heap(w, square(n), 8.2 * size, min(5.6 * size, 66 + 1.55 * size), rng)
    board(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "king", "man", "bag", "rice", "rim", "board")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 150, -1165], [0, -60, 0], 118),
    "king": eye([60, 40, -1130], [-420, -260, -560], 92),
    "side": eye([-1080, 260, 260], [0, -120, 0], 108),
    "heap": eye([140, 500, 1020], [300, -140, 300], 104),
}
PARTS = {"nucleus": "Threeyearsrunning", "membrane": "School", "cytoplasm": ("Fare", "streams"), "sky": "Chessmen"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
