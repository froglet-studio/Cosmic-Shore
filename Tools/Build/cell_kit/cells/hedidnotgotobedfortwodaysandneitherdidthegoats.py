"""It is some goats and they are dancing.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hedidnotgotobedfortwodaysandneitherdidthegoats"
SEED = 3679
NAME = "He Had Some of What They Were Having and He Joined In"
DESCRIPTION = "He had some goats, and he played a pipe, and when it was time to go home he played a special bit and they all came. And one night they did not come. And he went up to look, and he could hear feet. And they were in a clearing, and they were up on their back legs, and they were dancing. And there was an old one, and she had a bad hip, and she was doing a sort of kick. And he thought, they are poorly. And they would not go to bed. And the next day they went straight back to the same bush. And it had shiny leaves and it had little red berries. And so he had one. And then he had some more. And his feet started. And he told somebody about it, and he was a very serious man, and he said, that is wicked, and he threw them on the fire. And then there was the smell. And everybody came out of their rooms. And they raked them out, and they stood on them to put them out, and they put them in a jug with some hot water, to keep them. And somebody drank it. And they had always gone to sleep at the back when it was prayers, and that night they did not. And they sang all of it, and then they did it again. And people have been like that ever since, until about eleven o'clock."
SUBJECT = "Kaldi, the Ethiopian goatherd of legend, whose goats danced after eating the red cherries of a coffee bush, and the monks who roasted and brewed the beans."
ORIGIN = {
    "maker": "some goats who had had two days of it",
    "today": "he has just got up to join in",
    "needs": "somebody to go and get the serious man",
}
BERRIES, GOATS, GRASS = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # and they were in a clearing, and they were up on their back legs, and they were dancing: a ring of them right round the bush
    for n in range(11):
        a = math.radians(196 + 360 * n / 11); o = P(math.cos(a), 0, math.sin(a)); f = P(-o[2], 0, o[0]) * (1 if n % 2 else -1); lift = 150 * (n % 2); b = o * 770 + UP * (-560 + lift); k = 1.0; up = W.unit(UP + f * 0.22 * (1 if n % 3 else -1)); D_ = (GRASS, GOATS, BERRIES)[n % 3]; sd = W.unit(np.cross(up, f))
        tube(w, [b + up * 110, b + up * 210 + f * 14, b + up * 320 + f * 10], [42, 58, 40], D_, "they were up on their back legs and they were dancing", 9, 40, lambda t, k: W.BLUE if 0.3 < t < 0.55 else None or D_)
        for e in (-1, 1): kn = b + up * 62 + sd * 44 * e + f * (60 if e > 0 else -20); rod(b + up * 116 + sd * 30 * e, kn, 24, D_, "they were up on their back legs and they were dancing", 34, 0); rod(kn, kn - up * (62 if e < 0 else 10) + f * (46 if e > 0 else -10), 18, W.BLUE, "they were up on their back legs and they were dancing", 34, 0); rod(b + up * 300 + sd * 44 * e, b + up * (352 if e > 0 else 400) + sd * 60 * e + f * 100, 20, D_, "they were up on their back legs and they were dancing", 36, 3)
        h = b + up * 398 + f * 26; ball(h, 50, D_, "they were up on their back legs and they were dancing", 24, 13); tube(w, [h + f * 44, h + f * 104 - up * 22], [30, 18], W.BLUE, "they were up on their back legs and they were dancing", 7, 28); rod(h + f * 88 - up * 44, h + f * 80 - up * 104, 13, D_, "they were up on their back legs and they were dancing", 26, 0)
        for e in (-1, 1): tube(w, [h + up * 46 + sd * 22 * e, h + up * 112 + sd * 46 * e - f * 30, h + up * 118 + sd * 74 * e - f * 92], [13, 11, 7], BERRIES if n % 2 else W.BLUE, "they were up on their back legs and they were dancing", 5, 28)
    # and it had shiny leaves and it had little red berries: the bush goes up behind and over, and the core is in the middle of it
    for n in range(9):
        a = math.radians(8 + 164 * n / 8); o = P(math.cos(a), 0, math.sin(a)); pts = [P(0, -560, 0) + o * 440, o * 560 - UP * 120, o * (640 - 60 * (n % 2)) + UP * 330, o * (430 + 90 * (n % 2)) + UP * (720 + 40 * (n % 3))]; tube(w, pts, [30, 26, 20, 12], GRASS, "they went straight back to the same bush", 6, 60, lambda t, k: W.BLUE if int(t * 30) % 6 == 0 else GRASS)
        for m in range(11):
            t = 0.16 + 0.84 * m / 10; i = min(2, int(t * 3)); c = pts[i] + (pts[i + 1] - pts[i]) * (t * 3 - i); e = 1 if m % 2 else -1; sd = P(-o[2], 0, o[0]) * e; ax_ = W.unit(sd + UP * 0.45 - o * 0.25)
            for q in range(3): p = c + ax_ * (44 + 50 * q); (fill(w, p, W.unit(UP * 0.4 - o + sd * 0.1), ax_, ((52, 84, 46)[q], 11, 47), W.BLUE if q == 2 else GRASS if m % 3 else GOATS, "it had shiny leaves and it had little red berries", 446, 1130) if 500 < np.linalg.norm(p) < 1090 else None)
            if m % 2 == 0: [ball(c - sd * 34 - o * 30 + UP * 36 * u, 21, BERRIES, "it had shiny leaves and it had little red berries", 17, 9) for u in (-1, 1) if 500 < np.linalg.norm(c - sd * 34 - o * 30) < 1060]
    # he had a pipe, and he had some of what they were having, and he joined in
    b = P(0, -800, -610); f = P(0, 0, 1); man(w, b, W.unit(UP + X * 0.16), f, BERRIES, 1.7, ((2.3, 1.5), (1.5, 1.0)), 0.6, part="and his feet started"); h = b + W.unit(UP + X * 0.16) * 330; hd(h, 54, f, W.BLUE, GOATS, "and his feet started"); rod(h + X * 40 + UP * 90, h + X * 200 + UP * 200, 15, W.BLUE, "he played a pipe", 34, 3)
    # the serious man had them thrown on the fire, and then there was the smell
    for r in range(5): R = 150 + 128 * r; k = max(8, round(math.tau * R / 118)); [fill(w, P(math.cos(q) * R, -868 + 0.00020 * R * R, math.sin(q) * R), W.unit(P(-math.cos(q) * 0.2, 1, -math.sin(q) * 0.2)), P(math.cos(q), 0, math.sin(q)), (math.tau * R / k * 0.92, 9, 116), W.BLUE if (z_ + r) % 5 == 0 else GOATS if (z_ + 2 * r) % 4 == 0 else GRASS, "and they were in a clearing", 446, 1130) for z_ in range(k) for q in [math.tau * z_ / k + 0.3 * r] if np.linalg.norm(P(R, -868 + 0.00020 * R * R, 0)) < 1095]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and his feet started", "he played a pipe", "they were up on their back legs and they were dancing", "it had shiny leaves and it had little red berries")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "dance": eye([0, 60, -2050], [0, -40, 0], 88),
    "goat": eye([-380, -160, -1650], [-160, -420, -420], 60),
    "over": eye([700, 900, -1300], [0, -100, 0], 78),
}
PARTS = {"nucleus": "Campfires", "membrane": "Climbers", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "BleedingHeart", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Moonwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Anglerfish", "Charge", 2), ("Opabinia", "Mass", 4), ("Zeus", "Time", 4), ("Elephant", "Charge", 2), ("Deinopis", "Space", 4))]
HIVES = []
