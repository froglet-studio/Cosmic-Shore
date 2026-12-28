"""It is a boy in his nightie, and he is running about in the street.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "areallthechildreninbed"
SEED = 3072
NAME = "It Is Past Eight O'Clock"
DESCRIPTION = "It is a town, and it is all dark. And there is a boy, and he is in his nightgown, and he has got no shoes on, and he is running. He is going up the stairs of everybody's house, and he is going down. And he is knocking on the windows, and he is shouting through the holes in the locks. And he says, are all the children in bed? And he is a child! He is not in bed. And nobody ever says that to him. And there is one little boy who will not go to sleep. He is as wide awake as anything, and he is on his dad's arm, and he is wriggling. And my mum says it is not a bit like that really, there is no boy. She says he is a feeling. It comes up the road and it gets in your legs. And there is a thing in the middle of your head, and it is as big as a pea, and when it goes dark it says so. It tells all the rest of you. And it does not work if there is a light on, a blue one, so it is no good looking at a tablet, because it thinks it is the morning. And I said, how does it know, it is inside my head? And she said, your eyes tell it. There is a bit in your eye that can not see anything. It only knows if it is day."
SUBJECT = "Wee Willie Winkie runs through the town in his nightgown, melatonin pineal gland, bedtime"
ORIGIN = {
    "maker": "a thing in the middle of your head, as big as a pea",
    "today": "it is past eight o'clock, and he is not in bed",
    "needs": "you to put the tablet down",
}
TOWN, HIM, LIGHT = W.TEAMS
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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    street = lambda g: P(math.cos(g), 0, math.sin(g))                        # the street goes round, and up at the end
    N = 15
    for k in range(N):                                                       # it is a town, and it is all dark
        g = math.tau * k / N + 0.31
        o = street(g)
        t = P(-o[2], 0, o[0])
        front = o[2] < -0.45
        if front and abs(o[0]) < 0.55:                                       # you are standing in the gap
            continue
        r0 = 830 if front else 800
        base = -760
        hh = 5 + (k * 7) % 4 if front else 13 + (k * 7) % 6
        if abs(o[0]) < 0.35 and front:
            hh = 3
        wd = 3
        c = o * r0
        for i in range(-wd + 1, wd):                                         # the side that looks at you
            for j in range(hh):
                y = base + 52 * j
                win = abs(i) == 1 and j % 3 == 1
                q = c + t * 54 * i - o * 70 + UP * y
                if np.linalg.norm(q) > 1130 or np.linalg.norm(q) < 440:
                    continue
                fill(w, q, -o, UP, (50, 16 if win else 3, 48), LIGHT if win and (k + j + i) % 4 else W.BLUE if win or i == 0 and j % 6 == 5 else TOWN, "a town", 424, 1172)
                q2 = c + t * 54 * i + o * 90 + UP * y
                if np.linalg.norm(q2) < 1140 and j % 2 == 0:
                    fill(w, q2, o, UP, (50, 3, 48), TOWN, "a town", 424, 1172)
        for e in (-1, 1):
            for m in range(3):
                for j in range(hh):
                    q = c + t * e * 150 + o * (-45 + 50 * m) + UP * (base + 52 * j)
                    if np.linalg.norm(q) < 1140:
                        fill(w, q, t, UP, (47, 3, 48), W.BLUE if j == hh - 1 else TOWN, "a town", 424, 1172)
        for e in (-1, 1):
            for i in range(-wd + 1, wd):
                for m in range(3):
                    q = c + t * 56 * i + o * (10 + e * (100 - 40 * m)) + UP * (base + 52 * hh - 30 + 36 * m)
                    if np.linalg.norm(q) < 1140:
                        fill(w, q, UP + o * 0.95 * e, t, (52, 13, 53), HIM if (i + m) % 4 else W.BLUE, "the roofs", 424, 1172)
    for m in range(6):                                                       # and he has got no shoes on
        rr = 430 + 54 * m
        n = round(math.tau * rr / 50)
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            fill(w, P(rr * math.cos(g), -790, rr * math.sin(g)), UP, P(math.cos(g), 0, math.sin(g)), (math.tau * rr / n * 0.88, 14, 47), W.BLUE if (i * 3 + m) % 5 else TOWN, "the cobbles", 424, 1172)
    c = P(150, -560, -640)                                                   # and there is a boy, and he is in his nightgown, and he is running
    f = W.unit(P(-0.92, 0.10, -0.38))
    u = W.unit(P(-0.16, 1, -0.05))
    man(w, c, u, f, HIM, 3.0, ((1.25, 0.9), (0.9, 1.2)), 1.6, part="Wee Willie Winkie")
    s = np.cross(u, f)
    for m in range(8):
        r = 176 - 17 * m
        n = round(math.tau * r / 42)
        for i in range(n):
            g = math.tau * i / n
            v = f * math.cos(g) + s * math.sin(g)
            fly = -f * (7 - m) ** 1.5 * 5
            fill(w, c + u * (110 + 40 * m) + v * r * (0.92 + 0.1 * math.sin(4 * g)) + fly, v + u * 0.35, u - v * 0.35 + f * 0.25, (math.tau * r / n * 0.92, 14, 41), W.BLUE if m == 0 or i % 4 == 0 else HIM, "his nightgown", 424, 1172)
    hd = c + u * 545
    for i in range(12):                                                      # and he has got his cap on
        a = 0.17 * i
        q = hd + u * (70 + 30 * i * math.cos(a * 0.8)) - f * (4 + 17 * i * math.sin(a * 0.75) * 1.5)
        r = 92 - 7 * i
        d = W.unit(u * math.cos(a) - f * math.sin(a))
        x, y = W.tangent_pair(d)
        for j in range(max(5, round(math.tau * r / 40))):
            g = math.tau * j / max(5, round(math.tau * r / 40))
            v = x * math.cos(g) + y * math.sin(g)
            fill(w, q + v * r, v, d, (math.tau * r / max(5, round(math.tau * r / 40)) * 0.92, 13, 32), W.BLUE if i % 3 == 0 else LIGHT, "his cap", 424, 1172)
    lc = c + f * 330 + u * 330                                               # so that he can see
    for q in W.fibonacci(20):
        fill(w, lc + q * 40, q, W.tangent_pair(q)[0], (31, 11, 31), LIGHT, "his candle", 424, 1172)
    for i in range(3):
        fill(w, lc - UP * (56 + 26 * i), f, UP, (26, 26, 24), W.BLUE, "his candle", 424, 1172)
    for i in range(10):
        g = math.tau * i / 10
        fill(w, lc - UP * 126 + P(math.cos(g), 0, math.sin(g)) * 48, UP + P(math.cos(g), 0, math.sin(g)) * -0.4, P(math.cos(g), 0, math.sin(g)), (28, 10, 38), LIGHT, "his candle", 424, 1172)
    kc = P(-560, 90, 540)                                                    # there is a clock, and it has struck
    for j in range(24):
        for i in range(-2, 3):
            for (nn, tt) in ((P(0, 0, -1), X), (P(1, 0, 0), Z), (P(-1, 0, 0), Z)):
                q = P(kc[0], -760 + 54 * j, kc[2]) + nn * 136 + tt * 53 * i
                if np.hypot(q[1] - 210, i * 53) < 118 and nn[2] < 0:
                    continue
                if q @ q < 1135 ** 2:
                    fill(w, q, nn, UP, (50, 4, 50), W.BLUE if j % 8 == 7 else TOWN, "the church clock", 424, 1172)
    for m in range(3):
        rr = 30 + 42 * m
        for i in range(6 * m + 5):
            g = math.tau * i / (6 * m + 5)
            fill(w, P(kc[0], 210, kc[2] - 158) + P(math.cos(g), math.sin(g), 0) * rr, Z, P(math.cos(g), math.sin(g), 0), (math.tau * rr / (6 * m + 5) * 0.92, 14, 38), LIGHT if m < 2 else W.BLUE, "the church clock", 424, 1172)
    for d, L in ((P(-0.87, 0.5, 0) * -1, 2), (P(0, 1, 0), 4)):
        for i in range(L):
            fill(w, P(kc[0], 210, kc[2] - 184) + d * (14 + 27 * i), Z, d, (12, 14, 25), HIM, "the church clock", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his candle", "his cap", "limb", "Wee Willie Winkie", "his nightgown", "the church clock", "the roofs", "a town", "the cobbles")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 120, -1165], [0, -60, 0], 124),
    "him": eye([-200, -160, -1130], [100, -260, -640], 88),
    "above": eye([260, 1060, -360], [0, -160, 0], 106),
    "side": eye([-1060, 60, -440], [0, -80, 0], 106),
}
PARTS = {"nucleus": "Allthebettertohear", "membrane": "Gaslights", "cytoplasm": ("Candle", "even"), "sky": "Upstairsatthefront"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Orthocone", "Charge", 4), ("VampireSquid", "Space", 4), ("SeaAngel", "Mass", 4), ("Vipera", "Time", 4), ("Opabinia", "Space", 4))]
HIVES = []
