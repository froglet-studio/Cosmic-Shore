"""It is as high as a house and it is only standing on one word.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyputababyonthetop"
SEED = 3040
NAME = "The Little One Puts Her Hand Up and They All Cry"
DESCRIPTION = "It is a tower, and it is made of the town. There are about four hundred people in the bottom, all squashed in, with their arms out, and everybody has got their nose in somebody else's back. And then four of them get up on the shoulders. And then four of them. And there are ten floors! And you have got to take your shoes off. And they have all got a big long black sash on, wound round and round, and that is for your back, and it is for the next one's foot as well. They go up you like a ladder. And when you are in it you can not see how it is going, you can only feel it shake. So there is a band. And the band changes the tune when they get to a different bit, and that is how you know. That is the only way that anybody knows. And then there is a very little girl, and she has got a helmet on, and she is six. And she goes up everybody. She goes over the top, and she puts up one hand with four fingers, and it is only for a second. And that is it, it counts! And then you have to get it all down again. That is when it falls, my dad says. It is when they think that they have done it."
SUBJECT = "castellers, a Catalan human tower, pinya at the base, enxaneta raising a hand at the top, sashes, gralla music"
ORIGIN = {
    "maker": "the whole town, with its shoes off",
    "today": "she has put her hand up, and it is only for a second",
    "needs": "to get it all down again",
}
TOWN, PUSHING, TOWER = W.TEAMS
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
    floors = [(-640, 556, 9, 1.42), (-385, 524, 9, 1.40), (-130, 500, 8, 1.40), (125, 476, 8, 1.36), (372, 392, 6, 1.30), (606, 268, 4, 1.15), (800, 120, 2, 0.86)]
    for k, (y, r, n, s) in enumerate(floors):                                # and then some of them get up on the shoulders. And then some more
        for i in range(n):
            g = math.tau * (i + 0.5 * (k % 2) + 0.25) / n
            o = P(math.cos(g), 0, math.sin(g))
            t = P(-o[2], 0, o[0])
            c = o * r + UP * y
            u = W.unit(UP - o * 0.05)
            h = lambda a, b, e=0.0: c + (-o * a + u * b + t * e) * s
            dom = TOWER
            tube(w, [h(0, 76), h(2, 112), h(0, 152)], [32 * s, 36 * s, 33 * s], dom, "the tower", 9, 26 * s, lambda v, g2: W.BLUE if v < 0.55 else TOWER)        # a big long black sash
            for q in W.fibonacci(26):
                fill(w, h(6, 190) + q * 27 * s, q, W.tangent_pair(q)[0], (18 * s, 10 * s, 18 * s), W.BLUE if q @ UP > -0.1 else TOWER, "the tower", 424, 1172)
            for e in (-1, 1):
                T.limb(w, [h(0, 72, 13 * e), h(-3, 38, 17 * e), h(0, 4, 20 * e)], 14 * s, W.BLUE, 20 * s)
                nx = c + (o * -2 + u * 148) * s + t * e * math.pi * r / n * 0.92 - o * 8        # everybody has got hold of the next one
                T.limb(w, [h(0, 146, 32 * e), h(10, 152, 60 * e), nx], 11.5 * s, TOWER, 22 * s)
    c = P(0, 960, 0)                                                         # there is a very little girl, and she has got a helmet on
    h = lambda a, b, e=0.0: c + P(a, b, e)
    tube(w, [h(0, 30), h(0, 78)], [30, 27], PUSHING, "a very little girl", 8, 26)
    for q in W.fibonacci(26):
        fill(w, h(0, 112) + q * 31, q, W.tangent_pair(q)[0], (20, 11, 20), W.BLUE if q[1] < 0 else PUSHING, "a very little girl", 424, 1172)
    for e, hi in ((-1, 0), (1, 1)):
        T.limb(w, [h(0, 74, 0) + X * 26 * e, h(0, 96 if hi else 50, 0) + X * 52 * e, h(0, 168 if hi else 24, 0) + X * (58 if hi else 66) * e], 10, PUSHING, 19)
        T.limb(w, [h(0, 22) + X * 12 * e, h(0, -14) + X * 34 * e, h(0, -48) + X * 38 * e], 11, W.BLUE, 19)
    for i in range(4):                                                       # with four fingers
        fill(w, h(0, 188) + X * (43 + 10 * i), Z, UP, (7, 8, 24), PUSHING, "a very little girl", 424, 1172)
    G = -900.0
    for k in range(5):                                                       # there are about four hundred people in the bottom, all squashed in
        r = 640 + 62 * k - (60 if k == 4 else 0) * 0
        n = round(math.tau * r / 104)
        for i in range(n):
            g = math.tau * (i + 0.5 * (k % 2)) / n
            o = P(math.cos(g), 0, math.sin(g))
            t = P(-o[2], 0, o[0])
            y = -575 - 48 * k
            q0 = o * r + UP * y
            if np.linalg.norm(q0) > 1125:
                continue
            dom = (PUSHING, TOWN)[(i // 2 + k) % 2] if k else PUSHING
            for q in W.fibonacci(16):
                fill(w, q0 + q * 38, q, W.tangent_pair(q)[0], (31, 14, 31), W.BLUE if q[1] > 0.1 else dom, "the pinya", 424, 1172)
            for m in range(2):
                fill(w, q0 - UP * (62 + 50 * m) + o * 10, o, UP, (88, 52, 48), dom, "the pinya", 424, 1172)
            for e in (-1, 1):                                                # with their arms out
                for m in range(2):
                    fill(w, q0 - UP * 24 - o * (34 + 38 * m) + t * 40 * e + UP * 13 * m, UP, o, (22, 22, 36), dom if m == 0 else W.BLUE, "arms", 424, 1172)
    for s0, n, w0, hh in ((0.45, 5, 150, 7), (1.1, 6, 160, 10), (1.75, 5, 150, 8), (2.45, 6, 150, 9), (3.05, 5, 130, 6)):          # that is the square
        o = P(math.cos(s0), 0, math.sin(s0))
        t = P(-o[2], 0, o[0])
        for i in range(n):
            for j in range(hh + 6):
                q = o * 965 + t * 58 * (i - (n - 1) / 2) + UP * (-560 + 58 * j)
                win = i % 2 == 1 and j % 3 == 1
                fill(w, q, o, UP, (54, 24, 54), W.BLUE if win or j == hh + 5 else TOWN, "the square", 424, 1172)
                if i % 2 == 1 and j % 3 == 0:
                    fill(w, q - o * 40 + UP * 10, UP, t, (74, 12, 44), PUSHING, "balconies", 424, 1172)
    for k in range(3):                                                       # so there is a band
        g = -2.05 + 0.12 * k
        q = P(1000 * math.cos(g), -470, 1000 * math.sin(g)) * 0.98
        man(w, q, UP, W.unit(P(-q[0], 0, -q[2])), TOWN, 0.95, ((0.5, 0.55), (0.5, 0.55)), 0.0, part="the band")
        for i in range(6):
            d = W.unit(P(-q[0], 260, -q[2]))
            fill(w, q + UP * 172 + d * (36 + 22 * i), UP, d, (12 + 5 * i, 12 + 5 * i, 20), W.BLUE if i < 4 else PUSHING, "the band", 424, 1172)
    for r in range(6):
        rr = 560 + 60 * r
        n = round(math.tau * rr / 60)
        for i in range(n):
            g = math.tau * i / n
            fill(w, P(rr * math.cos(g), G + 34 + 0 * r, rr * math.sin(g)), UP, P(math.cos(g), 0, math.sin(g)), (54, 10, 55), W.BLUE if (i + r) % 4 == 0 else TOWN, "floor", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a very little girl", "the tower", "limb", "the band", "the pinya", "arms", "balconies", "the square", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 100, -1165], [0, 60, 0], 122),
    "her": eye([-260, 1040, -480], [0, 760, 0], 100),
    "up": eye([330, -330, -1030], [0, 160, 0], 108),
    "side": eye([-1080, 200, 60], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Bottomrow", "membrane": "Castlekeep", "cytoplasm": ("Confetti", "even"), "sky": "Itwasntverysteep"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 5), ("Beetle", "Time", 3), ("Ladybird", "Mass", 3))]
HIVES = []
