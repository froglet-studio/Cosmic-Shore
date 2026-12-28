"""The front half wants to go home, and the back half can not see.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "thebackhalf"
SEED = 2979
NAME = "Somebody Has Got to Be the Back"
DESCRIPTION = "There are two people in there. The one in the front can see out, through the mouth, and he does the head and he pulls the string for the eyelashes. And the one in the back can not see anything at all. He is all bent over, and he is holding on to the front one's belt, and it is very hot, and there have been beans. The front ones go left and the back ones go left as well, but later on. So in the middle it gets longer and then it gets shorter. Everybody thinks that is the best bit. When it sits down it crosses its legs. And there was a man who was the back for thirty-nine years, and they said to him, do you not want to be the front? And he said, I have not got the training."
SUBJECT = "A pantomime horse: two people in one costume, front legs and back legs, stage footlights, curtain, painted cloth, stitched middle"
ORIGIN = {
    "maker": "somebody's auntie, with a sewing machine and two old curtains",
    "today": "the front has gone left, and the back is just finding out",
    "needs": "somebody who does not mind being the back",
}
CURTAIN, HORSE, STAGE = W.TEAMS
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

BOARDS = -760.0


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    n = 25
    for i in range(n):                                                       # the middle. It gets longer, and then it gets shorter
        u = (i + 0.5) / n * 2 - 1
        x = 625.0 * u
        r = 472 - 62 * abs(u) ** 3 - 40 * math.exp(-(u / 0.10) ** 2) * 0
        y0 = -34 * (1 - abs(u)) + 40 * u * u
        k = round(math.tau * r / 58)
        for q in range(k):
            g = math.tau * (q + 0.5 * (i % 2)) / k
            o = UP * math.cos(g) + Z * math.sin(g)
            r1 = r * (1 + 0.035 * math.sin(3 * g + 5 * u))
            if i == 12:                                                      # that is the gap in the middle, and that is somebody's shirt
                continue
            patch = math.hypot(u - 0.52, math.remainder(g + 1.2, math.tau) * 0.8) < 0.17 or math.hypot(u + 0.42, math.remainder(g + 1.75, math.tau) * 0.8) < 0.15
            spot = math.sin(5.1 * u + 2.0 * math.sin(2 * g)) * math.sin(3 * g + 4 * u) > 0.62
            fill(w, P(x, y0, 0) + o * r1, o + X * 0.28 * u ** 3, X, (math.tau * r / k * 0.9, 18, 47), STAGE if patch else W.BLUE if spot else HORSE, "coat", 430, 1172)
    for e in (-1, 1):                                                        # two buttons and some big stitches
        for q in range(34):
            g = math.tau * q / 34
            o = UP * math.cos(g) + Z * math.sin(g)
            fill(w, P(30 * e, -34, 0) + o * 494, o, X + np.cross(X, o) * 0.5 * e, (11, 13, 44), STAGE, "stitches", 430, 1172)
    tube(w, [P(-560, 190, -60), P(-690, 380, -110), P(-690, 540, -190)], (222, 182, 156), HORSE, "neck", 18, 46.0, lambda u, g: HORSE if int(u * 7) % 4 else W.BLUE)
    H = P(-700, 610, -215)                                                   # its head. It is mostly teeth
    f = W.unit(P(-0.62, -0.62, -0.42))
    s = W.unit(np.cross(UP, f))
    t = np.cross(f, s)
    for m in range(8):
        r = (140, 158, 148, 122, 100, 94, 108, 100)[m]
        c = H + f * (-60 + 55.0 * m)
        k = round(math.tau * r / 38)
        for q in range(k):
            g = math.tau * q / k
            o = s * math.cos(g) + t * math.sin(g)
            if m > 4 and math.sin(g) < -0.75:
                continue
            fill(w, c + o * r, o, f, (math.tau * r / k * 0.9, 17, 50), STAGE if m > 5 else W.BLUE if math.sin(g) > 0.72 and m > 1 else HORSE, "head", 440, 1172)
    for i in range(6):                                                       # there is a man in there, looking out
        fill(w, H + f * 350 + s * (i - 2.5) * 32 - t * 74, f, t, (28, 17, 54), W.BLUE, "teeth", 440, 1172)
    for e in (-1, 1):
        c = H + s * e * 128 + t * 74 + f * 6
        for q in W.fibonacci(22):
            fill(w, c + q * 52, q, W.tangent_pair(q)[0], (31, 12, 31), STAGE if q @ W.unit(s * e + f * 0.6) > 0.68 else W.BLUE, "eyes", 440, 1172)
        for i in range(5):                                                   # eyelashes. He pulls a string
            a = -0.6 + 0.3 * i
            d = W.unit(t * 0.9 + s * e * 0.6 + f * math.sin(a) * 1.2)
            fill(w, c + d * 84, np.cross(d, f), d, (12, 11, 58), STAGE, "eyes", 440, 1172)
        for i in range(4):
            fill(w, H + s * e * (84 + 8 * i) + t * (166 + 34 * i) - f * 40, f, t + s * e * 0.3, (52 - 11 * i, 16, 33), HORSE if i < 3 else W.BLUE, "ears", 440, 1172)
    for i in range(15):                                                      # the mane is a mop
        u = i / 14
        p = P(-560, 440, 0) * (1 - u) + (H + t * 175 - f * 70) * u
        for e in (-1, 0, 1):
            fill(w, p + Z * 32 * e + UP * 20 * (1 - abs(e)), Z + 0.3 * X * e, UP + X * 0.6 + Z * 0.5 * e, (21, 13, 88), STAGE, "mane", 440, 1172)
    for m, (x, z, go) in enumerate(((-455, -125, 150), (-405, 130, -60), (455, -125, -40), (400, 130, 170))):   # the legs. These ones are in front, and these ones will be along later
        a = P(x, -430, z)
        b = P(x - go * 0.55, -590, z - 10)
        c = P(x - go, BOARDS + 52 + (34 if go > 100 else 0), z)
        T.limb(w, [a, b, c], 66, HORSE, 42, lambda q: 1.15 - 0.45 * q)
        for i in range(4):                                                   # they have both got their own shoes on
            fill(w, c + P(18 - 36 * i, -28, 0), UP, X, (72 - 8 * abs(i - 1), 40, 33), CURTAIN if m < 2 else STAGE, "shoes", 440, 1172)
        for i in range(8):
            g = math.tau * i / 8
            fill(w, c + P(46 * math.cos(g), 30, 46 * math.sin(g)), P(math.cos(g), 0, math.sin(g)), UP, (32, 13, 24), W.BLUE, "trousers", 440, 1172)
    tube(w, [P(640, 230, 0), P(790, 330, -20), P(880, 130, -50), P(850, -130, -60)], (30, 42, 52, 26), STAGE, "tail", 8, 34.0)
    for i in range(-16, 17):                                                 # the boards
        for j in range(-10, 13):
            fill(w, P(61 * i + (30 if j % 2 else 0), BOARDS - 18, 60 * j), UP, X, (54, 17, 58), STAGE if (i + 3 * j) % 9 else W.BLUE, "boards", 480, 1165)
    for i in range(-7, 8):                                                   # the lights along the front
        for k in range(5):
            g = math.pi * (k + 0.5) / 5
            fill(w, P(88 * i, BOARDS + 14 + 42 * math.sin(g), -690 - 42 * math.cos(g)), P(0, math.sin(g), -math.cos(g)), X, (24, 14, 70), W.BLUE if k > 2 else CURTAIN, "footlights", 440, 1172)
    for e in (-1, 1):                                                        # and the curtains. They were the other two
        for i in range(15):
            for m in range(20):
                y = BOARDS + 20 + 62.0 * m
                x = e * (1010 - 34 * i * (0.35 + 0.65 * max(0.0, (m - 7) / 13) ** 1.3)) if m > 6 else e * (1010 - 13 * i)
                z = 330 + 34 * math.sin(i * 1.5) + 14 * i
                fill(w, P(x, y, z), P(0.6 * math.cos(i * 1.5), 0, -1), UP, (37, 14, 57), CURTAIN if m not in (6,) else STAGE, "curtains", 455, 1165)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eyes", "teeth", "ears", "head", "mane", "neck", "stitches", "coat", "shoes", "trousers", "limb", "tail", "footlights", "curtains", "boards")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-40, 60, -1168], [0, -20, 0], 116),
    "head": eye([-900, 330, -660], [-780, 500, -150], 92) if False else eye([-560, 420, -920], [-790, 480, -160], 90),
    "back": eye([760, -200, -860], [330, -330, 0], 96),
    "behind": eye([240, 160, 1130], [0, -40, 0], 106),
}
PARTS = {"nucleus": "Marchers", "membrane": "Suits", "cytoplasm": ("Sock", "even"), "sky": "Doyoumind"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Lotus", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Butterfly", "Time", 3), ("Beetle", "Time", 3))]
HIVES = []
