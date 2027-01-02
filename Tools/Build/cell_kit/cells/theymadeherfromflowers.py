"""She was a lady and before that she was some flowers.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theymadeherfromflowers"
SEED = 3240
NAME = "Nobody Had Asked the Flowers"
DESCRIPTION = "His mum had said that he could not have a wife, not any person who had ever been born. She put a spell on. So two of them who did magic went out and they got the flowers off the oak trees, and the yellow ones off the broom, and the ones off the meadowsweet, and they made him one. They made her out of flowers. And she was the best lady that anybody had ever seen. And nobody had asked her. And she liked somebody else. And she found out how you could kill her husband, and it was really hard, he had to have one foot on a goat and one foot on a bath. And he turned into an eagle. And when they caught her they said, we will not kill you, we will do something else, you can be a bird, and it will be the sort that never comes out in the day, and all of the other birds will be horrible to you. And that is an owl. And if you look at the front of an owl it is still a flower."
SUBJECT = "Blodeuwedd from the Mabinogion: the woman whom Math and Gwydion made out of the flowers of oak, broom and meadowsweet, turned into an owl; her husband Lleu with one foot on a goat and one on a bath, become an eagle"
ORIGIN = {
    "maker": "two people who did magic, out of oak and broom",
    "today": "she only comes out at night now",
    "needs": "somebody to have asked",
}
OAK, MEADOW, BROOM = W.TEAMS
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
    for row, (R, L, zz, n, wd) in enumerate(((455, 150, -250, 26, 92), (540, 170, -150, 30, 96), (650, 160, -60, 34, 100))):      # if you look at the front of an owl it is still a flower
        for i in range(n):
            a = math.tau * (i + 0.5 * (row % 2)) / n; hs = 1 - 0.12 * math.cos(2 * a) + (0.10 if abs(math.sin(a)) < 0.3 else 0); v = P(math.cos(a), math.sin(a), 0)
            for k in range(3):
                p = v * (R * hs + L / 3 * k) + Z * (zz - 46 + 26 * k); q0 = np.linalg.norm(p)
                if 470 < q0 < 1112: fill(w, p, -Z + v * 0.45, v, (wd * (0.7, 1.0, 0.72)[k] * 0.94, 17, L / 3 * 0.96), W.BLUE if k == 2 else (MEADOW, BROOM, MEADOW)[row] if (i + k) % 9 else OAK, "if you look at the front of an owl it is still a flower", 446, 1130)
    for e in (-1, 1):                                                        # and two eyes
        c = P(e * 205, 150, -455)
        for m in range(3):
            r = 34 + 34 * m; n = 8 + 6 * m
            for i in range(n): a = math.tau * i / n; v = P(math.cos(a), math.sin(a), 0); fill(w, c + v * r - Z * (30 - 13 * m), -Z + v * 0.5, v, (math.tau * r / n * 0.9, 15, 32), W.BLUE if m == 1 else BROOM if m == 2 else OAK, "it will be the sort that never comes out in the day", 446, 1130)
        for i in range(6): fill(w, c + P(e * (-90 + 44 * i), 128 + 15 * i, 8), -Z, X * e + UP * 0.36, (30, 22, 42), OAK if i % 2 else W.BLUE, "it will be the sort that never comes out in the day", 446, 1130)
        for m in range(6):                                                   # with tufts
            fill(w, P(e * (420 + 38 * m), 690 + 46 * m, -90), -Z, UP + X * e * 0.8, (92 - 13 * m, 24, 58), W.BLUE if m == 5 else OAK if m % 2 else MEADOW, "that is an owl", 446, 1130)
    for m in range(4): fill(w, P(0, 40 - 46 * m, -500 - 18 * math.sin(m)), -Z + UP * 0.3 * (1 - m), UP, (62 - 15 * m, 40, 48), BROOM if m < 3 else W.BLUE, "that is an owl", 446, 1130)
    for m in range(9):                                                       # and all down her front
        y = -500 - 52 * m; r = 470 * math.cos((m - 1) / 11 * math.pi / 2) ** 0.6; n = round(math.tau * r / 82)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); p = P(v[0] * r, y, v[2] * r * 0.85); fr = v[2] < -0.25
            if 480 < np.linalg.norm(p) < 1112: fill(w, p, v - UP * 0.25, -UP - v * 0.25, (math.tau * r / n * 0.96, 17, 66), W.BLUE if (i + m) % 5 == 0 else (MEADOW if (i + m) % 2 else BROOM) if fr else OAK, "they made her out of flowers", 446, 1130)
            if fr and (i + m) % 3 == 0:
                x, yy = W.tangent_pair(v)
                for g in range(5): b = math.tau * g / 5; q = p + v * 28 + (x * math.cos(b) + yy * math.sin(b)) * 21; fill(w, q, v, x * math.cos(b) + yy * math.sin(b), (20, 13, 27), W.BLUE if (i + m) % 2 else BROOM, "they made her out of flowers", 446, 1130) if np.linalg.norm(q) < 1112 else None
    for i in range(230):                                                     # her back is leaves
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 230; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] > 0.05: fill(w, q * P(640, 660, 560), q - UP * 0.2, -UP + q * q[1], (76, 18, 92), W.BLUE if i % 9 == 0 else OAK if i % 4 else MEADOW, "they got the flowers off the oak trees", 446, 1130)
    def leaf(c, d, n0, L, dm):                                               # an oak leaf
        s = W.unit(np.cross(d, n0))
        for m in range(5):
            t = m / 4; wd = L * (0.16 + 0.20 * math.sin(math.pi * (0.15 + 0.8 * t)) * (1.25 if m % 2 else 0.8))
            for g in (-1, 1): p = c + d * L * (t - 0.1) + s * g * wd * 0.52 - n0 * 6 * g * g; fill(w, p, n0 + s * g * 0.4, d + s * g * 0.25, (wd * 0.98, 13, L / 4 * 0.9), W.BLUE if g > 0 and m == 4 else dm, "they got the flowers off the oak trees", 446, 1130) if 560 < np.linalg.norm(p) < 1112 else None
    for e in (-1, 1):                                                        # she has got wings
        for r in range(4):
            for i in range(8):
                t = i / 7; root = P(e * (600 + 330 * t), 330 + 60 * math.sin(2.6 * t) - 95 * r, 60 + 40 * r - 90 * t); d = W.unit(P(e * (0.25 + 0.9 * t), -0.95 + 0.5 * t, 0.05))
                leaf(root, d, W.unit(P(e * 0.1, 0.05, -1)), 150 + 18 * r, (OAK, MEADOW, OAK, BROOM)[r] if (i + r) % 5 else W.BLUE)
    tube(w, [P(-1000, -770, -330), P(-420, -830, -430), P(200, -800, -440), P(930, -690, -370)], [62, 78, 80, 52], OAK, "you can be a bird", 11, 56, lambda t, g: W.BLUE if g % 5 == 0 else OAK)      # and she sat on a branch
    for e in (-1, 1):
        for k in range(3): 
            for m in range(4): b = -0.5 + 0.75 * m; fill(w, P(e * 170 + 46 * (k - 1), -815 + math.cos(b) * 108, -430 - math.sin(b) * 108), P(0, math.cos(b), -math.sin(b)), P(0, -math.sin(b), -math.cos(b)), (32 - 5 * (m == 3), 26, 70), W.BLUE if m == 3 else BROOM, "that is an owl", 446, 1130)
    c = P(640, -690, -640); f = W.unit(P(-0.9, 0, -0.3)); s = np.cross(UP, f)      # one foot on a goat and one foot on a bath
    gt = P(540, -860, -450); beast(w, gt, UP, W.unit(P(-0.5, 0, -0.85)), W.BLUE, 1.0, legs=46, neck=(26, 26), ears=14, nose=24, tail=((-12, 8), (-16, 18)), horns=BROOM, trim=MEADOW, part="one foot on a goat and one foot on a bath", head_turn=0.0)
    bt = P(380, -890, -560)
    for m in range(3):
        for i in range(14): a = math.tau * i / 14; v = P(math.cos(a), 0, math.sin(a)); p = bt + v * P(80 + 14 * m, 0, 50 + 10 * m) + UP * 36 * m; fill(w, p, v, UP, (math.tau * 70 / 14 * 1.0, 14, 34), W.BLUE if m == 2 else MEADOW, "one foot on a goat and one foot on a bath", 446, 1130) if np.linalg.norm(p) < 1112 else None
    man(w, P(470, -780, -520), UP, W.unit(P(-0.5, 0, -0.85)), BROOM, 0.95, ((0.5, 1.2), (0.5, 1.2)), 0.5, hat=OAK, part="you had to stand on a goat and a bath")
    eg = P(-640, 690, -420); f = W.unit(P(-0.6, 0.35, -0.5)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)      # and he turned into an eagle
    ball(eg, (40, 40, 40), BROOM, "he turned into an eagle", 20, 13); ball(eg + f * 58 + u * 14, 26, W.BLUE, "he turned into an eagle", 12, 13); fill(w, eg + f * 96 + u * 8, u, f, (15, 18, 34), BROOM, "he turned into an eagle", 446, 1130)
    for g in (-1, 1):
        for i in range(5):
            for j in range(2): p = eg + s * g * (52 + 38 * i) + u * (10 + 17 * i) - f * (52 * j - 12); fill(w, p, u - s * g * 0.4, f, (34, 13, 50), W.BLUE if j else BROOM, "he turned into an eagle", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for (x, z, dm) in ((-560, -560, MEADOW), (-380, -700, OAK)):               # two of them who did magic
        c = P(x, -900, z); c = c * min(1, 1060 / np.linalg.norm(c)); man(w, c, UP, W.unit(P(0.4, 0, 0.6)), dm, 1.15, ((0.5, 1.4), (0.6, 1.3)), 0.0, hat=W.BLUE, part="two of them who did magic")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it will be the sort that never comes out in the day", "that is an owl", "one foot on a goat and one foot on a bath", "you had to stand on a goat and a bath", "he turned into an eagle", "two of them who did magic", "limb", "if you look at the front of an owl it is still a flower", "they made her out of flowers", "you can be a bird", "they got the flowers off the oak trees")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "goat": eye([620, -520, -1220], [200, -520, -200], 82),
    "wing": eye([-1080, 260, -560], [-200, 60, 0], 94),
    "back": eye([380, 200, 1240], [0, 0, 0], 96),
}
PARTS = {"nucleus": "Lookingatyou", "membrane": "Bighat", "cytoplasm": ("Rose", "even"), "sky": "Countingonit"}
FLORA = [
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Chestnut", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SwordBill", "Charge", 4), ("MoleCricket", "Time", 4), ("Panorpa", "Mass", 4), ("StagBeetle", "Space", 4), ("Alucita", "Space", 4))]
HIVES = []
