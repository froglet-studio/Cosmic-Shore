"""He has let go of the stick.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heletgoofthestick"
SEED = 3006
NAME = "The Stick Did Most of It"
DESCRIPTION = "He is carrying a stick, and it is as long as three of him, and he is running with it. And you think that he is going to poke somebody. And then he puts the end of it in a hole. And he stops, and he does not stop. All of the running goes in the stick! And it bends, it bends right round like a banana, and he goes up on the end of it with his feet first. And then the stick wants to be straight again. And so it gives him all of his running back, only it is upwards now. And he goes over the bar on his tummy, all folded up, like the washing. And he lets go. And then there is a very long time. He looks at it on the way past. You are allowed to touch it, only it has to stay up there. It wobbles, and everybody goes ooooh. And he is still falling, and he is looking at it. He has to wait until he gets down before he knows."
SUBJECT = "a pole vaulter folded over the bar with the bent pole springing straight, plant box, runway, landing mat, energy from running into height"
ORIGIN = {
    "maker": "a man with a stick as long as three of him",
    "today": "he has let go of it, and he is looking at the bar",
    "needs": "to get down before he knows",
}
BAR, HIM, MAT = W.TEAMS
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
    for e in (-1, 1):                                                        # it only has to stay up there
        for i in range(34):
            y = -800 + 45 * i
            if y > 640:
                break
            for f in (-1, 1):
                fill(w, P(760 * e, y, 0 + 26 * f), X, UP, (22, 30, 42), W.BLUE if i % 5 == 0 else BAR, "posts", 424, 1172)
    for i in range(33):
        x = -752 + 47 * i
        fill(w, P(x, 598 - 9 * math.cos(x / 480), -60), Z, X, (30, 30, 44), HIM if (i // 3) % 2 else W.BLUE, "the bar", 424, 1172)
    # he is all folded up over it, like the washing
    hip = P(40, 770, -90)
    back = [hip, P(60, 740, -230), P(40, 640, -360), P(10, 520, -440)]
    tube(w, back, [92, 108, 118, 88], HIM, "him", 12, 40, lambda u, g: W.BLUE if 1.4 < u < 1.8 else HIM)
    for e in (-1, 1):
        tube(w, [hip + P(52 * e, 0, 20), hip + P(72 * e, -30, 190), P(40 + 84 * e, 590, 330), P(40 + 92 * e, 420, 410)], [62, 58, 46, 34], W.BLUE, "legs", 9, 40, lambda u, g: MAT if u > 2.55 else (HIM if u < 0.9 else W.BLUE))
        q = P(40 + 92 * e, 400, 420)
        for i in range(4):
            fill(w, q + P(0, -16 - 8 * i, 30 * i - 10), P(0, 1, 0.3), P(0, -0.3, 1), (52, 34, 30), MAT, "shoes", 424, 1172)
        tube(w, [P(10 + 96 * e, 560, -430), P(10 + 260 * e, 600, -470), P(10 + 400 * e, 730, -440)], [38, 32, 25], HIM, "arms", 8, 34)   # and he has let go
        for i in range(-2, 3):
            g = 0.32 * i
            for j in range(2):
                fill(w, P(10 + 404 * e, 750, -440) + P(math.sin(g) * e, math.cos(g), 0) * (18 + 28 * j), Z, P(math.sin(g) * e, math.cos(g), 0), (13, 16, 26), W.BLUE, "hands", 424, 1172)
    hd = P(0, 400, -540)
    look = W.unit(P(0.1, 0.55, -0.6))
    for q in W.fibonacci(66):
        fill(w, hd + q * 88, q, W.tangent_pair(q)[0], (32, 15, 32), MAT if q @ W.unit(P(0, -0.8, 0.5)) > 0.25 else W.BLUE, "head", 424, 1172)
    for e in (-1, 1):
        for q in W.fibonacci(10):
            fill(w, hd + look * 84 + X * 34 * e + q * 17, q, W.tangent_pair(q)[0], (12, 9, 12), BAR, "eyes", 424, 1172)
    base = P(-120, -800, -560)                                               # the stick wants to be straight again
    tip = P(-700, 560, -460)
    for i in range(38):
        t = (i + 0.5) / 38
        b = math.sin(math.pi * t) * 250
        p = lambda t: base * (1 - t) + tip * t + P(-0.75, -0.25, -0.45) * math.sin(math.pi * t) * 260
        a = p(t + 0.013) - p(t - 0.013)
        ring(w, p(t), a, 19, 6, (17, np.linalg.norm(a) * 0.93), W.BLUE if i % 8 == 0 else MAT, "stick")
    G = -830.0
    for i in range(-15, 16):                                                 # all of the running went in there
        for j in range(5):
            z = -760 + 0 * i
            q = P(58 * (j - 2) - 120, G, -1150 + 47 * (i + 15))
            if q[2] < -500:
                fill(w, q, UP, Z, (54, 15, 43), W.BLUE if j in (0, 4) else BAR, "run up", 424, 1172)
    for i in range(7):
        for e in (-1, 1):
            fill(w, P(-120 + 52 * e, G + 18, -640 + 36 * i), UP, Z, (22, 26, 33), HIM, "the hole", 424, 1172)
    for i in range(-11, 12):                                                 # that is for landing on
        for j in range(12):
            for k in (0, 1):
                q = P(58 * i, G + 20 + 150 * k, -330 + 60 * j + 60)
                fill(w, q, UP, X, (55, 12, 54), MAT if (i // 3 + j // 3) % 2 or k == 0 else W.BLUE, "mat", 424, 1172)
        for m in range(3):
            fill(w, P(58 * i, G + 44 + 47 * m, -306), Z, X, (44, 15, 54), MAT, "mat", 424, 1172)
    for k in range(26):                                                      # and everybody goes ooooh
        g = 0.05 * math.pi + math.pi * 0.9 * (k % 13) / 12
        r = 900 + 100 * (k // 13)
        q = P(r * math.cos(g), -560 + 130 * (k // 13), r * math.sin(g))
        man(w, q, UP, -q, (BAR, HIM, MAT)[(k * 5) % 3], 0.9, ((0.4, 1.0), (0.4, 1.0)), part="ooooh")
        for a in range(-3, 4):
            if k < 13:
                fill(w, q + P(-math.sin(g), 0, math.cos(g)) * 34 * a - UP * 14, UP, P(-math.sin(g), 0, math.cos(g)), (60, 14, 32), W.BLUE, "seats", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the bar", "eyes", "hands", "shoes", "stick", "the hole", "him", "legs", "arms", "head", "posts", "ooooh", "limb", "run up", "mat", "seats")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-160, 260, -1120], [0, 30, 0], 116),
    "him": eye([420, 1010, -420], [20, 600, -120], 100),
    "stick": eye([-1090, -160, -330], [0, 60, 0], 108),
    "mat": eye([330, -330, -1050], [0, 120, 0], 108),
}
PARTS = {"nucleus": "Mindyournose", "membrane": "Hands", "cytoplasm": ("Fetch", "rays"), "sky": "Somebodywillbethere"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 5), ("Hare", "Time", 2), ("Ladybird", "Mass", 3))]
HIVES = []
