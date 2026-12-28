"""It is a girl with a crook and she has lost all of them.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "waggingtheirtails"
SEED = 3080
NAME = "Leave Them Alone"
DESCRIPTION = "She had some sheep. And she went to sleep, and now she has not got any. And she looked in all of the places. And somebody told her that you have got to leave them alone. Do not go and look! They will come home and they will all have got their tails behind them. And they did, only they had not got their tails. They were all hung up on a tree to dry. And that is in a bit that nobody does. And she got her crook and she went round and tried to put them back on. And my uncle has got sheep, and he says that a sheep knows where she lives. If she was born on a hill then she stays there, and there is no fence, and she shows it to her lamb. And that lamb shows hers. And it has been that hill for a thousand years, and it is only in the sheep. You could not buy it. When they all had to be killed because they were ill, he got new ones, and they just walked off. So somebody had to sit out there with them for years, until they knew. So she did not lose them. They were at home. It was only her who did not know where that was."
SUBJECT = "Little Bo Peep has lost her sheep, tails hung on a tree, hefted sheep, shepherdess with a crook"
ORIGIN = {
    "maker": "a sheep, and the sheep before her",
    "today": "she is looking everywhere but there",
    "needs": "leaving alone",
}
CROOK, SHEEP, HER = W.TEAMS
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
    pts = [P(150, -790, -620), P(150, -640, -560), P(200, -420, -480), P(330, -180, -430)]                    # she got her crook
    for i in range(12):
        g = -0.10 + 0.40 * i
        pts.append(P(560 * math.cos(g), 60 + 545 * math.sin(g), -230 + 14 * i))
    pts += [P(-600, -190, 0), P(-720, -160, 20), P(-770, -70, 20)]
    n = [46] * len(pts)
    tube(w, pts, n, CROOK, "a crook", 9, 48, lambda t, g: W.BLUE if int(t * 2) % 4 == 0 or g < 0.5 else CROOK)
    for k in range(13):                                                      # they were all hung up to dry
        i = 5 + k * 0.80
        g = -0.10 + 0.40 * (i - 4)
        base = P(560 * math.cos(g), 60 + 545 * math.sin(g), -230 + 14 * (i - 4))
        o = W.unit(P(math.cos(g), math.sin(g), 0))
        top = base + o * 66
        d = W.unit(o * 1.0 + P(0.25 * math.sin(k * 2.1), -0.15, -0.35))
        for m in range(4):
            fill(w, top + d * 22 * m, Z, d, (10, 10, 20), W.BLUE, "their tails", 440, 1130)
        for m in range(6):
            r = (20, 34, 42, 44, 36, 22)[m]
            q = top + d * (100 + 33 * m)
            x, y = W.tangent_pair(d)
            for j in range(7):
                a = math.tau * (j + 0.5 * (m % 2)) / 7
                v = x * math.cos(a) + y * math.sin(a)
                fill(w, q + v * r, v, d + v * 0.3, (math.tau * r / 7 * 0.95, 14, 34), W.BLUE if m == 5 or (m + j) % 5 == 0 else SHEEP, "their tails", 440, 1130)
    grd = lambda x, z: -640 + 70 * math.sin(x / 330 + 0.6) + 46 * math.cos(z / 260)
    for i in range(-18, 19):
        for j in range(-18, 19):
            x, z = 56 * i + (28 if j % 2 else 0), 56 * j
            q = P(x, grd(x, z), z)
            if np.linalg.norm(q) > 1100:
                continue
            fill(w, q, UP, X, (53, 9, 53), W.BLUE if (i + 2 * j) % 4 else HER, "a hill", 450, 1130)
            if (i * 5 + j * 3) % 9 == 0:
                for e in (-1, 0, 1):
                    fill(w, q + UP * 24 + X * 12 * e, Z, UP + X * 0.4 * e, (9, 9, 30), CROOK, "a hill", 450, 1130)
    for k in range(11):                                                      # they will come home
        g = -1.02 + 0.50 * k
        r = 760 + 70 * math.sin(k * 2.4)
        x, z = r * math.cos(g), r * math.sin(g)
        if k == 10:
            x, z = 420, -640
        y = grd(x, z)
        f = W.unit(P(math.sin(g) + 0.2, 0, -math.cos(g)))
        s = np.cross(UP, f)
        c = P(x, y + 118, z)
        kk = 1.0 + 0.2 * (k % 2)
        for q in W.fibonacci(74):
            fill(w, c + (f * q[0] * 104 + UP * q[1] * 72 + s * q[2] * 74) * kk, f * q[0] / 104 + UP * q[1] / 72 + s * q[2] / 74, UP + f * 0.3, (34 * kk, 20, 34 * kk), W.BLUE if (int(q[1] * 7 + 8)) % 3 == 0 else SHEEP, "some sheep", 440, 1130)
        for q in W.fibonacci(22):
            fill(w, c + (f * (122 + q[0] * 44) + UP * (44 + q[1] * 36) + s * q[2] * 32) * kk, q[0] * f + UP * q[1] + s * q[2], f, (24, 11, 24), HER if q[0] > 0.3 else CROOK, "some sheep", 440, 1130)
        for e in (-1, 1):
            fill(w, c + (f * 104 + UP * 60 + s * 48 * e) * kk, UP + s * 0.4 * e, s, (18, 11, 40), CROOK, "some sheep", 440, 1130)
            for d in (-1, 1):
                for m in range(2):
                    fill(w, c + (f * 58 * d + s * 36 * e - UP * (74 + 28 * m)) * kk, f, UP, (17, 17, 27), CROOK, "some sheep", 440, 1130)
        fill(w, c - f * 112 * kk + UP * 20, f, UP, (30, 10, 30), HER, "some sheep", 440, 1130)      # only they had not got their tails
    hx, hz = -330, -760                                                      # and somebody has gone out to look
    c = P(hx, grd(hx, hz) + 8, hz)
    f = W.unit(P(-0.80, 0, -0.60))
    man(w, c, UP, f, HER, 2.35, ((0.45, 0.95), (0.9, 0.35)), 0.3, part="Little Bo Peep")
    s = np.cross(UP, f)
    for m in range(6):
        r = 176 - 19 * m
        nn = round(math.tau * r / 40)
        for i in range(nn):
            a = math.tau * (i + 0.5 * (m % 2)) / nn
            v = f * math.cos(a) + s * math.sin(a)
            fill(w, c + UP * (52 + 38 * m) + v * r, v + UP * 0.45, UP - v * 0.45, (math.tau * r / nn * 0.92, 13, 39), W.BLUE if m == 0 or (m == 3 and i % 2) else HER, "Little Bo Peep", 440, 1130)
    hd = c + UP * 2.35 * 184
    for i in range(17):                                                      # and a bonnet
        a = -2.3 + 4.6 * i / 16
        v = UP * math.cos(a) + s * math.sin(a)
        for m in range(3):
            fill(w, hd + v * (78 + 15 * m) + f * (6 + 32 * m), v - f * 0.35, f + v * 0.4, (30, 12, 34), (HER, HER, W.BLUE)[m], "Little Bo Peep", 440, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "Little Bo Peep", "limb", "their tails", "a crook", "some sheep", "a hill")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -40, 0], 124),
    "her": eye([-360, -160, -1140], [-280, -330, -720], 88),
    "sheep": eye([900, -100, -620], [560, -420, -100], 96),
    "tails": eye([560, 900, -500], [120, 460, -200], 98),
}
PARTS = {"nucleus": "Countingsheep", "membrane": "Bunting", "cytoplasm": ("Sprig", "even"), "sky": "Foothills"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Bee", "Mass", 3), ("Swift", "Space", 4))]
HIVES = []
