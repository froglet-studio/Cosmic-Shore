"""A jar with an octopus coming out of the top of it, and the core's still in, and it's got the lid on its head.

They'd put the lid on so it wouldn't get out.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "octopusjar"
SEED = 1660
NAME = "It Can Do the Lid from the Inside"
DESCRIPTION = "There's a scientist, she's got a tank, she's got a jar with a crab in it. She wants to see if it can get in. It's got in. It took it about a minute. It had a feel all round and it put its arms flat on the lid and it leaned, and round it goes. So she thought, well, all right, clever, and she put the octopus in the jar. And she did the lid up. She did it up tight, she'd had to use a cloth. And she went to get her pencil. And it's looking at her through the glass, it's gone all pushed up against the side with one eye. And then it's got an arm up in the top. There's all those suckers, they've each got a mind of their own, there's two hundred and forty of them a side. And the lid goes. It just goes eek. And it comes up with it on, like somebody getting out of a tank. Fifty-four seconds. She wrote it down. It'd got the pencil."
SUBJECT = "octopus unscrewing a jar lid from the inside, octopus problem solving in the laboratory"
PARTS = {"nucleus": "Bronchi", "membrane": "Cilia", "cytoplasm": ("Bubbles", "even"), "sky": "Rightthroughthemiddle"}
ORIGIN = {
    "maker": "a living octopus, and somebody with a cloth",
    "today": "a scientist who's lost her pencil",
    "needs": "a tank at the back of a laboratory, on a Monday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
JAR, LID, OCTOPUS = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def rd(w, V, *a, **k):
    """a rod through the points that are inside the world"""
    V = [v for v in V if 484 < np.linalg.norm(v) < 1125]
    if len(V) > 1:
        w.rod(V, *a, **k)


def flier(w, c, f, n, k, col, tip, tag, flap=0.0):
    """a bird on the wing, seen flat: c its middle, f where it goes, n the side that faces you"""
    s = np.cross(n, f); P = curve([c - f * k * 0.50, c - f * k * 0.1, c + f * k * 0.35, c + f * k * 0.62], 500, 1100, max(13, k * 0.13)); tube_(w, P, [(0, k * 0.07), (0.4, k * 0.19), (0.75, k * 0.13), (1, k * 0.07)], tag, k * 0.13, 13, lambda t, g, i, q: W.BLUE if i % 4 == 3 else col, n)
    h = c + f * k * 0.74; w.part = tag + "head"; ball(w, h, (s, n, f), (k * 0.10, k * 0.10, k * 0.13), 22, (k * 0.09, 13, k * 0.09), lambda i, d: tip); w.part = tag + "bill"; rd(w, [h + f * k * (0.15 + 0.08 * i) for i in range(2)], k * 0.07, k * 0.06, k * 0.08, W.BLUE)
    for m in (-1, 1):
        for i in range(1, 8):
            t = i / 7; b = c + s * m * k * (0.12 + 0.95 * t) + f * k * (0.22 + 0.10 * math.sin(math.pi * t) - 0.26 * t * t) + n * flap * k * t; L = 3 if t < 0.8 else 2
            for j in range(L):
                p = b - f * k * 0.17 * j; w.part = tag + "wing"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(n - s * m * flap), f, (k * 0.125, 13, k * 0.15), W.BLUE if j == L - 1 and i % 2 else tip if t > 0.8 else col)
    for j in (-1, 0, 1):
        w.part = tag + "tail"; rd(w, [c - f * k * (0.55 + 0.11 * i) + s * j * k * (0.05 + 0.04 * i) for i in range(3)], k * 0.09, 13, k * 0.10, lambda i, *_: W.BLUE if i == 2 else col, normal=n)


def eye_(w, c, o, u, k, dark, tag="eye"):
    w.part = tag; w.plate(c, o, u, (k, 22, k), dark); w.plate(c + o * 22, o, u, (k * 0.5, 17, k * 0.5), W.BLUE)


def disc_(w, c, n, r, col, tag, m=10, th=14):
    """a flat round of two rows"""
    g = W.unit(np.cross(n, Y + X * 0.013)); h = np.cross(g, n); w.part = tag
    for rr, k in ((0.72, m), (0.28, max(4, m // 3))):
        for i in range(k):
            e = i / k * math.tau; o = g * math.cos(e) + h * math.sin(e); p = c + o * r * rr
            if 484 < np.linalg.norm(p) < 1135:
                w.plate(p, n, o, (math.tau * r * rr / k * 0.88, th, r * 0.42), col)


def man_(w, b, k, f, coat, skin, tag):
    """somebody standing: b the hem of the coat, k how tall the coat is, f where they look"""
    s = W.unit(np.cross(Y, f)); n = max(3, int(k / 34))
    for j in range(n):
        t = j / (n - 1); r = k * (0.33 - 0.13 * t)
        m = max(8, int(math.tau * r / 38))
        for i in range(m):
            a = i / m * math.tau; o = s * math.cos(a) + f * math.sin(a); p = b + Y * k * t + o * r; w.part = tag
            if 484 < np.linalg.norm(p) < 1130:
                w.plate(p, o, Y, (math.tau * r / m * 0.86, 20, k / (n - 1) * 0.84), W.BLUE if j == n - 2 and i % 3 == 0 else coat)
    h = b + Y * k * 1.26; w.part = tag + "face"; ball(w, h, (s, Y, f), (k * 0.15, k * 0.18, k * 0.16), 46, (k * 0.09, 17, k * 0.09), lambda i, d: coat if d[1] > 0.35 or d[2] < -0.3 else skin); return h, s


def hd(w, c, f, R, n, k, look, part="head"):
    """a round head that looks along f; gives back its side and its up"""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part; ball(w, c, (s, u, f), R, n, k, look); return s, u


def octopus(w):
    c = at(20, 760, 90)
    for i, d in enumerate(W.fibonacci(520)):                               # it's gone all pushed up
        g = np.array([d @ X, d @ Y, d @ Z]); p = c + at(g[0] * 272 * (1 - 0.16 * g[1]), g[1] * 226, g[2] * 230); w.part = "head"
        if 492 < np.linalg.norm(p) < 1108 and g[1] > -0.75:
            w.plate(p, W.unit(at(g[0] / 262, g[1] / 214, g[2] / 230)), Y if abs(g[1]) < 0.9 else X, (42, 18, 42), W.BLUE if math.sin(6 * g[0]) + math.sin(7 * g[1] + 3 * g[2]) > 1.25 else OCTOPUS)
    for m in (-1, 1):
        e = c + at(m * 150, -30, 200); o = W.unit(at(0.45 * m, 0.10, 0.88)); w.part = "eye"
        for r, n, k, C in ((78, 16, 32, W.BLUE), (42, 9, 28, LID)):
            u = W.unit(np.cross(o, Y)); v = np.cross(u, o)
            for i in range(n):
                a = i / n * math.tau; q = u * math.cos(a) + v * math.sin(a); w.plate(e + o * (30 + (66 - r) * 0.5) + q * r, W.unit(o + q * 0.4), q, (math.tau * r / n * 0.85, 24, k), C)
        w.plate(e + o * 56, o, X, (66, 20, 20), W.BLUE)
    for q in range(8):                                                     # there's two hundred and forty a side
        a = math.radians((-70, -25, 15, 43, 137, 165, 205, 250)[q]); o = at(math.cos(a), 0, math.sin(a)); o1 = at(math.cos(a + 0.35), 0, math.sin(a + 0.35)); o2 = at(math.cos(a + 0.75), 0, math.sin(a + 0.75)); o3 = at(math.cos(a + 0.35), 0, math.sin(a + 0.35)); end = (-420, -160, -560, -40, -480, -250, -520, -100)[q]
        A = curve([at(20, 640, 90) + o * 170 - Y * 60, o * 570 + Y * 500, o1 * 760 + Y * 330, o1 * 730 + Y * 60, o2 * 790 + Y * end, o2 * 900 + Y * (end - 90), o3 * 930 + Y * (end + 50), o3 * 850 + Y * (end + 70)], 560, 1080, 33); tube_(w, A, [(0, 92), (0.3, 72), (0.7, 48), (1, 20)], "arm", 48, 15, lambda t, f, i, q1: W.BLUE if (i % 5 == 4) else OCTOPUS, Y); w.part = "sucker"
        for i in range(5, len(A) - 3, 2):
            d = W.unit(A[i + 1] - A[i - 1]); t = i / len(A); n0 = W.unit(-A[i] + d * (A[i] @ d)); s = np.cross(d, n0)
            for g in (-1, 1):
                p = A[i] - n0 * (78 - 62 * t) * 0.6 + s * g * (90 - 72 * t) * 0.62 + Z * 0; w.plate(p, W.unit(s * g - n0), d, (34 - 12 * t, 30, 36 - 10 * t), LID)


def jar(w):
    for j in range(13):                                                    # you can see right in
        y = -500 + 78 * j; r = 545 if j < 11 else 545 - 40 * (j - 10); n = 36
        for i in range(n):
            a = (i + 0.5) / n * math.tau; o = at(math.cos(a), 0, math.sin(a))
            if math.sin(a) > -0.15 and 1 < j < 12 and i % 6:
                continue
            w.part = "jar"; w.plate(o * r + Y * y, o, Y, (math.tau * r / n * 0.86, 22, 68), W.BLUE if j in (0, 12) or i % 6 == 0 else JAR)
    for i in range(170):
        a = i * W.GOLDEN; r = 530 * math.sqrt((i + 0.5) / 170); p = at(r * math.cos(a), -545, r * math.sin(a)); w.part = "bottom"; w.plate(p, Y, X, (66, 20, 66), W.BLUE if i % 5 == 0 else JAR)
    L = at(20, 1000, 90); n = W.unit(at(0.16, 1, 0.22)); g = W.unit(np.cross(n, Z)); h = np.cross(g, n)   # it comes up with it on
    for r, m, k in ((60, 7, 60), (128, 14, 60), (196, 21, 60), (262, 28, 60)):
        for i in range(m):
            a = i / m * math.tau; o = g * math.cos(a) + h * math.sin(a); p = L + o * r; w.part = "lid"
            if np.linalg.norm(p) < 1122:
                w.plate(p, n, o, (math.tau * r / m * 0.88, 46, k), W.BLUE if r == 128 else LID)
    for i in range(34):
        a = i / 34 * math.tau; o = g * math.cos(a) + h * math.sin(a); p = L + o * 304 - n * 44; w.part = "thread"; w.plate(p, o, n, (47, 26, 84), W.BLUE if i % 2 else LID) if np.linalg.norm(p) < 1118 else None
    for i in range(420):
        a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 420); p = at(r * math.cos(a), -690 + 18 * math.sin(r / 60), r * math.sin(a)); w.part = "sand"
        if np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y + ring(2.1 * i, 0.25)), X, (52, 12, 52), W.BLUE if i % 6 == 0 else JAR)
    w.part = "pencil"; rd(w, [at(-560 + 34 * i, -610 + 9 * i, 560 - 12 * i) for i in range(9)], 30, 30, 34, lambda i, *_: W.BLUE if i > 6 else LID)


def build(w):
    octopus(w)
    jar(w)
    B.first(w, "eye", "lid", "thread", "head", "sucker", "arm", "pencil", "jar", "bottom", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, 820, 1220).tolist(), "target": at(20, 700, 200).tolist(), "fov": 80},
    "jar": {"pos": at(-820, -120, 980).tolist(), "target": at(-300, -60, 200).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Squid", "Space"))]
HIVES = []
