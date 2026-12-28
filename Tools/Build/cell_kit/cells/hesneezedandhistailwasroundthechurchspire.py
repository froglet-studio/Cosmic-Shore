"""Bless you. Oh. Now look what you have done to the church.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "hesneezedandhistailwasroundthechurchspire"
SEED = 4078
NAME = "They Forgot to Leave the Wood Out to Dry"
DESCRIPTION = "It is a church and it has got a very tall pointy hat, and it is all twisted, like a sweet. And there was a devil and he was flying over, and he was tired, and he had a sit down on it. And he put his tail round it so that he would not fall off. And they were all being ever so nice in church and there was some smoke that smelled of flowers and it went up his nose. And he sneezed. And that is one. And there is another one, and it says that a lady was getting married, and she was really good, and the church was so surprised that it turned round to look. And it says that if it happens again it will go straight. And there was a man and he had a look, and he said, it is the lead. It weighs as much as six elephants, and the wood was green, and there was a plague and all the good carpenters had died. And it leans over by as much as a very tall man lying down. And they have to keep going up and measuring it. And everybody from there is called a spireite. And they sell mugs."
SUBJECT = "Crooked spire of St Mary and All Saints, Chesterfield, devil legend, green timber and lead"
ORIGIN = {
    "maker": "the bride, she is ever so pleased with herself",
    "today": "a, a, a, no it has gone, a, a, CHOO",
    "needs": "a straight one, and somebody to say bless you",
}
SPIRE, DEVIL, CHURCH = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # that is the spire, it is all twisted, it goes round the core and up, like a sweet, and it leans
    PS = "that is the spire and it is all twisted"; FY = -800
    for r in range(17):
        t = r / 16; y = -330 + 82 * r; R = 640 * (1 - t) ** 0.72 + 26; R = max(R, math.sqrt(max(0, 520 ** 2 - y * y)) + 6) if y < 500 else R; cx = 150 * t * t; tw = 1.5 * t
        for s in range(8):
            a = math.tau * s / 8 + tw; e_ = P(math.cos(a), 0, math.sin(a)); ed = P(-math.sin(a), 0, math.cos(a)); half = R * math.tan(math.pi / 8)
            n = max(1, round(2 * half / 92))
            for g in range(n):
                u_ = ((g + 0.5) / n * 2 - 1) * half; q = e_ * R + ed * u_ + P(cx, y, 0)
                if e_[2] < -0.45 and y < 330 and y > -300: continue
                if 505 < np.linalg.norm(q) < 1088: fill(w, q, W.unit(e_ + UP * 0.45), W.unit(ed + UP * (0.22 if g % 2 else -0.22)), (76, 13, 2 * half / n * 0.88), W.BLUE if g % 2 == 0 and (r + s) % 5 == 0 else SPIRE if s % 2 else CHURCH, PS, 446, 1130)
    # that is the devil, he is sitting on the top, and that is his tail, it goes round and round so that he does not fall off
    PD = "that is the devil and he only wanted a sit down"; c = P(0, 0, 0); c0 = P(-300, 640, -300); f = W.unit(P(0.3, 0.1, -1)); sit(w, c0, f, DEVIL, 2.0, ((0.9, 1.9), (0.5, 0.9)), PD); h = c0 + UP * 244; hd(h, 58, f, DEVIL, DEVIL, PD, False); s = P(-f[2], 0, f[0]); s = W.unit(s); [fill(w, h + UP * (58 + 34 * g) + s * e * (34 + 16 * g), f, W.unit(UP + s * e * 0.5), (24 - 8 * g, 20, 40), W.BLUE if g else CHURCH, PD, 446, 1130) for e in (-1, 1) for g in range(2)]; [ball(h + f * 54 + s * e * 22 + UP * 12, P(12, 12, 10), W.BLUE, PD, 6, 8) for e in (-1, 1)]
    for e in (-1, 1): [fill(w, c0 + UP * (150 + 34 * g) - f * 70 + s * e * (80 + 68 * g), W.unit(f + s * e * 0.2), W.unit(s * e + UP * 0.45), (150 - 22 * g, 12, 64), W.BLUE if g == 1 else DEVIL, "and those are his wings and they are tired", 446, 1130) for g in range(4) if np.linalg.norm(c0 + UP * (150 + 34 * g) - f * 70 + s * e * (80 + 68 * g)) < 1070]
    pts = []
    for i in range(34): t = i / 33; a = math.radians(-128 - 700 * t); R = 720 + 60 * t; pts.append(P(math.cos(a) * R, 470 - 860 * t, math.sin(a) * R))
    tube(w, [p_ for p_ in pts if not (p_[2] < -330 and -330 < p_[1] < 300)][:14], [44 - 0.6 * i for i in range(len([p_ for p_ in pts if not (p_[2] < -330 and -330 < p_[1] < 300)][:14]))], DEVIL, "and that is his tail and he has gone round twice", 6, 76, lambda t, k: W.BLUE if k == 0 else DEVIL, th=12) if False else None
    for i in range(33):
        a_, b_ = pts[i], pts[i + 1]; m_ = (a_ + b_) / 2; d = W.unit(b_ - a_); o1 = W.unit(P(m_[0], 0, m_[2])); o2 = W.unit(np.cross(d, o1))
        if m_[2] < -330 and -340 < m_[1] < 330: continue
        [fill(w, m_ + (o1 * math.cos(b) + o2 * math.sin(b)) * 36, o1 * math.cos(b) + o2 * math.sin(b), d, (36, 12, np.linalg.norm(b_ - a_) / 2 * 0.84) if False else (36, 12, 118), W.BLUE if i % 5 == 0 else DEVIL, "and that is his tail and he has gone round twice", 446, 1130) for n in range(5) for b in [math.tau * n / 5] if np.linalg.norm(m_) < 1040]
    # and that is the church under it, and that is the bride, and that is the man who looks up at it with a string
    for i in range(20): a = math.tau * i / 20; [fill(w, P(math.cos(a) * 640, FY + 60 + 88 * m, math.sin(a) * 640), P(math.cos(a), 0, math.sin(a)), UP, (180, 14, 82), W.BLUE if (i + m) % 6 == 0 else CHURCH if m % 2 else SPIRE, "that is the church and it is only a bit surprised", 446, 1130) for m in range(5) if not (math.sin(a) < -0.86 and m < 4)]
    PB = "that is the bride and the church turned round to look"; c = P(-250, FY + 14, -780); f = W.unit(P(0.25, 0, -1)); man(w, c, UP, f, SPIRE, 1.6, ((0.9, 1.2), (0.9, 1.2)), 0.0, part=PB); hd(c + UP * 314, 44, f, W.BLUE, CHURCH, PB, True); [fill(w, c + UP * (30 + 62 * m) + P(math.cos(b), 0, math.sin(b)) * (122 - 30 * m), W.unit(P(math.cos(b), 0.5, math.sin(b))), P(-math.sin(b), 0, math.cos(b)), (68, 11, 72 - 16 * m), W.BLUE, PB, 446, 1130) for m in range(2) for n in range(9) for b in [math.tau * (n + 0.5 * m) / 9]]
    PM = "that is the man who measures it and it is the lead really"; c = P(380, FY + 14, -720); f = W.unit(P(-0.3, 0, -1)); man(w, c, UP, f, CHURCH, 1.7, ((0.4, 2.05), (0.3, 0.5)), 0.0, part=PM); hd(c + UP * 333, 47, W.unit(f + UP * 0.7), W.BLUE, DEVIL, PM, False); [fill(w, c + P(110, 330 - 62 * g, -30), -Z, UP, (13, 13, 57) if g < 4 else (44, 44, 50), DEVIL if g < 4 else W.BLUE, PM, 446, 1130) for g in range(5)]

    floors.lay(w, "star", FY - 6, "that is the churchyard and there is some confetti", DEVIL, CHURCH)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is the devil and he only wanted a sit down", "that is the spire and it is all twisted", "that is the bride and the church turned round to look")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "spire": eye([-60, 160, -1950], [0, 60, 0], 88),
    "devil": eye([-700, 1000, -1550], [-280, 740, -280], 42),
    "bride": eye([-100, -350, -1950], [40, -600, -720], 44),
}
PARTS = {"nucleus": "Bells", "membrane": "Gaslights", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "Hogweed", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Space", 4), ("Olm", "Mass", 4), ("Phyllosoma", "Time", 4), ("Chlamydoselachus", "Charge", 4), ("StickInsect", "Space", 4))]
HIVES = []
