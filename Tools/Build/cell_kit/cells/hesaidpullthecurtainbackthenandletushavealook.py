"""It is a bunch of grapes and a bird has just flown into it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidpullthecurtainbackthenandletushavealook"
SEED = 3608
NAME = "He Had Fooled the Birds and the Other One Had Fooled Him"
DESCRIPTION = "There were two of them, and they were both the best. And so there was going to be a competition, and everybody came. And the first one had done some grapes. And they were on a wall, and there was a leaf. And he pulled his curtain back, and everybody went, oh. And some birds came down and they had a go at them, and one of them hurt its beak. And he was very pleased. And he did a bow. And he said to the other one, come on then, let us see yours. And the other one did not say anything. And it was up on the wall, and it had got a curtain over it, and it was a green one, and it had got folds in. And he said, well, go on, pull the curtain back. And the other one said, you do it. And he went up and he put his hand out. And it was flat. And it was the curtain, that was what he had done, he had done a curtain. And he stood there. And he was very good about it. He said, I only got the birds, and he has got me."
SUBJECT = "Zeuxis and Parrhasius, the painting contest of ancient Greece told by Pliny the Elder, with birds pecking at painted grapes and a painted curtain."
ORIGIN = {
    "maker": "two people who were both the best",
    "today": "there is a sparrow with a headache",
    "needs": "him to pull the curtain back",
}
GRAPE, LEAF, CURTAIN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    n_ = 0                                                                    # and some birds came down and had a go at them: the core is the one in the middle
    for r, (y, half) in enumerate(((600, 4), (420, 5), (240, 5), (60, 5), (-120, 4), (-300, 4), (-480, 3), (-660, 2), (-840, 1))):
        for i in range(-half, half + 1):
            for zz in (0, 1):
                x = 176 * i * (0.94 if half > 1 else 0.6) + (88 if r % 2 else 0) * (1 if half > 1 else 0); z = -120 + 260 * zz + 40 * ((i * 3 + r) % 3); c = P(x, y + 12 * ((i + r) % 3), z); q = np.linalg.norm(c)
                if q < 600 or q > 1010 or (zz == 0 and math.hypot(x, y) < 560) or abs(x) > 860: continue
                ball(c, 92, GRAPE, "it was a bunch of grapes and you could nearly taste them", 40, 8, lambda v: W.BLUE if v @ W.unit(P(-0.5, 0.7, -0.6)) > 0.86 else GRAPE); n_ += 1
    tube(w, [P(0, 700, 120), P(40, 860, 80), P(-60, 1000, 40)], [36, 32, 30], LEAF, "there was a leaf", 8, 48, lambda t, k: W.BLUE if k % 3 == 0 else LEAF)
    for e, s_ in ((-1, 1.0), (1, 0.86)):
        c = P(330 * e, 800, -190); ax = W.unit(P(e, 0.05, -0.1))
        for m in range(6):
            hw = (60, 150, 190, 170, 110, 36)[m] * s_
            for v in range(-2, 3): p = c + ax * (74 * m - 120) * s_ + W.unit(P(0, 1, 0.35)) * hw * v / 2.2; (fill(w, p, P(0.12 * v, 0.1 * v, -1), ax, (hw * 0.44, 15, 70 * s_), W.BLUE if v == 0 else LEAF, "there was a leaf", 446, 1130) if np.linalg.norm(p) < 1104 else None)
    for e in (-1, 1):                                                         # and it had got a curtain over it, and it had got folds in
        for i in range(5):
            for r in range(1, 12):
                gath = 1 - 0.30 * math.exp(-((r - 8) / 2.4) ** 2); x = e * (810 + 56 * i * gath + 30 * (1 - gath) * 8); y = 740 - 116 * r; z = -260 - 40 * math.cos(i * 1.9); p = P(x, y, z); (fill(w, p, P(0.7 * math.sin(i * 1.9), 0, -1), UP, (62, 16, 110), W.BLUE if i % 4 == 1 else CURTAIN, "he had done a curtain", 446, 1130) if 485 < np.linalg.norm(p) < 1106 else None)
    rod(P(-760, 740, -260), P(760, 740, -260), 26, CURTAIN, "he had done a curtain", 60, 4)
    def bird(c, f, s_, dm):
        f = W.unit(f); sd = W.unit(np.cross(UP, f)); part = "some birds came down and had a go at them"; ball(c, (56 * s_, 50 * s_, 56 * s_), dm, part, 25, 14, lambda q: W.BLUE if q[1] < -0.5 else dm); ball(c + f * 74 * s_ + UP * 40 * s_, 38 * s_, dm, part, 20, 13); fill(w, c + f * 126 * s_ + UP * 36 * s_, UP, f, (22 * s_, 18, 50 * s_), W.BLUE, part, 446, 1130); fill(w, c - f * 100 * s_, UP, f, (60 * s_, 13, 100 * s_), dm, part, 446, 1130)
        for e in (-1, 1): [fill(w, c + sd * e * (76 + 70 * v) * s_ + UP * (34 + 46 * v) * s_, UP - sd * e * 0.6, sd * e + UP * 0.6, ((96 - 24 * v) * s_, 12, 74 * s_), W.BLUE if v else dm, part, 446, 1130) for v in (0, 1)]
    for c, f, s_ in ((P(-690, 330, -560), P(0.8, -0.1, 0.4), 1.05), (P(600, -330, -620), P(-0.8, 0.2, 0.4), 1.0), (P(-440, -560, -620), P(0.7, 0.5, 0.4), 0.9)): bird(c, f, s_, LEAF)
    for e, x in ((-1, -330), (1, 330)): c = P(x, -930, -430); man(w, c, UP, W.unit(P(-0.5 * e, 0.3, -0.8)), LEAF if e < 0 else CURTAIN, 1.75, ((1.3, 2.4), (0.9, 0.8)) if e < 0 else ((1.0, 1.0), (1.0, 1.0)), 0.1, part="there were two of them and they were both the best"); hd(c + UP * 340, 58, P(-0.4 * e, 0.3, -0.8), W.BLUE, CURTAIN if e < 0 else LEAF, "there were two of them and they were both the best")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "some birds came down and had a go at them", "there was a leaf", "there were two of them and they were both the best", "he had done a curtain")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "grapes": eye([0, 60, -2050], [0, 0, 0], 82),
    "bird": eye([-660, 220, -1620], [-160, 60, -100], 66),
    "under": eye([240, -760, -1500], [0, -60, 0], 74),
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Grapes", "cytoplasm": ("Feather", "even"), "sky": "Curtainup"}
FLORA = [
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Otter", "Mass", 2), ("Carassius", "Time", 4), ("Triops", "Charge", 4), ("Calopteryx", "Space", 4), ("Caddis", "Time", 4))]
HIVES = []
