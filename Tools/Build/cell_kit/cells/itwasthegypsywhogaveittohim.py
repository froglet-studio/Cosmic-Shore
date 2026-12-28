"""She has got wings and he has got a scarf.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasthegypsywhogaveittohim"
SEED = 3413
NAME = "He Had Been Told That It Would Only Stop Her Flying"
DESCRIPTION = "It was the morning of his wedding and he had gone to sleep in the chair with his kilt on. And he woke up, and there was somebody by the fire, and she had got little wings. And she kissed him on the head and she went up the chimney. And he looked up the chimney. And he had got a mother, and he had got Effie, and there was a cake. And there was an old lady in the corner, warming her hands. And he said, I am not having her in here. And he threw her out in the rain. And you should not do that. And they were all dancing, and he had got the ring in his hand, and she came in at the window, and nobody else could see her. And she took it off him and she ran. And he left his own wedding. And he went up into the wood after her, and it was full of them. And every time he put his hand out, she was somewhere else. She went up a tree. She brought him some water in her hands, and an egg. And he said, I only want to hold on to you for a minute. And there was the old lady again, and she had a pot on, and there was a lot of green smoke. And she had made him a scarf. And it was pink and it was very fine. And she said, put it round her shoulders and she will not be able to go. So he did. And she was so pleased with it. And then her wings came off, first one and then the other one, on the grass. And they make them come off with a hairpin and a bit of thread, and you still jump. And there is a wedding going by at the back. It is Effie, and it is his friend."
SUBJECT = "La Sylphide, romantic ballet by Taglioni and Bournonville: James the Scotsman, the sylph with wings, the witch Madge's poisoned scarf, Effie and Gurn's wedding procession."
ORIGIN = {
    "maker": "a witch, and she had been cold",
    "today": "it is round her shoulders",
    "needs": "him, only to hold on to for a minute",
}
TARTAN, WING, SCARF = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for i in range(84):                                                      # it was pink and it was very fine
        t = i / 83; a = -0.6 + math.tau * 1.55 * t; R = 640 + 90 * t + 34 * math.sin(t * 19); y = -470 + 1010 * t + 60 * math.sin(t * 13); c = P(math.sin(a) * R, y, -math.cos(a) * R * 0.92); d = W.unit(P(math.cos(a), 0.35 + 0.3 * math.cos(t * 13), 0.92 * math.sin(a))); o = W.unit(P(math.sin(a), 0, -math.cos(a))); b = W.unit(np.cross(d, o))
        if abs(c[1] - 10) < 270 and c[2] < 0 and abs(c[0]) < 440: continue
        [fill(w, c + b * 48 * z + o * 16 * math.sin(z * 1.6 + t * 40), W.unit(o + b * 0.35 * math.cos(z * 1.6 + t * 40)), d, (45, 14, 78), W.BLUE if abs(z) == 2 and i % 2 else SCARF, "it was pink and it was very fine", 446, 1130) for z in range(-2, 3) if 450 < np.linalg.norm(c + b * 48 * z) < 1095]
    for q in range(18): d = W.unit(P(0.25 + 0.5 * math.sin(q * 1.3), 0.2 - 0.5 * math.cos(q), -0.3)); b = P(690 + 14 * (q % 3), 470 - 14 * q, 240 - 20 * q) if 0 else P(-330 - 12 * q, -420 - 8 * (q % 2), -470); rod(b, b + P(-10 + 4 * (q % 3), -110 - 26 * (q % 3), -20), 13, W.BLUE if q % 3 == 0 else SCARF, "it was pink and it was very fine", 38)
    for g in (-1, 1):                                                         # she had got little wings
        for m in range(9):
            u = m / 8; a = math.radians(66 - 92 * u); d = P(g * math.cos(a), math.sin(a), 0.12); L = 6 + round(2 * math.sin(u * math.pi)); b = P(g * 200, 380 - 120 * u, 330) + d * 260
            [fill(w, b + d * (30 + 62 * q), P(-g * 0.3, 0.1, -1), d, (58 + 7 * q - (16 if q == L - 1 else 0), 14, 59), W.BLUE if q == L - 1 or q == 2 else WING if (q + m) % 5 else SCARF, "she had got little wings", 446, 1130) for q in range(L) if 450 < np.linalg.norm(b + d * (30 + 62 * q)) < 1095]
    hd = P(0, 650, -60); ball(hd, (108, 122, 110), WING, "there was somebody by the fire", 36, 15, lambda q: TARTAN if q[1] > 0.35 or q[2] > 0.2 else W.BLUE if abs(q[1] + 0.05) < 0.10 and 0.2 < abs(q[0]) < 0.6 else WING); ball(hd + P(0, 70, 96), 58, TARTAN, "there was somebody by the fire", 28, 13); [ball(hd + P(math.cos(a) * 104, 76 + 26 * math.sin(a * 2) * 0, math.sin(a) * 104), 19, SCARF if z % 2 else W.BLUE, "there was somebody by the fire", 14, 11) for z, a in enumerate([math.tau * v / 13 for v in range(13)])]; tube(w, [P(0, 540, -40), P(0, 480, -10)], [50, 62], WING, "there was somebody by the fire", 9, 34)
    for g in (-1, 1): tube(w, [P(g * 160, 470, 0), P(g * 400, 400, -200), P(g * 520, 520, -330), P(g * 420, 700, -360)], [58, 48, 38, 28], WING, "she was somewhere else", 10, 42, lambda t, k: W.BLUE if k == 4 else WING); [fill(w, P(g * 160, 470, 0) + P(math.cos(q) * 76, 20 * math.sin(q * 2), math.sin(q) * 76), P(math.cos(q), 0.4, math.sin(q)), UP, (40, 16, 48), W.BLUE, "she was somewhere else", 446, 1130) for q in [math.tau * z / 9 for z in range(9)]]
    for L in range(5):                                                        # you still jump
        R0 = 470 + 74 * L; y0 = -430 - 52 * L; k = 38 + 5 * L; [fill(w, P(math.cos(a) * R0, y0 + 26 * (i % 2), math.sin(a) * R0 * 0.9), P(math.cos(a) * 0.5, 1, math.sin(a) * 0.5), P(math.cos(a), -0.55, math.sin(a)), (math.tau * R0 / k * 0.88, 13, 106), W.BLUE if L == 4 or i % 6 == 0 else WING, "in a white dress", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (L % 2)) / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R0, y0, math.sin(a) * R0 * 0.9)) < 1090]
    for g in (-1, 1): tube(w, [P(60 * g, -600, -60), P(74 * g, -760, -120 - 60 * g), P(60 * g, -890, -150 - 110 * g)], [48, 38, 26], WING, "you still jump", 9, 46, lambda t, k: SCARF if t > 0.75 else WING)
    jm = P(-420, -930, -520); f = W.unit(P(0.6, 0, 0.4)); s_ = np.cross(UP, f)                       # with his kilt on
    [tube(w, [jm + s_ * g * 34 + UP * 130, jm + s_ * g * 40 + UP * 70, jm + s_ * g * 44], [26, 22, 20], WING, "he had gone to sleep in his kilt", 8, 34, lambda t, k: TARTAN if t > 0.5 else WING) for g in (-1, 1)]; [fill(w, jm + UP * (180 - 46 * h) + (X * math.cos(q) + Z * math.sin(q)) * (56 + 16 * h), X * math.cos(q) + Z * math.sin(q) + UP * 0.25, UP, (math.tau * (56 + 16 * h) / 16 * 0.93, 13, 44), (TARTAN, W.BLUE, TARTAN, SCARF)[(z + h * 2) % 4], "he had gone to sleep in his kilt", 446, 1130) for h in range(3) for z, q in enumerate([math.tau * v / 16 for v in range(16)])]; tube(w, [jm + UP * 200, jm + UP * 290], [54, 62], TARTAN, "he had gone to sleep in his kilt", 11, 38, lambda t, k: W.BLUE if k == 0 else TARTAN); ball(jm + UP * 356, 48, SCARF, "he had gone to sleep in his kilt", 23, 12); disc(jm + UP * 398, UP, 60, TARTAN, "he had gone to sleep in his kilt", 24, 15); [tube(w, [jm + UP * 296 + s_ * g * 60, jm + UP * 310 + s_ * g * 80 + f * 80, jm + UP * 370 + s_ * g * 60 + f * 170], [22, 18, 14], TARTAN, "he had gone to sleep in his kilt", 7, 34) for g in (-1, 1)]
    wt = P(560, -920, -480); tube(w, [wt, wt + UP * 90, wt + UP * 170 + P(-20, 0, -10), wt + UP * 230 + P(-60, 0, -20)], [120, 92, 66, 50], TARTAN, "the old lady had a pot on", 13, 42, lambda t, k: W.BLUE if k == 1 else TARTAN); ball(wt + P(-86, 260, -30), 46, SCARF, "the old lady had a pot on", 22, 12, lambda q: TARTAN if q[1] > 0.1 else SCARF); pt = P(330, -870, -620); rows(pt, (100, 80, 100), 34, 14, "the old lady had a pot on", lambda q, m, i: W.BLUE if m == 3 else TARTAN, lambda q: q[1] < 0.6); [ball(pt + P(24 * math.sin(m * 1.7), 100 + 62 * m, 14 * math.cos(m * 2)), 30 + 9 * m, WING if m % 2 else W.BLUE, "and there was a lot of green smoke", 26, 12) for m in range(4)]
    for n in range(9): a = math.radians(28 + 124 * n / 8); p = P(math.cos(a) * 930, -640 + 60 * math.sin(n), math.sin(a) * 930 * 0.9); man(w, p * min(1, 1040 / np.linalg.norm(p)), UP, W.unit(P(-math.sin(a), 0, math.cos(a))), (TARTAN, SCARF, WING)[n % 3], 0.85, ((0.6, 1.5), (0.3, 0.2)), 0.7, hat=W.BLUE if n in (4, 5) else None, part="there is a wedding going by at the back")
    for i in range(230): a = i * W.GOLDEN; r = 980 * math.sqrt((i + 0.5) / 230); p = P(math.cos(a) * r, -945 + 14 * math.sin(r * 0.02), math.sin(a) * r); fill(w, p, UP + P(0.15 * math.sin(i * 2), 0, 0.15 * math.cos(i * 3)), P(math.cos(i), 0, math.sin(i)), (86, 16, 78), W.BLUE if i % 5 == 0 else TARTAN if i % 3 else WING, "first one and then the other one, on the grass", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was somebody by the fire", "he had gone to sleep in his kilt", "the old lady had a pot on", "and there was a lot of green smoke", "she was somewhere else", "it was pink and it was very fine", "there is a wedding going by at the back", "she had got little wings")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sylph": eye([-560, 620, -1380], [0, 300, 0], 74),
    "ground": eye([60, -560, -1660], [40, -700, 0], 60),
    "back": eye([700, 300, 1180], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Flutter", "membrane": "Baretrees", "cytoplasm": ("Petal", "streams"), "sky": "Woodland"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "PampasGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tipula", "Mass", 4), ("Archaeopteryx", "Charge", 4), ("Merops", "Time", 4), ("Snakefly", "Space", 4), ("Nyctosaurus", "Time", 4))]
HIVES = []
