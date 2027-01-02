"""It is a rock and there are wolves all over it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "lookwellowolves"
SEED = 3158
NAME = "Somebody Has to Speak for Him"
DESCRIPTION = "He was a baby and he just walked in. He had not got anything on. And there was a tiger outside, and it had got its whole head in the door, and it was too big, it was stuck by the shoulders. And it said, that is mine. And the baby was not frightened, he was pushing the cubs out of the way to get to the warm bit. And the mother wolf said no. She said it to a tiger! And then you have to take him up to the rock when the moon is full and all of them have a look at him. And if they do not like him then two people have to say something, and it can not be his mum or his dad. And nobody did. And it was ever so quiet. And then the bear got up, and he is only the teacher, he is not even a wolf. And he said, I will speak for him, I have not got any nice words. And then there was a panther in a tree, and he said, I have got one bull, and it is a fat one, and it is just down the road. So he cost one bull. And when I came here I was four and I had a bag, and I did not say anything for two weeks. And there was a lady who did the dinners. She was not even a teacher. And she said, that one is with me. And I had not asked her. And I still go and see her and she gives me the crispy bit."
SUBJECT = "The Jungle Book by Rudyard Kipling, Mowgli at the Council Rock, Akela, Baloo, Bagheera, Shere Khan"
ORIGIN = {
    "maker": "a man's house that was empty all of a sudden",
    "today": "nobody has said anything yet",
    "needs": "one person who is not family",
}
TIGER, WOLF, ROCK = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    def slab(c, n, al, sx, sy, t, dm, sd, part):                             # you take him up to the rock
        n = W.unit(P(*n)); al = W.unit(P(*al) - n * (P(*al) @ n)); b = np.cross(n, al)
        for i in range(-sx, sx + 1):
            for k in range(-sy, sy + 1):
                r = (i / (sx + 0.4)) ** 2 + (k / (sy + 0.4)) ** 2
                if r > 1.02 + 0.12 * math.sin(3 * i + 2 * k + sd):
                    continue
                fill(w, P(*c) + al * 64 * i + b * 62 * k + n * 9 * math.sin(i * 2.1 + k * 1.3 + sd), n, al, (58, t, 60), W.BLUE if (3 * i + 5 * k + sd) % 11 == 0 else dm, part, 446, 1130)
    slab((-330, 480, -60), (0.10, 1, -0.16), (1, 0, 0.1), 8, 4, 26, ROCK, 0, "up to the rock")
    for j in range(22):
        y = 400 - 58 * j
        cx = -760 + 60 * math.sin(j * 0.7) - 1.2 * j
        r = 150 + 7 * j + 30 * math.sin(j * 1.9)
        for i in range(15):
            a = math.tau * (i + 0.5 * (j % 2)) / 15
            rr = r * (1 + 0.16 * math.sin(3 * a + j))
            q = P(cx + math.cos(a) * rr, y, 40 + math.sin(a) * rr)
            if np.linalg.norm(q) < 1100:
                fill(w, q, P(math.cos(a), 0.2 * math.sin(j), math.sin(a)), UP, (math.tau * r / 15 * 0.93, 18, 54), W.BLUE if (i + 3 * j) % 10 == 0 else ROCK, "up to the rock", 446, 1130)
    ak = P(60, 505, -160)                                                    # he is the head wolf
    fa = W.unit(P(0.75, 0, -0.65)); sa = np.cross(UP, fa)
    tube(w, [ak - fa * 330 + UP * 60, ak - fa * 170 + UP * 84, ak + UP * 96], [66, 78, 74], WOLF, "the head wolf", 10, 46, lambda t, g: W.BLUE if g % 7 == 0 else WOLF)
    tube(w, [ak - fa * 370 + UP * 40, ak - fa * 500 + UP * 20 + sa * 60], [34, 14], WOLF, "the head wolf", 7, 40, lambda t, g: W.BLUE if t > 0.7 else WOLF)
    hw = ak + fa * 110 + UP * 170
    ball(hw, 66, WOLF, "the head wolf", 30, 13)
    T.limb(w, [hw + fa * 50, hw + fa * 110 - UP * 14, hw + fa * 156 - UP * 22], 28, W.BLUE, 32)
    for e in (-1, 1):
        for i in range(3):
            fill(w, hw + sa * e * (38 + 4 * i) + UP * (58 + 26 * i), fa, UP, (34 - 10 * i, 14, 25), W.BLUE if i == 2 else WOLF, "the head wolf", 446, 1130)
        fill(w, hw + fa * 64 + sa * e * 28 + UP * 18, fa, sa, (18, 12, 14), TIGER, "the head wolf", 446, 1130)
        T.limb(w, [ak + fa * 60 + sa * e * 46 + UP * 60, ak + fa * 170 + sa * e * 50 + UP * 14, ak + fa * 250 + sa * e * 50 + UP * 4], 25, WOLF, 36)
    for i in range(-15, 16):                                                 # and all of them have a look
        for k in range(-14, 14):
            q = P(64 * i, 0, 64 * k)
            q[1] = -790 + 34 * math.sin(q[0] / 150) * math.cos(q[2] / 130)
            if np.linalg.norm(q) < 1100 and (i + k * k) % 6:
                fill(w, q, UP, X + Z * 0.2, (60, 11, 60), W.BLUE if (2 * i + 3 * k) % 13 == 0 else ROCK, "the grass", 446, 1130)
    pack = ((-470, -480, 1.45), (-250, -680, 1.6), (300, -700, 1.6), (520, -520, 1.45), (660, -280, 1.3), (640, 40, 1.3), (420, 330, 1.3), (60, 520, 1.3), (-320, 460, 1.3))
    for n, (x, z, k) in enumerate(pack):
        d = W.unit(P(-x, 0, -140 - z) if abs(x) > 60 else P(0, 0, -1))
        beast(w, P(x, -762, z), UP, d, WOLF if n % 4 != 2 else W.BLUE, k, legs=64, neck=(26, 60 if n % 3 else 88), ears=44, nose=44, tail=((-34, 8), (-66, -10)), horns=None, trim=W.BLUE if n % 4 != 2 else WOLF, part="wolves", head_turn=0.25 * (-1) ** n)
    c = P(20, -640, -460)                                                    # he had not got anything on
    slab((20, -690, -460), (0, 1, -0.1), (1, 0, 0), 2, 1, 60, W.BLUE, 3, "he just walked in")
    sit(w, c, P(0.1, 0, -1), TIGER, 1.2, ((0.6, 0.9), (0.8, 1.2)), "he just walked in")
    bc = P(770, -240, -60)                                                   # and then the bear got up
    fb = W.unit(P(-0.62, 0, -0.78)); sb = np.cross(UP, fb)
    tube(w, [bc - UP * 470, bc - UP * 260, bc, bc + UP * 190], [150, 200, 172, 110], TIGER, "I will speak for him", 15, 52, lambda t, g: W.BLUE if g % 6 == 0 else TIGER)
    hb = bc + UP * 330 + fb * 40
    ball(hb, 116, TIGER, "I will speak for him", 40, 14)
    ball(hb + fb * 112 - UP * 22, 58, W.BLUE, "I will speak for him", 28, 13)
    fill(w, hb + fb * 176 - UP * 4, fb, sb, (28, 14, 38), WOLF, "I will speak for him", 446, 1130)
    for e in (-1, 1):
        ball(hb + sb * e * 92 + UP * 88, 40, TIGER, "I will speak for him", 26, 13)
        ball(hb + fb * 104 + sb * e * 48 + UP * 38, 17, WOLF, "I will speak for him", 15, 11)
        tube(w, [bc + UP * 130 + sb * e * 130, bc + UP * 60 + sb * e * 240 + fb * 90, bc + UP * (230 if e < 0 else -40) + sb * e * 230 + fb * 210], [56, 48, 44], TIGER, "I will speak for him", 9, 44, lambda t, g: W.BLUE if t > 1.7 else TIGER)
    tr = [P(330, -790, 640), P(380, -300, 640), P(330, 240, 610), P(420, 640, 480)]              # there was a panther in a tree
    tube(w, tr, [78, 60, 52, 34], ROCK, "in a tree", 9, 54, lambda t, g: W.BLUE if (g + int(t * 5)) % 5 == 0 else ROCK)
    br = [P(340, 300, 600), P(560, 380, 330), P(800, 400, 20), P(920, 380, -210)]
    tube(w, br, [44, 40, 34, 20], ROCK, "in a tree", 8, 50, lambda t, g: W.BLUE if int(t * 7) % 5 == 0 else ROCK)
    pc = P(700, 440, 160); fp = W.unit(P(0.55, -0.05, -0.83)); sp = np.cross(UP, fp)
    tube(w, [pc - fp * 190 + UP * 50, pc + UP * 62, pc + fp * 170 + UP * 62], [44, 52, 50], WOLF, "in a tree", 9, 44, lambda t, g: WOLF)
    ball(pc + fp * 246 + UP * 86, 52, WOLF, "in a tree", 26, 13)
    for e in (-1, 1):
        ball(pc + fp * 290 + UP * 100 + sp * e * 24, 13, TIGER, "in a tree", 12, 11)
        fill(w, pc + fp * 240 + UP * 146 + sp * e * 34, fp, UP, (26, 13, 32), WOLF, "in a tree", 446, 1130)
        T.limb(w, [pc + fp * 130 + sp * e * 40 + UP * 30, pc + fp * 160 + sp * e * 66 - UP * 60, pc + fp * 170 + sp * e * 62 - UP * 130], 15, WOLF, 30)
    tube(w, [pc - fp * 220 + UP * 40, pc - fp * 280 - UP * 60, pc - fp * 260 - UP * 210, pc - fp * 330 - UP * 260], [18, 16, 15, 13], WOLF, "in a tree", 6, 36, lambda t, g: W.BLUE if t > 2.6 else WOLF)
    th = P(-720, -520, -420); ft = W.unit(P(0.62, 0.05, -0.78)); st = W.unit(np.cross(UP, ft)); ut = np.cross(ft, st)      # it had got its whole head in the door
    for q in W.fibonacci(150):
        v = th + ft * (q @ ft) * 150 + st * (q @ st) * 172 + ut * (q @ ut) * 156
        a = math.atan2(q @ ut, q @ st)
        stripe = math.sin(7 * a) > 0.35 and q @ ft < 0.72
        fill(w, v, q, UP - q * q[1] + X * 0.01, (42, 15, 46), WOLF if stripe else (W.BLUE if q @ ft > 0.80 and q @ ut < 0 else TIGER), "that is mine", 446, 1130)
    for e in (-1, 1):
        ball(th + ft * 138 + st * e * 72 + ut * 48, 24, W.BLUE, "that is mine", 19, 12)
        ball(th + st * e * 122 + ut * 140, 44, TIGER, "that is mine", 26, 13)
        for i in range(3):
            fill(w, th + ft * 160 + st * e * (74 + 62 * i) - ut * (34 - 14 * i), ut, st * e, (11, 11, 58), W.BLUE, "that is mine", 446, 1130)
        for m in range(2):
            fill(w, th + ft * (150 - 6 * m) + st * e * 34 - ut * (90 + 28 * m), ft, ut, (20 - 6 * m, 13, 26), W.BLUE, "that is mine", 446, 1130)
    fill(w, th + ft * 168 - ut * 6, ft, st, (30, 16, 46), WOLF, "that is mine", 446, 1130)
    for i in range(18):
        g = math.tau * i / 18
        v = st * math.cos(g) + ut * math.sin(g)
        q = th - ft * 40 + v * 235
        fill(w, q, v, ft, (76, 40, 90), W.BLUE if i % 4 == 0 else ROCK, "it was stuck by the shoulders", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he just walked in", "limb", "the head wolf", "that is mine", "I will speak for him", "in a tree", "wolves", "it was stuck by the shoulders", "up to the rock", "the grass")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "baby": eye([60, -420, -1230], [20, -620, -440], 88),
    "tiger": eye([-420, -260, -1220], [-680, -480, -380], 84),
    "bear": eye([240, 160, -1200], [720, 40, -60], 88),
}
PARTS = {"nucleus": "Falseteeth", "membrane": "Herds", "cytoplasm": ("Paw", "even"), "sky": "Highplace"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Cabbage", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hedgehog", "Time", 2), ("Fox", "Time", 2), ("Llama", "Mass", 2), ("Stegosaur", "Space", 2), ("Manis", "Charge", 4))]
HIVES = []
