"""It is a tin soldier and he is in a fish.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onelegisenough"
SEED = 3088
NAME = "He Did Not Shout Because He Was in Uniform"
DESCRIPTION = "There were twenty five and they were all made out of one spoon. And it ran out. So the last one has only got one leg. And he stood on it as well as they did on two. And there was a paper lady at a paper castle, and she was a dancer, and she had one leg up so high that he could not see it. So he thought that she had just got one too! And he fell out of the window. And it rained, and some boys made him a boat, and he went down the drain. And there was a rat who wanted to see his passport. And it was dark, and then he was in a fish. And he was still standing up straight. And then somebody cut it open, and it was the same kitchen! And there she was. And you think that it is going to be all right. And a boy put him in the stove. And the wind blew her in as well. And in the morning there was a little tin heart. And he never said anything. He could have shouted when they were looking for him, they nearly trod on him. And he thought that it would not be proper. My mum says that she knows some people like that. And she looked at my grandad. And he was looking out of the window."
SUBJECT = "The Steadfast Tin Soldier by Hans Christian Andersen, one leg, paper boat, swallowed by a fish, paper ballerina"
ORIGIN = {
    "maker": "one spoon, and it ran out",
    "today": "it is dark, and he has not moved",
    "needs": "to say something",
}
FISH, HIM, HER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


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
    A, B, C = 760.0, 520.0, 520.0                                            # and then he was in a fish
    for i in range(29):
        x = -720 + 50 * i
        t = min(0.999, abs(x) / 800)
        sc = (1 - t ** 2.4) ** 0.5
        ry, rz = B * sc + 40, C * sc + 30
        n = round(math.tau * (ry + rz) / 2 / 58)
        for k in range(n):
            g = math.tau * (k + 0.5 * (i % 2)) / n
            q = P(x, ry * math.sin(g), rz * math.cos(g))
            nn = W.unit(P(x / A ** 2 * (2 if abs(x) > 500 else 1), q[1] / B ** 2, q[2] / C ** 2))
            if q[2] < -60 and -390 < q[1] < 330 and abs(x) < 560:            # and then somebody cut it open
                continue
            belly = q[1] < -0.55 * ry
            fill(w, q, nn, X + UP * 0.35 * (1 if k % 2 else -1), (math.tau * (ry + rz) / 2 / n * 0.94, 4, 54), W.BLUE if (i + k) % (2 if belly else 4) == 0 else FISH, "a fish", 446, 1130)
    for i in range(-5, 6):                                                   # some ribs
        for m in range(15):
            g = -0.1 + (math.pi + 0.2) * m / 14
            sc = (1 - (abs(i) * 100 / 800) ** 2.4) ** 0.5
            q = P(100 * i, 470 * sc * math.cos(g) * 1.0, 455 * sc * math.sin(g))
            fill(w, q, X, P(0, -math.sin(g), math.cos(g)), (17, 17, 84), W.BLUE, "some ribs", 446, 1130)
    for e in (-1, 1):                                                        # its tail
        for i in range(8):
            for j in range(4):
                q = P(-800 - 34 * i, e * (30 + 34 * i * 0.9 + 0) + e * 38 * j * (0.4 + i / 8), 20 * math.sin(i / 2.0))
                fill(w, q, Z, P(-1, 0.9 * e, 0), (34 + 2 * i, 9, 40), W.BLUE if j == 3 else FISH, "a fish", 446, 1130)
    for i in range(13):                                                      # and a fin
        x = -330 + 55 * i
        for m in range(1 + min(i, 12 - i, 3)):
            fill(w, P(x - 22 * m, 575 - 0.00055 * x * x + 48 * m, 0), Z, UP - X * 0.45, (42, 9, 47), W.BLUE if i % 2 else FISH, "a fish", 446, 1130)
    ec = P(640, 130, -290)
    en = W.unit(P(0.55, 0.25, -0.8))
    x, y = W.tangent_pair(en)
    for m in range(4):
        r = 14 + 24 * m
        n = max(4, round(math.tau * r / 30))
        for i in range(n):
            g = math.tau * i / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, ec + en * 60 + o * r, en, o, (math.tau * r / n * 0.92, 18, 23), (FISH, HER, W.BLUE, HER)[m], "its eye", 446, 1130)
    for e in (-1, 1):
        for i in range(9):
            a = -1.1 + 2.2 * i / 8
            fill(w, P(800 + 74 * math.cos(a), -60 + e * 46, 130 * math.sin(a)), UP * e + X * 0.5, P(-math.sin(a), 0, math.cos(a)), (58, 26, 34), HER, "its mouth", 446, 1130)
    c = P(-250, -330, -640)                                                  # and he was still standing up straight
    f = W.unit(P(0.42, 0, -0.91))
    s = np.cross(UP, f)
    def col(p0, rs, h, n, dom, bands=()):
        for m, r in enumerate(rs):
            for i in range(n):
                g = math.tau * (i + 0.5 * (m % 2)) / n
                v = s * math.cos(g) + f * math.sin(g) * 0.75
                fill(w, p0 + UP * (h * (m + 0.5)) + v * r, v, UP, (math.tau * r * 0.88 / n * 0.95, 18, h * 0.93), W.BLUE if m in bands else dom, "a tin soldier", 446, 1130)
    for m in range(4):
        r = 26 + 30 * m
        n = max(5, round(math.tau * r / 34))
        for i in range(n):
            g = math.tau * i / n
            v = s * math.cos(g) + f * math.sin(g)
            fill(w, c - UP * 14 + v * r, UP, v, (math.tau * r / n * 0.92, 18, 28), W.BLUE if m == 3 else HIM, "a tin soldier", 446, 1130)
    col(c + s * 22, [31, 27, 27, 28, 30, 33, 36], 31, 8, W.BLUE, ())         # the last one has only got one leg
    fill(w, c + s * 22 + f * 32 + UP * 10, UP, f, (46, 22, 62), HIM, "a tin soldier", 446, 1130)
    for i in range(7):
        g = math.tau * i / 7
        v = s * math.cos(g) + f * math.sin(g)
        fill(w, c - s * 34 + UP * 206 + v * 26, v, UP, (22, 13, 28), W.BLUE, "a tin soldier", 446, 1130)
    col(c + UP * 220, [68, 70, 68, 68, 72, 78, 74], 29, 13, HIM, (1,))
    for m in range(6):
        for e in (-1, 1):
            fill(w, c + UP * (262 + 27 * m) + f * 66 + s * 25 * e, f, UP, (14, 13, 14), HER, "a tin soldier", 446, 1130)
    for m in range(9):
        fill(w, c + UP * (420 - 21 * m) + f * 72 + s * (52 - 12.5 * m), f, UP - s * 0.6, (20, 11, 23), W.BLUE, "a tin soldier", 446, 1130)
    hd = c + UP * 470
    for q in W.fibonacci(50):
        fill(w, hd + q * 56, q, W.tangent_pair(q)[0], (26, 12, 26), W.BLUE if q @ f > 0.0 else HIM, "a tin soldier", 446, 1130)
    for e in (-1, 1):
        fill(w, hd + f * 62 + s * 22 * e + UP * 8, f, UP, (13, 12, 17), HIM, "a tin soldier", 446, 1130)
        fill(w, hd + f * 64 + s * 17 * e - UP * 16, f, s * e - UP * 0.4, (11, 12, 30), HER, "a tin soldier", 446, 1130)
        for i in range(4):
            fill(w, c + UP * 418 + s * e * (84 + 12 * i), UP + s * e * 0.5, f, (13, 13, 44), HER, "a tin soldier", 446, 1130)
        col(c + UP * 250 + s * 98 * e, [22, 23, 24, 25, 26], 31, 6, HIM, (0,))
    col(c + UP * 514, [60, 57, 57, 59, 64], 29, 12, HIM, ())                 # he has got a tall hat
    for i in range(12):
        g = math.tau * i / 12
        v = s * math.cos(g) + f * math.sin(g)
        fill(w, c + UP * 664 + v * 34, UP, v, (30, 12, 48), HIM, "a tin soldier", 446, 1130)
    for m in range(4):
        fill(w, c + UP * (600 + 27 * m) + f * 66, f, UP, (24 - 3 * m, 16, 26), HER, "a tin soldier", 446, 1130)
    for m in range(15):                                                      # and a gun
        fill(w, c + UP * (215 + 33 * m) + s * 136 + f * 24, f, UP, ((34, 34, 30, 26)[m] if m < 4 else 15, 20 if m < 5 else 15, 31), HER if m < 5 else W.BLUE, "a tin soldier", 446, 1130)
    c2 = P(470, -470, -700)                                                  # and there she was
    f2 = W.unit(P(-0.6, 0, -0.8))
    s2 = np.cross(UP, f2)
    for i in range(11):
        fill(w, c2 + UP * (18 + 23 * i), f2, UP, (17 + 1.0 * i, 14, 21), W.BLUE, "a paper lady", 446, 1130)
    for i in range(10):                                                      # she had one leg up so high that he could not see it
        d = W.unit(-s2 * 0.62 + UP * 0.78)
        fill(w, c2 + UP * 268 + d * (34 + 24 * i), f2, d, (27 - 1.4 * i, 14, 22), W.BLUE, "a paper lady", 446, 1130)
    for m in range(4):
        n = 14 + 4 * m
        for i in range(n):
            g = math.tau * i / n
            v = s2 * math.cos(g) + f2 * math.sin(g)
            fill(w, c2 + UP * (276 - 9 * m + 10 * (i % 2)) + v * (44 + 34 * m), UP + v * 0.35 * (1 if i % 2 else -1), v, (math.tau * (44 + 34 * m) / n * 0.9, 13, 34), HER if m % 2 == 0 else W.BLUE, "a paper lady", 446, 1130)
    for m in range(5):
        for i in (-1, 0, 1):
            fill(w, c2 + UP * (306 + 25 * m) + s2 * i * (19 + 3 * abs(m - 2)), f2, UP, (20 + 3 * abs(m - 2), 14, 23), HER, "a paper lady", 446, 1130)
    for q in W.fibonacci(28):
        fill(w, c2 + UP * 474 + q * 38, q, W.tangent_pair(q)[0], (22, 11, 22), HER if q @ f2 < 0.1 or q[1] > 0.6 else W.BLUE, "a paper lady", 446, 1130)
    for q in W.fibonacci(8):
        fill(w, c2 + UP * 524 + q * 18, q, W.tangent_pair(q)[0], (19, 10, 19), HER, "a paper lady", 446, 1130)
    for e in (-1, 1):
        for i in range(8):
            a = 0.35 + 0.17 * i
            fill(w, c2 + UP * (410 + 112 * math.sin(a) * i / 6) + s2 * e * (52 + 17 * i - 1.8 * i * i), f2, UP * 0.6 + s2 * e * (0.9 - 0.2 * i), (13, 12, 22), W.BLUE, "a paper lady", 446, 1130)
    for i in range(-7, 8):                                                   # some boys made him a boat
        for e in (-1, 1):
            for m in range(3):
                x = 40 * i
                bw = 74 * (1 - (abs(i) / 8.0) ** 2) + 5
                q = P(-80 + x, -690 + 34 * m + 3.0 * abs(i) ** 1.6, -640 + e * (bw * (0.55 + 0.25 * m)))
                fill(w, q, Z * e - UP * 0.4, X, (37, 11, 33), W.BLUE if (i + m) % 3 else HER, "a boat", 446, 1130)
    for m in range(5):
        for i in range(-(4 - m), 5 - m):
            for e in (-1, 1):
                fill(w, P(-80 + 34 * i, -640 + 36 * m, -640 + e * (26 - 5 * m)), Z * e, X, (31, 11, 33), W.BLUE if (i + m) % 2 else HER, "a boat", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a tin soldier", "a paper lady", "its eye", "its mouth", "a boat", "some ribs", "a fish")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-80, 40, -1165], [-230, -20, -640], 88),
    "her": eye([360, -120, -1165], [470, -200, -700], 84),
    "back": eye([460, 520, 960], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Hearts", "membrane": "Paperdolls", "cytoplasm": ("Halfabeatbehind", "even"), "sky": "Settingthepace"}
FLORA = [
    {"species": "TubeSponge", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Elkhorn", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Flyingfish", "Charge", 5), ("Euprymna", "Space", 4), ("Shark", "Time", 2), ("Physalia", "Mass", 4), ("Wobbegong", "Mass", 4))]
HIVES = []
