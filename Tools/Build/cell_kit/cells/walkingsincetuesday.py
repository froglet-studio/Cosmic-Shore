"""He has got a whole room to himself, and it is made of sea.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "walkingsincetuesday"
SEED = 3023
NAME = "It Has Been Walking Since Last Tuesday"
DESCRIPTION = "He sits on his board, and he has got his back to the beach, and he is waiting. There are nine of them. They all look at the same bit of sea. And one of them starts to paddle, and it is not that one, and he stops, and he pretends that he was only stretching. And then it comes. It was a storm! It was a storm on the other side of the world, last Tuesday, and nobody was in it. It has been walking ever since. And it gets to the shallow part, and its feet slow down, and its head does not. So it falls over its own feet. That is all that it is. And he stands up. And it goes right over the top of him, and he is in a room, and it is green, and it is round, and it has got one window and it is getting smaller. And he puts his hand in the wall. He says that there is no noise in there. He says that it lasts for about a week. My dad had a watch on him, and it was four seconds. And then the door shut, and there was only his board."
SUBJECT = "a surfer inside the barrel of a breaking wave, swell from a distant storm, board, hand trailing in the wall of water"
ORIGIN = {
    "maker": "a storm on the other side of the world, and nobody was in it",
    "today": "it is falling over its own feet",
    "needs": "to not shut the door yet",
}
WAVE, REEF, HIM = W.TEAMS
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
    n = 60
    for j in range(25):                                                      # he is in a room, and it is green, and it is round
        z = -790 + 62.0 * j
        t = j / 24
        reach = 1.0 - 0.34 * t                                               # and there is one window, and it is getting smaller
        R = 640 - 30 * t
        for i in range(n):
            a = -0.62 * math.pi + (1.72 * math.pi) * i / n                   # from the floor, up the right, over the top, and down
            if i / n > 0.70 + 0.30 * (1 - 0.55 * abs(t - 0.35)):
                continue
            r = R + 40 * math.sin(a * 0.5) + 60 * max(0, a - 2.2)
            q = P(r * math.cos(a) * 1.06, r * math.sin(a) * 0.94 + 10, z)
            o = P(math.cos(a), math.sin(a), 0)
            line = (i + (j // 2)) % 9 == 0
            fill(w, q, o, Z, (1.72 * math.pi * r / n * 0.93, 6, 58), W.BLUE if line else WAVE, "wave", 424, 1172)
            if i / n > 0.60 and i % 2 == 0 and j % 2 == 0 and r < 720:
                fill(w, q + o * 60, o, Z, (40, 14, 90), W.BLUE, "back of it", 424, 1172)
        a = -0.62 * math.pi + 1.72 * math.pi * (0.70 + 0.30 * (1 - 0.55 * abs(t - 0.35)))
        r = R + 40 * math.sin(a * 0.5) + 60 * max(0, a - 2.2)
        lip = P(r * math.cos(a) * 1.06, r * math.sin(a) * 0.94 + 10, z)
        for k in range(9):                                                   # its feet slow down, and its head does not
            v = (k * 0.7549 + j * 0.37) % 1
            q = lip + P(-60 + 100 * ((k * 0.5698 + j * 0.21) % 1), -40 - 330 * v, 60 * ((k * 0.31) % 1) - 30)
            fill(w, q, P(1, 0.2, 0), P(0.1 * k - 0.4, -1, 0.1), (30 - 9 * v, 26, 50 - 16 * v), HIM if k % 4 else W.BLUE, "lip", 424, 1172)
    B = P(-120, -470, -560)                                                  # and he stands up
    d = W.unit(P(-0.42, -0.10, -0.90))
    up = W.unit(P(0.34, 1, 0) - d * (P(0.34, 1, 0) @ d))
    s = np.cross(up, d)
    for i in range(17):
        x = -250 + 32 * i
        u = (i - 8) / 8
        wd = 66 * math.sqrt(max(0.02, 1 - abs(u) ** 2.6))
        for e in (-1, 0, 1):
            fill(w, B + d * x + s * wd * 0.66 * e + up * (26 * max(0, u) ** 3 * 2), up, d, (wd * 0.63, 17, 30), W.BLUE if e == 0 else HIM, "board", 424, 1172)
    K = 1.95
    c = B + up * 12
    h = lambda a, b, e=0.0: c + (d * a + up * b + s * e) * K
    tube(w, [h(-12, 66), h(0, 96), h(16, 130)], [46, 54, 46], HIM, "him", 11, 32, lambda u, g: W.BLUE if 0.9 < u < 1.15 else HIM)
    for e in (-1, 1):                                                        # with his knees all bent
        tube(w, [h(-12, 66, 6 * e), h(26 * e + 6, 46, 26), h(38 * e, 6, 4)], [33, 29, 22], REEF, "his legs", 8, 32, lambda u, g: REEF if u < 0.8 else W.BLUE)
    tube(w, [h(16, 126, 22), h(20, 128, 66), h(10, 140, 116)] if s[0] > 0 else [h(16, 126, -22), h(20, 128, -66), h(10, 140, -116)], [23, 19, 15], W.BLUE, "his arms", 7, 30)      # and he puts his hand in the wall
    tube(w, [h(16, 126, -22), h(44, 116, -54), h(78, 122, -70)] if s[0] > 0 else [h(16, 126, 22), h(44, 116, 54), h(78, 122, 70)], [23, 19, 15], W.BLUE, "his arms", 7, 30)
    for q in W.fibonacci(46):
        fill(w, h(26, 168) + q * 46, q, W.tangent_pair(q)[0], (22, 12, 22), W.BLUE if q @ W.unit(d + up * -0.1) > 0.1 else REEF, "head", 424, 1172)
    for k in range(60):                                                      # that is where he has been
        t = (k * 0.7549) % 1
        v = (k * 0.5698) % 1 - 0.5
        q = B - d * (230 + 640 * t) + s * v * 160 * (0.4 + t) + up * (10 + 60 * t * (0.5 + v))
        fill(w, q, up, d, (24, 14, 34), W.BLUE if k % 3 else WAVE, "wake", 424, 1172)
    for i in range(-12, 13):                                                 # and this is what it is falling over
        for j in range(-12, 13):
            x, z = 64.0 * i, 64.0 * j
            y = -800 + 52 * math.sin(x / 150 + 1) * math.cos(z / 170) + 24 * math.sin(i * 2.1 + j * 1.3)
            fill(w, P(x, y, z), P(0.2 * math.sin(i * 1.7), 1, 0.2 * math.cos(j * 2.3)), X, (58, 13, 58), REEF if (i * 3 + j) % 7 else W.BLUE, "reef", 424, 1172)
    for k in range(8):                                                       # they all look at the same bit of sea
        g = 1.05 + 0.13 * k * 2.4
        q = P(-960 + 30 * (k % 3), -330 + 30 * math.sin(k), -420 + 130 * k)
        for i in range(7):
            u = (i - 3) / 3
            fill(w, q + Z * 24 * (i - 3), UP, Z, (44 * math.sqrt(max(0.05, 1 - u * u)), 13, 22), HIM if k % 2 else REEF, "nine of them", 424, 1172)
        for i in range(4):
            fill(w, q + UP * (22 + 23 * i), X, UP, (34 if i < 3 else 26, 24, 21), W.BLUE if i == 3 else (REEF if k % 2 else HIM), "nine of them", 424, 1172)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "head", "his arms", "him", "his legs", "board", "lip", "wave", "wake", "nine of them", "back of it", "reef")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-160, 40, -1160], [0, 0, 0], 116),
    "him": eye([-420, -130, -1020], [-60, -300, -400], 92),
    "out": eye([60, -60, 1080], [-40, 0, 0], 110),
    "side": eye([-1130, 160, -160], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Hangingten", "membrane": "Dinghies", "cytoplasm": ("Drop", "streams"), "sky": "Heavysea"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "WaterHyacinth", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crab", "Mass", 3), ("Lantern", "Charge", 3))]
HIVES = []
