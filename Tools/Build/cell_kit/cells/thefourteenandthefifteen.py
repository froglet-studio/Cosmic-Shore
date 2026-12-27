"""There are fifteen of them, and there is one place where there is not one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thefourteenandthefifteen"
SEED = 2844
NAME = "There Is a Thousand Dollars if You Can Do It"
DESCRIPTION = "It is a flat box with fifteen little squares in it, and they have got numbers on, and there is one gap. You cannot pick them up. You can only push one into the gap, and then the gap is somewhere else. They are all in order but the last two, and those are the wrong way round. That is all you have to do, is put those two right. The whole country went mad. There was a shopkeeper who forgot to open his shop. There was a man who stood under a lamp post all of a winter's night. A driver took his train straight through the station. They kept saying that they had done it once and could not remember how. And nobody had. Every time that you push one, something changes from odd to even, and the gap has got to come home, and so it cannot be done, not ever, and somebody had worked that out before they had sold the half of them. The money is still in the window."
SUBJECT = "The fifteen puzzle, 15 puzzle, sliding tile puzzle, fourteen fifteen Sam Loyd, parity of a permutation, even and odd, unsolvable, empty square"
ORIGIN = {
    "maker": "a postmaster, and a man who said that he had thought of it",
    "today": "there are two that are the wrong way round",
    "needs": "a thousand dollars, which will never be asked for",
}
ODD, EVEN, NUMBER = W.TEAMS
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

R = 690.0
STEP = 0.395                                     # how far round the core one square goes
DIGITS = {
    "1": (".#.", "##.", ".#.", ".#.", "###"), "2": ("###", "..#", "###", "#..", "###"), "3": ("###", "..#", ".##", "..#", "###"),
    "4": ("#.#", "#.#", "###", "..#", "..#"), "5": ("###", "#..", "###", "..#", "###"), "6": ("###", "#..", "###", "#.#", "###"),
    "7": ("###", "..#", "..#", ".#.", ".#."), "8": ("###", "#.#", "###", "#.#", "###"), "9": ("###", "#.#", "###", "..#", "###"),
    "0": ("###", "#.#", "#.#", "#.#", "###"),
}
ORDER = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 14, None)            # look at the end of it


def on(a, b, r=R):
    """A place on the ball in front of the core: a to the right and b up."""
    o = np.array([math.sin(a) * math.cos(b), math.sin(b), -math.cos(a) * math.cos(b)])
    return o * r, o


def flat(w, a, b, r, wide, thick, tall, dom):
    p, o = on(a, b, r)
    w.plate(p, o, W.unit(UP - o * (UP @ o)), (wide, thick, tall), dom)


def tile(w, a0, b0, n, dom, r=R):
    m = 6
    d = STEP * 0.93 / m
    for x in range(m):
        for y in range(m):
            a, b = a0 + (x - (m - 1) / 2) * d, b0 + (y - (m - 1) / 2) * d
            edge = x in (0, m - 1) or y in (0, m - 1)
            w.part = "tile"
            flat(w, a, b, r, r * d * 0.9 * math.cos(b), 13, r * d * 0.9, dom if edge else W.BLUE)
    s = str(n)
    for i, c in enumerate(s):
        for y, row in enumerate(DIGITS[c]):
            for x, dot in enumerate(row):
                if dot == "#":
                    q = 0.047
                    a = a0 + (x - 1 + (i - (len(s) - 1) / 2) * 3.75) * q * (0.92 if len(s) > 1 else 1.15)
                    w.part = "number"
                    flat(w, a, b0 + (2 - y) * q * 1.12, r + 27, 25, 20, 31, NUMBER)


def build(w):
    for k, n in enumerate(ORDER):
        x, y = k % 4, k // 4
        a, b = (x - 1.5) * STEP, (1.5 - y) * STEP
        if n is None:
            continue
        tile(w, a, b, n, ODD if n % 2 else EVEN)
    for i in range(28):                                                      # the edge of the box
        t = (i + 0.5) / 28 * 2 - 1
        for a, b in ((t * STEP * 2.12, STEP * 2.14), (t * STEP * 2.12, -STEP * 2.14), (STEP * 2.14, t * STEP * 2.12), (-STEP * 2.14, t * STEP * 2.12)):
            for r in (R - 6, R + 38):
                w.part = "box"
                flat(w, a, b, r, 34, 36, 34, W.BLUE if r > R else NUMBER)
    f = np.array([0.0, 0, -1.0])                                             # somebody who has nearly done it
    c, o = on(1.5 * STEP, -1.86 * STEP, 800)
    man(w, c, UP, W.unit(np.array([-0.75, 0, 0.3])), EVEN, 1.25, ((0.95, 0.35), (0.95, 0.2)), part="man")
    for g, dom, k in ((2.3, ODD, 1.5), (2.75, EVEN, 1.3), (3.25, ODD, 1.6), (3.75, EVEN, 1.4)):   # and more of them round the back, with one each
        p = np.array([760 * math.sin(g), -420.0, -760 * math.cos(g)])
        out = W.unit(p * np.array([1, 0, 1]))
        man(w, p, UP, out, dom, k, ((0.7, 0.05), (0.7, 0.05)), hat=NUMBER, part="man")
        w.part = "small"
        s = np.cross(UP, out)
        for x in range(4):
            for y in range(4):
                if (x, y) != (3, 0):
                    w.plate(p + (out * 74 + UP * 138) * k + s * 27 * (x - 1.5) + W.unit(UP + out * 0.9) * 0 + (UP * 0.75 - out * 0.3) * 27 * (y - 1.5), out * 0.8 + UP * 0.6, UP, (23, 11, 23), W.BLUE if (x + y) % 2 else dom)
    lamp = np.array([0.0, -420.0, 930.0])                                    # the lamp that he stood under
    for m in range(16):
        w.part = "lamp"
        w.plate(lamp + UP * 42 * m, Z, UP, (24 if m else 60, 24 if m else 60, 39), NUMBER if m % 4 else W.BLUE)
    for q in W.fibonacci(20):
        w.plate(lamp + UP * 712 + q * 47, q, W.tangent_pair(q)[0], (31, 11, 31), W.BLUE if q[1] < 0.2 else NUMBER)
    for i in range(520):                                                     # and it was snowing
        g = i * W.GOLDEN
        r = 500 + 400 * math.sqrt((i * 0.7549) % 1)
        p = np.array([r * math.cos(g), -438 - 7 * math.sin(r / 60), r * math.sin(g)])
        if p[2] > -140 and fits(p, 470, 1140):
            w.part = "snow"
            w.plate(p, UP, X, (30, 10, 30), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "number", "tile", "man", "small", "lamp", "box", "snow")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1168], [0, 0, 0], 118),
    "gap": eye([700, -420, -860], [420, -430, -420], 92),
    "lamp": eye([420, -60, 1080], [-40, -160, 700], 104),
    "side": eye([-1060, 260, -380], [-200, 0, -300], 104),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Score", "cytoplasm": ("Snowflake", "even"), "sky": "Leadlight"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
