"""He had a lovely proof, and there was no room to put it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "notenoughroom"
SEED = 2862
NAME = "There Was Not Enough Room to Write It Down"
DESCRIPTION = "He was a lawyer, and he did sums in the evenings. He had a big old book, and he used to write in the edges of it, very small. And there was a bit in the book about how you can take a square and cut it up into two squares. He wrote beside it, you cannot do that with a cube. You cannot do it with anything past a square, not ever. And he wrote, I have got a really wonderful reason, but there is not enough room for it here. And then he died. His son found it. And that was that, for three hundred and fifty-eight years. They all had a go. There was a prize. There was a lady who had to pretend that she was a man so as to have a go. There was a boy of ten who found it in a library, and he said to himself that he would do that, and he grew up, and he went up into his attic and he shut the door for seven years, and he only told his wife. It came to a hundred and thirty pages. So he was quite right about the room. But I do not think that he had got it. I think he had thought that he had."
SUBJECT = "Fermat's Last Theorem, Pierre de Fermat margin note, Arithmetica of Diophantus, Andrew Wiles, elliptic curves and modular forms, Sophie Germain, x cubed plus y cubed"
ORIGIN = {
    "maker": "a lawyer with a very good idea and a very small space",
    "today": "somebody has just shut the door of the attic",
    "needs": "a hundred and thirty pages",
}
SIX, EIGHT, NINE = W.TEAMS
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


def cube(w, c, n, px, dom, part, gone=0):
    """n this way and n that way and n the other. Only the outside of it is drawn, and gone is how many are missing from a corner."""
    u = W.unit(np.array([0.10, 0.94, -0.32]))
    a = W.unit(np.cross(u, np.array([0.55, 0, 0.83])))
    b = np.cross(a, u)
    h = (n - 1) / 2
    for i in range(n):
        for j in range(n):
            for k in range(n):
                if gone and (i, j, k) == GONE:
                    continue
                for x, d in ((i, a), (j, u), (k, b)):
                    if x in (0, n - 1):
                        s = 1 if x else -1
                        p = c + (a * (i - h) + u * (j - h) + b * (k - h)) * px + d * s * px * 0.5
                        w.part = part
                        w.plate(p, d, u if d is not u else a, (px * 0.86, 9, px * 0.86), dom if (i + j + k) % 2 else W.BLUE)
    return a, u, b


GONE = (0, 8, 0)
BOOK = np.array([0.0, -640.0, -330.0])
FACE = W.unit(np.array([0.0, 0.80, -0.60]))
DOWN = W.unit(np.cross(X, FACE))                 # down the page
if DOWN[1] > 0:
    DOWN = -DOWN


def leaf(x, y, up=0.0):
    """A place on the open book: x across, y down, and it rises towards the fold."""
    bulge = 58 * math.exp(-abs(x) / 90) * -1 + 74 * math.sin(math.pi * min(1, abs(x) / 520)) ** 0.7
    return BOOK + X * x + DOWN * y + FACE * (bulge + up)


def build(w):
    cube(w, np.array([-600.0, 330.0, -330.0]), 6, 33, SIX, "six")            # a cube, and another cube
    cube(w, np.array([590.0, 330.0, -330.0]), 8, 33, EIGHT, "eight")
    c = np.array([0.0, 800.0, -210.0])                                       # and that is very nearly one. There is one too few
    a, u, b = cube(w, c, 9, 33, NINE, "nine", 1)
    p = c + (a * (GONE[0] - 4) + u * (GONE[1] - 4) + b * (GONE[2] - 4)) * 33 + (-a + u * 0.2 - b) * 74
    for d in (a, u, b):
        for s in (-1, 1):
            w.part = "one"
            w.plate(p + d * 15 * s, d, u if d is not u else a, (27, 10, 27), NINE)
    for c in (np.array([-310.0, 500.0, -400.0]),):                           # add them up
        for m in range(-2, 3):
            w.part = "sign"
            w.plate(np.array([25.0 * m, 455.0, -480.0]), Z, X, (22, 15, 23), SIX if m % 2 else EIGHT)
            if m:
                w.plate(np.array([0.0, 455.0 + 25 * m, -480.0]), Z, UP, (22, 15, 23), EIGHT if m % 2 else SIX)
    for x in range(-9, 10):                                                  # the book
        if x == 0:
            continue
        for y in range(-5, 6):
            q = leaf(56.0 * x, 56.0 * y)
            q2 = leaf(56.0 * x + 2, 56.0 * y)
            if fits(q, 440, 1165):
                w.part = "page"
                w.plate(q, np.cross(DOWN, q2 - q), DOWN, (53, 10, 53), W.BLUE)
    for e in (-1, 1):                                                        # what was printed there
        for line in range(12):
            y = -250 + 42 * line
            x = 72.0
            k = 0
            while x < 350:
                long = 24 + 34 * (((line * 5 + k * 3 + (e > 0)) * 0.7549) % 1)
                if (line, e) in ((5, 1), (11, -1)) and x > 200:
                    break
                q = leaf(e * (x + long / 2), y, 18)
                q2 = leaf(e * (x + long / 2) + 4, y, 18)
                w.part = "print"
                w.plate(q, np.cross(DOWN, q2 - q), q2 - q, (15, 11, long * 0.86), EIGHT if e < 0 else SIX)
                x += long + 8
                k += 1
    for line in range(15):                                                   # and what he put in the edge of it, very small, until there was no more edge
        y = -262 + 36 * line
        x = 392.0
        k = 0
        while x < 498 - 2 * line * (line > 11) * 3:
            q = leaf(x, y + 5 * math.sin(k * 2 + line), 20)
            w.part = "note"
            w.plate(q, FACE, DOWN * math.cos(0.5 * math.sin(k * 2.3 + line)) + X * math.sin(0.5 * math.sin(k * 2.3 + line)), (9, 12, 22), NINE)
            x += 14
            k += 1
    man(w, leaf(560, 120, -40), UP, np.array([-0.9, 0, 0.1]), NINE, 1.35, ((0.8, -0.1), (0.4, -0.3)), hat=NINE, part="man")
    for i in range(12):                                                      # everybody who had a go. That one had to say that she was a man
        g = 1.12 + (math.tau - 2.24) * (i + 0.5) / 12
        o = np.array([math.sin(g), 0, -math.cos(g)])
        t = np.cross(UP, o)
        c = o * 880 + UP * (-640 + 40 * (i % 2))
        man(w, c, UP, -o, (SIX, NINE, EIGHT, NINE)[i % 4], (1.35, 1.2, 1.45)[i % 3], ((0.5, -0.05), (0.5, 0.5)), hat=NINE if i % 3 == 0 else None, part="man")
        for x in (-1, 0, 1):                                                 # with a desk, and a candle
            w.part = "desk"
            w.plate(c - o * 105 + t * 52 * x + UP * 138, UP, t, (76, 13, 49), W.BLUE if x else SIX)
            if x:
                for m in range(3):
                    w.plate(c - o * 105 + t * 62 * x + UP * (112 - 38 * m), o, UP, (15, 15, 35), W.BLUE)
        for m in range(3):
            w.part = "candle"
            w.plate(c - o * 96 + t * 44 + UP * (164 + 25 * m), o, UP, (17 - 3 * m, 17 - 3 * m, 23), NINE if m == 2 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "one", "sign", "six", "eight", "nine", "note", "print", "man", "candle", "desk", "page")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 160, -1160], [0, 40, 0], 122),
    "note": eye([420, -260, -1080], [320, -600, -420], 92),
    "goes": eye([-300, -60, 1120], [0, -420, 200], 110),
    "nine": eye([-700, 760, -560], [0, 700, -200], 92),
}
PARTS = {"nucleus": "Nobodybreatheout", "membrane": "Owls", "cytoplasm": ("Bookshop", "even"), "sky": "Blackboard"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
