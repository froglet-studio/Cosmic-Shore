"""It is falling down, and it is still at the top.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "stillatthetop"
SEED = 2986
NAME = "Clack Clack Clack Clack Clack Clack"
DESCRIPTION = "It is only some bits of wood, all in a row, and they are joined together with ribbons. You hold it by the top one. And you tip that one over, so it touches the next one, and then something goes all the way down. Clack clack clack clack clack clack. You can see it going. It is a block, and it is falling off the bottom of every other one, down and down, and then you look, and there are still six. None of them went anywhere. And if you tip it back it does it again. I did it for the whole of the journey. My dad said that he would give me five pounds to stop. It is the ribbons. There are three of them, and they go over one and under the next, and so every block has got a hinge at the top, or else it has got a hinge at the bottom, and it can not make up its mind. They found one in with the king in Egypt. I do not think that they did. Everybody says it, though."
SUBJECT = "Jacob's ladder folk toy, click-clack toy: wooden blocks held by three interlaced ribbons, a cascading flip that seems to fall down the chain, double-acting hinge"
ORIGIN = {
    "maker": "nobody knows, but they always say that it was in with the king",
    "today": "it has got half way down, and it has not gone anywhere",
    "needs": "somebody to tip it back again, and it is a long journey",
}
BACKS, RIBBON, FRONTS = W.TEAMS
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

N = 17


def way(u):
    """Where the chain goes: from the hand, down and round the middle."""
    g = math.pi / 2 - 0.30 - (math.tau - 0.62) * u
    return np.array([690 * math.cos(g), 690 * math.sin(g) + 20, 150 - 330 * u])


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)
    sites = []
    for k in range(N):                                                       # some bits of wood, all in a row
        u = (k + 0.5) / N
        c = way(u)
        d = W.unit(way(u + 0.004) - way(u - 0.004))
        o = P(0, 0, -1)
        o = W.unit(o - d * (o @ d))
        turn = math.pi / (1 + math.exp(-(k - 7.0) * 1.1))                    # clack clack clack clack
        s = np.cross(d, o)
        a = d * math.cos(turn) + o * math.sin(turn)
        n = o * math.cos(turn) - d * math.sin(turn)
        c = c + o * 40 * math.sin(turn)
        sites.append((c, a, n, s, d, o))
        for i in range(5):
            for j in range(3):
                q = c + s * 56 * (i - 2) + a * 64 * (j - 1)
                rim = False
                fill(w, q + n * 16, n, a, (53, 26, 60), W.BLUE if rim else FRONTS, "fronts", 424, 1172)
                fill(w, q - n * 16, -n, a, (53, 26, 60), W.BLUE if rim else BACKS, "backs", 424, 1172)
    for k in range(N - 1):                                                   # it is the ribbons
        (c, a, n, s, d, o), (c2, a2, n2, s2, d2, o2) = sites[k], sites[k + 1]
        for e in (-1, 0, 1):
            side = 1 if (e == 0) == (k % 2 == 0) else -1
            p = c + s * 92 * e + o * 44 * side
            q = c2 + s2 * 92 * e + o2 * 44 * side
            fill(w, (p + q) / 2, np.cross(d, s), d, (30, 13, 24), RIBBON, "ribbon", 424, 1172)
    for k in range(N):
        c, a, n, s, d, o = sites[k]
        for e in (-1, 0, 1):
            side = 1 if (e == 0) == (k % 2 == 0) else -1
            for i in range(-1, 2):
                fill(w, c + s * 92 * e + n * 42 * side + a * 62 * i, n, a, (30, 13, 57), RIBBON, "ribbon on", 424, 1172)
    # and that is the hand, at the very top. It only does one thing
    c, a, n, s, d, o = sites[0]
    top = c - d * 130
    for i in range(4):
        b = top + s * (56 * i - 84)
        T.limb(w, [b + o * 78 + d * 96, b + o * 96 - d * 10, b + o * 30 - d * 92], 24, RIBBON, 30) if False else None
        w.part = "hand"
        for j in range(5):
            f = j / 4
            fill(w, b + o * (96 - 30 * f * f) + d * (110 - 62.0 * j), o, d, (44, 40, 56), W.BLUE if j == 0 else RIBBON, "hand", 440, 1172)
    for j in range(3):
        fill(w, top - o * 86 + d * (90 - 62.0 * j) + s * 10, o, d, (62, 40, 56), W.BLUE if j == 0 else RIBBON, "hand", 440, 1172)
    Y = -935.0                                                               # it is a very long journey
    for i in range(72):
        g = math.tau * i / 72
        q = P(math.cos(g), 0, math.sin(g))
        al = P(-math.sin(g), 0, math.cos(g))
        for r in (330, 392, 454, 516, 578):
            if r < 400 and i % 2:
                continue
            fill(w, q * r + UP * Y, UP, al, (56, 20, math.tau * r / 72 * (1.85 if r < 400 else 0.92)), W.BLUE if r == 454 and i % 3 else (BACKS if r in (330, 578) else RIBBON), "road", 440, 1172)
    for k, (g, dom) in enumerate(((-2.0, FRONTS), (0.3, BACKS), (2.3, FRONTS))):
        q = P(math.cos(g), 0, math.sin(g))
        f = P(-math.sin(g), 0, math.cos(g))
        c = q * (516 if k != 1 else 400) + UP * (Y + 48)
        for i in range(-2, 3):
            for e in (-1, 0, 1):
                fill(w, c + f * 38 * i + q * 34 * e, UP, f, (31, 42, 35), dom, "car", 440, 1172)
                if abs(i) < 2:
                    fill(w, c + f * 38 * i + q * 34 * e + UP * 46, UP, f, (31, 38, 35), W.BLUE if e or i else dom, "car", 440, 1172)
        for i in (-1, 1):
            for e in (-1, 1):
                ring(w, c + f * 54 * i + q * 62 * e - UP * 14, q, 21, 7, (10, 17), RIBBON, "wheels")
    for k in range(30):                                                      # there is nothing out there but trees
        g = 2.39996 * k
        r = 180 if k < 4 else 625 + 14 * (k % 2)
        c = P(r * math.cos(g), Y + 8, r * math.sin(g))
        for m in range(3):
            ring(w, c + UP * (34 + 38 * m), UP, 44 - 13 * m, 8 - m, (14, 36), BACKS if k % 3 else FRONTS, "trees", 0.4)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hand", "ribbon on", "fronts", "backs", "ribbon", "wheels", "car", "road", "trees")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-160, 60, -1135], [0, 0, 0], 108),
    "falling": eye([-820, -420, -640], [160, -80, 0], 108),
    "hand": eye([-330, 820, -700], [60, 420, 0], 100),
    "road": eye([640, -560, -760], [-60, -300, 0], 112),
}
PARTS = {"nucleus": "Stegosaurus", "membrane": "Chairstack", "cytoplasm": ("Coin", "even"), "sky": "Parting"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Beetle", "Time", 3), ("Hare", "Time", 2))]
HIVES = []
