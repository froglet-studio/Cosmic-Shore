"""It is a hen and she thinks that it is the sky.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itlandedonhertail"
SEED = 3086
NAME = "So She Told Everybody"
DESCRIPTION = "It fell on her head. And it was an acorn. And she did not look, she just ran. She said that the sky is falling in and I must go and tell the king. And there was a cockerel, and he said how do you know? And she said, I saw it with my eyes and I heard it with my ears, and a bit of it fell on my tail. So that was good enough. And there is a duck and a goose and a turkey, and they all went. And nobody asked to see the bit. And then they met a fox. And he did not say no it is not. He said come with me, I know a short cut. And that is what I would watch out for. And my teacher did it with us. He told one person a thing and she told one more, and by the end there was a lion in the car park. And it was a cat. And they have found out that a thing that is not true goes faster than a thing that is. It goes six times as fast, and it was people who did it, it was not computers. It is because it is new. And a thing that is the same as yesterday, who are you going to tell? The sky did not fall in. She could have said that every single day."
SUBJECT = "Chicken Licken Henny Penny, the sky is falling, acorn, Foxy Loxy, rumour spreading faster than truth"
ORIGIN = {
    "maker": "an acorn",
    "today": "he knows a short cut",
    "needs": "somebody to ask to see the bit",
}
HEN, DUCK, FOX = W.TEAMS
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
    R = P(610, 620, 560)                                                     # come with me, he said
    for j in range(27):
        el = -1.30 + 0.10 * j
        n = max(6, round(math.tau * 600 * math.cos(el) / 66))
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            q = P(math.cos(el) * math.cos(g), math.sin(el), math.cos(el) * math.sin(g))
            o = q * R
            if o[2] < 60 and (o[0] / 470) ** 2 + ((o[1] + 20) / 370) ** 2 < 1:
                continue
            white = o[1] < -150 or (o[2] < -100 and o[1] < 260 and abs(o[0]) > 380)
            fill(w, o, W.unit(q / R), UP - q * q[1], (60, 4.6, 54), W.BLUE if white else FOX, "a fox", 446, 1130)
    for m in range(9):                                                       # and he did not say no it is not
        z = -330 - 40 * m
        wd = 330 - 22 * m
        for i in range(-4, 5):
            v = i / 4
            fill(w, P(wd * v, 430 - 12 * m - 110 * v * v, z), UP + X * v * 0.8, Z, (wd / 4 * 1.02, 8, 37), W.BLUE if abs(i) == 4 else FOX, "his face", 446, 1130)
            y = -440 + 90 * v * v
            fill(w, P(wd * 1.05 * v, y, z), UP - X * v * 0.5, Z, (wd / 4 * 1.05, 12, 37), W.BLUE if abs(i) > 2 else DUCK, "his face", 446, 1130)      # that is his tongue
        if m % 2 == 0:
            for e in (-1, 1):
                for h in range(3):
                    L = 1.5 if m == 8 else 1.0
                    fill(w, P(e * wd * 0.98, 300 - 12 * m - 28 * L * h, z), X, UP, (34 - 9 * h, 34 - 9 * h, 27 * L), W.BLUE, "his teeth", 446, 1130)
                    fill(w, P(e * wd * 1.02, -318 + 26 * h, z), X, UP, (30 - 8 * h, 30 - 8 * h, 25), W.BLUE, "his teeth", 446, 1130)
    for q in W.fibonacci(40):
        fill(w, P(0, 350, -690) + q * P(84, 54, 54), q, W.tangent_pair(q)[0], (33, 13, 33), HEN, "his nose", 446, 1130)
    for e in (-1, 1):
        c = P(265 * e, 520, -480)
        n = W.unit(P(0.25 * e, 0.12, -1))
        a, b = W.unit(X - n * n[0]), UP
        for i in range(-4, 5):
            for j in range(-2, 3):
                x, y = 34 * i, 32 * j
                if (x / 150) ** 2 + (y / 74) ** 2 > 1:
                    continue
                fill(w, c + a * x + b * (y + 0.32 * e * x), n, b, (31, 16, 29), HEN if abs(i) <= 1 else W.BLUE, "his eyes", 446, 1130)
        for m in range(8):                                                   # and he has pricked his ears up
            hw = 150 - 18 * m
            for i in range(-2, 3):
                fill(w, P(e * (400 + 14 * m) + hw * i / 2.5, 540 + 50 * m, -230 + 8 * m), -Z, UP, (hw / 2.5 * 0.94, 8, 48), W.BLUE if abs(i) < 1 and m < 5 else FOX, "his ears", 446, 1130)
        for i in range(3):
            for m in range(6):
                fill(w, P(e * (290 + 62 * m), 260 + (i - 1) * 24 * m * 0.8, -640 + 40 * m), Z, X * e + UP * (i - 1) * 0.4, (8, 8, 58), W.BLUE, "his face", 446, 1130)
    def bird(c, f, k, dom, beak, neck, tail, comb=False, wattle=False):
        f = W.unit(f)
        s = W.unit(np.cross(UP, f))
        for q in W.fibonacci(int(70 + 24 * k)):
            fill(w, c + (f * q[0] * 92 + UP * q[1] * 66 + s * q[2] * 62) * k, f * q[0] / 92 + UP * q[1] / 66 + s * q[2] / 62, f, (30 * k, 13, 30 * k), W.BLUE if q[1] < -0.35 else dom, "a bird", 446, 1130)
        for m in range(neck):
            for i in range(6):
                g = math.tau * i / 6
                v = f * math.cos(g) + s * math.sin(g)
                fill(w, c + (f * (74 + 7 * m) + UP * (46 + 24 * m) + v * 24) * k, v, UP, (23 * k, 11, 22 * k), W.BLUE if m == 1 else dom, "a bird", 446, 1130)
        hd = c + (f * (80 + 7 * neck) + UP * (62 + 24 * neck)) * k
        for q in W.fibonacci(26):
            fill(w, hd + q * 35 * k, q, W.tangent_pair(q)[0], (20 * k, 11, 20 * k), dom, "a bird", 446, 1130)
        for e in (-1, 1):
            fill(w, hd + (s * 33 * e + f * 14 + UP * 9) * k, s * e + f * 0.4, UP, (16 * k, 14, 16 * k), W.BLUE, "a bird", 446, 1130)
            fill(w, hd + (f * (50 + 6 * (beak > 1)) + UP * 9 * e) * k, UP * e, f + UP * 0.35 * e, (20 * beak * k, 11, 38 * k), FOX, "a bird", 446, 1130)      # and they are all saying it
            for m in range(4):
                fill(w, c + (f * (34 - 27 * m) + s * e * (72 + 5 * m) + UP * (6 + 9 * m)) * k, s * e + UP * 0.1, UP * 0.7 - f, (24 * k, 11, 52 * k), W.BLUE if m == 3 else dom, "a bird", 446, 1130)
            st = 30 * e
            for m in range(3):
                fill(w, c + (s * 24 * e + f * (st * (m + 1) * 0.6) - UP * (72 + 22 * m)) * k, f, UP - f * 0.02 * st, (11 * k, 11, 22 * k), FOX, "a bird", 446, 1130)
            fill(w, c + (s * 24 * e + f * (st * 1.8 + 16) - UP * 134) * k, UP, f, (30 * k, 10, 36 * k), FOX, "a bird", 446, 1130)
        for i in range(-tail, tail + 1):
            a = i * (0.9 / max(1, tail))
            d = W.unit(-f * 0.5 + UP * math.cos(a) + s * math.sin(a))
            for m in range(3):
                fill(w, c + (-f * 80 + UP * 20 + d * (14 + 31 * m)) * k, f, d, ((13 + 7 * m) * k, 11, 30 * k), W.BLUE if m == 1 else dom, "a bird", 446, 1130)
        if comb:
            for i in range(4):
                fill(w, hd + (f * (20 - 17 * i) + UP * (44 + 6 * (i % 2))) * k, s, UP, (15 * k, 13, 27 * k), FOX if dom != FOX else HEN, "a bird", 446, 1130)
        if wattle:
            for i in range(3):
                fill(w, hd + (f * 40 - UP * (30 + 17 * i)) * k, f, UP, (15 * k, 12, 16 * k), FOX, "a bird", 446, 1130)
    # and there is a duck and a goose and a turkey, and they all went
    for (c, f2, k, dom, beak, neck, tail, comb, wat) in (
            (P(110, -250, -560), P(0.75, 0.02, 0.6), 0.95, HEN, 1, 1, 2, True, True),
            (P(-130, -245, -670), P(1, 0.0, 0.25), 1.05, DUCK, 1, 2, 3, True, True),
            (P(-420, -300, -720), P(1, 0.12, 0.1), 1.05, HEN, 2, 1, 1, False, False),
            (P(-690, -330, -600), P(0.85, 0.05, -0.5), 1.15, W.BLUE, 2, 4, 1, False, False),
            (P(-900, -330, -240), P(0.5, 0.0, -0.85), 1.25, DUCK, 1, 2, 5, False, True)):
        bird(c, f2, k, dom, beak, neck, tail, comb, wat)
    ac = P(660, 260, -520)                                                  # it fell on her head, and it was an acorn
    d = W.unit(P(0.35, -0.90, -0.2))
    x, y = W.tangent_pair(d)
    for m in range(9):
        r = (96, 104, 104, 98, 88, 72, 52, 30, 12)[m]
        n = max(5, round(math.tau * r / 36))
        for i in range(n):
            g = math.tau * i / n
            v = x * math.cos(g) + y * math.sin(g)
            fill(w, ac + d * (30 * m) + v * r, v + d * 0.1 * m, d, (math.tau * r / n * 0.92, 13, 29), W.BLUE if i % 4 == 0 else FOX, "an acorn", 446, 1130)
    for m in range(4):
        r = (122, 104, 74, 34)[m]
        n = max(6, round(math.tau * r / 34))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            v = x * math.cos(g) + y * math.sin(g)
            fill(w, ac - d * (10 + 26 * m) + v * r, v - d * 0.5 * m, d + v * 0.4 * m, (math.tau * r / n * 0.9, 22, 34), DUCK, "an acorn", 446, 1130)
    for m in range(3):
        fill(w, ac - d * (112 + 26 * m), x, d, (22, 22, 25), DUCK, "an acorn", 446, 1130)
    r2 = np.random.default_rng(6)                                            # she said that the sky is falling in
    for k, q in enumerate(W.fibonacci(230)):
        if q[1] < 0.70:
            continue
        o = q * (930 + 90 * r2.random())
        if k % 7 == 0:
            o = o - UP * 120
        n = W.unit(q + 0.25 * r2.normal(size=3))
        for i in range(-1, 2):
            fill(w, o + W.tangent_pair(n)[0] * 47 * i, n, W.tangent_pair(n)[0], (84 - 26 * abs(i), 13, 44), W.BLUE if k % 5 else HEN, "the sky", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a bird", "his teeth", "his nose", "his eyes", "his face", "an acorn", "his ears", "a fox", "the sky")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -40, 0], 124),
    "hen": eye([-60, -60, -1165], [-60, -250, -640], 84),
    "line": eye([-1000, 120, -560], [-300, -160, -400], 100),
    "above": eye([160, 1000, -460], [0, -140, 0], 104),
}
PARTS = {"nucleus": "Acorns", "membrane": "Skyislands", "cytoplasm": ("Afterdark", "even"), "sky": "Overgrown"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Hare", "Time", 3), ("Ladybird", "Mass", 3))]
HIVES = []
