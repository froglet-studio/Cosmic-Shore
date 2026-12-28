"""Nobody has told it what a cat is.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "fairlysure"
SEED = 2809
NAME = "It Is Fairly Sure That It Is a Cat"
DESCRIPTION = "You give it a picture. It is only a lot of dots, and there is somebody looking at each dot, and all that they know is whether it is light or dark. They pull the strings to the ones behind them. Some of the strings are thick and some of them are thin. The ones behind them don't know what it is either, but one of them has got a feeling about an edge, and one has got a feeling about something pointed. So they pull their strings. The ones behind those think it might be an ear. And at the back there are three of them sitting in chairs, and there is a cat, and a dog, and a loaf of bread, and the cat has put his hand up. How did they know how thick the strings had to be? They got it wrong a million times, and every time somebody went round and pulled them all a little bit tighter or a little bit looser. It is ninety-one percent a cat. It is nine percent a loaf."
SUBJECT = "An artificial neural network, machine learning, image recognition, layers of neurons joined by weights, perceptron, deep learning, training by backpropagation, classifying a picture as cat, dog or bread"
ORIGIN = {
    "maker": "somebody who went round a million times and pulled all the strings a little bit",
    "today": "ninety-one percent a cat, and nine percent a loaf",
    "needs": "another picture, and to be told if it was right",
}
DOT, STRING, CAT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
PICTURE = [                                     # it is only a lot of dots
    "............",
    ".##......##.",
    ".###....###.",
    ".##########.",
    ".##########.",
    ".#..####..#.",
    ".#.o####.o#.",
    ".##########.",
    ".####oo####.",
    ".#.######.#.",
    "..#.oooo.#..",
    "...######...",
]
LAYERS = ((-520.0, 12, 560.0), (-215.0, 10, 690.0), (110.0, 8, 690.0), (410.0, 6, 560.0))


class Bigger:
    """The same thing drawn larger, about one place."""

    def __init__(self, w, c, k):
        self.w, self.c, self.k = w, c, k

    def add(self, at, frame, size, dom=W.BLUE, kind=W.PLAIN):
        self.w.part = self.part
        return self.w.add(self.c + (np.asarray(at, float) - self.c) * self.k, frame, tuple(s * self.k for s in size), dom, kind)

    plate, ring = W.World.plate, W.World.ring


def spots():
    out = []
    for m, (x, n, r) in enumerate(LAYERS):
        out.append([np.array([x, r * math.sin(math.tau * (k + 0.5 * (m % 2)) / n), r * math.cos(math.tau * (k + 0.5 * (m % 2)) / n)]) for k in range(n)])
    return out


def string(w, a, b, fat, dom, part="string"):
    """From one to the one behind. It goes round the core if it has to."""
    n = max(3, int(np.linalg.norm(b - a) / 52))
    pts = []
    for i in range(n + 1):
        p = a + (b - a) * i / n
        r = np.linalg.norm(p)
        if r < 505:
            p = p * 505 / max(r, 1)
        pts.append(p)
    for p, q in zip(pts, pts[1:]):
        d = q - p
        if np.linalg.norm(d) > 6 and fits((p + q) / 2, 455, 1160):
            w.part = part
            w.plate((p + q) / 2, (p + q) / 2, d, (fat, fat * 0.75, np.linalg.norm(d) - 4), dom)


def net(w, ends):
    """Thick strings and thin ones. The gold ones are how it got there this time."""
    at = spots()
    rng = np.random.default_rng(91)
    way = [(0, 3, 4, 7), (1, 3, 6), (1, 4), (2,)]
    for m, layer in enumerate(at):
        for k, c in enumerate(layer):
            on = k in way[m]
            size = 47 if on else 34
            for q in W.fibonacci(30 if on else 20):
                w.part = "node"
                w.plate(c + q * size, q, W.tangent_pair(q)[0], (size * 0.62, 11, size * 0.62), CAT if on else STRING if (k + m) % 2 else W.BLUE)
    for m in range(len(at) - 1):
        for k, a in enumerate(at[m]):
            near = sorted(range(len(at[m + 1])), key=lambda j: np.linalg.norm(at[m + 1][j] - a))[:4]
            for j in sorted(set(near) | ({x for x in way[m + 1]} if k in way[m] else set())):
                on = k in way[m] and j in way[m + 1]
                string(w, a, at[m + 1][j], 22 if on else rng.choice((7, 10, 14)), CAT if on else STRING if rng.random() < 0.4 else W.BLUE, "way" if on else "string")
    for k, a in enumerate(at[-1]):
        for j, b in enumerate(ends):
            on = k == way[-1][0] and j == 0
            string(w, a, b + np.array([-90.0, 0, 0]), 30 if on else 9 + 5 * (k % 2), CAT if on else W.BLUE, "way" if on else "string")
    return at


def picture(w, at):
    """The picture it was given, and somebody watching every dot."""
    c = np.array([-880.0, 0.0, 0.0])
    n = W.unit(np.array([-0.62, 0.0, -0.78]))
    s = W.unit(np.cross(UP, n))
    s = s if s[2] < 0 else -s
    for j, row in enumerate(PICTURE):
        for i, x in enumerate(row):
            p = c + s * 50 * (i - 5.5) + UP * 50 * (5.5 - j) + n * (14 if x == "#" else 0)
            if fits(p, 470, 1160):
                w.part = "dot"
                w.plate(p, n, UP, (45, 13, 45), DOT if x == "#" else W.BLUE if x == "." else CAT)
    rng = np.random.default_rng(2)
    for k, a in enumerate(at[0]):
        for _ in range(3):
            i, j = rng.integers(0, 12, 2)
            string(w, c + s * 50 * (i - 5.5) + UP * 50 * (5.5 - j) - n * 30, a, 7, DOT)


def chair(w, c, dom):
    """A chair for each thing that it might be."""
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            w.part = "chair"
            w.plate(c + np.array([44.0 * i, 0, 44.0 * j]), UP, [1, 0, 0], (40, 15, 40), W.BLUE)
        for m in range(4):
            if m % 2 or i:
                w.part = "chair"
                w.plate(c + np.array([44.0 * i, 28 + 42 * m, 72]), [0, 0, 1], UP, (40, 14, 38), dom)
    for i in (-1, 1):
        for j in (-1, 1):
            for m in range(2):
                w.part = "chair"
                w.plate(c + np.array([50.0 * i, -30 - 40 * m, 50.0 * j]), [1, 0, 0], UP, (15, 15, 37), dom)


def sitter(w, c, dom, ears, hand):
    """Somebody sitting up. c is the middle of the seat."""
    f = np.array([-0.35, 0, -0.94])
    s = np.cross(UP, f)
    h = lambda x, y, z=0.0: c + f * x + UP * y + s * z
    w.part = "sitter"
    T.limb(w, [h(-14, 30), h(-8, 72), h(0, 122)], 40, dom, 23)
    head = h(12, 172)
    for q in W.fibonacci(30):
        w.plate(head + q * 45, q, W.tangent_pair(q)[0], (26, 12, 26), W.BLUE if q @ f > 0.72 else dom)
    for e in (-1, 1):
        for m in range(3):
            if ears == "up":
                w.plate(head + UP * (50 + 17 * m) + s * e * (27 + 3 * m), f, UP, (34 - 11 * m, 12, 16), dom)
            else:
                w.plate(head + UP * (22 - 25 * m) + s * e * (54 + 5 * m), s, UP, (30, 12, 24), dom)
        w.plate(head + f * 52 + UP * 9 + s * 18 * e, f, UP, (13, 12, 19), dom)
        T.limb(w, [h(34, 24, 28 * e), h(44, -14, 28 * e), h(48, -44, 28 * e)], 13, dom, 21)
        up = hand and e == 1
        T.limb(w, [h(8, 106, 38 * e), h(24, 150 if up else 70, 74 * e), h(30, 226 if up else 36, 86 * e)], 12, dom, 23)
        if ears == "up":
            for m in (-1, 1):
                w.plate(head + f * 50 - UP * (12 + 5 * m) + s * 46 * e, f, s + UP * 0.18 * m * e, (6, 6, 44), W.BLUE)
    w.plate(head + f * 56 - UP * 12, f, s, (15, 14, 18), dom)
    if ears != "up":
        w.plate(head + f * 58 - UP * 34, f, UP, (17, 9, 26), CAT)


def loaf(w, c, dom):
    """A loaf. It has not put anything up."""
    for m in range(5):
        for k in range(9):
            g = -0.35 + (math.pi + 0.7) * k / 8
            o = np.array([math.cos(g), math.sin(g), 0])
            w.part = "sitter"
            w.plate(c + np.array([60 * math.cos(g), 62 + 58 * max(-0.6, math.sin(g)), 34.0 * (m - 2)]), o, [0, 0, 1], (31, 13, 31), dom if m % 2 else W.BLUE)


def build(w):
    ends = [np.array([690.0, 560.0, -220.0]), np.array([860.0, 20.0, -260.0]), np.array([690.0, -520.0, -220.0])]
    for i, c in enumerate(ends):
        dom = (CAT, STRING, DOT)[i]
        seat = c - UP * 90
        big = Bigger(w, c, 1.5)
        chair(big, seat, dom)
        if i < 2:
            sitter(big, seat, dom, ("up", "down")[i], i == 0)
        else:
            loaf(big, seat, dom)
    at = net(w, ends)
    picture(w, at)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "sitter", "chair", "dot", "node", "way", "string")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1174], [0, 0, 0], 118),
    "cat": eye([420, 520, -940], [780, 440, -160], 84),
    "picture": eye([-560, 120, -1010], [-760, 0, 0], 96),
    "through": eye([-300, 1080, -360], [60, 0, 0], 108),
}
PARTS = {"nucleus": "Sixgoesforapenny", "membrane": "Longdog", "cytoplasm": ("Catflap", "layers"), "sky": "Howmuchisthebigone"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
