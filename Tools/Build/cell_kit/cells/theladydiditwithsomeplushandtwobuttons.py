"""He is a bear, and he is the president, and he has got a button for an eye.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theladydiditwithsomeplushandtwobuttons"
SEED = 3810
NAME = "They Had Tied It to a Tree for Him and He Would Not"
DESCRIPTION = "There was a president, and he had little glasses, and he had a great many teeth. And he went hunting for a bear. And everybody had got one but him. And it was three days. And he was the president, and it was awkward. So some of them went off with the dogs, and they found one, and it was old, and it was tired, and it had got a bad leg. And they tied it to a willow tree. And they blew a horn. And they said, there you are, Mr President. And he looked at it. And it looked at him. And he said, no. He said that he could not look his children in the face. And there was a man who drew for the paper, and he drew it. And he did the bear a bit smaller, because it looked better. And the next day he did it smaller than that. And it had round ears, and it looked as if it was going to cry. And in Brooklyn there was a man with a sweet shop, and he had a wife, and she could sew. And she saw it, and she got some brown plush, and she stuffed it, and she put on two shoe buttons. And they put it in the window with the newspaper next to it. And somebody wanted it. And then twelve people wanted it. And he wrote to the president, and he said, can we call it after you. And he wrote back, and he said that he did not think that his name would be worth much to the bear business. But they could. And he did not like being called that. And there is one on every bed. And it does not know anything about it."
SUBJECT = "President Theodore Roosevelt refusing to shoot a tied bear in Mississippi in 1902, and Rose and Morris Michtom's teddy bear."
ORIGIN = {
    "maker": "a president, and a lady who could sew",
    "today": "he has said no, and it is looking at him",
    "needs": "a cuddle",
}
SWAMP, HUNT, BEAR = W.TEAMS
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
    # he is a bear, and he has got a button for an eye, and the core is his tummy
    def fur(t, k): return W.BLUE if (k * 5 + int(t * 30)) % 12 == 0 else BEAR
    for m in range(12):
        ph = math.pi * (m + 0.5) / 12; k = max(6, round(38 * math.sin(ph)))
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(math.cos(a) * math.sin(ph), math.cos(ph), math.sin(a) * math.sin(ph)); q = o * P(570, 560, 520) + P(0, -30, 60)
            if (o[2] < -0.45 and math.hypot(o[0], o[1]) < 0.86) or np.linalg.norm(q) < 470: continue
            fill(w, q, W.unit(o), P(-math.sin(a), 0, math.cos(a)), (138, 8, math.tau * 560 * math.sin(ph) / k * 0.92), fur(m / 12, n), "it had round ears and it looked as if it was going to cry", 446, 1130)
    hc = P(0, 740, -40); ball(hc, P(270, 220, 220), BEAR, "it had round ears and it looked as if it was going to cry", 66, 10, lambda q: W.BLUE if (q[0] * 7 + q[1] * 11) % 5 < 0.5 else BEAR, lambda q: np.linalg.norm(hc + q * 220) < 1050); sn = hc + P(0, -50, -210); ball(sn, P(110, 86, 90), W.BLUE, "it had round ears and it looked as if it was going to cry", 36, 11); ball(sn + P(0, 30, -90), P(36, 25, 18), HUNT, "it had round ears and it looked as if it was going to cry", 18, 11); [fill(w, sn + P(0, -20 - 24 * i, -92), -Z, UP, (11, 11, 22), HUNT, "it had round ears and it looked as if it was going to cry", 446, 1130) for i in range(2)]
    for e in (-1, 1): c = hc + P(110 * e, 46, -186); disc(c - Z * 16, W.unit(P(0.25 * e, 0.1, -1)), 40, HUNT, "the lady did it with some plush and two buttons", 20, 13); [fill(w, c - Z * 32 + P(13 * x, 13 * y, 0), -Z, X, (9, 9, 9), W.BLUE, "the lady did it with some plush and two buttons", 446, 1130) for x in (-1, 1) for y in (-1, 1)]; ea = hc + P(230 * e, 200, 30); disc(ea, W.unit(P(0.2 * e, 0, -1)), 96, BEAR, "it had round ears and it looked as if it was going to cry", 40, 34, lambda t: HUNT if t < 0.55 else BEAR) if np.linalg.norm(ea) < 1040 else None
    for e in (-1, 1): tube(w, [P(480 * e, 330, 0), P(700 * e, 160, -120), P(800 * e, -80, -260), P(760 * e, -240, -330)], [130, 132, 122, 90], BEAR, "it was brown plush and she stuffed it", 14, 60, fur, th=9); tube(w, [P(330 * e, -470, -60), P(480 * e, -600, -300), P(540 * e, -610, -500)], [150, 140, 128], BEAR, "it was brown plush and she stuffed it", 14, 60, fur, th=9); disc(P(552 * e, -612, -560), W.unit(P(0.12 * e, 0.05, -1)), 118, HUNT, "it was brown plush and she stuffed it", 40, 12, lambda t: W.BLUE if 0.4 < t < 0.7 else HUNT)
    for i in range(9): fill(w, P(-22 if i % 2 else 22, 470 - 0 * i, -300) if False else P(0, 500 - 0, -330) + P((i - 4) * 46, -20 * abs(i - 4) ** 0.5, 20 * abs(i - 4)), W.unit(P(0.1 * (i - 4), -0.2, -1)), UP, (42, 13, 46 if i % 2 else 66), HUNT if i % 2 else W.BLUE, "the lady did it with some plush and two buttons", 446, 1130)
    # they had tied it to a willow tree
    for n in range(9):
        a = math.radians(-6 + 24 * n); c = P(math.cos(a) * 880, -640, math.sin(a) * 880); tube(w, [c, c + UP * 260, c + UP * 480], [46, 36, 24], HUNT, "they tied it to a willow tree", 8, 54, lambda t, k: W.BLUE if k == 1 else HUNT) if n % 2 == 0 else None
        for i in range(9): v = math.tau * i / 9; p0 = c + UP * 500; R = 130 + 40 * (i % 2); [fill(w, p0 + P(math.cos(v), 0, math.sin(v)) * R * min(1, 0.35 + 0.35 * j_) + UP * (90 - 70 * j_ - 14 * j_ * j_ * 0), W.unit(P(math.cos(v), 0.4 if j_ < 1 else 0, math.sin(v))), W.unit(P(0.2 * math.cos(v), -1, 0.2 * math.sin(v))), (30, 9, 64), W.BLUE if j_ == 5 else SWAMP, "they tied it to a willow tree", 446, 1130) for j_ in range(6) if np.linalg.norm(p0 + P(math.cos(v), 0, math.sin(v)) * R + UP * 90) < 1090] if n % 2 == 0 else None
    for i in range(20): fill(w, P(-620 + 65 * i, -250 - 90 * math.sin(math.pi * i / 19), -440 - 60 * math.sin(math.pi * i / 19)), -Z, W.unit(P(1, -0.4 * math.cos(math.pi * i / 19), 0)), (18, 16, 58), W.BLUE if i % 2 else SWAMP, "they blew a horn", 446, 1130) if False else None
    # he had little glasses, and he had a great many teeth, and he said no
    b = P(-300, -900, -600); b = P(-170, -870, -680); g = W.unit(P(0.35, 0, -1)); s_ = np.cross(UP, g); man(w, b, UP, g, HUNT, 1.65, ((0.6, 1.2), (1.0, 2.2)), 0.3, part="he said that he could not look his children in the face"); h = b + UP * 323; hd(h, 55, g, W.BLUE, HUNT, "he said that he could not look his children in the face"); [disc(h + g * 58 + s_ * 23 * e + UP * 12, g, 18, SWAMP, "he had little glasses and he had a great many teeth", 13, 9) for e in (-1, 1)]; [fill(w, h + g * 60 + s_ * (11 * (i - 2.5)) - UP * 28, g, UP, (9, 12, 19), W.BLUE, "he had little glasses and he had a great many teeth", 446, 1130) for i in range(6)]; [fill(w, h + g * 60 + s_ * 22 * e - UP * 10, W.unit(g + UP * 0.3), s_, (13, 15, 40), BEAR, "he had little glasses and he had a great many teeth", 446, 1130) for e in (-1, 1)]; disc(h + UP * 44, UP, 104, SWAMP, "he had little glasses and he had a great many teeth", 32, 11, lambda t: W.BLUE if t > 0.85 else SWAMP); ball(h + UP * 66, P(50, 40, 50), SWAMP, "he had little glasses and he had a great many teeth", 21, 9)
    rod(b - s_ * 120 + UP * 10, b - s_ * 130 + UP * 330, 15, BEAR, "he said that he could not look his children in the face", 50)
    # and there was a man who drew for the paper
    b = P(200, -860, -610); g = W.unit(P(-0.6, 0, -0.75)); s_ = np.cross(UP, g); sit(w, b + UP * 60, g, SWAMP, 1.45, ((1.1, 1.6), (1.1, 1.3)), "there was a man who drew for the paper and he drew it"); hd(b + UP * 240, 45, g, W.BLUE, HUNT, "there was a man who drew for the paper and he drew it"); q = b + g * 140 + UP * 160; nn = W.unit(-Z * 0.8 + UP * 0.5); uu = W.unit(UP - nn * nn[1]); s2 = np.cross(nn, uu); [fill(w, q + s2 * 46 * x + uu * 46 * y, nn, uu, (43, 11, 43), W.BLUE, "there was a man who drew for the paper and he drew it", 446, 1130) for x in (-1, 0, 1) for y in (-1, 0, 1)]; ball(q - uu * 16 + nn * 14, P(26, 26, 9), BEAR, "there was a man who drew for the paper and he drew it", 14, 9); ball(q + uu * 26 + nn * 14, P(20, 18, 9), BEAR, "there was a man who drew for the paper and he drew it", 12, 9); [ball(q + uu * 46 + s2 * 18 * e + nn * 14, 9, BEAR, "there was a man who drew for the paper and he drew it", 8, 9) for e in (-1, 1)]
    for r in range(6): R = 350 + 122 * r; k = round(math.tau * R / 122); [fill(w, P(math.cos(a) * R, -890 + (190 if math.sin(a) > -0.05 else 0) + 10 * math.sin(4 * a), math.sin(a) * R), W.unit(UP + 0.08 * P(math.sin(5 * n), 0, math.cos(3 * n))), P(-math.sin(a), 0, math.cos(a)), (116, 11, math.tau * R / k * 0.92), W.BLUE if (n * 2 + r) % 8 == 0 else HUNT if r % 3 == 1 else SWAMP, "and it had got a bad leg", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 890 - (190 if math.sin(a) > -0.05 else 0)) < 1108]
    for i in range(50): a = i * 2.39996; R = 520 + 420 * ((i * 0.618) % 1); q = P(math.cos(a) * R, -640 if math.sin(a) > -0.05 else -830, math.sin(a) * R); ([fill(w, q + P(12 * j_, 40, 0), W.unit(P(math.cos(i), 0, math.sin(i))), W.unit(P(0.25 * (j_ - 1), 1, 0.1)), (13, 9, 92), SWAMP, "and it had got a bad leg", 446, 1130) for j_ in range(3)] if np.linalg.norm(q) < 1060 and abs(q[0]) > 420 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had little glasses and he had a great many teeth", "he said that he could not look his children in the face", "there was a man who drew for the paper and he drew it", "it had round ears and it looked as if it was going to cry")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "president": eye([-50, -450, -1700], [-60, -620, -660], 42),
    "face": eye([-200, 650, -1650], [0, 640, -100], 50),
    "side": eye([1400, 200, -1450], [0, 0, 0], 66),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Cartwheels", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Peafowl", "Charge", 4), ("Caprella", "Time", 4), ("Sloth", "Mass", 2), ("Casuarius", "Space", 2), ("SwordBill", "Space", 4))]
HIVES = []
