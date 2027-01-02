"""It is Pat-a-cake and it is a baby and a cake with a letter on it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "asfastasyoucan"
SEED = 3082
NAME = "And Mark It with B"
DESCRIPTION = "You have to have two people for it, or it does not go. You put your hands up, and somebody else puts their hands up, and you clap. And it is a cake, and it is for a man who has got an oven. Because they did not all have one! You made your own, and you took it down the street, and he put it in with everybody else's. And that is why you have got to prick it and mark it. It is so that you get yours back. It has got a B on it, and it is for baby and me. And my mum says that it was the first thing I could do. I could not talk and I could not walk and I did not know what a cake was. But she stopped with her hands up, and I put mine on them. And she said that there is a bit when they are nine months, when they look at a thing, and then they look at you, to see if you are looking at it too. And that is the start of all of it, that is before any words. So it is not a song about a cake. It is about somebody waiting with their hands up, and it is your go."
SUBJECT = "Pat-a-cake baker's man, clapping game, communal oven, joint attention in babies, letter B on a cake"
ORIGIN = {
    "maker": "somebody with their hands up",
    "today": "it is your go",
    "needs": "two people",
}
MUM, BABY, CAKE = W.TEAMS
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
    def ball(c, r, n, dom, part, th=14, f=None, face=None, sz=3.4):
        r = np.array(r if hasattr(r, "__len__") else (r, r, r), float)
        for q in W.fibonacci(n):
            m = float(r.mean())
            col = dom if f is None or q @ f < face else W.BLUE
            nn = W.unit(q / r)
            fill(w, c + q * r, nn, UP if abs(nn[1]) < 0.9 else X, (sz * m / math.sqrt(n), th, sz * m / math.sqrt(n)), col, part, 440, 1130)
    def hand(wr, n, up, side, k, dom, part):                                 # you put your hands up
        n, up = W.unit(n), W.unit(up)
        s = np.cross(up, n)
        for i in range(-1, 2):
            for j in range(3):
                fill(w, wr + s * 34 * k * i + up * (20 + 34 * j) * k, n, up, (32 * k, 26 * k, 32 * k), W.BLUE if j < 2 and i == 0 else dom, part, 440, 1130)
        for i in range(4):
            x = (i - 1.5) * 27 * k
            for j in range(3):
                fill(w, wr + s * (x * (1 + 0.12 * j)) + up * (122 + (4 - abs(i - 1.4) * 9) + 27 * j) * k, n, up, (23 * k, 22 * k, 25 * k), dom, part, 440, 1130)
        for j in range(3):
            fill(w, wr + s * side * (56 + 15 * j) * k + up * (34 + 22 * j) * k, n, up + s * side * 0.7, (23 * k, 22 * k, 26 * k), dom, part, 440, 1130)
    zc = -470
    m = P(560, 330, zc)                                                      # and somebody else puts their hands up
    toB = W.unit(P(-1, -0.05, -0.30))
    ball(m, 158, 170, MUM, "her face", f=toB, face=0.10)
    for q in W.fibonacci(150):                                               # her hair
        if q @ toB < 0.18 or q[1] > 0.55:
            fill(w, m + q * 188, q, UP * 0.9 + X * 0.3, (48, 14, 58), CAKE if q[1] > 0.93 else MUM, "her hair", 440, 1130)
    ball(m + P(150, 130, 40), 74, 40, MUM, "her hair")
    b = P(-560, 90, zc)                                                      # and it is for baby and me
    toM = W.unit(P(1, 0.20, -0.34))
    ball(b, 176, 190, BABY, "a baby", f=toM, face=-0.05)
    for i in range(7):                                                       # he has got one curl
        g = 0.9 * i
        r = 46 - 5 * i
        fill(w, b + UP * 204 + P(r * math.cos(g), r * math.sin(g), 0), Z, P(-math.sin(g), math.cos(g), 0), (17, 17, 34), BABY, "a baby", 440, 1130)
    for (c, t, r, dom, part) in ((m, toB, 158, MUM, "her face"), (b, toM, 176, BABY, "a baby")):
        s = np.cross(UP, t)
        for e in (-1, 1):
            n = W.unit(t + s * e * 0.42 + UP * 0.12)
            for h in range(2):
                fill(w, c + n * (r + 14 + 13 * h), n, UP, ((40, 20)[h], 11, (50, 26)[h]), (CAKE, W.BLUE)[h], part, 440, 1130)
            n = W.unit(t + s * e * 0.45 + UP * 0.48)
            fill(w, c + n * (r + 14), n, s, (13, 12, 50), dom, part, 440, 1130)
        for i in range(7):
            a = math.pi * (1.15 + 0.70 * i / 6)
            n = W.unit(t + s * 0.42 * math.cos(a) + UP * (0.45 * math.sin(a) - 0.05))
            fill(w, c + n * (r + 13), n, -s * math.sin(a) + UP * math.cos(a), (17, 12, 24), CAKE, part, 440, 1130)
        fill(w, c + t * (r + 14), t, UP, (26, 24, 30), dom, part, 440, 1130)
    tube(w, [m + P(10, -170, 0), m + P(70, -330, 20), m + P(90, -560, 40), m + P(40, -800, 60)], [96, 190, 224, 250], MUM, "her", 18, 52, lambda t, g: W.BLUE if int(t * 6) % 3 == 0 else MUM)
    tube(w, [b + P(0, -186, 0), b + P(-20, -330, 10), b + P(-20, -520, 10), b + P(0, -650, 0)], [104, 176, 206, 170], BABY, "a baby", 16, 48, lambda t, g: W.BLUE if int(t * 7) % 3 == 0 else BABY)
    for e in (-1, 1):                                                        # and I put mine on them
        z = zc - 60 + 130 * e if e < 0 else zc - 300 + 0
        x0 = -10 if e < 0 else 20
        y0 = -470 if e < 0 else -400
        zz = -520 if e < 0 else -760
        wm, wb = P(66, y0, zz), P(-66, y0, zz)
        hand(wm, -X, UP + X * 0.1, e, 1.35, MUM, "their hands")
        hand(wb, X, UP - X * 0.1, -e, 1.0, BABY, "their hands")
        tube(w, [m + P(-40, -270, -110 * (e > 0) + 60 * (e < 0)), P(400, y0 - 120, (zc + zz) / 2), wm + P(24, -20, 0)], [70, 56, 44], MUM, "her", 10, 40, None)
        tube(w, [b + P(80, -250, -110 * (e > 0) + 60 * (e < 0)), P(-300, y0 - 110, (zc + zz) / 2), wb + P(-24, -20, 0)], [60, 50, 38], BABY, "a baby", 10, 38, None)
    R = 520                                                                  # it is for a man who has got an oven
    for j in range(17):
        el = -0.62 + 0.128 * j
        n = max(6, round(math.tau * R * math.cos(el) / 74))
        for i in range(n):
            g = math.tau * (i + 0.5 * (j % 2)) / n
            o = P(math.cos(el) * math.cos(g), math.sin(el), math.cos(el) * math.sin(g))
            if o[2] < -0.30 or (o[2] < 0.1 and o[1] < 0.60 and abs(o[0]) < 0.95):
                continue
            fill(w, o * R, o, UP - o * o[1], (68, 24, 58), W.BLUE if (i + j) % 5 == 0 else CAKE, "an oven", 446, 1130)
    for i in range(25):                                                      # a big arch
        a = -0.35 + (math.pi + 0.70) * i / 24
        o = P(math.cos(a), math.sin(a), 0)
        for h in range(2):
            fill(w, o * 545 + P(0, 0, -150 - 58 * h), o, Z, (84, 34, 55), W.BLUE if (i + h) % 2 else CAKE, "an oven", 446, 1130)
    def cake(c, r, up, letter):                                              # and that is why you have got to prick it and mark it
        up = W.unit(up)
        a = W.unit(X - up * (X @ up))
        bb = np.cross(a, up)
        if bb[1] < 0 and up[1] < 0.5:
            bb = -bb
        for h in range(4):
            rr = r * (0.16 + 0.28 * h)
            n = max(5, round(math.tau * rr / (r * 0.30)))
            for i in range(n):
                g = math.tau * i / n
                o = a * math.cos(g) + bb * math.sin(g)
                fill(w, c + o * rr, up, o, (math.tau * rr / n * 0.92, 24, r * 0.26), CAKE, "a cake", 440, 1130)
        n = round(math.tau * r * 1.06 / 38)
        for i in range(n):
            g = math.tau * i / n
            o = a * math.cos(g) + bb * math.sin(g)
            fill(w, c + o * r * 1.13 - up * 12, o, up, (36, 14, 62), W.BLUE if i % 2 else BABY, "a cake", 440, 1130)
        S = r * 0.21
        rows = {"B": ("##.", "#.#", "##.", "#.#", "##."), "T": ("###", ".#.", ".#.", ".#.", ".#."), "K": ("#.#", "##.", "#..", "##.", "#.#"), "M": ("#.#", "###", "###", "#.#", "#.#")}[letter]
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == "#":
                    fill(w, c + a * (i - 1) * S * 1.25 + bb * (2 - j) * S + up * 24, up, bb, (S * 1.12, 16, S * 0.9), MUM if letter == "B" else W.BLUE, "with a letter on it", 440, 1130)
    cake(P(0, -690, -640), 200, P(0, 0.62, -0.78), "B")                      # it has got a B on it
    for k, (g, el, L) in enumerate(((0.45, 0.10, "T"), (1.15, -0.25, "K"), (1.95, 0.05, "M"), (2.75, -0.2, "T"), (1.55, 0.62, "K"), (0.9, 0.45, "M"), (2.3, 0.50, "T"))):
        o = P(math.cos(el) * math.cos(g), math.sin(el), math.cos(el) * math.sin(g))      # he put it in with everybody else's
        cake(o * 690, 92, o + UP * 0.3, L)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "with a letter on it", "their hands", "her face", "a cake", "her hair", "a baby", "her", "an oven")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 100, -1168], [0, -60, 0], 124),
    "hands": eye([-60, -160, -1165], [0, -400, -560], 86),
    "baby": eye([-160, 120, -1130], [-480, 20, -470], 88),
    "oven": eye([300, 420, 1040], [0, 60, 0], 104),
}
PARTS = {"nucleus": "Cakes", "membrane": "School", "cytoplasm": ("Mitten", "even"), "sky": "Pantry"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pineapple", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Myrmecobius", "Mass", 4), ("Macrotermes", "Charge", 4), ("Mouse", "Time", 3), ("Cockroach", "Time", 4), ("Koala", "Space", 2))]
HIVES = []
