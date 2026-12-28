"""It is a tub and it is hung up on the ceiling.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadtoldhimitwasgoingtorain"
SEED = 3515
NAME = "He Had Told Him That It Was Going to Rain a Lot"
DESCRIPTION = "He was a carpenter, and he was old, and he had got a lodger. And the lodger was very keen on his wife. And he had a book about the stars, and he said that he had been reading it. And he said, do not tell anybody, but it is going to rain on Monday. And it is going to be as bad as the one with the ark. And the old man was so upset. And he said, what about my wife. And the lodger said, you want three tubs, and you want to hang them up in the roof, and we will each get in one. And put a sandwich in. And have an axe, and when the water gets up to you then you can cut the string, and we will float out through the gable, and I will say good morning. So he did it. And they got up the ladders, and they got in. And he was tired out, and he went to sleep. And the other two got out again. And there was a man outside, and he had been kissed by the wrong thing, and he had gone and got a hot poker. And somebody shouted, water, water. And the old man woke up. And he thought, here it is. And he got his axe."
SUBJECT = "The Miller's Tale by Chaucer, Canterbury Tales: John the carpenter of Oxford asleep in a kneading tub hung from the rafters, Nicholas the clerk, Alison, Absolon and the hot coulter, a second Noah's flood."
ORIGIN = {
    "maker": "a carpenter, and he did not ask why",
    "today": "somebody has just shouted for some water",
    "needs": "an axe",
}
RAFTERS, PEOPLE, TUB = W.TEAMS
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
    def tub(c, R, H, k, part, dom=None, s=0):
        for i in range(k):
            a = math.tau * i / k; d = P(math.cos(a), 0, math.sin(a)); N = max(3, round(H / 74))
            for m in range(N): t = (m + 0.5) / N; fill(w, c + d * R * (0.84 + 0.18 * t) + UP * H * t, d - UP * 0.16, UP + d * 0.16, (math.tau * R / k * (0.80 + 0.16 * t), 26, H / N * 0.93), PEOPLE if m in (1, N - 1) and s else W.BLUE if m in (1, N - 1) or (i * 5 + m * 3) % 17 == 0 else dom or TUB, part, 446, 1130)
        disc(c, UP, R * 0.8, dom or TUB, part, 70, 22, lambda t: W.BLUE if 0.4 < t < 0.55 else dom or TUB)
    tub(P(0, -640, 0), 600, 520, 40, "you want to hang them up in the roof")      # you want three tubs, and you want to hang them up in the roof
    tub(P(-800, -190, 190), 170, 190, 15, "you want three tubs", RAFTERS); tub(P(800, -110, 190), 170, 190, 15, "you want three tubs", RAFTERS)
    for n in range(6):                                                        # and when the water gets up to you then you can cut the string
        a = math.radians(30 + 60 * n); lo = P(math.cos(a) * 600, -110, math.sin(a) * 600); hi = P(math.cos(a) * 330, 800, math.sin(a) * 200)
        if n in (4,): hi = lo + (hi - lo) * 0.42
        tube(w, [lo, (lo + hi) / 2 + P(math.cos(a), 0, math.sin(a)) * 60, hi], [18, 16, 15], TUB, "you can cut the string", 6, 44, lambda t, k: W.BLUE if (k + int(t * 22)) % 3 == 0 else TUB); ball(lo + UP * 6, 40, W.BLUE, "you can cut the string", 22, 12)
    for x in (-800, 800): [tube(w, [P(x + 120 * e, 90, 190), P(x + 20 * e, 420, 190), P(x * 0.86, 560, 180)], [12, 12, 12], TUB, "you can cut the string", 5, 42) for e in (-1, 1)]
    for z in (-420, -100, 220, 540):                                          # we will float out through the gable
        for e in (-1, 1): a_, b_ = P(0, 1010, z), P(e * 1010, 330, z); [fill(w, a_ + (b_ - a_) * (i + 0.5) / 15, Z, b_ - a_, (64, 54, 76), W.BLUE if (i + z // 100) % 6 == 0 else RAFTERS, "we will float out through the gable", 446, 1130) for i in range(15) if np.linalg.norm(a_ + (b_ - a_) * (i + 0.5) / 15) < 1120]
        [fill(w, P(-600 + 86 * i, 610, z), Z, X, (46, 44, 80), W.BLUE if i % 5 == 0 else RAFTERS, "we will float out through the gable", 446, 1130) for i in range(15) if abs(-600 + 86 * i) < 560]
    for i in range(11):
        for e in (-1, 1): [fill(w, P(e * (40 + 92 * i), 1050 - 62 * i, z), P(e * 0.56, 0.83, 0), P(e * 0.83, -0.56, 0), (86, 16, 80), W.BLUE if (i * 3 + z // 90) % 10 == 0 else TUB if (i + z // 90) % 2 else RAFTERS, "you want to hang them up in the roof", 446, 1130) for z in range(-360, 700, 90) if (i + z // 90 + (e > 0)) % 5 and np.linalg.norm(P(e * (40 + 92 * i), 1050 - 62 * i, z)) < 1130]
    m0 = P(-440, -200, -430)                                                  # and the old man woke up, and he got his axe
    tube(w, [m0 + P(0, -150, 70), m0, m0 + P(10, 130, -20)], [120, 128, 92], PEOPLE, "the old man woke up", 17, 46, lambda t, k: W.BLUE if k % 4 == 0 else PEOPLE); hd(m0 + P(16, 238, -46), 98, P(0.3, 0.1, -1), PEOPLE, W.BLUE, "the old man woke up"); tube(w, [m0 + P(10, 316, -20), m0 + P(-30, 410, 0), m0 + P(-130, 440, 0), m0 + P(-180, 350, -10)], [82, 54, 32, 14], TUB, "the old man woke up", 11, 38, lambda t, k: W.BLUE if int(t * 10) % 3 == 0 else TUB); ball(m0 + P(-184, 320, -10), 26, W.BLUE, "the old man woke up", 18, 12)
    tube(w, [m0 + P(90, 80, -20), m0 + P(220, 90, -90), m0 + P(310, 240, -80)], [46, 40, 30], PEOPLE, "he got his axe", 10, 40); tube(w, [m0 + P(-90, 70, -20), m0 + P(-190, 0, -60), m0 + P(-230, -90, -20)], [46, 38, 32], PEOPLE, "the old man woke up", 10, 40)
    rod(m0 + P(270, 170, -84), m0 + P(440, 470, -80), 24, RAFTERS, "he got his axe", 46); [fill(w, m0 + P(440 + 34 * u - 10 * v, 420 + 34 * v - 16 * u, -80), Z, P(-0.4, 1, 0), (34, 16, 40 + 10 * u), W.BLUE, "he got his axe", 446, 1130) for u in range(1, 4) for v in range(-1 , 2)]
    for q, n_ in ((P(-700, -800, -380), 0), (P(650, -800, -430), 1)): [rod(q + X * 40 * e, q + P(-60 if n_ == 0 else 80, 560, 320) + X * 40 * e, 17, RAFTERS, "they got up the ladders", 54, 4) for e in (-1, 1)]; [rod(q + P(-60 if n_ == 0 else 80, 560, 320) * t - X * 40, q + P(-60 if n_ == 0 else 80, 560, 320) * t + X * 40, 14, W.BLUE if i % 3 == 0 else RAFTERS, "they got up the ladders", 40) for i, t in enumerate([0.1 + 0.1 * z for z in range(9)])]
    [man(w, P(690, -780 + 250 * n, -400 + 142 * n - 70), W.unit(P(0.1, 1, 0.3)), P(0, -0.2, 1), PEOPLE if n else TUB, 1.6, ((1.0, 2.0), (1.0, 1.7)), 0.4, hat=W.BLUE if n else None, part="the other two got out again") for n in range(2)]
    g = P(260, -850, -640); man(w, g, UP, P(0.3, 0.2, -1), PEOPLE, 1.9, ((1.2, 1.3), (0.7, 0.5)), 0.2, part="he had gone and got a hot poker"); rod(g + P(-90, 260, -130), g + P(-250, 360, -170), 17, W.BLUE, "he had gone and got a hot poker", 36); ball(g + P(-270, 372, -174), 24, TUB, "he had gone and got a hot poker", 16, 12)
    for x in range(-12, 13): [fill(w, P(x * 90, -872, z * 90), UP, X, (85, 14, 85), W.BLUE if (x + z * 2) % 5 == 0 else PEOPLE if (x + z) % 2 else TUB, "it is going to rain on Monday", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 90, -872, z * 90)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the old man woke up", "he got his axe", "he had gone and got a hot poker", "the other two got out again", "you can cut the string", "they got up the ladders")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "tub": eye([0, 160, -1980], [0, 40, 0], 76),
    "axe": eye([-620, 260, -1500], [-160, -60, -160], 68),
    "roof": eye([500, -420, -1650], [40, 160, 0], 76),
}
PARTS = {"nucleus": "Tumblers", "membrane": "Rungs", "cytoplasm": ("Rain", "streams"), "sky": "Attic"}
FLORA = [
    {"species": "DevilsClaw", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Saguaro", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Elephant", "Mass", 1), ("Armadillo", "Charge", 4), ("DesertLocust", "Time", 4), ("Hornet", "Space", 4), ("Vinegaroon", "Charge", 4))]
HIVES = []
