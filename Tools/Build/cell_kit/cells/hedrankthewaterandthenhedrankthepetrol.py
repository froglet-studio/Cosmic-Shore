"""Stand back, madam. It is coming up now.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hedrankthewaterandthenhedrankthepetrol"
SEED = 3985
NAME = "He Drank It and He Put It Out Again and Everybody Clapped"
DESCRIPTION = "It is a man in a turban and there is a jet coming out of him, and there is a little castle and it is on fire. And he could swallow anything and he could bring it back up when he liked. And he swallowed a gallon of water. And then he had a pint of paraffin on the top. And the paraffin floats. And there was a little castle, it was tin, and it had a flame in it. And so he did the paraffin first, and it went up with a whoosh. And then he did the water, for ages, like a fireman, and he put it out. And he swallowed fifty nuts and one was a different one, and they said, when, and he brought it up when they said. And he had some goldfish. And his daughter came on and held his things. And the doctors looked, and there was nothing up with him. He said that he had practised in the bath."
SUBJECT = "Hadji Ali, vaudeville regurgitator, the Amazing Human Volcano and Fire Hydrant, kerosene and miniature castle, hazelnuts"
ORIGIN = {
    "maker": "a man in a turban, his cheeks are full",
    "today": "stand back, madam, a bit more, a bit more, thank you",
    "needs": "a towel, and some more water, and a goldfish",
}
TURBAN, CASTLE, FIRE = W.TEAMS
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
    # the core is his head, and that is his turban, it goes round and round, and it has got a jewel
    PT_ = "he had a turban on and he never said a word"; FY = -810
    for r in range(9):
        y = 330 + 66 * r; R = (430, 540, 590, 600, 575, 520, 430, 310, 170)[r]; k = max(6, round(math.tau * R / 88))
        for n in range(k): a = math.tau * n / k; q = P(math.cos(a) * R, y + 62 * math.sin(a * 1 + (0.6 if r % 2 else 2.4)) * min(1, R / 500), math.sin(a) * R * 0.92 + 20); fill(w, q, W.unit(P(math.cos(a), -0.4 + 0.17 * r, math.sin(a))), W.unit(P(-math.sin(a), 0.22 * (-1) ** r, math.cos(a))), (86, 24, math.tau * R / k * 0.93), W.BLUE if (n + 2 * r) % 9 == 0 else CASTLE if r % 3 == 1 else TURBAN, PT_, 446, 1130) if np.linalg.norm(q) > 485 else None
    J = P(0, 560, -590); ball(J, P(62, 78, 34), FIRE, PT_, 28, 13); [fill(w, J + P(0, 120 + 74 * i, 30 * i), W.unit(P(0, 0.3, -1)), UP, (66 + 14 * i, 12, 70), W.BLUE if i % 2 else FIRE, PT_, 446, 1130) for i in range(4)]
    PE = "his cheeks were full and he was looking at you"
    for e in (-1, 1): ball(P(e * 168, 110, -500), P(84, 66, 30), TURBAN, PE, 32, 13); ball(P(e * 158, 96, -536), P(32, 34, 18), FIRE, PE, 20, 13); [fill(w, P(e * (90 + 56 * g), 222 + 22 * math.sin(g * 1.2), -486), W.unit(P(0.3 * e, 0.3, -1)), W.unit(P(e, 0.3 - 0.3 * g, 0)), (26, 26, 54), CASTLE, PE, 446, 1130) for g in range(3)]; [fill(w, P(e * (50 + 62 * g), -50 - 18 * g + 40 * (g == 3), -516 + 14 * g), W.unit(P(0.2 * e, 0, -1)), W.unit(P(e, -0.3 + 0.9 * (g == 3), 0)), (54 - 9 * g, 30, 60), CASTLE, PE, 446, 1130) for g in range(4)]
    # and out it comes, whoosh, it goes over everybody and it lands on the castle
    PJ = "it came out like a fireman and it went on for ages"
    N = 25
    for i in range(N):
        t = i / (N - 1); q = P(40 + 700 * t, -150 + 420 * t - 830 * t * t, -540 + 60 * t - 20 * math.sin(t * 3)); d = W.unit(P(700, 420 - 1660 * t, 60)); u, v = W.tangent_pair(d); R = 26 + 34 * t; k = 5 + round(3 * t)
        [fill(w, q + (u * math.cos(b) + v * math.sin(b)) * R, u * math.cos(b) + v * math.sin(b), d, (math.tau * R / k * 0.9, 13, 38), W.BLUE if (i + n) % 2 else TURBAN, PJ, 446, 1130) for n in range(k) for b in [math.tau * n / k + i * 0.2] if np.linalg.norm(q + (u * math.cos(b) + v * math.sin(b)) * R) > 486]
    for i in range(26): a = i * W.GOLDEN; q = P(740, -540, -480) + P(math.cos(a) * (60 + 6 * i), 30 + 150 * ((i * 0.7549) % 1), math.sin(a) * (60 + 5 * i)); fill(w, q, W.unit(P(math.cos(a), 1, math.sin(a))), W.unit(P(math.cos(a), 0.6, math.sin(a)) + P(0.01, 0, 0)) if i % 2 else P(-math.sin(a), 0, math.cos(a)), (24, 13, 40), W.BLUE if i % 2 else TURBAN, PJ, 446, 1130) if np.linalg.norm(q) < 1080 else None
    # that is the castle, it is tin, and it is on fire, and it is only little
    PC = "it was a tin castle and it was on fire"; o = P(610, FY, -540)
    for (cx, cz, R, h) in ((-130, -90, 56, 4), (130, -90, 56, 4), (-130, 110, 56, 5), (130, 110, 56, 5)):
        [fill(w, o + P(cx + math.cos(b) * R, 34 + 60 * m, cz + math.sin(b) * R), P(math.cos(b), 0, math.sin(b)), UP, (40, 14, 56), W.BLUE if (n + m) % 6 == 0 else CASTLE, PC, 446, 1130) for m in range(h) for n in range(8) for b in [math.tau * n / 8] if np.linalg.norm(o + P(cx, 34 + 60 * m, cz)) < 1090]
        [fill(w, o + P(cx + math.cos(b) * 26 * (1 + g % 2), 60 * h + 44 + 34 * g, cz + math.sin(b) * 26), P(math.cos(b), 0, math.sin(b)), UP, (34, 13, 74), FIRE, PC, 446, 1130) for g in range(3) for b in (0.3 + g, 2.4 + g, 4.5 + g) if np.linalg.norm(o + P(cx, 60 * h + 80 + 34 * g, cz)) < 1090]
    [fill(w, o + P((g - 0.5) * 72, 34 + 60 * m, -100), -Z, UP, (66, 14, 56), W.BLUE if m == 2 else CASTLE, PC, 446, 1130) for g in range(2) for m in range(3) if m > 1 or g > 1]; [fill(w, o + P(e * 150, 34 + 60 * m, (g - 0.5) * 66 + 10), X * e, UP, (60, 14, 56), W.BLUE if m == 2 and g else CASTLE, PC, 446, 1130) for e in (-1, 1) for g in range(2) for m in range(3)]; [fill(w, o + P(20 * math.cos(b) * 2, 40 + 70 * m, 20 * math.sin(b) * 2), P(math.cos(b), 0, math.sin(b)), UP, (44 - 6 * m, 13, 74), FIRE if (n + m) % 3 else W.BLUE, PC, 446, 1130) for m in range(4) for n in range(5) for b in [math.tau * n / 5 + m]]
    # that is his coat, and his arms are folded, and there is his daughter with the goldfish
    PK = "his arms were folded and he was ever so calm"
    for r in range(5): y = -400 - 82 * r; R = (330, 470, 560, 590, 600)[r]; k = round(math.tau * R / 92); [fill(w, q, W.unit(P(math.cos(a), 0.6 - 0.12 * r, math.sin(a))), UP, (math.tau * R / k * 0.93, 13, 78), W.BLUE if abs(math.cos(a)) < 0.12 and math.sin(a) < 0 or (n + r) % 11 == 0 else FIRE if abs(math.cos(a)) < 0.42 and math.sin(a) < 0 else TURBAN if r % 2 else CASTLE, PK, 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, y, math.sin(a) * R * 0.86)] if np.linalg.norm(q) > 485 and np.linalg.norm(q) < 1090]
    for e in (-1, 1): tube(w, [P(e * 520, -500, -200), P(e * 470, -620, -520), P(-e * 90, -600 + 40 * e, -640)], [84, 78, 58], CASTLE, PK, 10, 66, lambda t, k: W.BLUE if t > 0.88 else CASTLE, th=13)
    c = P(-640, FY + 14, -500); f = W.unit(P(0.5, 0, -0.85)); PG = "his daughter had got the goldfish and she held the towel"; man(w, c, UP, f, FIRE, 1.75, ((0.9, 1.6), (0.9, 1.6)), 0.1, part=PG); hd(c + UP * 343, 50, f, W.BLUE, CASTLE, PG, True); q = c + f * 170 + UP * 280; ball(q, P(84, 76, 84), TURBAN, PG, 34, 12, None, lambda d: d[1] < 0.6 and int((d[0] + 2) * 5) % 2 == 0); ball(q + P(0, -10, 0), P(34, 24, 24), FIRE, PG, 20, 12)
    # and everybody is clapping, and there are fifty nuts
    for i in range(11):
        a = math.radians(20 + 14 * i); c = P(math.cos(a) * 850, FY + 40 + 60 * (i % 2), math.sin(a) * 850); f = W.unit(P(-math.cos(a), 0.3, -math.sin(a))); C = (FIRE, CASTLE, TURBAN)[i % 3]; man(w, c, UP, W.unit(P(f[0], 0, f[2])), C, 1.3, ((1.0, 1.9), (1.0, 1.9)), 0.1, part="everybody clapped and the doctors had a look"); hd(c + UP * 255, 38, f, W.BLUE, (CASTLE, TURBAN, FIRE)[i % 3], "everybody clapped and the doctors had a look", i % 2 == 0)
    for i in range(50): a = i * W.GOLDEN; R = 640 + 230 * ((i * 0.7549) % 1); q = P(math.cos(a) * R, FY + 32, math.sin(a) * R * 0.95); (ball(q, P(24, 28, 24), TURBAN if i == 7 else FIRE if i % 2 else W.BLUE, "there were fifty nuts and one was a different one", 20, 12) if q[2] < -250 and i % 1 == 0 and np.linalg.norm(q - P(610, FY, -540)) > 260 else None)
    for i in range(25):
        for j_ in range(13):
            x, z = (i - 12) * 84, (j_ - 6) * 160; q = P(x, FY - 8, z)
            if np.linalg.norm(q) < 1108: fill(w, q, UP, Z, (78, 13, 150), W.BLUE if (3 * i + j_) % 13 == 0 else FIRE if (i + j_) % 3 == 0 else CASTLE, "it was a stage and it got ever so wet", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it came out like a fireman and it went on for ages", "it was a tin castle and it was on fire", "his daughter had got the goldfish and she held the towel")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "man": eye([150, 50, -1950], [40, 20, 0], 78),
    "castle": eye([900, -250, -1800], [500, -480, -500], 46),
    "girl": eye([-1000, -300, -1650], [-520, -580, -450], 44),
}
PARTS = {"nucleus": "Druse", "membrane": "Tracery", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "TorchLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Carassius", "Charge", 4), ("Jacana", "Time", 4), ("Clawfish", "Space", 4), ("Salamander", "Mass", 4), ("Chelodina", "Space", 4))]
HIVES = []
