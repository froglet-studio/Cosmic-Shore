"""There are six slices and they are standing up in a row.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "coldinaminute"
SEED = 3037
NAME = "It Is a Machine for Making Toast Cold"
DESCRIPTION = "It is silver, and it is a row of little gates, and it has got a ring on top so that you can carry it. And there is a piece of toast in every one, and they are all standing up very straight, and they are not touching. My grandad likes it. He is the only one. Because it goes cold! It goes cold in about a minute. That is what it is for. It is not a mistake. If you put them in a heap then they are lovely and hot, but they are breathing. Toast has got a lot of steam in it. And it breathes out, and the next one gets it all in the back, and they go soggy, like a letter that has been in the rain. So you have to choose. You can have it hot, or you can have it so that it makes a noise. And he wants the noise. He says that a breakfast that does not make a noise is not a breakfast, it is only food. And there is some butter, and it is in curls, and it will not melt, not any more, so it sits there. And there is a pot of marmalade with a spoon that has got his school on it. And he has got the newspaper up, like a wall. You can only see his fingers. And one of them comes out and takes the crusty one."
SUBJECT = "a silver toast rack with slices upright, steam escaping, crispness, butter curls, marmalade, breakfast table"
ORIGIN = {
    "maker": "somebody who wanted a breakfast that makes a noise",
    "today": "it is cold already, and that is not a mistake",
    "needs": "the crusty one",
}
RACK, TOAST, PAPER = W.TEAMS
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
    D = W.unit(P(0.93, 0, 0.37))                                             # the way that the row goes
    F = W.unit(P(0.37, 0, -0.93))                                            # across a slice
    def slab(c, dom, crust, part, hole=False):
        for i in range(15):                                                  # they are all standing up very straight
            for j in range(16):
                x, y = -385 + 55 * i, -360 + 50 * j
                top = 300 + 80 * math.sqrt(max(0, 1 - (abs(abs(x) - 190) / 205) ** 2)) if abs(x) < 395 else 0
                if y > top or (abs(x) > 335 and 60 < y < 175):
                    continue
                rim = abs(x) > 330 or y < -340 or y > top - 55
                q = c + F * x + UP * y
                if hole and math.hypot(x, y) < 330:
                    continue
                fill(w, q, D, UP, (52, 34 if rim else 26, 47), crust if rim else (W.BLUE if (i * 5 + j * 7) % 11 == 0 else dom), part, 424, 1172)
    places = (-880, -690, -505, 505, 690, 880)
    for k, s in enumerate(places):                                           # and there is a piece of toast in every one
        slab(D * s + UP * (-60 if k != 3 else 40), TOAST, W.BLUE if k % 2 else TOAST, "toast")
    for s in (-970, -785, -598, -412, 412, 598, 785, 970):                   # it is a row of little gates
        for i in range(58):
            g = math.pi * (i + 0.5) / 58
            x, y = 445 * math.cos(g), -190 + 610 * math.sin(g) ** 0.72
            t = P(0, 0, 0) + F * (-445 * math.sin(g)) + UP * (610 * 0.72 * math.sin(g) ** -0.28 * math.cos(g))
            fill(w, D * s + F * x + UP * y, D, t, (26, 28, min(44, np.linalg.norm(t) * math.pi / 58 * 0.95)), RACK if i % 9 else W.BLUE, "gates", 424, 1172)
        for e in (-1, 1):
            for j in range(6):
                fill(w, D * s + F * 445 * e + UP * (-215 - 44 * j), D, UP, (26, 28, 41), RACK, "gates", 424, 1172)
    for e in (-1, 1):
        for i in range(44):
            s = -990 + 46 * i
            fill(w, D * s + F * 445 * e + UP * -470, UP, D, (40, 30, 43), W.BLUE if i % 6 == 0 else RACK, "the tray", 424, 1172)
            for q in range(2):
                fill(w, D * s + F * (150 + 140 * q) * e + UP * -484, UP, D, (124, 15, 43), RACK, "the tray", 424, 1172)
    for e in (-1, 1):                                                        # it has got a ring on top so that you can carry it
        for j in range(9):
            fill(w, UP * (470 + 40 * j) + D * 10 * e, D * e, UP, (34, 16, 37), RACK, "ring on top", 424, 1172)
    for i in range(26):
        g = math.tau * i / 26
        o = F * math.cos(g) + UP * math.sin(g)
        fill(w, UP * 930 + o * 112, o, np.cross(D, o), (38, 26, math.tau * 112 / 26 * 0.9), W.BLUE if i % 13 == 0 else RACK, "ring on top", 424, 1172)
    for k in (0, 1, 2, 4, 5):                                                # but they are breathing
        for m in range(3):
            for i in range(13):
                u = i / 12
                c = D * places[k] + F * (190 * (m - 1)) + UP * (420 + 380 * u) + F * 46 * math.sin(6 * u + k + m)
                fill(w, c, D, UP + F * 0.7 * math.cos(6 * u + k + m), (30 - 16 * u, 12, 30), W.BLUE if i % 3 else PAPER, "steam", 424, 1172)
    N = W.unit(P(0.42, 0.05, -0.90))                                        # he has got the newspaper up, like a wall
    S = np.cross(UP, N)
    c0 = P(-560, 330, 640)
    for i in range(12):
        for j in range(15):
            x, y = -300 + 55 * i, -400 + 55 * j
            q = c0 + S * x + UP * y - N * 0.0005 * x * x
            pic_ = 1 < i < 5 and 7 < j < 12
            fill(w, q, N, UP, (51, 14, 51), W.BLUE if pic_ or j == 13 or (j % 2 and i % 6 != 5) else PAPER, "newspaper", 424, 1172)
    for e in (-1, 1):                                                        # you can only see his fingers
        for k in range(4):
            q = c0 + S * (330 * e) + UP * (20 + 46 * k)
            tube(w, [q + N * 40 - S * 60 * e, q + N * 34 + S * 10 * e, q - N * 40 + S * 24 * e], [19, 20, 20], TOAST, "his fingers", 7, 28, lambda u, g: W.BLUE if u < 0.4 else TOAST)
    hand = D * 505 + UP * 455 + F * 60                                       # and one of them comes out and takes the crusty one
    tube(w, [hand + P(0, 0, -30), hand + P(-10, 110, -80), hand + P(120, 220, -190), hand + P(330, 180, -330)], [30, 36, 62, 92], PAPER, "his hand", 12, 40, lambda u, g: W.BLUE if 2.0 < u < 2.3 else PAPER)
    tube(w, [hand + P(0, 0, 40), hand + P(20, 110, 20), hand + P(110, 210, -120)], [27, 32, 44], PAPER, "his hand", 9, 36)
    for k in range(9):                                                       # and there is some butter, and it is in curls
        c = P(60 + 74 * (k % 3), -640 + 58 * (k // 3) * 0.5, -620 + 76 * (k // 3))
        for i in range(11):
            g = 1.7 * math.pi * i / 10
            r = 36 - 1.9 * i
            o = P(math.cos(g), math.sin(g), 0)
            fill(w, c + o * r, o, P(-math.sin(g), math.cos(g), 0), (52, 11, 19), W.BLUE if i % 5 == 0 else PAPER, "butter", 424, 1172)
    ring(w, P(135, -690, -560), UP, 200, 30, (15, 40), W.BLUE, "butter dish", 0.5)
    for i in range(-15, 16):                                                 # that is the table
        for j in range(-15, 16):
            x, z = 58 * i, 58 * j
            if math.hypot(x, z) > 850:
                continue
            fill(w, P(x, -745, z), UP, X, (55, 10, 55), W.BLUE if i % 4 == 0 or j % 4 == 0 else PAPER, "table", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his fingers", "his hand", "newspaper", "butter", "gates", "ring on top", "toast", "the tray", "butter dish", "steam", "table")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 200, -1160], [0, 0, 0], 120),
    "row": eye([-460, 420, -1020], [0, 0, 0], 104),
    "hand": eye([760, 640, -620], [420, 260, 250], 96),
    "behind": eye([300, 460, 1000], [0, -40, 0], 108),
}
PARTS = {"nucleus": "Chinashop", "membrane": "Knitting", "cytoplasm": ("Grain", "even"), "sky": "Bothsides"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Smilodon", "Mass", 2), ("Micromys", "Space", 4), ("Saiga", "Charge", 4), ("Macrotermes", "Time", 4), ("Goose", "Time", 5))]
HIVES = []
