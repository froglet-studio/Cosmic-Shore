"""It is some water and he keeps it in his head.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youhavetobowback"
SEED = 3136
NAME = "He Is Very Strong and Very Polite"
DESCRIPTION = "He lives in the river, and he is about as big as me. And he has got a shell, and a beak, and his arms are joined up in the middle, so if you pull one then it gets longer and the other one gets shorter. And he smells of fish. And he pulls horses in. And he is stronger than a grown-up, because there is a dish in the top of his head and it has got river in it. That is where he keeps it, all of the strong. And so you will never win. But he is very polite! It is the thing about him. So what you have to do is you say good afternoon and you bow. And he has to bow back. He can not help it. And it all runs out. And then he can not move, and he has to stay there, and he looks at you. And you can fill it up again if you want to, with a cup. And if you do then he is your friend for always, and he will do your garden, and he taught somebody how to mend bones. And he likes cucumbers better than anything. So people write their names on one and they throw it in, so he will know who it was from. And there is a sushi called after him and it is only cucumber. And they have put him on the signs, where the water is deep, and he is saying, do not swim here. He used to be the one who got you. And I think that somebody must have filled him up."
SUBJECT = "Kappa, Japanese river imp, water dish on the head, bowing, cucumber, kappa maki, water safety signs"
ORIGIN = {
    "maker": "the river, and he keeps a bit of it with him",
    "today": "he is thinking about whether to bow",
    "needs": "you to say good afternoon",
}
KAPPA, RIVER, GIFT = W.TEAMS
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
    for m in range(5):                                                       # there is a dish in the top of his head
        g = -1.10 + 0.20 * m
        r = 478 * math.cos(g)
        n = max(10, round(math.tau * r / 62))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n
            o = P(math.cos(a) * math.cos(g), math.sin(g), math.sin(a) * math.cos(g))
            fill(w, o * 478, o, P(-math.sin(a), 0, math.cos(a)), (88, 13, math.tau * r / n * 0.93), W.BLUE if (i + m) % 4 == 0 else RIVER, "a dish", 446, 1130)
    for i in range(54):
        a = math.tau * i / 54
        o = P(math.cos(a), 0, math.sin(a))
        fill(w, o * 505 - UP * 140, UP + o * 0.3, o, (55, 22, 84), W.BLUE if i % 3 == 0 else RIVER, "a dish", 446, 1130)
    for i in range(46):                                                      # and hair all round it
        a = math.tau * i / 46
        o = P(math.cos(a), 0, math.sin(a))
        for m in range(2 + (i * 5) % 2):
            fill(w, o * (520 + 34 * m - 3 * m * m) - UP * (196 + 44 * m), o - UP * 0.1, -UP + o * 0.35, (50 - 5 * m, 14, 43), W.BLUE if m == 1 and i % 3 == 0 else KAPPA, "his hair", 446, 1130)
    h = P(0, -480, -60)
    for i, q in enumerate(W.fibonacci(330)):                                 # he is about as big as me
        if q[1] > 0.42:
            continue
        fill(w, h + q * P(480, 330, 470), q / P(480, 330, 470), UP - q * q[1] + X * 0.01, (62, 14, 62), W.BLUE if i % 13 == 0 else KAPPA, "that is his face", 446, 1130)
    for e in (-1, 1):
        c = P(212 * e, -470, -500)
        n = W.unit(P(0.38 * e, 0.10, -1)); a, b = W.unit(np.cross(UP, n)), UP
        for i in range(16):
            g = math.tau * i / 16
            fill(w, c + n * 22 + (a * math.cos(g) + b * math.sin(g)) * 104, n, -a * math.sin(g) + b * math.cos(g), (44, 24, 39), GIFT, "he looks at you", 446, 1130)
        disc(c + n * 30, n, 56, W.BLUE, "he looks at you", 26, 15)
    for m in range(5):                                                       # and a beak
        wd = 260 - 44 * m
        for i in range(-2, 3):
            for y in (0, 1):
                fill(w, P(i * wd * 0.2, -590 - 40 * y - 9 * m, -545 - 40 * m + 12 * i * i), P(0.12 * i, 1 if y == 0 else -1, -0.35), P(0, -0.2, -1), (wd * 0.19, 16, 38), W.BLUE if y and m == 4 else GIFT, "a beak", 446, 1130)
    bc = P(0, -640, 420)                                                     # he has got a shell
    for q in W.fibonacci(260):
        if q[2] > -0.15:
            hx = int(6 * q[0] + 20) + int(5 * q[1] + 20)
            fill(w, bc + q * P(560, 480, 330), q / P(560, 480, 330), UP - q * q[1] + X * 0.01, (82, 9, 82), W.BLUE if hx % 3 == 0 else RIVER, "a shell", 446, 1130)
    tube(w, [P(-440, -640, -100), P(-660, -560, -260), P(-900, -350, -330), P(-960, -60, -350)], [78, 66, 54, 46], KAPPA, "his arms", 9, 48, lambda t, g: W.BLUE if int(t * 5) % 4 == 3 else KAPPA)      # one gets longer
    tube(w, [P(440, -640, -100), P(560, -690, -300), P(500, -740, -470)], [78, 66, 56], KAPPA, "his arms", 9, 48, lambda t, g: W.BLUE if int(t * 5) % 4 == 3 else KAPPA)      # and the other gets shorter
    for (c, d) in ((P(-965, 0, -355), UP), (P(480, -760, -540), P(-0.2, -0.1, -1))):
        d = W.unit(d); a, b = W.tangent_pair(d)
        for k in range(4):
            v = W.unit(d + a * (k - 1.5) * 0.5)
            for i in range(3):
                fill(w, c + v * (34 + 36 * i), b, v, (26 - 4 * i, 17, 34), W.BLUE if i == 2 else KAPPA, "his arms", 446, 1130)
            if k < 3:
                v = W.unit(d + a * (k - 1.0) * 0.5)
                fill(w, c + v * 62, b, v, (30, 11, 60), RIVER, "his arms", 446, 1130)
    cu = P(330, -640, -690)                                                  # he likes cucumbers better than anything
    d = W.unit(P(0.95, 0.42, -0.1)); a, b = W.tangent_pair(d)
    for i in range(-5, 6):
        r = 58 * (1 - (abs(i) / 6.4) ** 3)
        for k in range(8):
            g = math.tau * k / 8
            v = a * math.cos(g) + b * math.sin(g)
            fill(w, cu + d * 42 * i + UP * -2.4 * i * i + v * r, v, d, (math.tau * r / 8 * 0.92, 14, 39), W.BLUE if k % 4 == 0 else GIFT, "it has got a name on it", 446, 1130)
    for (x, y) in ((-3, 1), (-2, 1), (-2, -1), (0, 1), (0, -1), (1, 0), (3, 1), (3, -1)):
        fill(w, cu + d * 34 * x + UP * 16 * y - Z * 78, -Z, d, (13, 13, 26), W.BLUE, "it has got a name on it", 446, 1130)
    c = P(-420, -815, -720)                                                  # you say good afternoon and you bow
    f = W.unit(P(0.70, 0, 0.30)); s = np.cross(UP, f)
    for e in (-1, 1):
        for i in range(4):
            fill(w, c + s * e * 30 + UP * (24 + 48 * i), f, UP, (44, 44, 45), W.BLUE if i == 0 else GIFT, "you have to bow", 446, 1130)
    for i in range(5):
        d = W.unit(f + UP * 0.12)
        fill(w, c + UP * 222 + d * (20 + 42 * i), UP - f * 0.1, d, (106, 60, 40), GIFT if i % 3 else W.BLUE, "you have to bow", 446, 1130)
    ball(c + UP * 236 + f * 280, 48, W.BLUE, "you have to bow", 27, 13, lambda q: GIFT if q[1] > 0.1 else W.BLUE)
    for e in (-1, 1):
        for i in range(3):
            fill(w, c + UP * (190 - 40 * i) + f * 170 + s * e * 62, f, UP, (24, 24, 37), GIFT if i < 2 else W.BLUE, "you have to bow", 446, 1130)
    for k in range(9):                                                       # and it all runs out
        a = -0.55 + 0.09 * k
        for i in range(8):
            o = P(math.cos(a), 0, math.sin(a))
            q = o * (560 + 60 * i - 2 * i * i) + UP * (-120 - 9 * i * i)
            if k % 2 == 0 or i > 2:
                fill(w, q, UP + o * 0.3 * i, o - UP * 0.28 * i, (36, 12, 56), W.BLUE if (i + k) % 3 == 0 else RIVER, "it all runs out", 446, 1130)
    for i in range(-16, 17):                                                 # he lives in the river
        for k in range(-16, 16):
            x, z = 62 * i, 62 * k
            y = -850 + 30 * math.sin(x / 95 + 0.8 * math.sin(z / 200))
            q = P(x, y, z)
            if np.linalg.norm(q) < 1105 and (i + 2 * k) % 6:
                fill(w, q, UP - X * 0.32 * math.cos(x / 95 + 0.8 * math.sin(z / 200)), Z, (58, 9, 58), W.BLUE if y > -835 else RIVER, "the river", 446, 1130)
    for k in range(13):                                                      # and there are some reeds
        a = 0.35 + 0.19 * k
        for j in range(7 + k % 4):
            q = P(math.cos(a) * 860 + 8 * j, -820 + 62 * j, math.sin(a) * 700)
            if np.linalg.norm(q) < 1080:
                fill(w, q, X, UP + X * 0.1, (22, 13, 58), GIFT if j > 5 + k % 4 - 1 else KAPPA, "some reeds", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he looks at you", "a beak", "it has got a name on it", "you have to bow", "his arms", "his hair", "a dish", "it all runs out", "that is his face", "a shell", "some reeds", "the river")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bow": eye([-620, -480, -1080], [-240, -640, -640], 86),
    "face": eye([260, -260, -1180], [0, -480, -420], 88),
    "above": eye([360, 980, -560], [0, -40, 0], 100),
}
PARTS = {"nucleus": "Bearfishing", "membrane": "Bamboo", "cytoplasm": ("Froglet", "even"), "sky": "Stillwater"}
FLORA = [
    {"species": "SeaLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Solaster", "Space", 4), ("Haliclystus", "Charge", 4), ("Chelmon", "Time", 4), ("SandDollar", "Mass", 4), ("Isopod", "Charge", 4))]
HIVES = []
