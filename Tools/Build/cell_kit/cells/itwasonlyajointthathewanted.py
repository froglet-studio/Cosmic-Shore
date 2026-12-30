"""It is a man and he has rained on himself.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasonlyajointthathewanted"
SEED = 3417
NAME = "He Had Had His Arm Up Like That for a Year"
DESCRIPTION = "They were going along in the wood, a girl and a dog and somebody made of straw, and they heard a groan. And there was a man, and he was made of tin, and he had got his axe up in the air, and he was not moving. And she said, did you groan. And he said, yes, I did. I have been doing it for more than a year. And nobody has come. And he had been chopping a tree down, and it came on to rain, and he had not got his can with him. It was in his house, on the shelf. He could see the house. So she went and got it. And she did his neck first, and the straw one turned his head from side to side for him, until it went by itself. And then he said, now my arms. And he put his axe down, and he said, oh, that is better. And he used to be a person. And his axe kept slipping, and every time it did, he had got a bit more tin on. And there was not a heart in it any more. He knocked on the front of himself, and it went bong. And he cried a bit, and she had to do his jaw again."
SUBJECT = "The Tin Woodman rusted in the forest with his axe raised, The Wonderful Wizard of Oz by L. Frank Baum, 1900: Dorothy, Toto, the Scarecrow, the oil can, no heart."
ORIGIN = {
    "maker": "a tinsmith, a bit at a time",
    "today": "somebody has heard him groaning",
    "needs": "his can, it is on the shelf",
}
LEAF, TIN, COAT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for h in range(13):                                                       # somebody made of tin
        y = -500 + 78 * h; R = 510 + 26 * math.sin(math.pi * h / 12); k = 40
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; p = P(math.sin(a) * R, y, 20 - math.cos(a) * R * 0.94)
            if p[2] < 0 and math.hypot(p[0] / 1.0, (y + 20) / 1.02) < 420: continue
            fill(w, p, P(math.sin(a), 0, -math.cos(a)), UP, (math.tau * R / k * 0.96, 19, 75), W.BLUE if h in (0, 12) and i % 2 else COAT if (i * 7 + h * 3) % 29 == 0 else TIN, "he was made of tin", 446, 1130)
    for i in range(34): a = math.tau * i / 34; fill(w, P(math.cos(a) * 452, -20 + math.sin(a) * 452, -455 + 0.00035 * (math.cos(a) * 452) ** 2), W.unit(P(math.cos(a) * 0.4, math.sin(a) * 0.4, -1)), P(-math.sin(a), math.cos(a), 0), (52, 30, 74), W.BLUE if i % 3 == 0 else LEAF, "there was not a heart in it any more", 446, 1130)
    for q, (R, y) in enumerate(((470, 545), (380, 590), (280, 625), (190, 650))): [fill(w, P(math.cos(a) * R, y, math.sin(a) * R + 20), P(math.cos(a) * 0.4, 1, math.sin(a) * 0.4), P(-math.sin(a), 0, math.cos(a)), (100, 18, math.tau * R / (32 - 6 * q) * 0.95), W.BLUE if i % 5 == 0 else TIN, "he was made of tin", 446, 1130) for i, a in enumerate([math.tau * z / (32 - 6 * q) for z in range(32 - 6 * q)])]
    for h in range(5): [fill(w, P(math.sin(a) * 124, 690 + 44 * h, 10 - math.cos(a) * 124), P(math.sin(a), 0, -math.cos(a)), UP, (52, 16, 42), COAT if h == 0 else W.BLUE if h == 4 else TIN, "his head from side to side", 446, 1130) for a in [math.tau * z / 14 for z in range(14)]]
    [ball(P(g * 48, 812, -126), 20, W.BLUE, "his head from side to side", 13, 11) for g in (-1, 1)]; [fill(w, P(0, 776 - 6 * m, -140 - 34 * m), P(0, 1, 0), Z, (28 - 6 * m, 26 - 6 * m, 32), LEAF, "his head from side to side", 446, 1130) for m in range(3)]; [fill(w, P(24 * (m - 2), 722 - 3 * abs(m - 2), -132), -Z, X, (18, 18, 21), COAT, "she had to do his jaw again", 446, 1130) for m in range(5)]
    for h in range(5): R = 178 - 40 * h; [fill(w, P(math.sin(a) * R, 900 + 34 * h, 10 - math.cos(a) * R), P(math.sin(a), 1.1, -math.cos(a)), P(-math.sin(a), 1, math.cos(a)), (math.tau * R / 14 * 0.92, 15, 46), W.BLUE if h == 0 else TIN, "his head from side to side", 446, 1130) for a in [math.tau * z / 14 for z in range(14)]]
    tube(w, [P(500, 440, 0), P(690, 480, -100), P(780, 620, -180), P(700, 740, -230)], [92, 74, 66, 58], TIN, "he had got his axe up in the air", 11, 44, lambda t, k: COAT if k in (4, 5) else W.BLUE if k == 0 else TIN); rod(P(760, 660, -290), P(450, 890, -330), 26, LEAF, "he had got his axe up in the air", 44); [fill(w, P(440 - 46 * q + 30 * z, 880 - 56 * z * (0.6 + 0.25 * q) - 50 * q, -330), -Z, P(-0.7, -0.7, 0), (54, 20 - 3 * q, 52), W.BLUE if q == 2 else COAT, "he had got his axe up in the air", 446, 1130) for q in range(3) for z in (-1, 0, 1) if np.linalg.norm(P(440 - 46 * q + 30 * z, 880 - 56 * z * (0.6 + 0.25 * q) - 50 * q, -330)) < 1100]
    tube(w, [P(-500, 440, 0), P(-700, 270, -90), P(-740, 30, -170), P(-660, -180, -290)], [92, 74, 66, 58], TIN, "knocked on the front of himself", 11, 44, lambda t, k: COAT if k in (5, 6) else W.BLUE if k == 0 else TIN); [tube(w, [P(-650, -190, -300), P(-600 + 20 * z, -260, -340 - 26 * z), P(-560 + 20 * z, -300, -380 - 26 * z)], [22, 20, 14], TIN, "knocked on the front of himself", 6, 34) for z in range(3)]
    for g in (-1, 1): tube(w, [P(250 * g, -540, 0), P(256 * g, -690, -20), P(250 * g, -880, -30)], [128, 104, 112], TIN, "and he was not moving", 13, 46, lambda t, k: COAT if k == 3 else W.BLUE if k == 6 else TIN); [fill(w, P(250 * g + 60 * x, -935, -60 - 62 * z), UP, X, (56, 40, 56), W.BLUE if z == 3 else TIN, "and he was not moving", 446, 1130) for x in (-1, 0, 1) for z in range(4)]
    gl = P(360, -935, -590); man(w, gl, UP, W.unit(P(-0.6, 0, 0.5)), COAT, 1.6, ((1.5, 1.7), (0.6, 0.3)), 0.4, hat=None, part="she did his neck first"); [fill(w, gl + UP * (150 - 44 * h) + P(math.cos(q), 0, math.sin(q)) * (46 + 22 * h), P(math.cos(q), 0.3, math.sin(q)), UP, (math.tau * (46 + 22 * h) / 12 * 0.93, 12, 42), W.BLUE if (z + h) % 2 else COAT, "she did his neck first", 446, 1130) for h in range(3) for z, q in enumerate([math.tau * v / 12 for v in range(12)])]; cn = gl + P(-120, 300, 40); ball(cn, (46, 30, 46), LEAF, "it was in his house, on the shelf", 22, 12); rod(cn, cn + P(-110, 90, 40), 12, W.BLUE, "it was in his house, on the shelf", 32)
    st = P(-380, -935, -590); man(w, st, UP, W.unit(P(0.6, 0, 0.5)), LEAF, 1.75, ((1.3, 1.9), (1.0, 1.7)), 0.7, hat=COAT, part="somebody made of straw"); [fill(w, st + UP * y + P(math.cos(q), 0, math.sin(q)) * R, P(math.cos(q), -0.4, math.sin(q)), UP, (11, 10, 50), W.BLUE if z % 3 == 0 else LEAF, "somebody made of straw", 446, 1130) for y, R in ((190, 70), (60, 60)) for z, q in enumerate([math.tau * v / 9 for v in range(9)])]
    beast(w, P(70, -900, -600), UP, W.unit(P(-0.5, 0, 0.8)), COAT, 0.55, part="a girl and a dog")
    for n, (a, R) in enumerate(((20, 900), (52, 940), (90, 900), (128, 940), (160, 900), (196, 900))):
        a = math.radians(a); b = P(math.cos(a) * R, -900, math.sin(a) * R); b = b * min(1, 1060 / np.linalg.norm(b)) if b[1] < -899 and 0 else P(math.cos(a) * 640, -900, math.sin(a) * 600); t_ = P(math.cos(a) * 900, 0, math.sin(a) * 880); tp = P(math.cos(a) * 880, 480, math.sin(a) * 850); tube(w, [b, (b + t_) / 2 + P(0, 0, 0), t_, tp], [92, 74, 60, 40], COAT, "they were going along in the wood", 9, 62, lambda t, k: W.BLUE if k % 5 == 4 else COAT); [ball(tp * 0.98 + P(150 * math.cos(q + n), 60 * math.sin(q * 2) - 60, 150 * math.sin(q + n)), (120, 76, 120), LEAF, "they were going along in the wood", 52, 14, lambda q_: W.BLUE if q_[1] < -0.5 else LEAF) for q in (0, 2.1, 4.2)]
    hu = P(-840, -640, 330) * 0.92; [fill(w, hu + P(62 * x, 62 * y, -124), -Z, UP, (59, 20, 59), W.BLUE if (x, y) in ((0, 0), (1, 0)) else COAT if (x + y) % 2 else LEAF, "he could see the house", 446, 1130) for x in range(-2, 3) for y in range(-2, 3)]; [fill(w, hu + P(g * (90 - 44 * m) , 180 + 50 * m, -110), P(g, 1, -0.4), P(g, -1, 0), (120, 16, 66), COAT, "he could see the house", 446, 1130) for g in (-1, 1) for m in range(3)]
    for i in range(210): a = i * W.GOLDEN; r = 1010 * math.sqrt((i + 0.5) / 210); p = P(math.cos(a) * r, -962, math.sin(a) * r); fill(w, p, UP + P(0.12 * math.sin(i * 2), 0, 0), P(math.cos(i), 0, math.sin(i)), (84, 15, 80), W.BLUE if i % 7 == 0 else COAT if i % 4 == 0 else LEAF, "and it came on to rain", 446, 1130) if np.linalg.norm(p) < 1110 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his head from side to side", "she had to do his jaw again", "he had got his axe up in the air", "it was in his house, on the shelf", "she did his neck first", "somebody made of straw", "a girl and a dog", "there was not a heart in it any more", "knocked on the front of himself")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "head": eye([-420, 860, -1360], [60, 380, 0], 74),
    "friends": eye([30, -560, -1680], [0, -720, 0], 60),
    "side": eye([1180, 200, -700], [0, 0, 0], 92),
}
PARTS = {"nucleus": "Bells", "membrane": "Woodside", "cytoplasm": ("Heart", "even"), "sky": "Redwoods"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 3), ("Beetle", "Time", 3))]
HIVES = []
