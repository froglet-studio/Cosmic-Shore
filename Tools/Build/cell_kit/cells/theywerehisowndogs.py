"""He is a stag and he is a man and it is his own dogs.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theywerehisowndogs"
SEED = 3258
NAME = "He Tried to Tell Them Who He Was"
DESCRIPTION = "He had been out hunting, and they had got plenty, so he told everybody to stop because it was hot. And he went for a walk by himself. And there was a wood that he did not know, and a pool. And there was a lady having a bath in it. Only it was the goddess, the one who does hunting, and all of her friends tried to stand in front of her but she was taller. And her bow was over there with her clothes. So she threw some water at him. And she said, go and tell everybody that you saw me, if you can. And his head felt funny. And there was something growing out of it. And he put his hand up, and it was not a hand. And he ran, and he was surprised at how quick he was. And he looked in a stream, and he tried to say, oh no, and it was only a noise. And then his dogs saw him. He had fifty. He knew all of their names. And he stopped and he tried to say it, it is me. And his friends were shouting, where is he, he is missing the best bit."
SUBJECT = "Actaeon and Artemis, Greek myth from Ovid: the hunter changing into a stag, antlers branching from a man's head, the goddess Diana bathing in the woodland pool splashing him, and his own fifty hounds leaping up round him"
ORIGIN = {
    "maker": "a lady who does not like to be looked at in the bath",
    "today": "he can still remember all of their names",
    "needs": "somebody to say, down",
}
STAG, DOG, HORN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    """A thick thing with a bend in it. bands says what colour it is, by how far along and which plate round."""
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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
    for q in W.fibonacci(400):                                               # his head felt funny
        if q[2] < -0.30 and math.hypot(q[0] / 0.84, (q[1] + 0.04) / 0.80) < 1: continue
        fill(w, q * P(500, 510, 500), q, UP - q * q[1], (70, 24, 70), W.BLUE if q[1] < -0.86 or abs(q[0]) < 0.05 else HORN if q[0] > 0 and q[1] > 0.62 else STAG, "his head felt funny", 446, 1130)
    for i in range(40): a = math.tau * i / 40; v = P(math.cos(a) * 0.84, math.sin(a) * 0.80 - 0.04, 0); fill(w, P(v[0] * 510, v[1] * 510, -300), -Z + v * 0.4, P(-v[1], v[0], 0), (64, 28, 46), W.BLUE if i % 4 == 0 else STAG, "he tried to say it and it was only a noise", 446, 1130)
    for e in (-1, 1):                                                        # and there was something growing out of it
        main = [P(e * 170, 470, 40), P(e * 330, 640, 60), P(e * 560, 740, 40), P(e * 760, 700, -20), P(e * 860, 560, -80)]
        tube(w, main, [58, 52, 44, 36, 24], HORN, "there was something growing out of it", 10, 42, lambda t, g: W.BLUE if g % 5 == 0 else HORN)
        for (b0, b1, b2, r) in ((P(e * 330, 640, 60), P(e * 300, 790, 40), P(e * 200, 920, 20), 34), (P(e * 520, 730, 40), P(e * 510, 850, 10), P(e * 440, 950, -20), 32), (P(e * 700, 715, 0), P(e * 720, 800, -30), P(e * 680, 850, -60), 28), (P(e * 250, 560, 40), P(e * 330, 560, -180), P(e * 350, 640, -330), 32), (P(e * 800, 640, -40), P(e * 930, 610, -60), P(e * 980, 480, -90), 26)): tube(w, [b0, b1, b2], [r, r * 0.8, r * 0.45], HORN, "there was something growing out of it", 8, 38, lambda t, g: W.BLUE if t > 0.86 else HORN)
        er = P(e * 520, 250, -30); d = W.unit(P(e, 0.12, -0.15))             # ears
        for m in range(5): [fill(w, er + d * 46 * m + UP * 34 * k * (1 - abs(m - 1.6) / 4), -Z + UP * 0.3 * k, d, (36 * (1 - abs(m - 1.6) / 4), 18, 48), W.BLUE if k == 0 and 0 < m < 4 else STAG, "his head felt funny", 446, 1130) for k in (-1, 0, 1)]
        ey = P(e * 250, 372, -330); [fill(w, ey + P(math.cos(b) * 62, math.sin(b) * 40, 0), P(math.cos(b) * 0.4, math.sin(b) * 0.4, -1), P(-math.sin(b), math.cos(b), 0), (24, 26, 40), HORN, "he was surprised", 446, 1130) for b in [math.tau * j / 9 for j in range(9)]]; ball(ey + Z * 10, 34, W.BLUE, "he was surprised", 17, 13, lambda q: STAG if q[2] < -0.75 else W.BLUE)
    for m in range(9):                                                       # and he ran
        y = -530 - 46 * m; r = 190 + 33 * m - 1.4 * m * m; n = round(math.tau * r / 62)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a) * 0.8); fill(w, v * r + UP * y, v + UP * 0.12, UP, (math.tau * r / n * 0.95, 20, 52), W.BLUE if v[2] < -0.72 or (i + 2 * m) % 11 == 0 else HORN if m in (5, 6) else STAG, "and his friends were shouting", 446, 1130)
    tube(w, [P(-330, -640, -40), P(-600, -560, -160), P(-640, -290, -330)], [84, 68, 56], STAG, "he put his hand up and it was not a hand", 11, 46, lambda t, g: W.BLUE if g % 6 == 0 else HORN if t > 0.4 and g % 2 else STAG)      # and it was not a hand
    for g in (-1, 1): [fill(w, P(-645 + 34 * g, -236 + 50 * m, -350 - 13 * m), P(g, 0, -0.3), UP + X * 0.12 * -g, (62 - 13 * m, 62 - 13 * m, 48), HORN if m else W.BLUE, "he put his hand up and it was not a hand", 446, 1130) for m in range(3)]
    tube(w, [P(330, -640, -40), P(590, -580, -180), P(620, -330, -350)], [84, 66, 52], STAG, "and that one is still a hand", 11, 46, lambda t, g: W.BLUE if g % 5 == 0 else HORN if t < 0.6 else STAG)
    ball(P(626, -262, -366), (62, 72, 40), W.BLUE, "and that one is still a hand", 34, 15)
    for i in range(4): tube(w, [P(584 + 30 * i, -210, -370), P(570 + 40 * i, -140, -382), P(564 + 46 * i, -84 - 10 * abs(i - 1.5), -372)], [19, 17, 13], W.BLUE, "and that one is still a hand", 6, 34)
    tube(w, [P(566, -270, -372), P(500, -230, -390)], [20, 14], W.BLUE, "and that one is still a hand", 6, 34)
    for n in range(17):                                                      # he had got fifty dogs and he knew all of their names
        a = -math.pi / 2 + math.tau * (n + 0.5) / 17; R = 730 - 30 * (n % 2); v = P(math.cos(a), 0, math.sin(a)); hi = 90 * (n % 3); c = v * R + UP * (-740 + hi)
        if c[2] < -330: continue
        f = W.unit(-v + UP * (0.35 + 0.22 * (n % 3))); up = W.unit(UP - f * f[1]); beast(w, c, up, f, DOG if n % 4 else HORN, 1.25, legs=48, neck=(30, 44), ears=18, nose=36, tail=((-30, 24), (-46, 60)), horns=None, trim=W.BLUE, part="and his dogs saw him", head_turn=0.0)
    ly = P(60, -800, -640)                                                   # there was a lady having a bath in it
    for m in range(4):
        r = 60 + 54 * m; n = round(math.tau * r / 52)
        for i in range(n): a = math.tau * i / n; v = P(math.cos(a), 0, math.sin(a)); fill(w, ly + v * r + UP * (-14 + 5 * math.sin(m * 2)), UP + v * 0.14 * math.cos(m * 2), v, (math.tau * r / n * 0.93, 18, 49), W.BLUE if m % 2 else DOG, "there was a pool in the wood", 446, 1130)
    man(w, ly - UP * 70, UP, W.unit(P(-0.2, 0, 1)), W.BLUE, 1.35, ((1.3, 1.2), (0.9, 1.3)), 0.05, hat=HORN, part="and she threw some water at him")
    for i in range(15): t = i / 14; fill(w, ly + P(-40 - 130 * t + 13 * math.sin(i * 2.4), 200 + 170 * t - 110 * t * t, 40 + 60 * t + 20 * math.cos(i * 2.4)), P(math.sin(i), 1, math.cos(i)), X, (24, 22, 30), DOG if i % 3 else W.BLUE, "and she threw some water at him", 446, 1130)
    for n in range(10):                                                      # there was a wood that he did not know
        a = 0.05 + (math.pi - 0.1) * n / 9; c = P(math.cos(a) * 940, -520, math.sin(a) * 880); c = c * min(1, 1010 / np.linalg.norm(c)); tube(w, [c - UP * 260, c + UP * 60, c + UP * 330 - W.unit(P(c[0], 0, c[2])) * 60], [50, 40, 26], DOG if n % 2 else STAG, "there was a wood that he did not know", 9, 50, lambda t, g: W.BLUE if g % 7 == 0 else HORN if n % 3 == 0 and g % 2 else DOG)
        for u in range(5): b = 2.4 * u; q = c + UP * (90 + 50 * u); d = P(math.cos(b), 0.7, math.sin(b)); [fill(w, q + d * (40 + 44 * m), np.cross(d, UP), d, (24 - 5 * m, 18 - 3 * m, 42), DOG, "there was a wood that he did not know", 446, 1130) for m in range(3)]
    for i in range(-14, 15):
        for k in range(-14, 15):
            p = P(68 * i, -870 + 13 * math.sin(i * 1.1) * math.cos(k * 0.9), 68 * k)
            if np.linalg.norm(p) < 1112 and math.hypot(p[0] - 60, p[2] + 640) > 230: fill(w, p, UP, X, (64, 18, 64), W.BLUE if (i * 2 + k * 3) % 11 == 0 else DOG if (i // 2 + k // 2) % 2 else STAG, "he went for a walk by himself", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was surprised", "and that one is still a hand", "he put his hand up and it was not a hand", "and she threw some water at him", "there was a pool in the wood", "and his dogs saw him", "there was something growing out of it", "limb", "he tried to say it and it was only a noise", "his head felt funny", "and his friends were shouting", "there was a wood that he did not know", "he went for a walk by himself")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bath": eye([380, -560, -1240], [40, -560, -200], 82),
    "hand": eye([920, -160, -900], [280, -260, -200], 84),
    "horns": eye([-520, 940, -640], [0, 240, 0], 94),
}
PARTS = {"nucleus": "Antlers", "membrane": "Vikinghall", "cytoplasm": ("Birdsong", "even"), "sky": "Longgrass"}
FLORA = [
    {"species": "DragonTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Papyrus", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Welwitschia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Catfish", "Mass", 4), ("Symphysodon", "Time", 4), ("TreeFrog", "Space", 4), ("Waterscorpion", "Charge", 4), ("Heloderma", "Mass", 4))]
HIVES = []
