"""He throws them as near as he can, and he is not trying to hit her.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "allroundher"
SEED = 2983
NAME = "The Trick Is to Miss"
DESCRIPTION = "She stands in front of the board and puts her arms out. And he goes all the way back over there, and he has got twelve knives, and he throws them at her. Only he does not. He throws them at the bits where she is not. There goes one by her ear. There is one under her arm. And when he has thrown all of them she steps out, and the shape of her is still there, all done in knives. Then they strap her on to a big round wheel, and somebody spins it, and he does it again. She has to go round upside down and smile. And I said, he must be ever so good. And my mum said, she is the good one. He only has to throw. She has to not move. They are married, and they had a row in the van on the way here. You could tell, because there was one a little bit closer than the rest."
SUBJECT = "Knife throwing act, impalement arts: an assistant strapped to a spinning wheel of death target board, knives stuck all round the outline of her body, circus sideshow"
ORIGIN = {
    "maker": "two people who are married",
    "today": "there are eleven in, and there is one to go",
    "needs": "one of them to miss, and one of them not to move",
}
BOARD, HIM, HER = W.TEAMS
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
    for m in range(10):                                                      # the wheel. It is going round, with her on it
        r = 508 + 58.0 * m
        n = round(math.tau * r / 62)
        for i in range(n):
            g = math.tau * i / n
            s = int(12 * g / math.tau + 0.5) % 12
            dom = W.BLUE if m == 4 else (HIM if m > 7 else BOARD)
            fill(w, P(r * math.cos(g), r * math.sin(g), 96), Z, P(math.cos(g), math.sin(g), 0), (math.tau * r / n * 0.9, 15, 52), dom, "wheel", 440, 1160)
    ring(w, P(0, 0, 96), Z, 1084, 104, (34, 62), HER, "rim")
    # she has got her arms out and her feet apart, and the middle of her is the brightest thing there is
    H = P(0, 640, -90)
    for i, q in enumerate(W.fibonacci(120)):                                  # and she is smiling
        hair = q[1] > 0.45 or (q[2] > 0.1 and q[1] > -0.5)
        fill(w, H + q * P(150, 165, 130), q, W.tangent_pair(q)[0], (44, 18, 44), HER if hair else W.BLUE, "head", 440, 1160)
    for e in (-1, 1):
        fill(w, H + P(56 * e, 26, -146), P(0, 0, -1), UP, (42, 20, 52), BOARD, "eyes", 440, 1160)
        for i in range(3):
            fill(w, H + P((150 - 8 * i) * e, -40 - 52.0 * i, 10), X * e, UP, (52, 26, 48), HER, "hair", 440, 1160)
    for i in range(-3, 4):
        fill(w, H + P(24 * i, -66 + 4 * i * i, -142), P(0, 0, -1), X, (20, 18, 22), HER, "smile", 440, 1160)
    for e in (-1, 1):
        tube(w, [P(300 * e, 400, -70), P(560 * e, 500, -90), P(840 * e, 600, -90)], [122, 88, 56], HER, "arm", 10, 44, lambda u, g: HER if u < 1.75 else W.BLUE)
        tube(w, [P(210 * e, -430, -90), P(330 * e, -670, -100), P(440 * e, -900, -100)], [165, 112, 66], HER, "leg", 12, 46, lambda u, g: HER if u < 1.6 else HIM)
        for a in range(5):                                                   # her fingers are all out. It is part of it
            g = 0.62 + (a - 2) * 0.36
            fill(w, P(e * (872 + 62 * math.cos(g)), 612 + 72 * math.sin(g), -90), Z, P(e * math.cos(g), math.sin(g), 0), (24, 24, 72), W.BLUE, "fingers", 440, 1160)
        for c, d in ((P(700 * e, 550, -90), P(0.94 * e, 0.34, 0)), (P(390 * e, -790, -100), P(0.42 * e, -0.9, 0))):
            ring(w, c, W.unit(d), 100, 16, (16, 44), HIM, "strap")
    # and all round her there are knives
    spots = [(-190, 800), (188, 770), (-330, 610), (430, 640), (-640, 660), (690, 690), (-700, 340), (560, 300), (-660, 60), (640, -20), (-590, -330), (560, -380), (-610, -700), (650, -720), (-170, -760), (150, -800), (0, -560)]
    for k, (x, y) in enumerate(spots):
        lean = P(0.12 * math.sin(3.1 * k), 0.16 + 0.1 * math.cos(2.3 * k), -1)
        d = W.unit(lean)
        a = P(x, y, 74)
        side = W.unit(np.cross(d, UP))
        for i in range(4):
            fill(w, a + d * (26 + 42 * i), side, d, (34 + 6 * i, 13, 39), W.BLUE, "blade", 440, 1160)
        fill(w, a + d * 186, d, UP, (74, 34, 17), BOARD, "handle", 440, 1160)
        for i in range(3):
            fill(w, a + d * (216 + 40 * i), side, d, (33, 31, 37), HIM if i % 2 == 0 else BOARD, "handle", 440, 1160)
    G = -838.0
    for i in range(-9, 10):                                                  # that is where he stands. It is a long way
        for j in range(-6, 7):
            p = P(60 * i, G - 14, -330 + 60 * j)
            fill(w, p, UP, X, (54, 14, 54), BOARD if (i + j) % 3 else HIM, "sand", 600, 1160)
    him = P(520, G, -480)
    man(w, him, UP, P(-0.7, 0, 0.8), HIM, 1.25, ((0.5, 0.35), (-0.7, 0.75)), 0.6, hat=HIM, part="him")
    d = W.unit(P(-0.62, 0.62, 0.75))                                         # there it goes
    for n, c in enumerate((P(330, -430, -560), P(-330, -330, -640))):
        for i in range(4):
            fill(w, c + d * 40 * i, X, d, (36, 14, 37), W.BLUE, "thrown", 440, 1160)
        for i in range(1, 4):
            fill(w, c - d * 40 * i, X, d, (30, 30, 37), HIM, "thrown", 440, 1160)
    for e in (-1, 1):                                                        # what it goes round on
        for i in range(9):
            fill(w, P(330 * e + 26 * e * i, -330 - 62.0 * i, 250), Z, P(26 * e, -62, 0), (64, 48, 62), BOARD, "stand", 440, 1160)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eyes", "smile", "thrown", "blade", "handle", "strap", "fingers", "head", "hair", "arm", "leg", "him", "limb", "rim", "stand", "wheel", "sand")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-160, 60, -1140], [0, 40, 0], 122),
    "her": eye([-420, 700, -860], [60, 420, 0], 96),
    "him": eye([880, -420, -790], [-120, -160, -40], 104),
    "edge": eye([1080, 260, -480], [0, 60, 60], 100),
}
PARTS = {"nucleus": "Yourmove", "membrane": "Itgoesonlikethat", "cytoplasm": ("Dart", "even"), "sky": "Hassomebodyseenit"}
FLORA = [
    {"species": "JoshuaTree", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 4), ("Swift", "Space", 3), ("Beetle", "Time", 3))]
HIVES = []
