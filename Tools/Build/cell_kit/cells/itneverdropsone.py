"""Two hundred and forty needles, and it does not look down.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itneverdropsone"
SEED = 2963
NAME = "She Would Not Look Up From Her Knitting"
DESCRIPTION = "He liked her, and every time that he went round she was knitting. She would not even look up. So he thought, right. And he made a machine to do it, so that she would have some time. He gave it a needle for every single stitch, all in a row, with a little hook on, and it did the whole row in one go, clunk. It took him years. It did stockings. And he showed it to the Queen, and she said, what about all the people who knit. She would not let him have the piece of paper for it. And that was that. I do not know what happened about the lady. I expect that she was still knitting. It goes round now, they have got them in a circle, and it does a sock with no beginning."
SUBJECT = "The knitting machine: William Lee's stocking frame of 1589, hooked bearded latch needles in a row or circle, loops through loops, Queen Elizabeth refuses the patent"
ORIGIN = {
    "maker": "a man who liked somebody, and she would not look up",
    "today": "it has got down as far as the toe, and it has not dropped one yet",
    "needs": "a needle for every single stitch",
}
STRIPE, SOCK, STEEL = W.TEAMS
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

NEEDLES = 40
WAY = [np.array(p, float) for p in ((0, 210, 0), (0, 20, 0), (0, -190, 0), (0, -400, 20), (0, -600, -30), (0, -690, -230), (0, -700, -480), (0, -690, -720), (0, -660, -880))]
FAT = (500, 500, 498, 490, 440, 330, 268, 236, 130)


def along(u):
    i = min(len(WAY) - 2, int(u))
    f = u - i
    a, b, c, d = WAY[max(0, i - 1)], WAY[i], WAY[i + 1], WAY[min(len(WAY) - 1, i + 2)]
    p = 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
    t = 0.5 * ((c - a) + 2 * (2 * a - 5 * b + 4 * c - d) * f + 3 * (3 * b - a - 3 * c + d) * f * f)
    return p, W.unit(t), float(np.interp(u, range(len(FAT)), FAT))


def build(w):
    u, row = 0.0, 0
    while u < len(WAY) - 1.02:                                               # the sock. Every stitch is a V, and it hangs on the one before it
        p, t, r = along(u)
        x = W.unit(np.cross(t, np.array([0, 0.25, -1.0]))) if abs(t[1]) > 0.5 else W.unit(np.cross(t, UP))
        x = x if x[0] > 0 else -x
        y = np.cross(t, x)
        n = NEEDLES if r > 380 else max(10, round(math.tau * r / 62))
        heel = 3.7 < u < 4.9
        for i in range(n):
            g = math.tau * i / n
            o = x * math.cos(g) + y * math.sin(g)
            s = np.cross(t, o)
            back = heel and o @ Z > 0.1
            dom = W.BLUE if row in (3, 4) else SOCK if back or u > 7.0 else STRIPE if (row // 4) % 2 else SOCK
            for e in (-1, 1):
                q = p + o * r + s * e * math.tau * r / n * 0.235
                fill(w, q, o, t + s * e * -0.5, (math.tau * r / n * 0.34, 17, 47), dom, "stitch", 440, 1168)
        u += 48.0 / max(60.0, np.linalg.norm(along(u + 0.02)[0] - p) / 0.02)
        row += 1
    for i in range(NEEDLES):                                                 # the needles. They go up in a wave, one after the other
        g = math.tau * i / NEEDLES
        o = np.array([math.cos(g), 0, math.sin(g)])
        lift = 120 * max(0.0, math.cos(2 * g + 0.6)) ** 2
        for k in range(8):
            fill(w, o * 548 + UP * (190 + lift + 45.0 * k), o, UP, (17, 24, 41), STEEL if k != 5 else W.BLUE, "needle", 440, 1165)
        for k in range(6):                                                   # the hook on the end
            a = math.pi * (k + 0.5) / 6
            c = o * 548 + UP * (536 + lift)
            fill(w, c - o * 34 + o * 34 * math.cos(a) + UP * 34 * math.sin(a), o * math.cos(a) + UP * math.sin(a), UP * math.cos(a) - o * math.sin(a), (17, 14, 16), STEEL, "needle", 440, 1165)
    for m in range(3):                                                       # the drum that they slide up and down in
        n = 60
        for i in range(n):
            g = math.tau * (i + 0.5 * m) / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            fill(w, o * 606 + UP * (150 + 52 * m), o, UP, (56, 28, 47), STEEL if (i // 3) % 4 or m == 1 else W.BLUE, "drum", 440, 1165)
    for e in range(4):                                                       # the wool. It comes down from up there
        a = math.tau * e / 4 + 0.55
        o = np.array([math.cos(a), 0, math.sin(a)])
        c = o * 640 + UP * 760
        for m in range(8):
            r = 104 - 10.5 * m
            ring(w, c + UP * 25.0 * m, UP, r, max(7, round(math.tau * r / 32)), (22, 22), STRIPE if e % 2 else SOCK, "wool", tilt=0.35)
        b = np.array([math.cos(a + 0.5), 0, math.sin(a + 0.5)])
        T.limb(w, [c + UP * 215, c + UP * 170 - o * 170, b * 520 + UP * 640, b * 520 + UP * 420], 8, W.BLUE, 26)
    man(w, np.array([-880.0, -330.0, -430.0]), UP, np.array([0.7, 0, -0.7]), SOCK, 1.5, ((0.75, 0.2), (0.75, 0.2)), part="lady")
    a = np.array([-880.0, -330.0, -430.0])
    f, s = W.unit(np.array([0.7, 0, -0.7])), W.unit(np.array([0.7, 0, 0.7]))
    for m in range(4):                                                       # her skirt, and what she is knitting
        ring(w, a + UP * (118 - 30.0 * m), UP, 54 + 14 * m, 14, (14, 28), SOCK, "lady")
        for i in range(-1, 2):
            fill(w, a + f * (112 + 5 * m) + s * 30 * i + UP * (196 - 30.0 * m), f, UP, (26, 12, 26), STRIPE if m % 2 else W.BLUE, "knitting")
    for e in (-1, 1):
        T.limb(w, [a + f * 116 + s * 90 * e + UP * 262, a + f * 108 - s * 30 * e + UP * 204], 6, STEEL, 22)
    man(w, np.array([850.0, -330.0, -480.0]), UP, np.array([-0.6, 0, -0.75]), STEEL, 1.45, ((0.8, 0.35), (0.8, 0.35)), hat=STRIPE, part="man")
    for x0, dom in ((-880.0, STEEL), (850.0, STRIPE)):
        for i in range(-3, 4):
            for j in range(-3, 4):
                if math.hypot(i, j) < 3.3:
                    fill(w, np.array([x0 + 52.0 * i, -346.0, -455 + 52.0 * j]), UP, X, (47, 18, 47), dom, "step", 440, 1165)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "knitting", "lady", "man", "limb", "wool", "needle", "drum", "stitch", "step")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 0, -1172], [0, -30, 0], 116),
    "toe": eye([560, -420, -1000], [-60, -600, -300], 98),
    "needles": eye([-720, 620, -640], [80, 330, 0], 100),
    "behind": eye([500, 160, 1050], [-40, -60, 0], 106),
}
PARTS = {"nucleus": "Sewingmachine", "membrane": "Workbasket", "cytoplasm": ("Mitten", "even"), "sky": "Phonographs"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.7},
    {"species": "Ocotillo", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Butterfly", "Time", 3), ("Beetle", "Time", 3))]
HIVES = []
