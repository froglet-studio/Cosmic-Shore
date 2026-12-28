"""There is one that is not true, and the needle knows which.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theneedleknows"
SEED = 2968
NAME = "Is Your Name Brian"
DESCRIPTION = "They ask you easy ones first. They say, is your name Brian? And it is. So you say yes, and all the pens go along nicely. There is one for your heart, and there is one for your breathing, and there is one for your fingers, in case they get wet. And they say, is today a Tuesday, and that is true as well. And then they say, did you eat it? And you say no. And you say it ever so well. You do not even blink. And one of the pens goes mad. The man who thought of it thought of Wonder Woman too, she had got a rope that did the same thing. It does not really work. It only knows if you are frightened. You would be frightened if you had not eaten it."
SUBJECT = "The polygraph or lie detector: pens drawing pulse, breathing and sweat on a moving roll of paper, chest tube, finger clips, William Marston"
ORIGIN = {
    "maker": "the same man who thought of Wonder Woman",
    "today": "they have just asked him about the cake",
    "needs": "somebody who would mind being asked",
}
MACHINE, INK, PAPER = W.TEAMS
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

FLOOR = -560.0
PENS = 40.0                                                                  # where the pens are. In front of that, it is already written down


def said(k, z):
    """How far over the pen was, all the way back to when they said is your name Brian."""
    s = (PENS - z) / 100.0
    if k == 0:                                                               # his heart
        u = (s * 1.05) % 1
        return 78 * math.exp(-((u - 0.45) / 0.07) ** 2) - 34 * math.exp(-((u - 0.62) / 0.06) ** 2)
    if k == 1:                                                               # and he is breathing
        return 44 * math.sin(s * 1.9)
    if k == 2:                                                               # his fingers
        return 26 * math.sin(s * 0.8) - 10 * math.sin(s * 2.1)
    mad = max(0.0, 1 - s / 5.2)                                              # and that one is the cake
    return 12 * math.sin(s * 2.0) + 98 * mad ** 0.4 * math.sin(s * 7.3) * (1 if mad > 0 else 0)


def on(p, r=462.0):
    p = W.unit(np.array(p, float))
    return p * r, p


def build(w):
    for i in range(-8, 9):                                                   # the paper. There is a lot of it
        for j in range(-19, 13):
            x, z = 61.0 * i, 57.0 * j
            y = FLOOR - 0.00012 * z * z
            fill(w, np.array([x, y, z]), UP + Z * 0.00024 * z, Z, (57, 12, 53), PAPER, "paper", 440, 1165)
    for k, x0 in enumerate((-372.0, -128.0, 118.0, 368.0)):
        was = None
        z = PENS
        while z > -1010:
            p = np.array([x0 + said(k, z), FLOOR + 24 - 0.00012 * z * z, z])
            if was is not None:
                fill(w, (p + was) / 2, UP, p - was, (17, 17, np.linalg.norm(p - was) * 0.94), INK if k != 3 else W.BLUE if z < -560 else INK, "writing", 440, 1172)
            was = p
            z -= 23.0
        a = np.array([x0 + said(k, PENS), FLOOR + 48, PENS])                 # the pen
        b = np.array([x0, FLOOR + 130, 560.0])
        T.limb(w, [a, a * 0.4 + b * 0.6 + UP * 40, b], 15, MACHINE, 42)
        for m in range(3):
            ring(w, a + UP * (4 + 26.0 * m), UP, 12 + 6 * m, 6, (9, 22), INK, "nib")
    for i in range(-9, 10):                                                  # the machine that they are all stuck on
        for m in range(8):
            x, y = 60.0 * i, FLOOR + 26 + 52.0 * m
            fill(w, np.array([x, y, 610 + 5 * m]), Z, X, (47, 21, 55), MACHINE if m != 5 or i % 3 else W.BLUE, "machine", 440, 1165)
            if m > 6:
                for k in range(4):
                    fill(w, np.array([x, y + 26, 640 + 52.0 * k]), UP, X, (47, 22, 55), MACHINE, "machine", 440, 1165)
    for i in (-5, -1, 3, 7):                                                 # dials
        ring(w, np.array([60.0 * i - 60, FLOOR + 190, 566.0]), Z, 52, 12, (14, 26), PAPER, "dial")
    # Brian. He is trying to have a nice ordinary face
    for e in (-1, 1):
        c, n = on((0.36 * e, 0.20, -0.9))
        x = W.unit(np.cross(UP, n))
        y = np.cross(n, x)
        for r, d in ((88, INK), (62, W.BLUE)):
            m = round(math.tau * r / 26)
            for i in range(m):
                g = math.tau * i / m
                fill(w, c * 1.02 + (x * math.cos(g) + y * math.sin(g)) * r, n, -x * math.sin(g) + y * math.cos(g), (24, 20, math.tau * r / m * 0.88), d, "eye", 430, 1172)
        for q in range(7):                                                   # he is looking at the cake
            g = math.tau * q / 6
            v = c * 1.03 + x * 30 * (1 if x[0] < 0 else -1) - y * 14 + (x * math.cos(g) + y * math.sin(g)) * (19 if q < 6 else 0)
            fill(w, v, n, x, (18, 20, 18), INK, "eye", 430, 1172)
        for i in range(8):                                                   # his eyebrows have gone right up
            u = (i - 3.5) / 3.5
            fill(w, c * 1.05 + x * 92 * u + y * (152 - 30 * u * u), n, x - y * 0.55 * u, (28, 20, 25), MACHINE, "brow", 430, 1172)
        a = np.array([470.0 * e, 10.0, 10.0])
        for i in range(12):
            g = -1.9 + 3.8 * i / 11
            for r in (92, 58):
                fill(w, a + X * e * (24 if r > 60 else 8) + UP * r * math.sin(g) + (Z * 0.7 + X * e * 0.7) * r * (0.1 + 0.8 * math.cos(g)), X * e - Z * 0.5, UP * math.cos(g) + 0.01 * Z, (32, 18, 28), PAPER, "ear", 430, 1172)
    for m in range(5):                                                       # his nose
        r = 22 + 9.0 * m
        ring(w, np.array([0, 24 - 24.0 * m, -470 - 15.0 * m]), W.unit(np.array([0, -0.6, -1.0])), r * 0.8, 8, (14, 24), PAPER, "nose")
    for i in range(10):                                                      # that is not a smile
        u = (i - 4.5) / 4.5
        c, n = on((0.30 * u, -0.40 + 0.035 * math.sin(u * 7), -0.88))
        fill(w, c * 1.03, n, X, (24, 20, 25), INK, "mouth", 430, 1172)
    for i in range(26):                                                      # crumbs
        g = i * W.GOLDEN
        c, n = on((0.30 * math.cos(g) * math.sqrt(i / 26), -0.50 + 0.14 * math.sin(g) * math.sqrt(i / 26), -0.84))
        fill(w, c * 1.09, n, UP, (13, 12, 13), PAPER, "crumbs", 430, 1172)
    for i in range(12):                                                      # it is only that it is warm in here
        g = -1.05 + 2.1 * ((i * 0.618) % 1)
        c, n = on((math.sin(g), 0.48 - 0.30 * ((i * 0.7549) % 1), -math.cos(g)))
        for m in range(3):
            fill(w, c * 1.10 + UP * 19 * m, n, UP, (26 - 8 * m, 14, 17), W.BLUE, "sweat", 430, 1172)
    for i in range(330):                                                     # his mum did his hair
        g = i * W.GOLDEN
        y = 0.42 + 0.58 * (i / 330)
        v = np.array([math.sqrt(1 - y * y) * math.cos(g), y, math.sqrt(1 - y * y) * math.sin(g)])
        if v[2] < -0.35 and v[1] < 0.72 or abs(v[0] - 0.24) < 0.045:
            continue
        s = X if v[0] > 0.24 else -X
        s = W.unit(s - v * (s @ v))
        fill(w, v * (474 + 22 * (i % 2)), v + 0.12 * s, s + 0.35 * np.array([0, 0, -1.0]), (31, 14, 66), MACHINE, "hair", 430, 1172)
    c = np.array([-800.0, -130.0, -420.0])                                   # it was only a small slice
    for m in range(5):
        for r in (56.0, 104.0, 150.0):
            n = round(math.tau * r / 50)
            for i in range(n):
                g = math.tau * (i + 0.5) / n
                if 5.1 < g < 6.1:
                    continue
                o = np.array([math.cos(g), 0, math.sin(g)])
                if r > 140 or m == 4:
                    fill(w, c + o * r + UP * 38.0 * m, o if m < 4 else UP, np.cross(o, UP), (34 if m < 4 else 44, 24, math.tau * r / n * 0.88), (INK if m % 2 else PAPER) if m < 4 else W.BLUE, "cake", 440, 1172)
    for g in (5.1, 6.1):
        o = np.array([math.cos(g), 0, math.sin(g)])
        for m in range(4):
            for r in (30.0, 78.0, 126.0):
                fill(w, c + o * r + UP * 38.0 * m, np.cross(o, UP), o, (34, 14, 44), INK if m % 2 else PAPER, "cake", 440, 1172)
    for m in range(6):
        ring(w, c - UP * (34 + 34.0 * m), UP, (196, 40, 34, 34, 60, 110)[m], (26, 8, 7, 7, 10, 16)[m], (18, 32), MACHINE, "stand", tilt=1.8 if m in (0, 5) else 0.0)
    for k in range(3):                                                       # one for your heart, one for your breathing, and one for your fingers
        e = (-1, 1, 1)[k]
        s = np.array([(560, 600, 520)[k] * e, (-120, 60, -250)[k], (60, 180, 330)[k]], float)
        T.limb(w, [s, s * 1.25 + UP * (120 - 60 * k), np.array([(-250, 60, 330)[k], -170.0, 700.0]) , np.array([(-250, 60, 330)[k], -190.0, 640.0])], 13, INK, 36)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "brow", "mouth", "nose", "crumbs", "sweat", "ear", "hair", "cake", "stand", "nib", "writing", "limb", "dial", "machine", "paper")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 120, -1168], [0, -70, 0], 112),
    "face": eye([-260, 60, -1060], [0, 0, -300], 80),
    "cake": eye([-420, 130, -1060], [-700, -80, -300], 84),
    "pens": eye([760, -180, -640], [60, -500, 40], 98),
}
PARTS = {"nucleus": "Shipinabottle", "membrane": "Throughtheeye", "cytoplasm": ("Touche", "even"), "sky": "Seamstress"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Ocotillo", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 3), ("Moth", "Space", 4), ("Ant", "Mass", 3))]
HIVES = []
