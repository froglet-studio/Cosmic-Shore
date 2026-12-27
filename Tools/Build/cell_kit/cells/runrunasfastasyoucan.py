"""It is a gingerbread man and he is on a fox's nose.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "runrunasfastasyoucan"
SEED = 3061
NAME = "He Is a Quarter Gone"
DESCRIPTION = "It is a river, and there is a fox in it, and he is swimming. And there is a gingerbread man on his nose. And he has got three buttons and he has got a very big smile. He has run away from a little old woman and a little old man, and there was a cow, and there was a horse, and there were some people in a field, and they are all on the bank now, and they are out of breath. And they are pointing. And he is waving at them! You can't catch me. And he was on the tail first. And it got a bit deep. So the fox said, get on my back. And then he said, get on my shoulder. And then he said, get on my nose, you will be nice and dry. And every time it was a good idea. That is what is wrong with it. It was always only a little bit nearer, and it was always because of the water. And he can not get wet, he would go soft. So he never got to pick between the fox and not the fox. It was only ever the next bit. And then it goes snap. And he says, oh dear, I am a quarter gone. And he says, I am half gone. He is still telling them how it is going! And I made one, and I gave him legs that were too thin, and he did not run anywhere. He just broke when I picked him up."
SUBJECT = "the Gingerbread Man riding on the fox's nose across a river, run run as fast as you can, runaway pancake"
ORIGIN = {
    "maker": "a little old woman, and some raisins",
    "today": "he is on his nose, and it is nice and dry",
    "needs": "not to have got on his tail",
}
RIVER, BANK, FOX = W.TEAMS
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
    wave = lambda x, z: -330 + 22 * math.sin(x / 95 + z / 160) + 14 * math.sin(z / 70 - x / 200)
    for i in range(-20, 21):                                                 # it is a river
        for j in range(-20, 21):
            x, z = 55 * i, 55 * j
            y = wave(x, z)
            if x * x + z * z + y * y > 1120 ** 2 or math.hypot(x, z) < 300 or abs(z - 0.25 * x) > 640:
                continue
            nx, nz = (wave(x + 4, z) - wave(x - 4, z)) / 8, (wave(x, z + 4) - wave(x, z - 4)) / 8
            fill(w, P(x, y, z), P(-nx, 1, -nz), X, (52, 12, 52), W.BLUE if y > -306 else RIVER, "a river", 424, 1172)
    c = P(140, 0, 0)                                                         # and there is a fox in it, and he is swimming
    R = P(620, 430, 440)
    for k, q in enumerate(W.fibonacci(420)):
        o = q * R
        if q[2] < -0.1 and np.hypot(o[0] + 140, o[1]) < 340 or q[1] < -0.86:
            continue
        nn = W.unit(q / R)
        al = X - nn * nn[0]
        fill(w, c + o, nn, al, (54, 15, 66), W.BLUE if q[1] < -0.55 or k % 13 == 0 else FOX, "a fox", 424, 1172)
    h = P(-440, 300, -430)                                                   # and he has got a very long nose
    f = W.unit(P(-0.90, 0.26, -0.22))
    s = W.unit(np.cross(UP, f))
    u2 = np.cross(f, s)
    tube(w, [P(-250, 150, -400), P(-340, 220, -430), h], [190, 180, 165], FOX, "his neck", 17, 48, None)
    for q in W.fibonacci(150):
        v = f * q[0] * 170 + u2 * q[1] * 150 + s * q[2] * 185
        fill(w, h + v, v, W.tangent_pair(q)[0], (46, 16, 46), W.BLUE if q[1] < -0.25 else FOX, "his face", 424, 1172)
    for i in range(8):
        r = 104 - 9 * i
        cc = h + f * (150 + 36 * i) - u2 * 20
        for k in range(9):
            g = math.tau * k / 9
            o = s * math.cos(g) + u2 * math.sin(g)
            fill(w, cc + o * r, o, f, (math.tau * r / 9 * 0.93, 14, 34), W.BLUE if math.sin(g) < -0.3 else FOX, "his nose", 424, 1172)
    for q in W.fibonacci(16):
        fill(w, h + f * 446 - u2 * 6 + q * 38, q, W.tangent_pair(q)[0], (28, 12, 28), BANK, "his nose", 424, 1172)
    for e in (-1, 1):
        for i in range(5):
            fill(w, h + u2 * (140 + 38 * i) + s * e * (112 + 8 * i) - f * 20, f, u2 + s * e * 0.25, (104 - 21 * i, 24, 37), W.BLUE if i > 3 else FOX, "his face", 424, 1172)
        fill(w, h + f * 132 + s * e * 92 + u2 * 62, f + s * e * 0.5, s * e + u2 * 0.5, (20, 26, 58), BANK, "his face", 424, 1172)
        fill(w, h + f * 146 + s * e * 98 + u2 * 60, f + s * e * 0.5, s * e + u2 * 0.5, (9, 16, 34), W.BLUE, "his face", 424, 1172)
    tl = [P(700, 60, 60), P(860, 200, 120), P(900, 400, 120), P(820, 580, 80), P(700, 660, 60)]
    tube(w, tl, [80, 150, 170, 120, 40], FOX, "his tail", 14, 48, lambda u, g: W.BLUE if u > 2.9 else FOX)
    gc = h + f * 285 + u2 * 74                                               # and there is a gingerbread man on his nose
    gf = W.unit(P(0.15, 0.0, -1))
    gx = W.unit(np.cross(UP, gf))
    rows = ["....BBBB....", "...BBBBBB...", "...B#BB#B...", "...BBBBBB...", "...B####B...", "....BBBB....", "BB...BB...BB", "BBBBBBBBBBBB", "BBBBB##BBBBB", "...BBBBBB...", "...BB##BB...", "...BBBBBB...", "..BBBBBBBB..", "..BBB..BBB..", ".BBBB..BBBB.", ".BBB....BBB."]
    for r, row in enumerate(rows):
        for k, ch in enumerate(row):
            if ch == ".":
                continue
            fill(w, gc + gx * (k - 5.5) * 24 + UP * (15 - r) * 24, gf, UP, (23, 36 if ch == "B" else 52, 23), BANK if ch == "B" else W.BLUE, "a gingerbread man", 424, 1172)
    for e in (1,):                                                           # and they are all on the bank now
        for i in range(38):
            for j in range(4):
                x = -1000 + 54 * i
                z = e * (700 + 50 * j) + 0.25 * x
                q = P(x, -290 + 34 * j + 16 * math.sin(i * 0.8), z)
                if np.linalg.norm(q) < 1130:
                    fill(w, q, P(0, 1, -0.5 * e), X, (56, 16, 50), BANK, "the bank", 424, 1172)
    for k in range(7):
        x = -330 + 125 * k
        man(w, P(x, -195, 770 + 0.25 * x), UP, W.unit(P(-0.5, 0, -0.8)), BANK if k % 2 else RIVER, 1.35, ((1.2, 0.8), (0.5, 0.4)), 0.6, hat=W.BLUE if k % 3 == 0 else None, part="you can't catch me")
    for i in range(13):                                                      # and he is swimming
        a = P(-860 + 20 * abs(i - 6), wave(-800, -560) + 30, -590 + 45 * i)
        fill(w, a, UP + X * -0.6, Z, (40, 20, 40), W.BLUE, "a ripple", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a gingerbread man", "his nose", "his face", "limb", "you can't catch me", "his neck", "his tail", "a fox", "a ripple", "the bank", "a river")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 100, -1168], [0, 20, 0], 124),
    "nose": eye([-560, 420, -1080], [-560, 380, -400], 92),
    "side": eye([1080, 200, -420], [0, 40, 0], 108),
    "above": eye([-200, 1080, -300], [0, -100, 0], 106),
}
PARTS = {"nucleus": "Bakes", "membrane": "Bulrushes", "cytoplasm": ("Gingerbread", "even"), "sky": "Stillwater"}
FLORA = [
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Hare", "Time", 3), ("Crab", "Mass", 3))]
HIVES = []
