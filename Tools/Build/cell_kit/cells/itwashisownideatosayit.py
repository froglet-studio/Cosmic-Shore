"""It is a fox and there is somebody in his mouth.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwashisownideatosayit"
SEED = 3434
NAME = "He Only Opened It to Say So"
DESCRIPTION = "He had seven wives, and he was very handsome, he had got blue feet and white nails. And you could set your clock by him. And he had a bad dream, and it was orange, with black on its ears, and it was looking at him. And he told his wife. And she said, it is something that you have eaten. And she told him what to take for it. So he told her about all of the people in books who had not listened to their dreams, and it took a very long time. And then he felt better. And he was walking about in the cabbages. And there was somebody in there. And he said, do not go, I have only come for the singing. I knew your father, he used to shut his eyes when he did it. And so he got up on his toes and he put his neck out and he shut his eyes. And that was that. And he was off, over his shoulder, and they were all after him, the old lady, and the dogs, and the pig, and the bees had come out. And he said, up there, if I were you, I would turn round and tell them what I thought of them. And he said, I will."
SUBJECT = "The Nun's Priest's Tale from The Canterbury Tales by Geoffrey Chaucer: Chanticleer the cockerel, his hen Pertelote, the dream, Sir Russell the fox flatters him, carries him off and is tricked into opening his mouth."
ORIGIN = {
    "maker": "his mum and dad, in a hole, and he can not help it",
    "today": "he has been told that he ought to say something",
    "needs": "to keep his mouth shut",
}
FOX, YARD, COCK = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    up_ = [P(700, 260, 60), P(480, 470, -40), P(180, 610, -110), P(-160, 620, -150), P(-430, 540, -170), P(-620, 440, -180)]; tube(w, up_, [300, 214, 164, 138, 112, 78], FOX, "there is somebody in his mouth", 20, 66, lambda t, k: W.BLUE if k % 7 == 6 else FOX, 11); ball(P(-690, 430, -190), (74, 66, 72), YARD, "there is somebody in his mouth", 32, 15, lambda q: W.BLUE if q[1] > 0.7 else YARD)
    lw = [P(700, -120, 60), P(500, -400, -30), P(210, -560, -90), P(-120, -610, -120), P(-400, -560, -140), P(-540, -500, -150)]; tube(w, lw, [230, 150, 116, 98, 80, 46], FOX, "he only opened it to say so", 16, 62, lambda t, k: W.BLUE if t > 0.5 or k % 5 == 4 else FOX, 11)
    for m in range(9): t = m / 8; x = 330 - 830 * t; [fill(w, P(x, 470 - 34 * q - 60 * t * t + 30 * math.sin(math.pi * t), -230 + 20 * t), P(0, 0.1, -1), UP, (44 - 15 * q, 26 - 6 * q, 34), W.BLUE, "that was that", 446, 1130) for q in range(3 if m in (6, 7) else 2) if np.linalg.norm(P(x, 470 - 34 * q, -230)) > 455]; [fill(w, P(x * 0.86, -470 + 32 * q + 20 * math.cos(math.pi * t) * 0 - 30 * math.sin(math.pi * t), -230), P(0, -0.1, -1), UP, (42 - 15 * q, 25 - 6 * q, 32), W.BLUE, "that was that", 446, 1130) for q in range(2) if np.linalg.norm(P(x * 0.86, -470 + 32 * q, -230)) > 455]
    for m in range(9): t = m / 8; p = P(420 - 760 * t, -480 - 60 * math.sin(math.pi * t), 20 + 0 * m); fill(w, p, UP, X, (150 - 60 * t, 24, 88), YARD, "he only opened it to say so", 446, 1130) if np.linalg.norm(p) > 470 else None
    hd = P(800, 170, 120)
    rows(P(700, 90, 130), (330, 430, 330), 72, 11, "it was orange, with black on its ears", lambda q, m, i: W.BLUE if q[1] < -0.35 and q[2] < 0 else FOX, lambda q: np.linalg.norm(P(700, 90, 130) + q * P(330, 430, 330)) > 480 and np.linalg.norm(P(700, 90, 130) + q * P(330, 430, 330)) < 1080)
    for ex, ey in ((300, 670), (560, 600)):                                   # two ears
        for q in range(6): wd = 190 * (1 - 0.15 * q); [fill(w, P(ex + 26 * q + v * wd * 0.46, ey + 54 * q, -350 + 14 * q), P(-0.1, 0.1, -1), UP + P(0.3, 0, 0), (wd * 0.45, 24, 52), YARD if q > 3 else COCK if q in (1, 2) and v > 0 else FOX, "it was orange, with black on its ears", 446, 1130) for v in (-0.5, 0.5) if np.linalg.norm(P(ex + 26 * q + v * wd, ey + 54 * q, -340)) < 1100]
    ec = P(410, 440, -400); ball(ec, (128, 96, 40), COCK, "it was looking at him", 34, 16, lambda q: YARD if math.hypot(q[0] + 0.25, q[1]) < 0.40 and q[2] < 0 else COCK); [fill(w, ec + P(math.cos(a) * 146, math.sin(a) * 112, 10), Z, P(-math.sin(a) * 146, math.cos(a) * 112, 0), (26, 24, 56), W.BLUE, "it was looking at him", 446, 1130) for a in [math.tau * z / 14 for z in range(14)]]
    for m in range(5): [fill(w, P(640 - 20 * m, -20 - 74 * m, -200 - 20 * z), P(-0.2, 0, -1), P(0.5, -1, 0), (46, 12, 84), W.BLUE if z % 2 else FOX, "it was orange, with black on its ears", 446, 1130) for z in range(1)]
    tl = [P(840, -420, 420), P(640, -330, 700), P(300, -60, 850), P(-80, 220, 860), P(-360, 440, 760), P(-480, 640, 620)]; tube(w, tl, [80, 130, 180, 190, 140, 40], FOX, "he was off, over his shoulder", 15, 68, lambda t, k: W.BLUE if t > 0.78 else YARD if k % 6 == 5 else FOX, 18)
    cb = P(-640, 800, -330); tr = P(-900, 0, 60)                             # he only opened it to say so
    tube(w, [P(-900, -900, 60) * 0.9, P(-890, -300, 60), P(-850, 200, 60), P(-800, 560, -60), P(-600, 700, -300)], [92, 78, 68, 54, 36], YARD, "up there, if I were you", 10, 62, lambda t, k: W.BLUE if k % 6 == 3 else YARD); [ball(P(-880 + 60 * n, 440 + 80 * (n % 2), 160 + 90 * n), (110, 74, 100), COCK, "up there, if I were you", 50, 14) for n in range(3)]
    ball(cb, (112, 92, 84), COCK, "he was very handsome", 34, 15, lambda q: W.BLUE if q[1] < -0.6 else COCK); tube(w, [cb + P(70, 50, 0), cb + P(120, 120, -10), cb + P(130, 180, -20)], [62, 44, 38], COCK, "he was very handsome", 10, 34, lambda t, k: W.BLUE if k == 1 else COCK); ch = cb + P(140, 214, -30); ball(ch, 42, COCK, "he was very handsome", 20, 12); [fill(w, ch + P(-34 + 24 * m, 52 + 8 * (m % 2), 0), Z, UP, (22, 18, 44), YARD, "he was very handsome", 446, 1130) for m in range(4)]; [fill(w, ch + P(50 + 26 * m, 0 - 4 * m, -8), UP, X, (22 - 8 * m, 20 - 6 * m, 27), W.BLUE, "he was very handsome", 446, 1130) for m in range(2)]; fill(w, ch + P(34, -48, -10), Z, UP, (20, 14, 42), YARD, "he was very handsome", 446, 1130)
    [tube(w, [cb + P(-80, 40, 10 * (n - 3)), cb + P(-170 - 8 * n, 130 - 26 * n, 16 * (n - 3)), cb + P(-250 - 6 * n, 80 - 60 * n, 22 * (n - 3)), cb + P(-270, -40 - 60 * n, 26 * (n - 3))], [22, 28, 26, 9], (COCK, FOX, W.BLUE)[n % 3], "he had got blue feet and white nails", 6, 40) for n in range(6)]; [fill(w, cb + P(-10 - 40 * m, 10 - 20 * m, -88), P(0, 0, -1), P(-1, -0.4, 0), (74 - 12 * m, 12, 52), FOX if m % 2 else W.BLUE, "he was very handsome", 446, 1130) for m in range(3)]; [rod(cb + P(20 * g, -84, 0), cb + P(24 * g, -140, -10), 14, FOX, "he had got blue feet and white nails", 30) for g in (-1, 1)]
    ol = P(-460, -920, -560); tube(w, [ol, ol + UP * 90, ol + UP * 190, ol + UP * 260], [116, 88, 58, 46], COCK, "they were all after him", 13, 42, lambda t, k: W.BLUE if k in (0, 3) else COCK); ball(ol + UP * 312, 50, FOX, "they were all after him", 23, 12, lambda q: W.BLUE if q[2] > 0 or q[1] > 0.5 else FOX); tube(w, [ol + P(50, 230, 0), ol + P(130, 270, 10), ol + P(170, 340, 20)], [22, 19, 15], COCK, "they were all after him", 6, 32); rod(ol + P(170, 220, 20), ol + P(200, 520, 40), 14, YARD, "they were all after him", 44)
    for n in range(2): beast(w, P(-190 + 210 * n, -900, -620 + 40 * n), UP, W.unit(P(1, 0, 0.1)), (YARD, COCK)[n], 0.8, part="they were all after him")
    pg = P(300, -900, -560); ball(pg, (110, 72, 70), COCK, "they were all after him", 32, 13); ball(pg + P(112, 14, -4), 48, COCK, "they were all after him", 22, 12, lambda q: W.BLUE if q[0] > 0.6 else COCK)
    for n in range(9): a = n * 2.4; p = P(-100 + 260 * math.cos(a) * 1.2, -740 + 50 * math.sin(a * 1.3), -640 + 40 * math.sin(a)); ball(p, (22, 17, 17), FOX, "the bees had come out", 14, 10, lambda q: YARD if abs(q[0]) < 0.3 else FOX); [fill(w, p + P(0, 24, 12 * g), P(0, 1, g), X, (22, 7, 26), W.BLUE, "the bees had come out", 446, 1130) for g in (-1, 1)]
    for n in range(20): a = n * W.GOLDEN; r = 360 + 560 * math.sqrt((n + 0.5) / 20); c = P(math.cos(a) * r, -930, abs(math.sin(a) * r) * 0.9); ball(c + UP * 20, 34, W.BLUE, "walking about in the cabbages", 20, 12) if np.linalg.norm(c) < 1080 else None; [fill(w, c + UP * 14 + P(math.cos(q), 0, math.sin(q)) * 54, P(-math.cos(q), 1, -math.sin(q)), P(math.cos(q), 0.8, math.sin(q)), (52, 11, 58), COCK, "walking about in the cabbages", 446, 1130) for q in [math.tau * z / 6 for z in range(6)]] if np.linalg.norm(c) < 1070 else None
    for x in range(-12, 13): [fill(w, P(x * 88, -970, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else YARD if (x + z) % 2 else COCK, "I have only come for the singing", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -970, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was very handsome", "he had got blue feet and white nails", "it was looking at him", "that was that", "they were all after him", "the bees had come out", "it was orange, with black on its ears")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cock": eye([-900, 720, -1220], [-260, 260, 0], 78),
    "chase": eye([-120, -500, -1660], [0, -560, 0], 64),
    "bite": eye([-1160, 60, -760], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Onlyahat", "membrane": "Weathercocks", "cytoplasm": ("Feather", "even"), "sky": "Hamlet"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 4), ("Beetle", "Time", 3))]
HIVES = []
