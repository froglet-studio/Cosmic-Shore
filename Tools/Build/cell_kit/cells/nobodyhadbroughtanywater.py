"""It is an orange and there is somebody in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nobodyhadbroughtanywater"
SEED = 3419
NAME = "It Did Say to Open Them Near a Tap"
DESCRIPTION = "There was a prince and he had never laughed, and they tried everything. And then an old witch fell over in front of him with her legs up and he laughed so much that he had to be held. And she said, right. You are going to fall in love with three oranges. And he did. And they were in a kitchen a long way off, and there was a cook in it who was as big as the house, and she had got a spoon. And his friend gave her a ribbon, and she thought that it was lovely, and while she was looking at it he got the oranges. And they took them across the desert. And the oranges got bigger. And they got as big as sheds. And they were pulling them on ropes. And the prince went to sleep. And his friend was so thirsty, and he thought, well, it is an orange. So he cut it. And there was a princess in it. And she said, water, please, or I will die. And there was not any. And he thought, I will do another one. And there was a princess in that. And he ran away. And there is one left."
SUBJECT = "The Love for Three Oranges, L'amore delle tre melarance by Carlo Gozzi, opera by Prokofiev: the melancholy prince, Fata Morgana, the giant cook Creonta, Truffaldino, princesses die of thirst in the desert."
ORIGIN = {
    "maker": "a witch, with her legs up",
    "today": "the second one has been opened as well",
    "needs": "a tap",
}
PEEL, COOK, SAND = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def cc(q, m, i): return W.BLUE if (m * 5 + i * 3) % 19 == 0 else PEEL
    def cut(q): a = math.atan2(q[0], -q[2]); return abs(a) < 0.78 and q[1] > -0.80      # so he cut it
    rows(P(0, 0, 20), (660, 640, 660), 80, 20, "there was a princess in it", cc, lambda q: not cut(q))
    for s_ in range(9):                                                       # it is an orange
        a = 0.80 + (math.tau - 1.60) * s_ / 8
        for m in range(17):
            ph = math.pi * (m + 0.5) / 17; [fill(w, P(math.sin(ph) * math.sin(a) * R, math.cos(ph) * R * 0.97, 20 - math.sin(ph) * math.cos(a) * R), P(math.cos(a), 0, math.sin(a)), P(math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)), (88, 13, 92), W.BLUE if R > 540 else PEEL, "well, it is an orange", 446, 1130) for R in (572, 480)]
    for g in (-1, 0, 1):                                                      # and the peel came down
        for m in range(8): t = m / 7; x = g * (170 + 330 * t); p = P(x, -520 - 250 * t ** 0.8 + 130 * t ** 5, -400 - 330 * t); w_ = 170 * (1 - 0.72 * t); [fill(w, p + X * z * w_ * 0.5, P(0.1 * g, 0.8 - t, -0.7), P(g * 0.5, -0.8 + 1.5 * t ** 4, -0.8), (w_ * 0.47, 20, 60), W.BLUE if m == 7 else PEEL, "so he cut it", 446, 1130) for z in (-0.5, 0.5)]
    rod(P(0, 660, 20), P(30, 790, 20), 42, SAND, "there is one left", 40); [[fill(w, P(30, 770, 20) + W.unit(P(g, 0.35 - 0.09 * m, 0.2 * g)) * (60 + 66 * m) + Z * 40 * z, UP + P(-0.3 * g, 0, 0.3 * z), P(g, 0.3 - 0.1 * m, 0), (40 if 0 < m < 4 else 26, 13, 64), W.BLUE if z == 0 else SAND, "there is one left", 446, 1130) for m in range(5) for z in (-1, 0, 1)] for g in (-1, 1)]
    pr = P(0, -560, -440); man(w, pr, UP, -Z, COOK, 0.95, ((0.7, 1.9), (0.7, 1.9)), 0.0, hat=W.BLUE, part="she said, water, please"); [fill(w, pr + UP * (96 - 34 * h) + P(math.cos(q), 0, math.sin(q)) * (30 + 24 * h), P(math.cos(q), 0.4, math.sin(q)), UP, (math.tau * (30 + 24 * h) / 11 * 0.92, 11, 34), W.BLUE if h == 2 else COOK, "she said, water, please", 446, 1130) for h in range(3) for q in [math.tau * z / 11 for z in range(11)]]
    o2 = P(-620, -700, -430); rows(o2, (215, 205, 215), 50, 17, "there was a princess in that", cc, lambda q: q[1] < 0.12); [fill(w, o2 + P(math.cos(a) * 208, 22, math.sin(a) * 208), UP, P(-math.sin(a), 0, math.cos(a)), (38, 16, 52), W.BLUE, "there was a princess in that", 446, 1130) for a in [math.tau * z / 25 for z in range(25)]]; lid = P(-880, -600, -120); rows(lid, (190, 180, 190), 50, 17, "there was a princess in that", cc, lambda q: q[0] < 0.12)
    p2 = o2 + P(-30, 40, 0); tube(w, [p2 + P(110, 20, -10), p2 + P(20, 40, -10), p2 + P(-60, 60, -10)], [70, 54, 40], COOK, "there was a princess in that", 9, 38, lambda t, k: W.BLUE if k == 1 else COOK); ball(p2 + P(-120, 96, -10), 46, SAND, "there was a princess in that", 22, 12, lambda q: COOK if q[1] > 0.3 else SAND); tube(w, [p2 + P(-40, 80, -50), p2 + P(20, 60, -150), p2 + P(30, -30, -230)], [18, 16, 11], SAND, "there was a princess in that", 6, 32)
    o3 = P(640, -720, -380); rows(o3, (212, 205, 212), 50, 17, "they were pulling them on ropes", cc); [rod(o3 + P(-150, 60, -130), P(330 - 60 * z, -760, -640), 11, W.BLUE, "they were pulling them on ropes", 34) for z in (0, 1)]; [fill(w, o3 + P(math.cos(a) * 226, 0, math.sin(a) * 226), P(math.cos(a), 0, math.sin(a)), UP, (50, 13, 26), COOK, "they were pulling them on ropes", 446, 1130) for a in [math.tau * z / 26 for z in range(26)]]
    tr = P(260, -930, -630); man(w, tr, UP, W.unit(P(-0.8, 0, -0.4)), COOK, 1.5, ((0.8, 1.9), (0.7, 0.5)), 0.6, hat=PEEL, part="his friend was so thirsty"); rod(tr + P(-90, 330, -20), tr + P(-190, 480, -20), 13, W.BLUE, "his friend was so thirsty", 34)
    sl = P(-60, -905, -600); tube(w, [sl + P(-190, 0, 10), sl + P(-90, 8, 0), sl + P(30, 12, 0), sl + P(110, 6, 0)], [30, 42, 52, 34], SAND, "the prince went to sleep", 9, 38, lambda t, k: W.BLUE if k == 2 else SAND); ball(sl + P(160, 22, 0), 42, COOK, "the prince went to sleep", 21, 12); [fill(w, sl + P(160 + 42 * math.cos(a), 66, 42 * math.sin(a)), P(math.cos(a), 0, math.sin(a)), UP, (22, 10, 36), PEEL if z % 2 else W.BLUE, "the prince went to sleep", 446, 1130) for z, a in enumerate([math.tau * v / 9 for v in range(9)])]
    ck = P(760, -820, 330); tube(w, [ck, ck + UP * 200, ck + UP * 420, ck + UP * 640, ck + UP * 780], [230, 232, 212, 190, 90], COOK, "a cook in it who was as big as the house", 20, 62, lambda t, k: W.BLUE if k in (3, 9) else COOK, 19); hd = ck + P(-30, 890, -30); hd = hd * min(1, 940 / np.linalg.norm(hd)); ball(hd, 126, SAND, "a cook in it who was as big as the house", 38, 15); [ball(hd + P(g * 44 - 30, 24, -116), 20, W.BLUE, "a cook in it who was as big as the house", 13, 11) for g in (-1, 1)]; ball(hd + P(-24, -14, -138), 32, COOK, "a cook in it who was as big as the house", 18, 12); [fill(w, hd + P(math.cos(a) * 116, 120 + 56 * h, math.sin(a) * 116), P(math.cos(a), 0, math.sin(a)), UP, (54, 14, 54), W.BLUE if h else COOK, "a cook in it who was as big as the house", 446, 1130) for h in range(2) for a in [math.tau * z / 13 for z in range(13)]]
    tube(w, [ck + P(-150, 600, -100), ck + P(-330, 500, -230), ck + P(-400, 700, -300)] if 0 else [P(600, -170, 200), P(560, -330, -60), P(700, -250, -260)], [78, 66, 50], COOK, "she had got a spoon", 11, 46, lambda t, k: W.BLUE if k == 2 else COOK); rod(P(700, -420, -290), P(760, 330, -330), 30, SAND, "she had got a spoon", 50, 5); [fill(w, P(766, 400, -340) + P(math.cos(a) * R, math.sin(a) * R * 1.3, 24 * (1 - R / 90)), -Z, P(math.cos(a), math.sin(a), 0.4), (math.tau * R / 10 * 0.95, 14, 50), W.BLUE if R > 60 else SAND, "she had got a spoon", 446, 1130) for R in (34, 84) for a in [math.tau * z / 10 for z in range(10)]]
    [fill(w, P(790, -90, -110) + P(g * 62 * m, 20 * math.sin(m * 1.6), -20), P(0, 0.2, -1), P(g, 0.5, 0), (58 + 18 * (m == 2), 13, 58), PEEL if m % 2 else W.BLUE, "she thought that it was lovely", 446, 1130) for g in (-1, 1) for m in range(1, 4)]
    for x in range(-13, 14):                                                  # they took them across the desert
        for z in range(-12, 13):
            y = lambda x, z: -965 + 54 * math.sin(x * 0.42 + 0.9 * math.sin(z * 0.35)); p = P(x * 84, y(x, z), z * 84)
            if np.linalg.norm(p) < 1125: fill(w, p, UP + P(-(y(x + 1, z) - y(x - 1, z)) / 168, 0, -(y(x, z + 1) - y(x, z - 1)) / 168), X, (81, 18, 81), W.BLUE if y(x, z) > y(x + 1, z) and y(x, z) > y(x - 1, z) else SAND, "they took them across the desert", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she said, water, please", "there was a princess in that", "his friend was so thirsty", "the prince went to sleep", "there is one left", "she had got a spoon", "she thought that it was lovely", "a cook in it who was as big as the house")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sand": eye([-60, -520, -1680], [-40, -700, 0], 62),
    "cook": eye([-620, 260, -1360], [260, -60, 0], 80),
    "above": eye([240, 1080, -700], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Segments", "membrane": "Festmasks", "cytoplasm": ("Amphora", "even"), "sky": "Pyramids"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Time", 4), ("Hare", "Time", 3))]
HIVES = []
