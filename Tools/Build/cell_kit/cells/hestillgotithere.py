"""It is a well and there is an eye at the bottom.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hestillgotithere"
SEED = 3216
NAME = "He Said It Was Worth It"
DESCRIPTION = "There is a tree and it is the biggest one, and it has got three roots, and under one of them there is a well. And if you drink it then you know things. And there is a man who looks after it and he is only a head. And he came, and he had walked all the way, and he said, please can I have some. And the head said, what will you give me. And he thought about it. And he gave him his eye. He just took it out. And he put it in the well, and it went down and down, and it is still looking. And he drank it. And it did not make him happy. He knew what was going to happen, all of it, to everybody, and how it finishes. And he put on a big hat with a floppy side so that you can not see. And he has got two birds and they go out every day and they come home and they tell him. And he said that he worries that one day one of them is not going to come back. So it did not even tell him that."
SUBJECT = "Odin gives his eye to Mimir's well of wisdom under the root of the world tree Yggdrasil, the severed head, two ravens Huginn and Muninn"
ORIGIN = {
    "maker": "wanting to know things",
    "today": "it is still looking",
    "needs": "one of the birds to come home",
}
ROOT, HIM, WELL = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    C = P(170, 0, 0)                                                         # there was a man, and he gave him his eye
    for i in range(520):
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 520; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        p = C + q * P(640, 720, 560)
        if q[2] > 0.55 or y > 0.62 or y < -0.72: continue
        if p[2] < 0 and math.hypot(p[0] / 330, p[1] / 250) < 1: continue
        if 455 < np.linalg.norm(p) < 1112: fill(w, p, q, UP - q * q[1], (68, 18, 68), W.BLUE if i % 9 == 0 else HIM, "he came and he had walked all the way", 446, 1130)
    for m in range(2):                                                       # and it is still looking
        for i in range(34):
            a = math.tau * i / 34; k = 1 + 0.16 * m; x, y = math.cos(a) * 372 * k, math.sin(a) * 268 * k * (1 if abs(math.cos(a)) < 0.9 else 0.8)
            fill(w, P(x, y, -470 + 60 * m - 0.0006 * x * x), P(math.cos(a), math.sin(a), -1.2), P(-math.sin(a) * 1.3, math.cos(a), 0), (52, 30, 72), W.BLUE if m == 0 else HIM if i % 4 else ROOT, "it was still looking", 446, 1130)
    for i in range(11):                                                      # eyebrow
        t = i / 10; p = P(-430 + 700 * t, 330 + 90 * math.sin(math.pi * t) - 90 * t, -500 + 40 * abs(2 * t - 1))
        for g in range(2): fill(w, p + UP * 46 * g, -Z, X + UP * (0.7 - 1.2 * t), (44, 34, 76), W.BLUE if g else ROOT, "he came and he had walked all the way", 446, 1130)
    for i in range(8): fill(w, P(430 + 14 * i, 190 - 62 * i, -570 - 12 * i), -Z + X * 0.2, UP, (120 + 6 * i, 40, 59), W.BLUE if i == 7 else HIM, "he came and he had walked all the way", 446, 1130)      # nose
    for i in range(9):                                                       # and the other one is shut
        t = i / 8; p = P(560 + 170 * t, 110 - 50 * math.sin(math.pi * t), -480 + 230 * t); fill(w, p, -Z + X * 0.8, X, (40, 26, 26), ROOT, "he just took it out", 446, 1130)
        if i % 2: fill(w, p - UP * 36, -Z + X * 0.8, UP, (13, 14, 44), W.BLUE, "he just took it out", 446, 1130)
    for i in range(24):                                                      # a big grey beard
        a = -math.pi / 2 + (i - 11.5) * 0.088; 
        for m in range(8):
            t = m / 7; k = 1 - 0.42 * t; p = C * (1 - 0.5 * t) + P(math.cos(a) * 610 * k, -400 - 58 * m, math.sin(a) * 545 * (1 - 0.12 * t) + 14 * math.sin(i * 2.1 + m))
            if 470 < np.linalg.norm(p) < 1112: fill(w, p, P(math.cos(a), 0.1, math.sin(a)), UP + X * 0.3 * math.sin(m + i), (50 * k + 4, 18, 58), W.BLUE if i % 3 == 0 else HIM, "he worries that one day one of them is not going to come back", 446, 1130)
    hu = W.unit(P(0.42, 1, -0.06)); hx, hz = W.tangent_pair(hu)              # he put on a big hat with a floppy side
    hc = P(200, 470, 0)
    for m in range(5):
        r = 470 + 78 * m; n = round(math.tau * r / 78)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = hx * math.cos(a) + hz * math.sin(a); side = max(0, v[0]); fr = max(0, -v[2])
            if fr > 0.55 and m > 2: continue
            p = hc + v * r * 0.92 - UP * (m * 62 * side ** 2) + UP * 16 * math.sin(3 * a) * m * 0.5
            if 480 < np.linalg.norm(p) < 1112: fill(w, p, hu + v * 0.6 * side, v, (math.tau * r / n * 0.88, 20, 74), W.BLUE if m == 4 else ROOT, "he put on a big hat with a floppy side", 446, 1130)
    for m in range(6):
        r = 400 - 52 * m; n = round(math.tau * r / 76)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = hx * math.cos(a) + hz * math.sin(a); p = hc + v * r * 0.95 + hu * (62 * m + 30) - X * 13 * m * m * 0.5
            if 480 < np.linalg.norm(p) < 1112: fill(w, p, v + hu * 0.6, hu - v * 0.6, (math.tau * r / n * 0.92, 18, 66), W.BLUE if m == 0 else ROOT, "he put on a big hat with a floppy side", 446, 1130)
    wl = P(-240, -850, -520)                                                 # there is a well
    for m in range(4):
        for i in range(18):
            a = math.tau * (i + 0.5 * (m % 2)) / 18; v = P(math.cos(a), 0, math.sin(a)); p = wl + v * 190 + UP * (52 * m - 30)
            if np.linalg.norm(p) < 1112: fill(w, p, v, UP, (62, 40, 49), W.BLUE if (i + m) % 5 == 0 else WELL, "under one of them there is a well", 446, 1130)
    for i in range(30):
        g = i * W.GOLDEN; r = 156 * math.sqrt((i + 0.5) / 30); fill(w, wl + P(math.cos(g) * r, 62, math.sin(g) * r), UP, X, (44, 13, 44), WELL if i % 3 else W.BLUE, "under one of them there is a well", 446, 1130)
    ey = wl + UP * 190; ball(ey, 74, W.BLUE, "he put it in the well", 44, 14, lambda q: ROOT if q[2] < -0.86 else WELL if q[2] < -0.55 else W.BLUE)
    for i in range(20):
        a = math.tau * i / 20; fill(w, ey + P(math.cos(a) * 120, -92, math.sin(a) * 120), P(math.cos(a), 0.6, math.sin(a)), UP, (17, 14, 60 if i % 2 else 34), WELL if i % 2 else W.BLUE, "he put it in the well", 446, 1130)
    md = P(130, -800, -660)                                                  # he is only a head
    ball(md, (72, 86, 74), W.BLUE, "he is only a head", 38, 14, lambda q: HIM if q[1] > 0.55 else W.BLUE)
    for i in range(9):
        for m in range(3): fill(w, md + P(-60 + 15 * i, -60 - 34 * m, -60 + 2 * abs(i - 4) * 3), -Z, UP, (13.5, 16, 33), HIM if (i + m) % 2 else W.BLUE, "he is only a head", 446, 1130)
    for g in (-1, 1): fill(w, md + P(g * 28, 18, -72), -Z, X, (15, 18, 26), ROOT, "he is only a head", 446, 1130)
    for e, c, op in ((-1, P(-800, 300, -300), 1), (1, P(860, -330, -420), 0)):      # he has got two birds
        f = W.unit(P(-e * 0.5, 0.1, -0.8)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
        ball(c, (66, 62, 88), ROOT, "he has got two birds", 34, 14, lambda q: W.BLUE if q[1] < -0.8 else ROOT); ball(c + f * 100 + u * 44, 46, ROOT, "he has got two birds", 22, 13)
        for i in range(3): fill(w, c + f * (152 + 26 * i) + u * (40 - 6 * i), u, f, (26 - 6 * i, 22 - 3 * i, 25), W.BLUE, "he has got two birds", 446, 1130)
        for g in (-1, 1):
            fill(w, c + f * 128 + u * 58 + s * g * 34, s * g, f, (15, 13, 15), WELL, "he has got two birds", 446, 1130)
            for i in range(6):
                for k in range(3):
                    p = c + s * g * (58 + (46 if op else 9) * i) + u * ((26 + 13 * i) if op else 10 - 10 * k) - f * ((20 if op else 26) * i + 40 * k)
                    if 480 < np.linalg.norm(p) < 1112: fill(w, p, u if op else s * g, -f + s * g * 0.3, (43 if op else 34, 13, 42), W.BLUE if k == 2 and i % 2 else ROOT, "he has got two birds", 446, 1130)
        for i in range(-1, 2): 
            p = c - f * 120 + s * 30 * i - u * 20
            if np.linalg.norm(p) < 1112: fill(w, p, u, -f + s * 0.25 * i, (28, 13, 84), ROOT, "he has got two birds", 446, 1130)
    for n, (a0, tw) in enumerate(((0.5, 1.2), (2.2, 1.1), (3.7, -1.0))):      # it has got three roots
        pts = [];
        for i in range(12):
            t = i / 11; a = a0 + tw * t; r = 330 + 680 * math.sin(math.pi * 0.5 * min(1, 1.6 * t)); y = 900 - 1720 * t ** 1.3
            p = P(math.cos(a) * r, y, math.sin(a) * r * (1 if math.sin(a) > 0 else 0.85)); q = np.linalg.norm(p); pts.append(p * min(1, 1010 / q))
        tube(w, pts, [92 - 5.5 * i for i in range(12)], WELL, "there is a tree and it has got three roots", 9, 56, lambda t, g: W.BLUE if g % 4 == 0 else ROOT if g % 4 == 2 else WELL)
    for i in range(-14, 15):
        for k in range(-14, 15):
            p = P(66 * i, -925 + 12 * math.sin(i + k), 66 * k)
            if np.linalg.norm(p) < 1112 and (i * 2 + k) % 5: fill(w, p, UP, X, (62, 14, 62), W.BLUE if (i + k) % 6 == 0 else WELL if (i // 2) % 2 else ROOT, "it goes down and down", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put it in the well", "he is only a head", "under one of them there is a well", "it was still looking", "he just took it out", "he has got two birds", "he came and he had walked all the way", "he worries that one day one of them is not going to come back", "he put on a big hat with a floppy side", "there is a tree and it has got three roots", "it goes down and down")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "well": eye([-60, -420, -1300], [-120, -660, -300], 80),
    "bird": eye([-1080, 380, -420], [-200, 120, 0], 92),
    "hat": eye([700, 700, -900], [120, 120, 0], 98),
}
PARTS = {"nucleus": "Brassdiver", "membrane": "Caravanserai", "cytoplasm": ("Leaf", "even"), "sky": "Redwoods"}
FLORA = [
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Liverwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Egret", "Space", 4), ("Calopteryx", "Mass", 4), ("Symphysodon", "Time", 4), ("Macrochelys", "Charge", 4), ("Argyroneta", "Charge", 4))]
HIVES = []
