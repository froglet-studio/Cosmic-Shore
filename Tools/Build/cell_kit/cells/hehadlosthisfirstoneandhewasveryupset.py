"""He has got a stone on his head and he is walking to London.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadlosthisfirstoneandhewasveryupset"
SEED = 3770
NAME = "It Was So That He Would Stay the Same and He Did"
DESCRIPTION = "There was a man, and he was a postman, sort of, and he walked. And he walked to London with somebody's letters, and he walked back. And he was a bit too heavy. And he read that you ought to have a steady weight. And he found a stone in the road, and it was a nice one, and it was twenty three pounds, and that was how much he had to lose. And he put it on his head. And he thought, now when I am thinner I will still weigh the same, and it will not be a shock. And he walked home with it. And he put it down to have his tea, and he picked it up again. And people said, why have you got a stone on your head. And he said, it is the difference. And he lived in a cottage that he had built, and it was all stones that he had carried home on his head, one at a time, and he had got used to it. And when the last one was in he did not feel right. So he kept one on. And he had a hat with a flat top. And somebody asked him about it when he was very old, and he was a hundred and four. And he said, it was so that I would not miss it. And they had a photograph, no, it was a drawing, because there were not any. And he is walking along, and he has got a stick, and he has got a bag, and the stone is up there. And he does not look as if he has noticed. And it is quite a big one."
SUBJECT = "Simeon Ellerton of Craike in Durham, 1695 to 1799, a pedestrian messenger who carried a stone on his head."
ORIGIN = {
    "maker": "a man who was a bit too heavy",
    "today": "he is on his way home, and he has not noticed",
    "needs": "a hat with a flat top",
}
COAT, LONDON, STONES = W.TEAMS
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
    # he put it on his head, and it is the core, and he is walking along underneath
    b = P(0, -985, -30); f = W.unit(P(-0.55, 0, -0.83)); s_ = np.cross(UP, f); k = 1.0
    hp = b + UP * 210; ch = b + UP * 400 
    for e in (-1, 1): kn = b + UP * 110 + f * 60 * e + s_ * 44 * e; ft = b + f * 120 * e + s_ * 44 * e + UP * (16 if e > 0 else 40); tube(w, [hp + s_ * 40 * e, kn, ft], [48, 36, 28], LONDON, "he walked to London with somebody's letters", 9, 38, lambda t, k: W.BLUE if t > 0.86 else LONDON); fill(w, ft + f * 24 - UP * 14, UP, f, (50, 26, 92), STONES, "he walked to London with somebody's letters", 446, 1130)
    tube(w, [hp - UP * 60, hp, ch, ch + UP * 46], [128, 104, 112, 66], COAT, "there was a man and he was a postman", 14, 42, lambda t, k: W.BLUE if k == 1 else COAT)
    for m in range(5): fill(w, hp + UP * (10 + 38 * m) + f * 116, f, UP, (18, 12, 22), STONES, "there was a man and he was a postman", 446, 1130)
    h = ch + UP * 116; hd(h, 72, f, W.BLUE, STONES, "he does not look as if he has noticed")
    disc(h + UP * 66, UP, 168, COAT, "he had a hat with a flat top", 46, 13, lambda t: W.BLUE if t > 0.86 else COAT)
    for e, (q1, q2) in zip((-1, 1), ((P(-0.2, -120, 0), P(0.5, -200, 0)), (P(0.3, -110, 0), P(1.1, -140, 0)))): sh = ch + s_ * 118 * e; el = sh + f * 60 * q1[0] * 3 + UP * q1[1] + s_ * 34 * e; ha = sh + f * 110 * q2[0] + UP * q2[1] + s_ * 30 * e; tube(w, [sh, el, ha], [40, 34, 26], COAT, "there was a man and he was a postman", 8, 38, lambda t, k: W.BLUE if t > 0.9 else COAT)
    st = ch + s_ * 148 + f * 130 - UP * 130; rod(st + UP * 30, P(st[0], -985, st[2]) + f * 40, 16, STONES, "he has got a stick and he has got a bag", 50)
    bg = hp - s_ * 150 - UP * 10; [fill(w, bg + s_ * -26 * i + UP * (30 * j_) , -s_, UP, (110, 14, 29), W.BLUE if j_ == 1 else LONDON, "he has got a stick and he has got a bag", 446, 1130) for i in (0, 1) for j_ in (-1, 0, 1)]; [fill(w, bg + UP * 90 + (ch + s_ * 60 - bg - UP * 90) * (i + 0.5) / 7 + f * 92, f, W.unit(ch + s_ * 60 - bg - UP * 90), (24, 11, 40), LONDON, "he has got a stick and he has got a bag", 446, 1130) for i in range(7)]
    # the road goes round, and it is stones, and he walked home with one every time
    for r in range(3):
        R = 520 + 116 * r; kk = round(math.tau * R / 108); [fill(w, P(math.cos(a) * R, -770 + 60 * math.sin(2 * a) + 0.08 * R, math.sin(a) * R), W.unit(UP + 0.12 * P(math.sin(5 * n), 0, math.cos(3 * n))), P(-math.sin(a), 0, math.cos(a)), (100, 14, math.tau * R / kk * 0.88), W.BLUE if (n * 5 + r) % 7 == 0 else STONES if (n + r) % 3 else COAT, "he found a stone in the road", 446, 1130) for n in range(kk) for a in [math.tau * (n + 0.5 * (r % 2)) / kk] if abs(math.cos(a) * R) + max(0, -math.sin(a) * R - 200) > 210 or math.sin(a) > 0.5]
    # he lived in a cottage that he had built, and it was all stones
    c = P(-690, -640, 60)
    for m in range(8):
        for n in range(20): v = n / 20 * 4; sd = int(v); u = (v - sd) * 2 - 1 + 0.1 * (m % 2); o = (P(0, 0, -1), X, P(0, 0, 1), -X)[sd]; t = np.cross(UP, o); q = c + o * (165 if sd % 2 == 0 else 180) + t * u * 160 + UP * (30 + 56 * m); dr = sd == 0 and m < 4 and abs(u) < 0.3; (fill(w, q, W.unit(o + P(math.sin(7 * n + m), math.cos(5 * n), 0) * 0.15), t, (50, 26, 60), LONDON if sd == 0 and m == 5 and abs(abs(u) - 0.6) < 0.2 else W.BLUE if (n * 3 + m) % 7 == 0 else STONES, "a cottage that he had built and it was all stones", 446, 1130) if not dr and np.linalg.norm(q) < 1100 else None)
    for e in (-1, 1): [fill(w, c + UP * (500 + 62 * i - 20) + Z * e * (190 - 66 * i) + X * (-160 + 80 * j_), W.unit(P(0, 0.75, 0.75 * e)), X, (88, 12, 75), W.BLUE if (i + j_) % 4 == 0 else COAT, "a cottage that he had built and it was all stones", 446, 1130) for i in range(3) for j_ in range(5) if np.linalg.norm(c + UP * (480 + 62 * i) + Z * e * (190 - 66 * i) + X * (-160 + 80 * j_)) < 1090]
    # and London, with a dome on it
    L_ = P(700, -560, 260)
    for n in range(16): v = math.tau * n / 16; o = P(math.cos(v), 0, math.sin(v)); [fill(w, L_ + o * 116 + UP * (60 + 74 * m), o, UP, (36 if m < 5 else 44, 13, 70), W.BLUE if (n + m) % 4 == 0 else LONDON, "he walked to London", 446, 1130) for m in range(6)]
    ball(L_ + UP * 560, P(126, 142, 126), LONDON, "he walked to London", 74, 13, lambda q: W.BLUE if q[1] > 0.86 else LONDON); rod(L_ + UP * 710, L_ + UP * 830, 14, COAT, "he walked to London", 40)
    for n in range(12): a = math.radians(-22 + 7.4 * n); q = P(math.cos(a) * 900, -600, math.sin(a) * 900); H = 2 + (n * 5) % 4; [fill(w, q + UP * (62 * m), -P(math.cos(a), 0, math.sin(a)), UP, (96, 14, 58), W.BLUE if (m + n) % 3 == 0 else LONDON, "he walked to London", 446, 1130) for m in range(H) if np.linalg.norm(q + UP * 62 * m) < 1100]
    # and people said, why have you got a stone on your head
    for n, (x, z, C_) in enumerate(((330, -700, LONDON), (440, -620, COAT), (-420, -690, STONES))): q = P(x, -745, z); g = W.unit(P(-x, 0, 500)); man(w, q, UP, g, C_, 1.05, ((1.2, 1.9), (0.3, 0.5)), 0.0, part="why have you got a stone on your head"); hd(q + UP * 206, 36, W.unit(g + UP * 0.6), W.BLUE, C_, "why have you got a stone on your head")
    # clouds
    for x, y, z in ((-460, 720, 240), (420, 780, 120), (0, 800, 520)): [fill(w, P(x, y, z) + q * P(150, 40, 80), W.unit(q * P(0.4, 1, 0.6)), X, (34, 10, 74), W.BLUE if i % 3 else STONES, "it is quite a big one", 446, 1130) for i, q in enumerate(W.fibonacci(40)) if np.linalg.norm(P(x, y, z) + q * P(150, 40, 80)) < 1080]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he does not look as if he has noticed", "a cottage that he had built and it was all stones", "why have you got a stone on your head", "he walked to London")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "man": eye([-500, -500, -1800], [0, -640, -60], 48),
    "cottage": eye([-900, -100, -1500], [-680, -380, 20], 46),
    "london": eye([900, 0, -1600], [700, -260, 200], 48),
}
PARTS = {"nucleus": "Druse", "membrane": "Climbers", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pterosaur", "Space", 2), ("Tyrannosaurus", "Charge", 2), ("Pachycephalosaurus", "Time", 2), ("Triceratops", "Mass", 2), ("Weta", "Space", 4))]
HIVES = []
