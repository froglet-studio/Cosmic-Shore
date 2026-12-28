"""He types it, and it comes out in metal, and it is hot.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "alineatatime"
SEED = 2975
NAME = "A Whole Line, and It Is Still Hot"
DESCRIPTION = "He is typing, and every time that he presses one, a little brass thing drops down a slide from up there. It has got the letter cut in the side. And they all stand in a row, and he puts the spaces in, and they get pushed out until the line is tight. And then he pulls the handle, and hot metal goes squirt, against all of them, and out it comes, a whole line, in one piece, and it is still hot. That is why it is called that. And then an arm comes down, a very big arm, and it picks up all the brass ones and takes them right to the top, and they go along a rail, and each of them drops off at its own slot. They have all got different teeth. They know where they live. If he makes a mistake he runs his finger down the keys, and it says etaoin shrdlu, and sometimes that got in the paper."
SUBJECT = "The Linotype machine: brass matrices falling from a magazine, slug of molten type metal, spacebands, distributor bar, Ottmar Mergenthaler 1886, etaoin shrdlu"
ORIGIN = {
    "maker": "a watchmaker who wanted to get on with it",
    "today": "he has run his finger down the keys, and it is going to get in the paper",
    "needs": "hot metal, and all the little brass ones to know where they live",
}
IRON, BRASS, HOT = W.TEAMS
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
    """A thick thing with a bend in it. bands says what colour it is, by how far along."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, g), part, 448.0, 1150.0)

LETTERS = {
    "E": "11111 10000 11110 10000 11111", "T": "11111 00100 00100 00100 00100", "A": "01110 10001 11111 10001 10001",
    "O": "01110 10001 10001 10001 01110", "I": "01110 00100 00100 00100 01110", "N": "10001 11001 10101 10011 10001",
    "S": "01111 10000 01110 00001 11110", "H": "10001 10001 11111 10001 10001", "R": "11110 10001 11110 10010 10001",
    "D": "11110 10001 10001 10001 11110", "L": "10000 10000 10000 10000 11111", "U": "10001 10001 10001 10001 01110",
}


def brass(w, p, n, up, k, teeth, part, dom):
    """One of the little brass ones. It has got a notch in the top with teeth in, and nobody else's teeth are the same."""
    x = np.cross(up, n)
    fill(w, p - up * 10 * k, n, up, (40 * k, 13, 44 * k), dom, part, 440, 1172)
    for e in (-1, 1):
        fill(w, p + up * 27 * k + x * e * 14 * k, n, up + x * e * 0.3, (11 * k, 13, 27 * k), dom, part, 440, 1172)
        if teeth & (1 if e < 0 else 2):
            fill(w, p + up * 24 * k + x * e * 4 * k, n, x, (9 * k, 11, 9 * k), W.BLUE, part, 440, 1172)


def build(w):
    F = -Z
    # the slides. They all live up there, and they come down when he calls them
    top, low = np.array([0.0, 915.0, 420.0]), np.array([0.0, 505.0, -130.0])
    d = W.unit(low - top)
    n = W.unit(np.cross(d, X))
    n = n if n[1] > 0 else -n
    long = np.linalg.norm(low - top)
    for i in range(-9, 10):
        for k in range(12):
            p = top + d * long * (k + 0.5) / 12 + X * 58.0 * i * (0.72 + 0.28 * (1 - k / 12))
            fill(w, p, n, d, (15, 40, long / 12 * 0.92), IRON if k % 5 else W.BLUE, "slides", 440, 1172)
            fill(w, p + X * 25 - n * 24, n, d, (42, 13, long / 12 * 0.92), IRON, "slides", 440, 1172)
            if (i * 5 + k * 3) % 7 < 3:
                fill(w, p + X * 25 + n * 4, n, d, (34, 14, 34), BRASS, "asleep", 440, 1172)
    for i in range(17):                                                      # these ones are on their way
        g = 0.18 * i
        x = -430 + 830 * ((i * 0.618) % 1)
        p = np.array([x - 150 * (i % 4) / 4, 460 - 52.0 * ((i * 0.7549) % 1) * 7, -480 - 70 * math.sin(math.pi * ((i * 0.7549) % 1))])
        brass(w, p, W.unit(np.array([0.3 * math.sin(2 * i), 0.2, -1])), W.unit(np.array([0.5 * math.sin(1.7 * i), 1, 0])), 0.95, i % 4, "coming down", BRASS)
    for i in range(19):                                                      # and there they stand, in a row
        brass(w, np.array([-470 + 50.0 * i, -190.0, -560.0]), F, UP, 1.08, (i * 7) % 4, "in a row", BRASS if i % 6 != 5 else W.BLUE)
        fill(w, np.array([-470 + 50.0 * i, -258.0, -560.0]), UP, X, (62, 24, 46), IRON, "shelf", 440, 1172)
    for row, word in enumerate(("ETAOIN", "SHRDLU")):                        # that is what comes out. It is backwards, it has to be
        z, y = -640.0 - 140 * row, -430.0 - 150 * row
        for i, ch in enumerate(word):
            for r, bits in enumerate(LETTERS[ch].split()):
                for c, b in enumerate(bits):
                    if b == "1":
                        fill(w, np.array([410 - 150.0 * i - 23 * c, y + 26 - 11.0 * r + 34, z - 6 - 20.0 * r]), UP - 0.5 * Z, X, (20, 26, 20.5), HOT, "the line", 440, 1172)
        for i in range(17):
            fill(w, np.array([-440 + 56.0 * i, y - 20, z - 44]), UP - 0.5 * Z, X, (118, 22, 52), IRON if i % 8 else W.BLUE, "the line", 440, 1172)
    for m in range(8):                                                       # the pot. It is as hot as anything
        r = (150, 170, 178, 178, 172, 158, 138, 108)[m]
        ring(w, np.array([-790.0, -330 + 41.0 * m, 60.0]), UP, r, round(math.tau * r / 46), (18, 37), IRON if m % 3 else HOT, "pot")
    for i in range(30):
        g, r = i * W.GOLDEN, 26 * math.sqrt(i)
        fill(w, np.array([-790 + r * math.cos(g), -20 + 5 * math.sin(i), 60 + r * math.sin(g)]), UP, np.array([math.cos(g), 0, math.sin(g)]), (32, 13, 32), HOT, "metal", 440, 1172)
    tube(w, [(-690, -90, -90), (-640, -140, -260), (-560, -170, -430), (-500, -185, -500)], (42, 38, 32, 24), HOT, "squirt", 9, 34.0)
    P = lambda a, b, c: np.array([a, b, c], float)                           # the arm. It takes them all back up
    tube(w, [P(640, -560, 330), P(860, -260, 260), P(930, 130, 160), P(840, 470, 60), P(620, 700, 20)], (66, 60, 54, 48, 40), IRON, "arm", 11, 44.0, lambda u, g: W.BLUE if abs(u % 1 - 0.5) < 0.09 else IRON)
    for i in range(7):
        brass(w, P(600 - 46 * i, 628 - 6 * i, -30 + 8 * i), F, UP, 1.0, i % 4, "going home", BRASS)
    for i in range(-10, 11):
        fill(w, P(55 * i, 985, 440), F, X, (44, 34, 50), BRASS if i % 4 else W.BLUE, "rail", 440, 1172)
    for i in range(9):                                                       # and each of them lets go at its own slot
        brass(w, P(-440 + 112 * i, 915 - 13 * (i * 5 % 7), 505), F, UP + 0.3 * X * math.sin(3 * i), 0.8, i % 4, "going home", BRASS)
    for i in range(15):                                                      # ninety keys
        for j in range(6):
            fill(w, P(-420 + 60 * i, -620 - 24 * j, -290 - 50 * j), UP - 0.4 * Z, X, (40, 22, 42), (IRON, W.BLUE, BRASS)[0 if i < 6 else 1 if i < 9 else 2], "keys", 440, 1172)
    man(w, P(770, -560, -560), UP, np.array([-0.9, 0, 0.25]), HOT, 1.75, ((0.85, -0.1), (0.85, 0.1)), hat=IRON, part="man")
    for i in range(-3, 4):
        for j in range(-3, 4):
            fill(w, P(770 + 50 * i, -582, -540 + 50 * j), UP, X, (46, 18, 46), IRON, "step", 440, 1168)
    for i in range(4):                                                       # the ones that he did before
        for j in range(5):
            for k in range(3):
                fill(w, P(-900 + 58 * j, -560 + 36 * i, -330 + 66 * k), UP, X, (58, 27, 52), HOT if (i + j) % 6 else W.BLUE, "done", 440, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the line", "in a row", "man", "limb", "keys", "coming down", "going home", "squirt", "metal", "pot", "arm", "asleep", "slides", "rail", "shelf", "done", "step")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 30, -1172], [0, 0, 0], 116),
    "line": eye([60, -160, -1130], [0, -540, -640], 92),
    "slides": eye([-560, 860, -520], [60, 560, 160], 100),
    "arm": eye([1080, 260, -330], [200, 180, 60], 104),
}
PARTS = {"nucleus": "Straightdownhesaid", "membrane": "Crewoftwelve", "cytoplasm": ("Coin", "even"), "sky": "Madamorderedthefish"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Ocotillo", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Beetle", "Time", 3), ("Ant", "Mass", 3))]
HIVES = []
