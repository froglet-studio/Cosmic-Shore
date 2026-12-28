"""It is a castle and there is somebody singing in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heonlyknewhalfofit"
SEED = 3532
NAME = "He Sang the First Half Outside Every Single One"
DESCRIPTION = "The king had gone on a very long trip, and he was coming home, and somebody pinched him. And they put him in a castle. And they did not say which one. And nobody knew. And he had a friend, and he used to sing with him, and they had made up a song, and it was only the two of them who knew it. So the friend got his harp, and he went off to look. And there are ever such a lot of castles. And he went to the first one, and he sat down under the wall, and he sang half of it. And a man tipped a bucket out. So he went to the next one. And it took him more than a year. And his shoes went. And they used to let him in sometimes, and he would do them a tune for his dinner, and he would say, have you got anybody in the tower. And he got to one, and it was right up on a rock, and there was a river going round it. And it was getting dark. And he sat down, and he did not think that it would be. And he sang the first half. And then he stopped. And it was quiet. And then right up at the top there was a little window, and it had got bars on. And somebody was doing the other half. And he was a bit flat. He always had been."
SUBJECT = "Blondel the minstrel searching the castles of Austria for King Richard the Lionheart, imprisoned at Durnstein above the Danube in 1193, by singing a song that only they two knew; the Minstrel of Reims."
ORIGIN = {
    "maker": "a duke, and he would not say who was in it",
    "today": "it has got to the second verse",
    "needs": "the other half",
}
CASTLE, RIVER, SINGERS = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    def tower(c, R, H, dm, part, roof=None, k=0):
        n = max(8, round(math.tau * R / 74)); m_ = round(H / 78)
        for m in range(m_):
            for i in range(n):
                a = math.tau * (i + 0.5 * (m % 2)) / n; p = c + P(math.cos(a) * R, 78 * m + 39, math.sin(a) * R); win = m % 4 == 2 and i % 4 == 1 and math.sin(a) < 0.3
                if 470 < np.linalg.norm(p) < 1130: fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / n * 0.93, 9 + 14 * win, 72), W.BLUE if win else dm, part, 446, 1130)
        for i in range(n): a = math.tau * i / n; p = c + P(math.cos(a) * (R + 22), H + 42, math.sin(a) * (R + 22)); (fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / n * 0.9, 28, 74), W.BLUE if i % 4 == 0 else dm, part, 446, 1130) if i % 2 == 0 and np.linalg.norm(p) < 1130 else None)
        if roof is not None: [fill(w, c + P(math.cos(a) * (R * (1 - v / 4) + 6), H + 80 + 74 * v, math.sin(a) * (R * (1 - v / 4) + 6)), P(math.cos(a), 0.7, math.sin(a)), P(-0.6 * math.cos(a), 1, -0.6 * math.sin(a)), (max(20, math.tau * R * (1 - v / 4) / n * 0.95), 24, 84), W.BLUE if (i + v) % 6 == 0 else roof, part, 446, 1130) for v in range(4) for i, a in enumerate([math.tau * z / n for z in range(n)]) if np.linalg.norm(c + P(math.cos(a) * R, H + 80 + 74 * v, math.sin(a) * R)) < 1120]
    tower(P(-650, -560, -60), 170, 700, CASTLE, "there are ever such a lot of castles", SINGERS); tower(P(660, -560, -60), 170, 1010, CASTLE, "right up at the top there was a little window"); tower(P(-430, -500, 480), 130, 1080, RIVER, "there are ever such a lot of castles", CASTLE); tower(P(400, -500, 520), 120, 900, SINGERS, "there are ever such a lot of castles", CASTLE)
    for i in range(29):                                                       # and they put him in a castle
        a = math.pi * i / 28; [fill(w, P(math.cos(a) * (480 + 70 * v), math.sin(a) * (470 + 70 * v) - 40, -140 + 60 * v), P(0, 0, -1), P(math.cos(a), math.sin(a), 0), (52 + 6 * v, 28, 64), W.BLUE if (i + v) % 5 == 0 else RIVER if v == 0 else CASTLE, "they put him in a castle", 446, 1130) for v in range(2)]
    [fill(w, P(x * 88, 560 + 0.0 * x, -40), P(0, 0, -1), X, (110, 18, 80), W.BLUE if x % 3 == 0 else CASTLE, "they put him in a castle", 446, 1130) for x in range(-5, 6)]; [fill(w, P(x * 176, 650, -40), P(0, 0, -1), X, (66, 34, 92), CASTLE, "they put him in a castle", 446, 1130) for x in range(-2, 3)]
    for e in (-1, 1): [fill(w, P(e * 520, -120 - 86 * m, -90), P(0, 0, -1), UP, (96, 24, 80), W.BLUE if m % 4 == 1 else CASTLE, "they put him in a castle", 446, 1130) for m in range(5)]
    k0 = P(660, 210, -262)                                                    # and somebody was doing the other half
    hd(k0, 78, P(-0.3, -0.3, -1), SINGERS, CASTLE, "somebody was doing the other half"); [fill(w, k0 + P(math.cos(q) * 62, 74 + 22 * (z % 2), math.sin(q) * 62), P(math.cos(q), 0, math.sin(q)), UP, (30, 12, 58), W.BLUE if z % 2 else RIVER, "somebody was doing the other half", 446, 1130) for z in range(9) for q in [math.tau * z / 9]]; [rod(k0 + P(x, -110, -110), k0 + P(x, 110, -110), 11, W.BLUE, "it had got bars on", 48) for x in (-100, -50, 50, 100)]; [fill(w, k0 + P(math.cos(q) * 140, math.sin(q) * 150, -70), P(0, 0, -1), P(-math.sin(q), math.cos(q), 0), (34, 60, 50), RIVER, "it had got bars on", 446, 1130) for q in [math.tau * z / 17 for z in range(17)]]
    b0 = P(-330, -800, -640); f = W.unit(P(0.7, 0.8, -0.2)); sit(w, b0 + UP * 60, W.unit(P(0.7, 0, -0.5)), SINGERS, 2.7, ((1.1, 1.3), (1.2, 1.7)), "he got his harp"); hd(b0 + UP * 400 + P(20, 0, -10), 84, P(0.6, 0.5, -0.6), SINGERS, RIVER, "he got his harp", 0.9)
    hp = b0 + P(210, 90, -60); tube(w, [hp, hp + P(-30, 170, 0), hp + P(10, 330, 0), hp + P(110, 380, 0), hp + P(210, 330, 0), hp + P(130, 130, 0), hp], [26, 24, 24, 28, 28, 26, 24], CASTLE, "he got his harp", 7, 40, lambda t, k: W.BLUE if int(t * 22) % 6 == 0 else CASTLE); [rod(hp + P(16 + 28 * i, 60 + 40 * i, 0), hp + P(16 + 28 * i, 330 + 6 * i, 0), 9, W.BLUE, "he got his harp", 56) for i in range(6)]
    pth = [hp + P(190, 420, -20), P(140, -250, -560), P(330, -40, -480), P(470, 130, -420)]
    for n in range(26):                                                       # he sang the first half, and then he stopped
        t = n / 25; j = min(2, int(t * 3)); u = t * 3 - j; p = pth[j] * (1 - u) + pth[j + 1] * u + P(24 * math.sin(n * 1.9), 40 * math.sin(n * 1.1), 0); (ball(p, 26, RIVER if n < 13 else SINGERS, "he sang the first half", 17, 12), fill(w, p + P(24, 58, 0), P(0, 0, -1), UP, (11, 11, 90), W.BLUE, "he sang the first half", 446, 1130)) if n % 2 == 0 else None
    u0 = P(-650, 230, -290); man(w, P(-650, 150, -200), UP, P(0.2, 0, -1), RIVER, 1.3, ((1.6, 1.2), (1.6, 1.4)), 0.0, hat=SINGERS, part="a man tipped a bucket out"); tube(w, [u0 + P(0, 60, -110), u0 + P(0, 10, -170)], [34, 52], W.BLUE, "a man tipped a bucket out", 9, 34); [fill(w, u0 + P(20 * math.sin(m * 2.0), -60 - 80 * m, -200 - 14 * m), P(0, 0, -1), UP, (50 - 4 * m, 15, 66), W.BLUE if m % 2 else RIVER, "a man tipped a bucket out", 446, 1130) for m in range(6)]
    for r in range(3, 12):                                                    # and there was a river going round it
        R = 94 * r; k = round(math.tau * R / 94); 
        for i, a in enumerate([math.tau * z / k for z in range(k)]):
            y = -600 - 60 * max(0, r - 5) - (90 if r > 7 else 0); p = P(math.cos(a) * R, y + 16 * math.sin(5 * a + r), math.sin(a) * R); (fill(w, p, P(math.cos(a) * 0.6 * (r in (5, 6, 7)), 1, math.sin(a) * 0.6 * (r in (5, 6, 7))), P(-math.sin(a), 0, math.cos(a)), (92, 22, 88), W.BLUE if (r * 5 + i * 2) % 17 == 0 else RIVER if r > 7 else SINGERS if (r * 3 + i) % 5 else CASTLE, "there was a river going round it", 446, 1130) if np.linalg.norm(p) < 1120 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he sang the first half", "it had got bars on", "somebody was doing the other half", "he got his harp", "a man tipped a bucket out")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "castle": eye([0, 60, -2050], [0, -20, 0], 78),
    "blondel": eye([-420, -260, -1700], [-60, -260, -80], 66),
    "window": eye([820, 340, -1450], [240, 60, -40], 68),
}
PARTS = {"nucleus": "Secondverse", "membrane": "Score", "cytoplasm": ("Note", "even"), "sky": "Moonroad"}
FLORA = [
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Mass", 4), ("Centrocercus", "Time", 4), ("Velociraptor", "Charge", 2), ("FlyingFrog", "Space", 3), ("Lion", "Mass", 1))]
HIVES = []
