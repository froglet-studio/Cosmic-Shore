"""It is a bed and there is a lady and she is telling a story, and it is nearly morning.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "andthentomorrow"
SEED = 3094
NAME = "She Stopped Just Before the Good Bit"
DESCRIPTION = "He was cross with one person, and so he was cross with all of them. He got married every day, and every morning he had her killed. And there was a girl, and she had read a thousand books, and she said I will do it. And her dad said no. And she had got a plan, and it was her little sister. Her sister sat on the end of the bed and said, tell us a story. And so she did. And there was a man in it, and he told a story too, and there was one inside that. And then it was morning. And she stopped. And he had to know! So he said, tomorrow then. And it went on for one thousand and one nights. And they had three babies in it, and nobody ever says. And by the end he was not cross any more. And they found out about that. If you stop in the middle of a thing then you keep it in your head, and if you finish it then it goes. A lady saw a waiter do it, he knew all of the dinners until they had paid. And my mum does it with me. She shuts the book and I say what happens. And I thought that the stories were there to keep her alive. And my sister says no. They were to teach him how to be somebody else, a bit at a time."
SUBJECT = "Scheherazade, One Thousand and One Nights, story within a story, Zeigarnik effect, cliffhanger"
ORIGIN = {
    "maker": "a girl who had read a thousand books",
    "today": "it is nearly morning",
    "needs": "to know what happened next",
}
ARCH, HER, KING = W.TEAMS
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
    def ogee(t, hw, hh):                                                     # there was one inside that
        # t runs from the left foot (0) over the point (0.5) to the right foot (1)
        s = 1 if t > 0.5 else -1
        u = abs(t - 0.5) * 2
        if u > 0.62:
            v = (1 - u) / 0.38
            return s * hw * (0.86 + 0.0 * v), -hh + 1.05 * hh * v
        v = 1 - u / 0.62
        x = 0.86 + 0.22 * math.sin(math.pi * min(1, v * 1.7)) * (v < 0.59)
        x = x * (1 - v ** 2.2) if v > 0.0 else x
        return s * hw * x, 0.05 * hh + 0.95 * hh * (v ** 0.95 if v < 0.72 else 0.732 + (v - 0.72) * 0.957)
    for k, (z, hw, hh, col) in enumerate(((-470, 720, 690, ARCH), (-330, 660, 650, KING), (-190, 610, 620, ARCH), (-40, 575, 600, HER), (120, 560, 590, ARCH), (290, 530, 560, KING), (450, 470, 520, ARCH))):
        M = 60
        pts = [ogee(i / M, hw, hh) for i in range(M + 1)]
        for i in range(M):
            a, b = P(*pts[i], z), P(*pts[i + 1], z)
            d = b - a
            L = np.linalg.norm(d)
            if L < 5:
                continue
            n = W.unit(P(d[1], -d[0], 0)) * (-1 if True else 1)
            m = (a + b) / 2
            h = max(1, round(L / 52))
            for q in range(h):
                c = a + d * (q + 0.5) / h
                fill(w, c, Z, d, (44, 26, L / h * 0.92), col, "a story inside a story", 446, 1130)
                if k % 2 == 0:
                    fill(w, c - n * 40, Z, d, (20, 34, L / h * 0.92), W.BLUE, "a story inside a story", 446, 1130)
        for e in (-1, 1):                                                    # feet
            fill(w, P(e * hw * 0.86, -hh - 16, z), UP, X, (104, 30, 60), W.BLUE, "a story inside a story", 446, 1130)
    bc = P(-60, -560, -640)                                                  # it is a bed
    for i in range(-7, 8):
        for j in range(-3, 4):
            for m in range(2):
                q = bc + P(50 * i, -34 * m, 50 * j)
                fill(w, q, UP, X, (47, 30, 47), (HER if (i + j) % 2 else KING) if m == 0 else W.BLUE, "a bed", 446, 1130)
    for i in range(-7, 8):
        for h in range(2):
            fill(w, bc + P(50 * i, -84 - 36 * h, -178 + 6 * (i % 2)), -Z, UP, (46, 12, 35), KING if (i + h) % 3 else W.BLUE, "a bed", 446, 1130)
    for e in (-1, 1):
        for m in range(4):
            for i in range(3 - m // 2):
                fill(w, bc + P(e * 340 - e * 16 * m, 36 + 27 * m, -80 + 80 * i), P(-e * 0.5, 1, 0), Z, (66, 30, 74), W.BLUE if m % 2 else (HER if e < 0 else KING), "some cushions", 446, 1130)
    def sit(c, f, dom, k, arms, veil=None, hat=None, crown=False, part="her"):
        f = W.unit(P(*f))
        s = np.cross(UP, f)
        T.limb(w, [c + UP * 8 * k, c + UP * 44 * k, c + UP * 80 * k], 27 * k, dom, 20 * k)
        for e in (-1, 1):
            T.limb(w, [c + s * 14 * k * e + UP * 12 * k, c + (s * 50 * e + f * 30) * k + UP * 14 * k, c + (s * -4 * e + f * 58) * k + UP * 10 * k], 14 * k, W.BLUE, 19 * k)
            x, y = arms[(e + 1) // 2]
            T.limb(w, [c + s * 30 * k * e + UP * 72 * k, c + (s * 44 * e + f * 26 * x + UP * (54 + 34 * y)) * k, c + (s * 44 * e + f * 64 * x + UP * (72 + 60 * y)) * k], 10 * k, dom, 18 * k)
        hd = c + UP * 118 * k + f * 3 * k
        for q in W.fibonacci(34):
            fill(w, hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom, part, 446, 1130)
        for e in (-1, 1):
            fill(w, hd + (f * 31 + s * 11 * e + UP * 5) * k, f, s, (10 * k, 11, 9 * k), dom, part, 446, 1130)
        if veil is not None:
            for m in range(6):
                for i in range(-3, 4):
                    a = i * 0.42
                    v = -f * math.cos(a) + s * math.sin(a)
                    fill(w, hd + UP * (24 - 24 * m) * k + v * (36 + 5 * m) * k, v, UP, (18 * k, 11, 23 * k), W.BLUE if m == 5 else veil, part, 446, 1130)
        if hat is not None:
            for m in range(4):
                r = (36, 42, 36, 20)[m] * k
                for i in range(12):
                    g = math.tau * i / 12
                    v = f * math.cos(g) + s * math.sin(g)
                    fill(w, hd + UP * (20 + 15 * m) * k + v * r, v + UP * 0.35 * (m - 1), UP, (math.tau * r / 12 * 0.94, 12, 14 * k), hat if (i + m) % 3 else W.BLUE, part, 446, 1130)
            for m in range(3):
                fill(w, hd + (f * 44 + UP * (40 + 17 * m)) * k, f, UP, ((13 - 3 * m) * k, 12, 16 * k), HER, part, 446, 1130)
            for i in range(-2, 3):
                fill(w, hd + (f * 27 + s * 9 * i - UP * (28 + 8 * (2 - abs(i)))) * k, f, UP, (9 * k, 12, 22 * k), hat, part, 446, 1130)
        return hd
    sit(bc + P(-190, 24, -20), (0.72, 0, -0.62), HER, 2.1, ((1.0, 0.75), (0.8, 0.35)), veil=HER, part="a lady telling a story")
    sit(bc + P(200, 24, 10), (-0.72, 0, -0.5), KING, 2.2, ((0.5, 0.5), (0.7, 0.0)), hat=KING, part="he has to know")
    sit(bc + P(10, 24, -120), (-0.5, 0, 0.55), ARCH, 1.25, ((0.7, 0.2), (0.7, 0.2)), veil=ARCH, part="her little sister")
    for i in range(30):                                                      # and it is nearly morning
        a = -2.0 + 4.0 * i / 29
        o = P(math.cos(a + 0.5), math.sin(a + 0.5), 0)
        for m in range(1 + round(2.2 * math.cos(a * 0.75) ** 2)):
            fill(w, P(-640, 480, -420) + o * (118 - 26 * m), Z, P(-o[1], o[0], 0), (24, 14, 18), W.BLUE, "a moon", 446, 1130)
    r3 = np.random.default_rng(9)
    for k in range(26):                                                      # and there was a man in it, and he told a story too
        u = k / 25
        g = 2.3 - 4.6 * u
        q = P(-90, -250, -700) * (1 - u) ** 2 + P(900 * math.cos(g), 60 + 300 * u, -560 + 900 * u) * (1 - (1 - u) ** 2)
        if np.linalg.norm(q) < 540:
            q = q * 540 / np.linalg.norm(q)
        n = W.unit(r3.normal(size=3) + P(0, 0.4, -1))
        t = W.tangent_pair(n)[0]
        for e in (-1, 1):
            fill(w, q + t * 30 * e, n + t * 0.35 * e, np.cross(n, t), (56, 9, 74), W.BLUE if k % 3 else ARCH, "some pages", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a lady telling a story", "he has to know", "her little sister", "limb", "some cushions", "a moon", "some pages", "a bed", "a story inside a story")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([-60, -240, -1165], [-60, -420, -640], 84),
    "inside": eye([-760, 160, -900], [0, 0, 0], 100),
    "back": eye([500, 380, 1000], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Typewriter", "membrane": "Grandhotel", "cytoplasm": ("Quill", "even"), "sky": "Moonroad"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "BleedingHeart", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Actias", "Mass", 4), ("Tomopteris", "Time", 4), ("Wisp", "Space", 4), ("Acherontia", "Charge", 4), ("Bathypterois", "Space", 4))]
HIVES = []
