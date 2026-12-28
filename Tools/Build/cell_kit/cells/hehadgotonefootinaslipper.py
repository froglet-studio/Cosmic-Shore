"""It is a sofa and he is going to get up in a minute.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgotonefootinaslipper"
SEED = 3421
NAME = "He Has Been Meaning to Answer That Since the Summer"
DESCRIPTION = "He had woken up at eight, and he thought, I will get up. And he had a lot to do. There was a letter from the man at his farm, and it said that there was not any money, and he had read it, and it had made him feel tired. And they wanted him out of his flat. And he had got a dressing gown, and it was so big that it went round him twice, and it was soft, and it did what he did. And he had got one foot in a slipper. And he shouted for his man, and his man was as bad as he was, he lived on top of the stove. And he said, where is my handkerchief. And his man said, you are lying on it. And there was a plate from last night with a bone on it. And there was dust on the mirror, and you could have written on it. And people kept coming to see him, all morning, in their good coats, and they said, come out, it is the first of May. And he said, do not come near me, you have come in from the cold. And it got to be half past four. And that is a hundred and fifty pages, and he has not got up yet."
SUBJECT = "Oblomov by Ivan Goncharov: the Russian landowner who cannot get off his sofa, his oriental dressing gown, the servant Zakhar on the stove, Stolz, dust and cobwebs, Oblomovism."
ORIGIN = {
    "maker": "nobody in particular, he has always been here",
    "today": "it has just struck half past four",
    "needs": "both slippers",
}
GOWN, SOFA, DUST = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None, th=16):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, th, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    def cc(q, m, i): return W.BLUE if m % 5 == 2 else DUST if m % 5 == 4 and i % 2 else GOWN
    rows(P(20, -30, -10), (470, 700, 540), 80, 21, "it went round him twice", cc, lambda q: not (q[2] > 0 and math.hypot(q[1] / 0.62, (q[0] - 0.12) / 0.70) < 1), ax=X, sx=UP) if 1 else None
    for i in range(44): a = math.tau * i / 44; fill(w, P(20 + math.cos(a) * 452, 28 + math.sin(a) * 352, -418 - 40 * abs(math.sin(a))), W.unit(P(math.cos(a) * 0.4, math.sin(a) * 0.4, -1)), P(-math.sin(a), math.cos(a), 0), (56, 28, 54), W.BLUE if i % 2 else DUST, "it was soft", 446, 1130)
    for x in range(-10, 11):                                                  # it is a sofa
        top = 500 + 170 * math.cos(x * math.pi / 21); [fill(w, P(x * 80, y, 440 + 26 * math.cos(x * 1.57) * math.cos(y * 0.0393)), P(0.12 * math.sin(x * 1.57), 0, -1), UP, (77, 30, 77), W.BLUE if x % 4 == 0 and round(y / 80) % 2 == 0 else SOFA, "it is a sofa", 446, 1130) for y in range(-520, int(top), 80) if np.linalg.norm(P(x * 80, y, 440)) < 1090]; fill(w, P(x * 80, top + 24, 420), P(0, 1, -0.5), P(1, -170 * math.pi / 21 / 80 * math.sin(x * math.pi / 21), 0), (90, 60, 84), W.BLUE if x % 2 else DUST, "it is a sofa", 446, 1130) if np.linalg.norm(P(x * 80, top, 420)) < 1080 else None
        [fill(w, P(x * 80, -570, z * 80), UP, X, (77, 30, 77), W.BLUE if (x + z) % 7 == 0 else SOFA, "it is a sofa", 446, 1130) for z in range(-5, 5) if np.linalg.norm(P(x * 80, -570, z * 80)) < 1090]; [fill(w, P(x * 80, -640 - 70 * h, -430), -Z, UP, (72, 20, 67), W.BLUE if h == 1 and x % 2 else SOFA if h == 0 else DUST, "it is a sofa", 446, 1130) for h in range(2) if abs(x) < 10]
    for g in (-1, 1): tube(w, [P(g * 880, -290, -440), P(g * 880, -290, -100), P(g * 880, -290, 240)], [140, 140, 140], SOFA, "it is a sofa", 15, 68, lambda t, k: W.BLUE if k == 0 else DUST if k == 3 else SOFA, 19); disc(P(g * 880, -290, -452), -Z, 128, DUST, "it is a sofa", 42, 15, lambda t: W.BLUE if 0.3 < t < 0.7 else DUST); [fill(w, P(g * 880, -460 - 70 * h, z * 80), X * g, UP, (77, 22, 67), SOFA, "it is a sofa", 446, 1130) for h in range(3) for z in range(-5, 4) if np.linalg.norm(P(g * 880, -460 - 70 * h, z * 80)) < 1090]; ball(P(g * 800, -820, -420), (52, 70, 52), DUST, "it is a sofa", 28, 13)
    pl = P(-790, 30, -200); ball(pl, (150, 190, 170), W.BLUE, "you are lying on it", 50, 15, lambda q: DUST if abs(q[1]) < 0.12 else W.BLUE); hd = P(-660, 250, -330); ball(hd, (122, 130, 118), GOWN, "he thought, I will get up", 36, 15, lambda q: DUST if q[1] > 0.45 or q[0] < -0.6 else GOWN); [[fill(w, hd + P(g * 48 + 18 * (m - 1), 14 - 6 * (m == 1), -122), -Z, X, (12, 14, 17), W.BLUE, "he thought, I will get up", 446, 1130) for m in range(3)] for g in (-1, 1)]; ball(hd + P(8, -26, -128), (22, 26, 22), SOFA, "he thought, I will get up", 14, 11); [fill(w, hd + P(22 * (m - 2), -74 - 4 * abs(m - 2), -112), -Z, X, (14, 14, 20), DUST, "he thought, I will get up", 446, 1130) for m in range(5)]
    tube(w, [P(-480, 60, -440), P(-560, -130, -580), P(-520, -350, -640), P(-500, -520, -650)], [86, 74, 60, 50], GOWN, "it did what he did", 11, 46, lambda t, k: W.BLUE if k == 8 else DUST if t > 0.86 else GOWN); [tube(w, [P(-500 + 24 * (z - 1), -540, -650), P(-500 + 30 * (z - 1), -610, -660)], [17, 13], SOFA, "it did what he did", 6, 32) for z in range(3)]; [fill(w, P(-490 + 20 * math.sin(m), -650 - 50 * m, -655), P(0.3 * math.sin(m * 2), 0, -1), UP, (90 - 14 * m, 11, 48), W.BLUE, "where is my handkerchief", 446, 1130) for m in range(3)]
    for g in (0, 1): a_ = P(640, -40 - 60 * g, -120 - 170 * g); b_ = P(860, -70 - 20 * g, -200 - 150 * g); tube(w, [a_, b_, b_ + P(70, -20, -20)], [92, 66, 54], DUST, "he had got one foot in a slipper", 10, 44); tube(w, [b_ + P(80, 20, -10), b_ + P(96, 110, -20), b_ + P(70, 180, -30)], [56, 52, 30], GOWN if g else SOFA, "he had got one foot in a slipper", 9, 38, lambda t, k, g=g: W.BLUE if g and k == 1 else GOWN if g else SOFA)
    sp = P(420, -925, -600); tube(w, [sp + P(-90, 0, 20), sp, sp + P(90, 6, -20)], [44, 50, 34], GOWN, "he had got one foot in a slipper", 9, 36, lambda t, k: W.BLUE if k == 0 else GOWN)
    for g in (-1, 1):                                                         # there was dust on the mirror
        c = P(g * 860, 640, 330); [rod(c, c + P(-g * math.cos(q) * L, -math.sin(q) * L, -40), 9, W.BLUE, "nobody had been up there with a duster", 40) for q, L in ((-0.1, 330), (0.4, 360), (0.9, 380), (1.4, 380), (1.8, 330))]; [[fill(w, c + P(-g * math.cos(q) * R, -math.sin(q) * R * (1 - 0.06 * math.cos((q * 4) % math.tau)), -40 * R / 380), Z, P(g * math.sin(q), -math.cos(q), 0), (10, 9, R * 0.19), DUST, "nobody had been up there with a duster", 446, 1130) for q in [0.1 * z for z in range(0, 18)]] for R in (110, 190, 270, 340)]
    mr = P(0, 820, 300); [fill(w, mr + P(math.cos(a) * 250, math.sin(a) * 120, 0), P(math.cos(a), math.sin(a), -0.6), P(-math.sin(a), math.cos(a), 0), (44, 30, 50), GOWN if z % 3 else W.BLUE, "there was dust on the mirror", 446, 1130) for z, a in enumerate([math.tau * v / 26 for v in range(26)])]; [fill(w, mr + P(x * 58, y * 58, 14), -Z, UP, (55, 11, 55), DUST if (x + y) % 2 else W.BLUE, "there was dust on the mirror", 446, 1130) for x in range(-4, 5) for y in range(-2, 3) if math.hypot(x * 58 / 230, y * 58 / 104) < 1]
    sv = P(-600, -930, -520); [fill(w, sv + P(x * 56, 30 + 56 * y, -90 + 60 * z), (P(0, 0, -1) if z == 0 else P(x, 0, 0) if abs(x) == 2 else UP), UP if z == 0 or abs(x) == 2 else X, (53, 20, 53), GOWN if (x, y) == (0, 0) and z == 0 else W.BLUE if (x + y) % 2 else DUST, "he lived on top of the stove", 446, 1130) for x in range(-2, 3) for y in range(4) for z in range(3) if (z == 0 or abs(x) == 2 or y == 3) and np.linalg.norm(sv + P(x * 56, 30 + 56 * y, -90 + 60 * z)) < 1120]; sit(w, sv + P(0, 240, -40), W.unit(P(0.5, 0, -1)), SOFA, 1.15, ((0.6, 0.3), (0.9, 1.4)), "he lived on top of the stove")
    for n in range(4): p = P(60 + 150 * n, -940, -680 + 60 * n) if n else P(80, -920, -620); man(w, p, UP, W.unit(P(-0.4, 0, 1)), (DUST, GOWN, SOFA, DUST)[n], 1.25, ((1.1, 1.6 if n % 2 else 0.6), (0.5, 0.2)), 0.2, hat=(SOFA if n % 2 == 0 else W.BLUE), part="people kept coming to see him") if n != 2 else None
    lt = P(-190, -930, -660); [fill(w, lt + P(x * 62, 6 * (x == 0), z * 62), UP + P(0.12 * x, 0, 0), X, (59, 11, 59), W.BLUE if (x + z) % 2 else DUST, "there was not any money", 446, 1130) for x in (-1, 0, 1) for z in (0, 1)]; pt = P(250, -440, -420); disc(pt, UP, 96, DUST, "a plate from last night", 32, 13, lambda t: W.BLUE if t > 0.8 else DUST); rod(pt + P(-50, 24, 0), pt + P(50, 24, 10), 15, W.BLUE, "a plate from last night", 32)
    for x in range(-12, 13): [fill(w, P(x * 88, -975, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else DUST if (x + z) % 2 else GOWN, "do not come near me", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -975, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he thought, I will get up", "where is my handkerchief", "he had got one foot in a slipper", "a plate from last night", "there was not any money", "it did what he did", "people kept coming to see him", "he lived on top of the stove", "you are lying on it", "there was dust on the mirror")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-700, 420, -1440], [-240, 60, 0], 72),
    "callers": eye([200, -500, -1680], [40, -680, 0], 62),
    "side": eye([1160, 300, -820], [0, -60, 0], 90),
}
PARTS = {"nucleus": "Post", "membrane": "Cuckooclock", "cytoplasm": ("Envelope", "even"), "sky": "Bedroom"}
FLORA = [
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "OldManCactus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Boojum", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Watusi", "Space", 2), ("Zebra", "Charge", 2), ("Chameleon", "Mass", 3), ("Myrmeleon", "Time", 4), ("Porcupine", "Time", 1))]
HIVES = []
