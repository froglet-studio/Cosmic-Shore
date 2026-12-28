"""It is her boyfriend and that is what he really looks like.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heshouldhavesaidnobuthehadpromised"
SEED = 3560
NAME = "She Asked Him to Come in His Ordinary Clothes"
DESCRIPTION = "He used to come and see her in the evening, and he was very nice, and he was quite ordinary. And he had told her who he was. And she said to her old nurse, he is only the king of the gods. And it was not her old nurse, it was his wife, and she had got a wig on. And she said, that is what they all say, dear. She said, I would ask him to prove it. I would ask him to come as he is when he is at home. And so she thought about it. And he came, and she said, will you give me something. And he said, anything, I promise, and he did it on the river, and that is the one that you cannot break. And she said, I want to see you how you really are. And he said, oh no. And he put his hand over her mouth, but it was out. So he went up, and he got the smallest one that he had. He had got big ones and he had got a little one, and he left the big ones. And he put the rain on, and he came back down, and he was as quiet as he could be. And it was the roof first. And there was a baby, and it had not been born yet, and he got it out just in time. And he had nowhere to put it. So he sewed it in his leg."
SUBJECT = "Semele, mother of Dionysus, consumed by the lightning of Zeus after Hera, disguised as her nurse Beroe, persuades her to ask him to appear in his true form; the oath by the Styx and the infant sewn into his thigh; Ovid, Metamorphoses book three."
ORIGIN = {
    "maker": "his wife, in a wig",
    "today": "he has got the little one with him",
    "needs": "a cloud with some rain in it",
}
RAIN, LADY, BOLT = W.TEAMS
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
    for e in (-1, 1):                                                         # and he went up, and he got the smallest one that he had
        for zz, k_ in ((-90, 1.0), (330, 0.72)):
            pts = [P(e * x, y, zz + 0.05 * y * (zz < 0)) for x, y in ((250, 960), (640, 690), (520, 560), (880, 270), (690, 210), (930, -170), (720, -230), (800, -560))]
            for m, (p, q) in enumerate(zip(pts, pts[1:])):
                d = q - p; L = np.linalg.norm(d); k = max(2, round(L / 66)); o = np.cross(W.unit(d), P(0, 0, 1)); wd = (150 - 11 * m) * k_
                [fill(w, p + d * (h + 0.5) / k + o * wd * 0.5 * g, P(0, 0, -1), d, (wd * 0.94, 26, L / k * 0.95), W.BLUE if (h + (g > 0)) % 5 == 0 else BOLT, "he got the smallest one that he had", 446, 1130) for h in range(k) for g in (-0.5, 0.5) if np.linalg.norm(p + d * (h + 0.5) / k + o * wd * 0.5 * g) < 1105]
    zc = P(0, 760, -110); hd(zc, 176, P(0, -0.35, -1), BOLT, RAIN, "that is what he really looks like"); [fill(w, zc + P(math.cos(q) * (182 + 40 * v), math.sin(q) * (182 + 40 * v), -30 + 20 * v), P(math.cos(q) * 0.4, math.sin(q) * 0.4, -1), P(math.cos(q), math.sin(q), 0), (50, 14, 100), W.BLUE if (z + v) % 3 == 0 else BOLT, "that is what he really looks like", 446, 1130) for v in (0, 1) for z in range(18) for q in [math.tau * z / 18] if np.linalg.norm(zc + P(math.cos(q) * 260, math.sin(q) * 260, 0)) < 1125]
    for r in range(5): [fill(w, zc + P(38 * i, -120 - 48 * r, -178 + 16 * r), P(0.1 * i, -0.2, -1), UP, (34, 18, 46), W.BLUE if (i + r) % 2 else RAIN, "that is what he really looks like", 446, 1130) for i in range(-3 + r // 2, 4 - r // 2) if np.linalg.norm(zc + P(38 * i, -120 - 48 * r, -178 + 16 * r)) > 470]
    for n in range(11): a = math.radians(-14 + 208 * n / 10); c = P(math.cos(a) * 850, math.sin(a) * 720 + 60, 520 + 40 * (n % 2)); ball(c, (150, 104, 110), RAIN, "he put the rain on", 56, 16, lambda q: W.BLUE if q[1] > 0.55 else RAIN) if np.linalg.norm(c) < 1000 else None
    for n in range(70): a = 2.399 * n; R = 520 + 470 * ((n * 0.7549) % 1); p = P(math.cos(a) * R, 420 - 1050 * ((n * 0.5698) % 1), math.sin(a) * R); (fill(w, p, P(1, 0.2, 0), P(-0.2, 1, 0), (11, 11, 82), W.BLUE if n % 3 == 0 else RAIN, "he put the rain on", 446, 1130) if 500 < np.linalg.norm(p) < 1100 else None)
    for i in range(9):                                                        # and it was the roof first
        for e in (-1, 1): [fill(w, P(e * (250 + 92 * j), 360 - 150 * j - 0 + 30 * math.sin(i * 2.0 + j), -380 + 96 * i) + P(e * 330, -330, 0), P(e * 0.85, 1, 0.3 * math.sin(i * 3.0 + j)), Z, (94, 20, 84), W.BLUE if (i + j) % 4 == 0 else LADY, "it was the roof first", 446, 1130) for j in range(1, 4) if i > 3 and (i * 5 + j * 3) % 7 not in (0, 3) and 480 < np.linalg.norm(P(e * (580 + 92 * j), 30 - 150 * j, -380 + 96 * i)) < 1100]
    for x in (-840, 840):
        for z in (-260, 260): [fill(w, P(x + math.cos(q) * 46, -790 + 66 * m, z + math.sin(q) * 46), P(math.cos(q), 0, math.sin(q)), UP, (40, 16, 60), W.BLUE if m in (0, 7) or (z_ + m) % 6 == 0 else LADY, "it was the roof first", 446, 1130) for m in range(8) for z_ in range(7) for q in [math.tau * z_ / 7] if np.linalg.norm(P(x + math.cos(q) * 46, -790 + 66 * m, z)) < 1110]
    bd = P(0, -640, -470)                                                     # and she said, I want to see you how you really are
    [fill(w, bd + P(84 * i, -40, 84 * j), UP, X, (80, 36, 80), W.BLUE if (i + j) % 3 == 0 else RAIN if j == -1 else LADY, "he used to come and see her in the evening", 446, 1130) for i in range(-4, 5) for j in range(-1, 3)]; [fill(w, bd + P(e * 380, 30 + 62 * m, 40), P(e, 0, 0), UP, (56, 26, 58), W.BLUE if m == 1 else LADY, "he used to come and see her in the evening", 446, 1130) for e in (-1, 1) for m in range(3)]
    sm = bd + P(-30, -10, -40); sit(w, sm, P(0.1, 0.4, -1), LADY, 2.3, ((1.0, 2.6), (1.1, 2.5)), "she wanted to see how he really was"); hd(sm + P(0, 316, -20), 80, P(0.05, 0.9, -0.7), LADY, BOLT, "she wanted to see how he really was", 1.5)
    nu = P(-560, -820, -500); man(w, nu, UP, W.unit(P(0.7, 0.2, -0.7)), RAIN, 2.2, ((0.9, 1.0), (1.0, 2.2)), 0.1, part="it was not her old nurse"); hd(nu + UP * 420, 78, P(0.4, 0.1, -1), RAIN, W.BLUE, "it was not her old nurse"); ball(nu + P(0, 500, 26), 50, W.BLUE, "it was not her old nurse", 24, 13)
    lg = P(560, -780, -470); tube(w, [lg + P(-230, 60, 0), lg + P(-60, 100, 0), lg + P(110, 40, 0), lg + P(130, -60, -20)], [88, 98, 80, 64], BOLT, "he sewed it in his leg", 13, 46, lambda t, k: W.BLUE if (k + int(t * 9)) % 9 == 0 else BOLT); [fill(w, lg + P(-130 + 34 * i, 150 + 14 * (i % 2), -72), P(0, 0.6, -1), P(0.3 * (-1) ** i, 1, 0.5), (13, 13, 64), LADY, "he sewed it in his leg", 446, 1130) for i in range(6)]; ball(lg + P(-50, 220, -20), 46, LADY, "he sewed it in his leg", 20, 12, lambda q: W.BLUE if q[1] > 0.5 else LADY)
    for x in range(-12, 13): [fill(w, P(x * 92, -860, z * 92), UP, X, (87, 14, 87), W.BLUE if (x + z * 2) % 5 == 0 else RAIN if (x + z) % 2 else LADY, "he did it on the river", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 92, -860, z * 92)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she wanted to see how he really was", "it was not her old nurse", "he sewed it in his leg", "that is what he really looks like", "he got the smallest one that he had", "he used to come and see her in the evening", "it was the roof first")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bolt": eye([0, 140, -2050], [0, 20, 0], 78),
    "her": eye([-420, -60, -1550], [-20, -160, -40], 68),
    "roof": eye([740, 200, -1500], [160, -40, 0], 74),
}
PARTS = {"nucleus": "Stormcloud", "membrane": "Lightning", "cytoplasm": ("Thunderbolt", "streams"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "PampasGrass", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Quetzalcoatlus", "Charge", 2), ("Axolotl", "Time", 3), ("Platypus", "Mass", 1), ("Jacana", "Space", 4), ("Crayfish", "Mass", 4))]
HIVES = []
