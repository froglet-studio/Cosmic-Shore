"""He has got big ears and nobody will tell him.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheputflowersonhim"
SEED = 3224
NAME = "He Did Not Know Why They All Ran Away"
DESCRIPTION = "They were doing a play, and they were not very good at it, and they were practising in the wood because it was a secret. And one of them wanted to do all of the parts. He wanted to be the lion as well. And he went behind a bush, and somebody was in there, who does tricks, and when he came out again he had got a donkey's head. And everybody screamed and they ran away. And he said, what are they doing that for. And he did not know. He walked up and down and he sang, so that they would know he was not scared. And there was a queen, and she was a fairy and she was asleep in some flowers, and somebody had put some juice on her eyes. And she woke up and he was the first thing, and she thought that he was the best thing that she had ever seen. And she put roses round his ears. And he had got fairies to scratch him, and they were called Mustardseed and Cobweb. And he said, what I would really like is some hay. And in the morning he had got his own head back and he thought it was a dream. And he said, it has not got a bottom."
SUBJECT = "A Midsummer Night's Dream, Nick Bottom the weaver with the ass's head, Titania in her bower, Puck, fairies Mustardseed and Cobweb"
ORIGIN = {
    "maker": "somebody who wanted to do all of the parts",
    "today": "he does not know yet",
    "needs": "some hay",
}
EARS, ROSES, WOOD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for i in range(360):                                                     # he had got a donkey's head
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 360; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < -0.28 and math.hypot(q[0] / 0.82, (q[1] + 0.06) / 0.72) < 1: continue
        p = q * P(520, 520, 520)
        fill(w, p, q, UP - q * q[1], (68, 18, 70), W.BLUE if i % 12 == 0 or (abs(q[1]) < 0.5 and q[2] < -0.1 and i % 2) else EARS, "he had got a donkey's head", 446, 1130)
    for i in range(320):
        g = i * W.GOLDEN; y = 1 - 1.75 * (i + 0.5) / 320; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r); p = P(0, 610, 10) + q * P(360, 350, 350)
        if np.linalg.norm(p) > 540: fill(w, p, q, W.tangent_pair(q)[0], (60, 18, 60), W.BLUE if i % 12 == 0 else EARS, "he had got a donkey's head", 446, 1130)
    for e in (-1, 1):
        ball(P(e * 178, 690, -335), 104, W.BLUE, "she thought he was the best thing", 34, 14, lambda q: WOOD if q[2] < -0.72 else W.BLUE)
        for i in range(6): fill(w, P(e * (100 + 32 * i), 838 - 5 * i * i * 0.9, -345 + 8 * i), -Z, X, (30, 30, 27), EARS, "she thought he was the best thing", 446, 1130)
        for i in range(12):                                                  # nostrils
            a = math.tau * i / 12; fill(w, P(e * 180 + math.cos(a) * 62, 408 + math.sin(a) * 42, -385), P(math.cos(a), math.sin(a), -1), P(-math.sin(a), math.cos(a), 0), (28, 30, 30), W.BLUE if i % 4 == 0 else ROSES, "he sang so that they would know he was not scared", 446, 1130)
        ax = W.unit(P(e * 1.0, 0.16, -0.05)); sd = W.unit(np.cross(ax, Z)); base = P(e * 330, 830, -60)               # big ears
        for m in range(8):
            t = m / 7; wd = 140 * math.sin(math.pi * (0.16 + 0.84 * t)) ** 0.8
            for k in range(-2, 3):
                p = base + ax * 46 * m + sd * wd * k / 2.2 + Z * 26 * (2 - abs(k)) * 0.8
                if np.linalg.norm(p) < 1114: fill(w, p, -Z + sd * 0.35 * k, ax, (max(13, wd / 2.2 * 0.92), 24, 44), ROSES if abs(k) < 2 and m < 7 else W.BLUE if m == 7 else EARS, "he has got big ears and nobody will tell him", 446, 1130)
    for i in range(9):                                                       # a fringe
        for m in range(4): fill(w, P(-110 + 27 * i, 985 - 44 * m, -170 - 46 * m + 8 * (i % 2)), -Z, UP - X * 0.3 * math.sin(i), (22, 16, 50), WOOD if (i + m) % 3 else W.BLUE, "he had got a donkey's head", 446, 1130)
    for row, (y, k) in enumerate(((330, 1.0), (-372, 1.0))):                  # what I would really like is some hay
        for i in range(-5, 6):
            a = -math.pi / 2 + i * 0.15; fill(w, P(math.cos(a) * 430, y - (14 if row == 0 else -14) * abs(i), math.sin(a) * 465), P(math.cos(a), 0, math.sin(a)), UP, (58, 40, 104), W.BLUE, "what I would really like is some hay", 446, 1130)
        for i in range(-7, 8):
            if row == 0: continue
            a = -math.pi / 2 + i * 0.13; fill(w, P(math.cos(a) * 462, y + (74 if row == 0 else -74) - (18 if row == 0 else -18) * abs(i), math.sin(a) * 490), P(math.cos(a), 0.2, math.sin(a)), UP, (58, 36, 50), ROSES, "what I would really like is some hay", 446, 1130)
    for i in range(34):
        a = i * W.GOLDEN; r = 30 + 110 * ((i * 0.7549) % 1); p = P(330 + 40 * math.cos(a), -330 + 20 * math.sin(a), -500 - 0.7 * r); fill(w, p, P(math.cos(a), 0.4, 0), P(0.9, 0.35 * math.sin(i), -0.6), (13, 13, 190), WOOD if i % 3 else W.BLUE, "what I would really like is some hay", 446, 1130)
    for n in range(15):                                                      # and she put roses round his ears
        a = math.tau * n / 15; c = P(math.cos(a) * 330, 915 + 20 * math.sin(2 * a), 0 + math.sin(a) * 330)
        if not 520 < np.linalg.norm(c) < 1040: continue
        o = W.unit(c - P(0, 700, 0)); x, y = W.tangent_pair(o)
        for r in range(2):
            for g in range(5): b = math.tau * (g + 0.5 * r) / 5; v = x * math.cos(b) + y * math.sin(b); fill(w, c + v * (18 + 24 * r) + o * (18 - 14 * r), o + v * 0.7, v, (30 + 8 * r, 13, 34), W.BLUE if r and g % 2 else ROSES, "she put roses round his ears", 446, 1130)
        fill(w, c - o * 14 + x * 50, o, x, (26, 13, 56), WOOD, "she put roses round his ears", 446, 1130)
    for m in range(5):                                                       # and he was only a weaver
        r = 380 + 62 * m; y = -560 - 52 * m; n = round(math.tau * r / 76)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); p = P(v[0] * r * 1.25, y, v[2] * r * 0.8)
            if 480 < np.linalg.norm(p) < 1112: fill(w, p, v + UP * 0.9, UP - v * 0.8, (math.tau * r / n * 1.05, 20, 72), W.BLUE if (abs(v[0]) < 0.12 and v[2] < 0) or i % 9 == 0 else ROSES if (i // 2) % 2 else WOOD, "he wanted to be the lion as well", 446, 1130)
    for (x, y, z, dm, k) in ((-700, -60, -420, ROSES, 0.9), (720, 60, -400, WOOD, 0.9), (-420, -480, -700, W.BLUE, 0.9), (520, -520, -640, W.BLUE, 0.9)):      # they were called Mustardseed and Cobweb
        c = P(x, y, z); f = W.unit(P(-x, 60 - y, 0)); man(w, c, UP, W.unit(P(-x, 0, -120)), dm, k, ((0.8, 1.2), (0.7, 1.0)), 0.3, hat=EARS, part="they were called Mustardseed and Cobweb")
        s = np.cross(UP, W.unit(P(-x, 0, -120)))
        for g in (-1, 1):
            for r in range(2):
                for j in range(3): 
                    p = c + UP * (130 + 30 * r * (1 if r else -1)) * k - W.unit(P(-x, 0, -120)) * 34 + s * g * (40 + 38 * j) + UP * (26 * j if r else -14 * j)
                    if 480 < np.linalg.norm(p) < 1112: fill(w, p, W.unit(P(-x, 0, -120)), s * g + UP * (0.7 if r else -0.4), (46 - 6 * j, 13, 37), W.BLUE if j % 2 else dm if dm is not W.BLUE else ROSES, "they were called Mustardseed and Cobweb", 446, 1130)
    c = P(-60, -800, -690); f = W.unit(P(0.1, 0, 1))                          # there was a queen and she was asleep in some flowers
    for r in range(3):
        for g in range(9 + 3 * r): b = math.tau * g / (9 + 3 * r); v = P(math.cos(b), 0, math.sin(b)); p = c + v * (70 + 50 * r) - UP * (10 + 26 * r); fill(w, p, UP + v * (0.9 - 0.3 * r), v, (46, 13, 62), W.BLUE if g % 3 == 0 else ROSES if r != 1 else EARS, "she was asleep in some flowers", 446, 1130) if np.linalg.norm(p) < 1112 else None
    sit(w, c + UP * 20, f, W.BLUE, 1.5, ((0.7, 1.2), (0.6, 1.0)), "there was a queen and she was a fairy")
    for n in range(12):                                                      # they were practising in the wood
        a = 0.12 + (math.pi - 0.24) * n / 11; b = P(math.cos(a) * 860, -860, math.sin(a) * 860); b = b * min(1, 1060 / np.linalg.norm(b)); H = 13 + n % 4
        for m in range(H):
            p = b * (1 - 0.004 * m) + UP * 62 * m
            if 500 < np.linalg.norm(p) < 1112: fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (44 - 1.4 * m, 44 - 1.4 * m, 59), W.BLUE if m % 4 == 0 else EARS, "they were practising in the wood", 446, 1130)
        top = b + UP * 62 * H
        for g in W.fibonacci(30):
            p = top + g * P(150, 110, 120)
            if 520 < np.linalg.norm(p) < 1112: fill(w, p, g, W.tangent_pair(g)[0], (52, 15, 52), W.BLUE if g[1] > 0.8 else WOOD, "they were practising in the wood", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a queen and she was a fairy", "she thought he was the best thing", "what I would really like is some hay", "he sang so that they would know he was not scared", "she put roses round his ears", "he has got big ears and nobody will tell him", "they were called Mustardseed and Cobweb", "limb", "he had got a donkey's head", "she was asleep in some flowers", "he wanted to be the lion as well", "they were practising in the wood")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "queen": eye([120, -420, -1300], [-20, -500, -300], 82),
    "ears": eye([-760, 720, -860], [0, 360, 0], 94),
    "fairy": eye([980, 120, -760], [300, 40, -200], 90),
}
PARTS = {"nucleus": "Posy", "membrane": "Fronds", "cytoplasm": ("Boxingmatch", "even"), "sky": "Notwhereitwasput"}
FLORA = [
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.59},
    {"species": "Magnolia", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paddlefish", "Mass", 4), ("Colinus", "Charge", 4), ("Kingfisher", "Time", 3), ("Chlamydoselachus", "Space", 4), ("Latimeria", "Mass", 4))]
HIVES = []
