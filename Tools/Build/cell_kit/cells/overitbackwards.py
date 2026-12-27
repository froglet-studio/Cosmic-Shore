"""Everybody else goes over it the other way up.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "overitbackwards"
SEED = 2944
NAME = "He Went Over It on His Back"
DESCRIPTION = "You had to jump over a stick. And there was a way to do it, and everybody did it that way, one leg and then the other leg, and your face down. And he was not very good at it. He was too tall and his legs got in. So he started to go over it lying down. It was not on purpose, it just came on. It went a bit more every week, until he was going over it backwards, with his head first, looking at the sky. And they looked in the book to see if you were allowed, and it did not say. They said he looked like a fish that had fallen in a boat. And he won. And now they all do."
SUBJECT = "Dick Fosbury and the Fosbury flop, high jump at the 1968 Olympics: going over the bar backwards with an arched body so that the centre of mass passes under it"
ORIGIN = {
    "maker": "a boy who was no good at it the proper way",
    "today": "his middle has gone over, and there are only his feet to do",
    "needs": "him not to think about his feet",
}
MAT, HIM, TRACK = W.TEAMS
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


def build(w):
    body = [(-330, 470, -210), (-120, 610, -200), (120, 640, -180), (330, 560, -170), (470, 420, -170)]
    vest = lambda u, g: W.BLUE if 1.55 < u < 1.8 else TRACK if u < 1.55 else HIM   # shorts, and then a stripe, and then the vest
    tube(w, body, (128, 138, 122, 142, 120), HIM, "body", 16, bands=vest)
    for e in (-1, 1):                                                        # legs. They come over after, all by themselves
        z = 74.0 * e
        tube(w, [(-370, 430, -210 + z), (-600, 400, -230 + z * 1.3), (-740, 250 + 30 * e, -260 + z * 1.5), (-770, 10 + 60 * e, -260 + z * 1.6)], (78, 68, 52, 36), HIM, "leg", 10)
        f = np.array([-790.0, -60 + 60 * e, -262 + z * 1.6])
        for i in range(4):                                                   # odd shoes, he had, and it was on purpose
            ring(w, f + W.unit(np.array([-0.55, -0.8, 0])) * 32 * (i - 0.5), W.unit(np.array([-0.55, -0.8, 0])), 46 - 5 * i, 9, (15, 29), W.BLUE if e < 0 else TRACK, "shoe")
    tube(w, [(500, 390, -170), (580, 300, -180)], (62, 58), HIM, "neck", 9)
    h = np.array([660.0, 205, -200])                                         # head, and it is looking at the sky
    for q in W.fibonacci(110):
        fill(w, h + q * np.array([96, 112, 96.0]), q, W.tangent_pair(q)[0], (34, 17, 34), TRACK if q[1] < -0.15 or q[0] > 0.75 else HIM, "head")
    for e in (-1, 1):
        tube(w, [(400, 470, -170 + 130 * e), (520, 360, -190 + 215 * e), (640, 190, -200 + 235 * e), (700, 10, -190 + 215 * e)], (52, 46, 38, 30), HIM, "arm", 8)
        for i in range(4):
            fill(w, np.array([712.0 + 9 * i, -50, -190 + 215.0 * e + 19 * (i - 1.5)]), X, UP, (14, 14, 58), HIM, "hand")
    a, b = np.array([-190.0, 415, -640]), np.array([60.0, 432, 660])           # the stick
    for i in range(23):
        t = (i + 0.5) / 23
        p = a * (1 - t) + b * t
        if np.linalg.norm(p) > 432:
            fill(w, p, UP, b - a, (24, 24, 53), TRACK if i % 4 < 2 else W.BLUE, "bar", 425.0)
    for p in (a, b):
        for m in range(22):
            fill(w, np.array([p[0], p[1] + 40 - 52.0 * m, p[2]]), X, UP, (30, 30, 47), W.BLUE if m % 3 == 0 else TRACK, "post")
        for i in range(-1, 2):
            fill(w, np.array([p[0] + 60 * i, -742, p[2]]), UP, X, (110, 20, 54), TRACK, "post")
    for i in range(12):                                                      # what he is going to land on
        for j in range(-7, 8):
            for m in range(4):
                x, z = 300.0 + 58 * i, 60.0 * j
                p = np.array([x, -690 + 62.0 * m + 14 * math.sin(i + j) * (m == 3), z])
                if m == 3:
                    fill(w, p, UP + 0.15 * X * math.sin(1.7 * i + j), X, (54, 26, 52), MAT, "mat")
                elif abs(j) == 7 or i in (0, 11):
                    fill(w, p, X if i in (0, 11) else Z, UP, (52, 22, 54), MAT if (i + j) % 6 else W.BLUE, "mat")
    for i in range(-17, 18):                                                 # the track goes round, and nobody is on it, they are all looking
        for j in range(-17, 18):
            x, z = 60.0 * i, 60.0 * j
            r = math.hypot(x, z)
            p = np.array([x, -770.0, z])
            if fits(p, 500, 1150):
                lane = int(r // 88)
                fill(w, p, UP, X, (55, 15, 55), W.BLUE if r % 176 < 24 else TRACK if r < 420 or x < -40 and abs(z) < 420 else MAT, "track")
    for m in range(6):                                                       # everybody. There were eighty thousand
        r = 1085 - 0.0 * m
        yy = -560 + 118 * m
        rr = math.sqrt(1130.0 ** 2 - yy * yy) - 34
        q = 46
        for i in range(q):
            g = 0.12 + (math.pi - 0.24) * (i + 0.5) / q
            o = np.array([math.cos(g), 0, math.sin(g)])
            fill(w, o * rr + UP * (yy - 34), UP, o, (math.pi * rr / q * 0.9, 13, 60), MAT, "stand")
            if (i * 7 + m * 5) % 8:
                fill(w, o * (rr - 6) + UP * (yy + 8), o, UP, (34, 24, 50), HIM if (i * 5 + m * 3) % 4 else TRACK, "everybody")
                fill(w, o * (rr - 6) + UP * (yy + 48), o, UP, (20, 18, 20), HIM, "everybody")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "head", "shoe", "hand", "bar", "body", "neck", "leg", "arm", "post", "mat", "everybody", "stand", "track")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1172], [0, 40, 0], 114),
    "over": eye([-480, 860, -620], [100, 420, -100], 100),
    "head": eye([420, -60, -1040], [600, 220, -200], 84),
    "run": eye([-1040, -420, -300], [120, 160, 0], 104),
}
PARTS = {"nucleus": "Campervan", "membrane": "Bunting", "cytoplasm": ("Star", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swallow", "Time", 4), ("Butterfly", "Time", 3), ("Beetle", "Mass", 3), ("Swift", "Space", 3))]
HIVES = []
