"""It is a beach and there is a man, and he is tied down with string.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "justhishair"
SEED = 3091
NAME = "They Did It While He Was Asleep"
DESCRIPTION = "He was so tired that he went to sleep on the grass. And when he woke up he could not turn his head. It was all pegged down, all of his hair was, and there was something walking up his leg. And it was a man, and he was as big as a finger, and he had got a bow and arrow. And there were hundreds. And one of them had built a stage next to his ear so that he could do a speech. And they gave him some dinner, and it was whole cows, and he had three in one bite. And there is not one string there that would hold him. He could snap any of them. It is just that there are so many. And my grandad says that this is how you do it, if it is you that is small. And then he worked it out, how much he would eat. If he is twelve times as tall then you do not need twelve dinners. It is twelve and twelve and twelve, and that is one thousand seven hundred and twenty eight. And the man who wrote it did that sum! It is in the book, they have got a clever king. And they had a war there, and it was about which end you open an egg. And he did not laugh. He stood in the sea and he took all of their ships home on a string."
SUBJECT = "Gulliver in Lilliput tied down with threads, tiny people, square cube law, Big-endians and little-endians"
ORIGIN = {
    "maker": "somebody who did the sum",
    "today": "somebody is going to do him a speech",
    "needs": "one thousand seven hundred and twenty eight dinners",
}
THEM, HIM, EGG = W.TEAMS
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
    def blob(c, r, n, dom, part, th=13):
        r = np.array(r, float)
        for k, q in enumerate(W.fibonacci(n)):
            s = 3.5 * float(r.mean()) / math.sqrt(n)
            fill(w, c + q * r, q / r, X if abs(q[0]) < 0.9 else UP, (s, th, s), dom(q) if callable(dom) else dom, part, 446, 1130)
    BY = -640
    for i in range(21):                                                      # and he is tied down with string
        x = -430 + 52 * i
        r = 190 if x < 300 else 190 - 0.16 * (x - 300)
        if x < 260:
            for k in range(15):
                g = math.tau * k / 15
                if math.sin(g) < -0.55:
                    continue
                q = P(x, BY + r * 0.8 * math.sin(g), -210 + r * 1.12 * math.cos(g))
                btn = 0.93 < math.sin(g) and i % 3 == 1
                fill(w, q, P(0, math.sin(g), math.cos(g)), X, (math.tau * r / 15 * 0.92, 14, 49), EGG if btn else (W.BLUE if i in (8, 9) else HIM), "a man", 446, 1130)
        else:
            for e in (-1, 1):
                rr = 92 - 0.03 * (x - 260)
                for k in range(9):
                    g = math.tau * k / 9
                    q = P(x, BY - 20 + rr * math.sin(g), -210 + 104 * e + rr * math.cos(g))
                    fill(w, q, P(0, math.sin(g), math.cos(g)), X, (math.tau * rr / 9 * 0.92, 14, 49), W.BLUE if i > 17 else HIM, "a man", 446, 1130)
    for e in (-1, 1):
        for m in range(5):
            for i in range(-1, 2):
                fill(w, P(690, BY - 60 + 44 * m, -210 + 104 * e + 48 * i), X, UP, (45, 60, 41), EGG if m < 4 else HIM, "his shoes", 446, 1130)
    h = P(-640, BY + 40, -330)
    f = W.unit(P(0.12, 0.62, -0.78))                                         # he could not turn his head
    blob(h, (176, 150, 168), 170, lambda q: HIM if q[0] < -0.35 else W.BLUE, "his face")
    s = W.unit(np.cross(f, X))
    for e in (-1, 1):
        n = W.unit(f + s * 0.42 * e - X * 0.12)
        fill(w, h + n * 180, n, s, (34, 12, 40), HIM, "his face", 446, 1130)
        fill(w, h + n * 192, n, s, (17, 10, 20), THEM, "his face", 446, 1130)
        n = W.unit(f + s * 0.44 * e - X * 0.42)
        fill(w, h + n * 178, n, s, (17, 13, 62), HIM, "his face", 446, 1130)
    for m in range(4):
        fill(w, h + f * (174 + 13 * m) + X * (6 + 13 * m), f, X, (34, 24, 24), W.BLUE, "his face", 446, 1130)
    for i in range(-2, 3):
        n = W.unit(f + s * 0.16 * i + X * 0.46)
        fill(w, h + n * 178, n, s, (17, 12, 27), HIM, "his face", 446, 1130)
    for k in range(17):                                                      # all of his hair was
        a = -1.2 + 2.4 * k / 16
        d = W.unit(P(-math.cos(a), 0, 0) + Z * math.sin(a) * 1.15)
        a0 = h + d * 150 + UP * 20
        a1 = P(h[0], BY - 90, h[2]) + d * 330
        for i in range(8):
            u = (i + 0.5) / 8
            q = a0 + (a1 - a0) * u + UP * 40 * math.sin(math.pi * u)
            fill(w, q, UP - d * 0.3, a1 - a0, (11, 11, np.linalg.norm(a1 - a0) / 8 * 0.92), HIM, "his hair", 446, 1130)
        for m in range(3):
            fill(w, a1 + UP * (22 * m - 18), d, UP, (18 - 3 * m, 18 - 3 * m, 21), EGG, "some pegs", 446, 1130)
    for i in range(13):
        x = -400 + 86 * i
        if abs(x + 20) < 250:
            continue
        for k in range(17):
            g = -0.42 + (math.pi + 0.84) * k / 16
            r = 218 if x < 260 else 214
            q = P(x, BY + (r * 0.86 if x < 260 else 96) * math.sin(g) + 6, -210 + (r * 1.16) * math.cos(g))
            fill(w, q, P(0, math.sin(g), math.cos(g)), P(0, math.cos(g), -math.sin(g)), (13, 11, 50), EGG if i % 2 else THEM, "string", 446, 1130)
        for e in (-1, 1):
            for m in range(3):
                fill(w, P(x, BY - 100 + 23 * m, -210 + 290 * e), Z, UP, (18, 18, 21), EGG, "some pegs", 446, 1130)
    for j in range(11):                                                      # and it was about which end you open an egg
        el = -1.35 + 0.135 * j
        n = round(math.tau * 510 * math.cos(el) / 62) + 4
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            q = P(math.cos(el) * math.cos(g), math.sin(el), math.cos(el) * math.sin(g))
            if j > 7 and (i * 7 + j * 3) % (13 - j) < 1 + (j - 8):
                continue
            if q[1] * 510 < -430 and q[2] < 0.2:
                continue
            fill(w, q * P(500, 490, 500), q, UP - q * q[1], (58, 9, 56), EGG if j % 3 else W.BLUE, "an egg", 446, 1130)
    for i in range(-17, 18):
        for j in range(-12, 13):
            x, z = 56 * i, 56 * j - 120
            q = P(x, BY - 118 + 8 * math.sin(i * 1.3 + j), z)
            if np.linalg.norm(q) > 1090 or (abs(z + 210) < 170 and -450 < x < 720):
                continue
            fill(w, q, UP, X, (53, 10, 53), W.BLUE if (i * 3 + j) % 4 else THEM, "a beach", 446, 1130)
    r2 = np.random.default_rng(7)
    for k in range(38):                                                      # and there were hundreds
        x = -900 + 1800 * ((k * 0.618) % 1)
        z = -210 + (330 + 130 * ((k * 0.7549) % 1)) * (1 if k % 3 == 0 else -1)
        q = P(x, BY - 108, z)
        if np.linalg.norm(q) > 1080:
            continue
        man(w, q, UP, W.unit(P(-0.3 * np.sign(x), 0, -np.sign(z + 210))), THEM, 0.62 + 0.1 * (k % 2), ((1.0, 0.9), (0.8, 0.2)), 0.6, hat=EGG if k % 4 == 0 else None, part="they were as big as a finger")
    for (x, y, z) in ((-330, BY + 160, -250), (-560, BY + 200, -300)):
        man(w, P(x, y, z), UP, P(-1, 0, 0.1), THEM, 0.72, ((1.1, 0.3), (0.9, 0.5)), 0.8, part="they were as big as a finger")
    sc = P(-560, BY - 110, -690)                                             # and one of them had built a stage next to his ear
    for i in range(-2, 3):
        for j in range(-1, 2):
            fill(w, sc + P(52 * i, 236, 52 * j), UP, X, (49, 14, 49), W.BLUE if i % 2 else EGG, "a stage", 446, 1130)
        if i % 2 == 0:
            for j in (-1, 1):
                for m in range(5):
                    fill(w, sc + P(52 * i, 22 + 44 * m, 52 * j), Z, UP, (18, 18, 42), EGG, "a stage", 446, 1130)
    man(w, sc + P(0, 246, 0), UP, P(-0.3, 0, 1), THEM, 1.0, ((1.0, 1.0), (0.3, 0.4)), 0.2, hat=EGG, part="somebody doing a speech")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his face", "somebody doing a speech", "they were as big as a finger", "limb", "a stage", "some pegs", "his hair", "string", "his shoes", "a man", "an egg", "a beach")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -60, 0], 124),
    "face": eye([-720, -140, -900], [-600, -560, -360], 92),
    "them": eye([360, -380, -1080], [100, -620, -300], 96),
    "above": eye([120, 1000, -520], [0, -220, -60], 104),
}
PARTS = {"nucleus": "Nodding", "membrane": "Alittleoffthetop", "cytoplasm": ("Arrow", "even"), "sky": "Witheverything"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 4), ("Swift", "Space", 4), ("Ant", "Mass", 4))]
HIVES = []
