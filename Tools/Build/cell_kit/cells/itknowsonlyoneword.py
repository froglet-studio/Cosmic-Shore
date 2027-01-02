"""It is a broom and it has got a bucket in each hand.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itknowsonlyoneword"
SEED = 3177
NAME = "He Knew How to Start It"
DESCRIPTION = "The old man went out. And he had left his hat. And he had to fill up the bath, the boy did, and it was a lot of stairs to the river. And he thought, I have heard him do it, I know what he says. And he said it to the broom. And it stood up, and it had got two legs, and somebody had given it a head. And it went down to the river and it came back, and it went down and it came back, and it was so quick. And he sat down. And the bath was full, and the bowls were full, and the cups. And he said, all right, that is enough, thank you. And it went down to the river. And he had forgotten the other word. He tried all of the words that he had. And it was over the step. And so he got the axe. And he chopped it down the middle, and it lay there, and it was all quiet and he could breathe again. And then one half got up. And then the other half got up. So now there were two of them, and they each got a bucket. And he shouted for him. And the old man came in, and he only said, in the corner, broom, be what you were. And that is all, there is not a telling off. And I did it with the tap, I put the plug in and I went to look at a snail. And my mum came up and she had got her work shoes on. And she turned it off. And she looked at me, and she took the shoes off, and she tipped them out."
SUBJECT = "The Sorcerer's Apprentice by Goethe, enchanted broom carrying water, flood, axe splitting it in two"
ORIGIN = {
    "maker": "a word, and somebody who was not listening to the end",
    "today": "there are two of it now",
    "needs": "the other word",
}
BROOM, WATER, STAIRS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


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


def sit(w, c, f, dom, k, arms, part, face=True):
    """Somebody sitting down, legs over the edge. c is the seat."""
    f = W.unit(np.array(f, float))
    s = np.cross(UP, f)
    w.part = part
    T.limb(w, [c + UP * 12 * k, c + UP * 46 * k, c + UP * 84 * k], 27 * k, dom, 20 * k)
    for j, e in enumerate((-1, 1)):
        T.limb(w, [c + s * 15 * k * e + UP * 12 * k, c + (s * 17 * e + f * 58) * k + UP * 12 * k, c + (s * 18 * e + f * 66) * k - UP * 52 * k], 13 * k, dom, 19 * k)
        x, y = arms[j]
        T.limb(w, [c + (s * 30 * e + UP * 78) * k, c + (s * 44 * e + f * 26 * x + UP * (62 + 34 * y)) * k, c + (s * 44 * e + f * 66 * x + UP * (76 + 66 * y)) * k], 10 * k, dom, 18 * k)
    hd = c + UP * 124 * k + f * 3 * k
    for q in W.fibonacci(34):
        w.plate(hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        w.plate(hd + (f * 31 + s * 11 * e + UP * 5) * k + f * 6, f, s, (9 * k, 11, 9 * k), dom)
    return hd


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    N = 62                                                                   # it was a lot of stairs
    for i in range(N):
        t = i / (N - 1)
        a = -2.0 + 4.1 * math.pi * t
        o = P(math.cos(a), 0, math.sin(a)); tg = P(-math.sin(a), 0, math.cos(a))
        y = -800 + 1270 * t
        for m in range(3):
            q = o * (540 + 66 * m) + UP * y
            if np.linalg.norm(q) < 1090:
                fill(w, q, UP, o, (106, 32, 62), W.BLUE if m == 2 or (i + m) % 6 == 0 else STAIRS, "a lot of stairs", 446, 1130)
        if i % 2 == 0:
            for m in range(4):                                               # and it was over the step
                q = o * (738 + 5 * m) + UP * (y - 20 - 50 * m)
                if np.linalg.norm(q) < 1090:
                    fill(w, q, o, UP + tg * 0.2 * math.sin(i), (48, 14, 47), W.BLUE if (i // 2 + m) % 3 == 0 else WATER, "it was over the step", 446, 1130)
    def broom(c, up, f, k, dm, half=0, bucket=True):                         # it went down and it came back
        up = W.unit(up); f = W.unit(f - up * (W.unit(f) @ up)); s = np.cross(up, f)
        part = "it went down and it came back"
        for i in range(6):
            q = c + up * (150 + 42 * i) * k
            if np.linalg.norm(q) < 1090:
                fill(w, q, f, up, (24 * k, 24 * k, 38 * k), dm if i % 3 else W.BLUE, part, 446, 1130)
        for m in range(4):
            r = (30 + 17 * m) * k
            n = 10
            for i in range(n):
                a = math.tau * i / n
                v = f * math.cos(a) + s * math.sin(a)
                if half and (v @ s) * half < -0.1:
                    continue
                fill(w, c + up * (132 - 34 * m) * k + v * r * 0.9, v, up - v * 0.4, (math.tau * r / n * 0.8, 13, 35 * k), W.BLUE if m == 0 else dm, part, 446, 1130)
        for e in (-1, 1):
            if half and e != half:
                continue
            tube(w, [c + (up * 285) * k, c + (up * 262 + s * 62 * e + f * 20) * k, c + (up * 190 + s * 88 * e + f * 40) * k], [13 * k, 12 * k, 11 * k], dm, part, 6, 30 * k, lambda t, g: dm)
            if bucket:
                bc = c + (up * 118 + s * 90 * e + f * 40) * k
                for m in range(3):
                    r = (30 + 7 * m) * k
                    for i in range(9):
                        a = math.tau * i / 9
                        v = f * math.cos(a) + s * math.sin(a)
                        fill(w, bc + up * 22 * m * k + v * r, v, up, (math.tau * r / 9 * 0.9, 13, 21 * k), W.BLUE if m == 1 else STAIRS, "a bucket in each hand", 446, 1130)
                for i in range(5):
                    a = i * W.GOLDEN
                    fill(w, bc + up * 56 * k + (f * math.cos(a) + s * math.sin(a)) * 20 * k, up, f, (25 * k, 13, 25 * k), WATER, "a bucket in each hand", 446, 1130)
    for n in range(11):
        i = 6 + 5 * n
        t = i / (N - 1)
        a = -2.0 + 4.1 * math.pi * t
        o = P(math.cos(a), 0, math.sin(a)); tg = P(-math.sin(a), 0, math.cos(a))
        c = o * 610 + UP * (-800 + 1270 * t + 14)
        if np.linalg.norm(c + UP * 330) < 1080:
            broom(c, UP, tg * (1 if n % 2 else -1) + UP * 0.1, 0.92, BROOM)
    broom(P(-520, -800, -400), UP * 1 + X * -0.12, P(-0.3, 0, -1), 1.35, BROOM, half=0)            # and one half got up, and the other half
    broom(P(520, -800, -380), UP * 1 + X * 0.12, P(0.3, 0, -1), 1.35, BROOM, half=0)
    c = P(10, -830, -690)                                                    # he knew how to start it
    man(w, c, UP, P(0.1, 0, -1), STAIRS, 1.65, ((0.3, 1.5), (0.3, 1.5)), 0.25, part="he knew how to start it")
    hd = c + UP * 1.65 * 186
    for m in range(6):                                                       # and he had left his hat
        r = 84 - 14 * m if m else 122
        for i in range(12):
            a = math.tau * i / 12
            v = P(math.cos(a), 0, math.sin(a))
            fill(w, hd + UP * (40 + 36 * m) + P(10 * m, 0, 0) + v * r, v + UP * (0.4 if m else 3), UP - v * 0.4 if m else v, (math.tau * r / 12 * 0.9, 14, 35 if m else 48), WATER if (i + 2 * m) % 5 else W.BLUE, "he had left his hat", 446, 1130)
    ax = c + P(210, 260, 30)                                                 # and so he got the axe
    rod(c + P(74, 400, -10), c + P(150, 560, 10), 20, BROOM, "he got the axe", 38)
    for i in range(3):
        for j in range(-1, 2):
            fill(w, c + P(160 + 40 * i, 575 - 18 * i + 34 * j * (1 + 0.35 * i), 10), Z, UP + X * 0.4 * j, (38, 20, 32 * (1 + 0.35 * i)), W.BLUE, "he got the axe", 446, 1130)
    for i in range(-15, 16):                                                 # and the bath was full
        for k in range(-14, 14):
            q = P(64 * i, 0, 64 * k)
            ph = q[0] / 95 + 0.9 * math.sin(q[2] / 150)
            q[1] = -870 + 34 * math.sin(ph)
            if np.linalg.norm(q) < 1105:
                fill(w, q, UP - X * 0.45 * math.cos(ph), Z, (60, 17, 60), W.BLUE if math.sin(ph) > 0.72 else WATER, "the bath was full, and the bowls", 446, 1130)
    for (x, z, k) in ((-600, -340, 1.0), (620, -300, 0.9), (-60, 620, 1.2), (520, 520, 0.8)):
        for m in range(3):
            r = (70 + 18 * m) * k
            for i in range(13):
                a = math.tau * i / 13
                v = P(math.cos(a), 0, math.sin(a))
                fill(w, P(x, -790 + 36 * m * k, z) + v * r, v - UP * 0.4, UP + v * 0.4, (math.tau * r / 13 * 0.9, 15, 37 * k), W.BLUE if m == 2 else STAIRS, "the bath was full, and the bowls", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had left his hat", "he got the axe", "he knew how to start it", "limb", "a bucket in each hand", "it went down and it came back", "a lot of stairs", "it was over the step", "the bath was full, and the bowls")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boy": eye([60, -480, -1260], [10, -600, -520], 86),
    "stairs": eye([760, 220, -900], [200, -40, -200], 96),
    "above": eye([-320, 980, -580], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Mowing", "membrane": "Witchhouse", "cytoplasm": ("Hallowseve", "even"), "sky": "Wellshaft"}
FLORA = [
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Axolotl", "Mass", 2), ("Caddis", "Space", 4), ("Pipa", "Time", 4), ("Aix", "Charge", 4), ("Manatee", "Space", 2))]
HIVES = []
