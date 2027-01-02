"""It is a clock and it is all made of wood.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadborrowedawatchandhedreweverybitofit"
SEED = 3654
NAME = "He Had Never Seen One Before and It Went for Forty Years"
DESCRIPTION = "He had a farm, and it was tobacco, and he was twenty one. And there was a man who came past and he had a watch. And he had never seen a watch. And he said, can I look at it. And the man said, you can have it. And he took it home and he took it to bits. And he drew every bit, and he worked out how many teeth everything had. And then he put it back together. And he thought, I could do a big one. And there was not any metal. And so he got some wood, and he had a knife. And he cut all the wheels, and it was every single tooth. And it took him two years. And it was like the watch, but it was as big as a cupboard. And it went. And it struck the hours. And there was not another clock for miles, and people walked a very long way and they stood in his house and they waited for it to go. And it went for forty years. And when he was old somebody lent him some books about the stars, and he taught himself, and he did an almanac, with all the days in it and when the moon was. And he wrote a letter to a very important man, and he said, you said that everybody was equal, and you did not do it. And he put an almanac in with it."
SUBJECT = "Benjamin Banneker, African American farmer and astronomer of Maryland, carving a striking clock from wood about 1753 after studying a borrowed pocket watch, his almanacs and his letter to Thomas Jefferson."
ORIGIN = {
    "maker": "a man with a knife and a lot of wood",
    "today": "it is just going to strike",
    "needs": "somebody to walk a long way to hear it",
}
WOOD, WHEEL, PEOPLE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def gear(c, ax, R, k, D, part, th=34, spokes=6):                            # he cut all the wheels, and it was every single tooth
        u, v_ = W.tangent_pair(ax)
        for z_ in range(k):
            q = math.tau * z_ / k; o = u * math.cos(q) + v_ * math.sin(q); al = -u * math.sin(q) + v_ * math.cos(q)
            for rr, D_ in ((R, D), (R - 58, W.BLUE if z_ % 5 == 0 else D)): (fill(w, c + o * rr, ax, al, (54, th, math.tau * rr / k * 0.92), D_, part, 446, 1130) if 500 < np.linalg.norm(c + o * rr) < 1100 else None)
            (fill(w, c + o * (R + 50), ax, o, (math.tau * R / k * 0.50, th, 46), W.BLUE if z_ % 2 else D, part, 446, 1130) if 500 < np.linalg.norm(c + o * (R + 50)) < 1100 else None)
        for s_ in range(spokes): q = math.tau * s_ / spokes; o = u * math.cos(q) + v_ * math.sin(q); [fill(w, c + o * t_, ax, o, (34, th * 0.7, 66), D, part, 446, 1130) for t_ in np.arange(40, R - 80, 72) if 500 < np.linalg.norm(c + o * t_) < 1100]
    gear(P(0, 0, 60), W.unit(P(0.10, 0.05, -1)), 650, 40, WHEEL, "he cut every single tooth", 40, 0)
    gear(P(-640, 560, -170), W.unit(P(0.25, -0.15, -1)), 190, 15, WOOD, "it was like the watch but it was as big as a cupboard"); gear(P(700, 440, -190), W.unit(P(-0.25, -0.1, -1)), 220, 17, PEOPLE, "it was like the watch but it was as big as a cupboard"); gear(P(560, -620, -260), W.unit(P(-0.2, 0.2, -1)), 170, 13, WOOD, "it was like the watch but it was as big as a cupboard"); gear(P(-600, -520, 260), W.unit(P(0.2, 0.2, -1)), 260, 19, PEOPLE, "it was like the watch but it was as big as a cupboard")
    for e in (-1, 1):                                                         # as big as a cupboard: two posts, a floor and a roof with a bell
        for m in range(-8, 9): p = P(520 * e, 100 * m, 520); [fill(w, p + X * 60 * v, -Z, UP, (56, 22, 96), W.BLUE if (m + v) % 5 == 0 else WOOD, "there was not any metal and so he got some wood", 446, 1130) for v in (-1, 0, 1) if 500 < np.linalg.norm(p + X * 60 * v) < 1090]
        for m in range(7): p = P(e * (70 + 96 * m), 900 - 52 * m, 60); [fill(w, p + Z * 92 * v, W.unit(P(0.5 * e, 1, 0)), Z, (104, 24, 86), W.BLUE if (m + v) % 4 == 0 else WOOD, "there was not any metal and so he got some wood", 446, 1130) for v in range(-2, 3) if 500 < np.linalg.norm(p + Z * 92 * v) < 1100]
    for r, R in enumerate((50, 92, 112, 128, 168)): k = max(8, round(math.tau * R / 60)); [fill(w, P(0, 800 - 50 * r, -170) + P(math.cos(q), 0, math.sin(q)) * R, P(math.cos(q), 0.4 if r == 0 else -0.2 * (r == 4), math.sin(q)), UP, (math.tau * R / k * 0.92, 20, 48), W.BLUE if r == 3 else PEOPLE, "it struck the hours", 446, 1130) for z_ in range(k) for q in [math.tau * z_ / k]]; ball(P(0, 566, -170), 34, WHEEL, "it struck the hours", 14, 12)
    pb = P(-60, -560, -560); d = W.unit(P(-0.42, -1, 0)); top = P(150, -90, -620); [fill(w, top + d * (60 + 74 * m), -Z, d, (26, 20, 70), W.BLUE if m % 3 == 2 else WOOD, "it went and it went for forty years", 446, 1130) for m in range(6)]; disc(top + d * 560, -Z, 124, PEOPLE, "it went and it went for forty years", 42, 30, lambda t: W.BLUE if t < 0.35 else PEOPLE)
    for n in range(9):                                                        # and people walked a very long way, and they stood in his house and they waited for it to go
        x = -720 + 180 * n; c = P(x, -905, -420 - 60 * (n % 2) + 0.0003 * x * x); (man(w, c, UP, W.unit(P(-0.3 * x / 700, 0.7, 0.5)), PEOPLE if n % 2 else WOOD, 1.25 + 0.1 * (n % 3), ((0.5, 0.3), (0.5, 0.3)) if n % 3 else ((1.0, 2.2), (0.5, 0.3)), 0.2, part="they stood in his house and they waited for it to go"), hd(c + UP * (246 + 20 * (n % 3)), 40, P(-0.2 * x / 700, 0.6, 0.6), W.BLUE, WHEEL, "they stood in his house and they waited for it to go")) if np.linalg.norm(c) < 1120 and n != 4 else None
    him = P(-470, -560, -560); sit(w, him, W.unit(P(0.7, 0.1, -0.6)), WHEEL, 1.6, ((1.3, 1.3), (1.2, 1.4)), "he had a knife and it took him two years"); hd(him + UP * 226, 54, P(0.6, -0.1, -0.7), W.BLUE, WHEEL, "he had a knife and it took him two years", 0.8); wc = him + P(150, 130, -110); u, v_ = W.tangent_pair(W.unit(P(0.4, 0.2, -1))); [fill(w, wc + (u * math.cos(q) + v_ * math.sin(q)) * 58, W.unit(P(0.4, 0.2, -1)), u * math.cos(q) + v_ * math.sin(q), (22, 18, 34), WOOD if z_ % 2 else W.BLUE, "he had a knife and it took him two years", 446, 1130) for z_ in range(13) for q in [math.tau * z_ / 13]]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it struck the hours", "he had a knife and it took him two years", "it went and it went for forty years", "they stood in his house and they waited for it to go")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "clock": eye([0, 40, -2050], [0, 0, 0], 86),
    "him": eye([-80, -260, -1750], [-140, -360, -300], 64),
    "bell": eye([620, 760, -1500], [40, 320, 0], 74),
}
PARTS = {"nucleus": "Gears", "membrane": "Woodgrain", "cytoplasm": ("Star", "even"), "sky": "Starchart"}
FLORA = [
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Moonwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hyacinth", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.51},
    {"species": "BleedingHeart", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Duskbat", "Space", 4), ("Nightjar", "Space", 3), ("Vipera", "Time", 4), ("VelvetWorm", "Charge", 4), ("SeaAngel", "Mass", 4))]
HIVES = []
