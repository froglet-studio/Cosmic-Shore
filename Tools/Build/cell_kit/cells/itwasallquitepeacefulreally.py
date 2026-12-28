"""It is a lion and it has got hold of somebody.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasallquitepeacefulreally"
SEED = 3549
NAME = "He Was in the Lion and He Was Not Even Bothered"
DESCRIPTION = "It had been eating the sheep, and everybody was sick of it. So they all went up the hill, and he had got a gun, and he fired it, and he fired it again. And they said, it is dead, it is dead. And he said, wait a minute, I am just putting some more in. And then somebody shouted. And he looked round, and it was in the air. And it got him by the shoulder, and it shook him, like a dog does with a slipper. And he thought that it was going to be awful, and it was not. It all went soft. And he was not frightened, and it did not hurt a bit, and it was like being nearly asleep. And he had a look at the lion, and it had its paw on the back of his head, so he moved his head over a bit, because it was heavy. And he thought, I wonder if it is like this for the mice. And then a man called Mebalwe went for it, and it bit him, and it bit another one, and then it remembered that it was dead. And his arm was in bits, and he set it himself. And it was never right. And thirty years after that they brought him home, and nobody could tell if it was him. And somebody had a look at the arm."
SUBJECT = "David Livingstone mauled by a lion at Mabotsa in February 1844, his account of feeling no pain or terror, a sort of dreaminess; saved by Mebalwe; his body identified in London in 1874 by the badly healed humerus."
ORIGIN = {
    "maker": "it had been about the sheep to begin with",
    "today": "it has got to the shoulder",
    "needs": "Mebalwe, who is on his way",
}
LION, FOLK, GRASS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    bk = [P(-520, 560, 0), P(-180, 620, 30), P(220, 610, 40), P(560, 520, 30), P(720, 330, 10)]   # and it was a lion, and it was in the air
    tube(w, bk, [190, 168, 156, 176, 128], LION, "it was in the air", 21, 60, lambda t, k: W.BLUE if (k * 5 + int(t * 20) * 3) % 23 == 0 else LION, 10)
    for z, dx in ((-190, 0), (190, 60)):
        tube(w, [P(-580 + dx, 480, z), P(-680 + dx, 180, z * 1.2), P(-640 + dx, -180, z * 1.3), P(-690 + dx, -560, z * 1.35), P(-790 + dx, -610, z * 1.4)], [122, 92, 72, 66, 62], LION, "it was in the air", 13, 58, lambda t, k: W.BLUE if (k * 3 + int(t * 19)) % 19 == 0 else LION, 10)
        tube(w, [P(680 - dx, 380, z), P(800 - dx, 90, z * 1.2), P(640 - dx, -200, z * 1.3), P(730 - dx, -560, z * 1.35), P(620 - dx, -610, z * 1.4)], [142, 116, 68, 60, 58], LION, "it was in the air", 13, 58, lambda t, k: W.BLUE if (k * 3 + int(t * 19)) % 19 == 0 else LION, 10)
        for e, x in ((0, -790 + dx), (1, 620 - dx)): [tube(w, [P(x - 20, -610, z * 1.4 + 38 * g), P(x - 86, -630, z * 1.4 + 42 * g), P(x - 104, -668, z * 1.4 + 42 * g)], [18, 15, 6], W.BLUE, "it was heavy", 6, 26) for g in (-1, 0, 1)]
    tube(w, [P(790, 400, 0), P(960, 300, -60), P(1010, 60, -120), P(930, -140, -160)], [32, 26, 24, 22], LION, "it was in the air", 8, 50); ball(P(915, -190, -165), (54, 74, 54), FOLK, "it was in the air", 28, 13, lambda q: W.BLUE if q[1] < -0.6 else FOLK)
    hc = P(-560, 640, -300); f = W.unit(P(-0.25, -0.35, -1)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)   # and it had got a great big mane
    for r in range(4):
        R = 226 + 52 * r; k = round(math.tau * R / 70); [fill(w, hc - f * (30 + 56 * r) + (s_ * math.cos(a) + u_ * math.sin(a)) * R, f * 0.75 + (s_ * math.cos(a) + u_ * math.sin(a)) * 0.6, s_ * math.cos(a) + u_ * math.sin(a), (58, 15, 118), W.BLUE if (i + r) % 6 == 0 else FOLK if (i + r) % 2 else LION, "it had been eating the sheep", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (r % 2)) / k for z in range(k)])]
    ball(hc, (206, 214, 196), LION, "it had been eating the sheep", 48, 16, lambda q: W.BLUE if q @ u_ < -0.8 else LION); ball(hc + f * 196 - u_ * 24, (100, 74, 92), W.BLUE, "it had been eating the sheep", 34, 13); disc(hc + f * 296 + u_ * 12, f + u_ * 0.5, 34, GRASS, "it had been eating the sheep", 26, 20)
    for e in (-1, 1): disc(hc + f * 196 + s_ * e * 88 + u_ * 78, f + s_ * e * 0.3, 40, GRASS, "it had been eating the sheep", 24, 18, lambda t: FOLK if t < 0.4 else W.BLUE); ball(hc + s_ * e * 166 + u_ * 186, 50, LION, "it had been eating the sheep", 24, 13)
    [tube(w, [hc + f * 210 + s_ * e * 58 - u_ * 90, hc + f * 220 + s_ * e * 56 - u_ * 150], [17, 6], W.BLUE, "it got him by the shoulder", 6, 24) for e in (-1, 1)]
    mc = hc + f * 236 - u_ * 176                                              # and it did not hurt a bit
    tube(w, [mc + s_ * -70, mc + P(60, -90, -20), mc + P(70, -230, -10)], [56, 66, 54], FOLK, "it did not hurt a bit", 11, 42, lambda t, k: W.BLUE if 0.8 < t < 0.92 else FOLK); hd(mc + P(-190, -70, -30), 74, P(-0.3, 0.2, -1), FOLK, W.BLUE, "it did not hurt a bit")
    [tube(w, [mc + P(70 + 34 * e, -230, -10), mc + P(110 + 60 * e, -350, -30), mc + P(80 + 80 * e, -460, 10), mc + P(50 + 84 * e, -470, -60)], [34, 30, 27, 24], GRASS if e else FOLK, "it did not hurt a bit", 8, 38, lambda t, k: W.BLUE if t > 0.88 else GRASS) for e in (-1, 1)]; tube(w, [mc + P(-10, -70, -60), mc + P(-60, -190, -80), mc + P(-40, -290, -90)], [26, 23, 19], FOLK, "it did not hurt a bit", 7, 34, lambda t, k: W.BLUE if t > 0.86 else FOLK)
    ht = P(-330, -330, -470); disc(ht, P(0.5, 0.8, -0.4), 104, FOLK, "he moved his head over a bit", 34, 13, lambda t: W.BLUE if t > 0.75 else FOLK); ball(ht + P(26, 44, -20), 58, FOLK, "he moved his head over a bit", 26, 12)
    mb = P(330, -800, -600); man(w, mb, UP, P(-0.95, 0.1, -0.3), FOLK, 2.6, ((1.5, 2.2), (1.3, 1.8)), 0.9, part="a man called Mebalwe went for it"); rod(mb + P(110, 330, -100), mb + P(-330, 470, -120), 24, W.BLUE, "a man called Mebalwe went for it", 48, 3)
    for n, (x, y, z) in enumerate(((-60, -800, -640), (640, -770, -400), (850, -640, -80), (-880, -650, 60))): c = P(x, y, z); ball(c, (82, 60, 58), W.BLUE, "everybody was sick of it", 30, 14, lambda q: GRASS if (int(q[0] * 5) + int(q[1] * 5)) % 3 == 0 else W.BLUE); ball(c + P(-88, 34, -14), 32, FOLK, "everybody was sick of it", 20, 12); [rod(c + P(40 * a_, -50, 26 * b_), c + P(40 * a_, -110, 26 * b_), 17, FOLK, "everybody was sick of it", 28) for a_ in (-1, 1) for b_ in (-1, 1)]
    for r in range(13):                                                       # and they all went up the hill
        for i in range(-11, 12):
            x = i * 92; z = -800 + 128 * r; y = -900 + 170 * math.exp(-((x - 40) ** 2 + (z - 60) ** 2) / 420000.0) + 14 * math.sin(i * 1.7 + r); p = P(x, y, z)
            if np.linalg.norm(p) < 1120: fill(w, p, P(0.0005 * x, 1, 0.0005 * z), X, (122, 13, 86), W.BLUE if (i * 3 + r) % 11 == 0 else LION if (i + r * 2) % 9 == 0 else GRASS, "they all went up the hill", 446, 1130)
    for n in range(46): a = 2.399 * n; R = 560 + 380 * ((n * 0.7549) % 1); c = P(math.cos(a) * R, -790, math.sin(a) * R); [rod(c + P(18 * e, 0, 0), c + P(40 * e + 16 * math.sin(n), 110 + 40 * (n % 3), 0), 13, GRASS if e else W.BLUE, "they all went up the hill", 42) for e in (-1, 0, 1)] if np.linalg.norm(c + UP * -10) < 1120 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it did not hurt a bit", "it got him by the shoulder", "it had been eating the sheep", "it was heavy", "he moved his head over a bit", "a man called Mebalwe went for it", "everybody was sick of it", "it was in the air")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lion": eye([0, 100, -2050], [0, 20, 0], 78),
    "face": eye([-560, 460, -1550], [-240, 220, -60], 66),
    "hill": eye([620, -200, -1500], [60, -120, 0], 74),
}
PARTS = {"nucleus": "Bones", "membrane": "Thistles", "cytoplasm": ("Burr", "even"), "sky": "Savanna"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Beetle", "Mass", 3), ("Swift", "Space", 2))]
HIVES = []
