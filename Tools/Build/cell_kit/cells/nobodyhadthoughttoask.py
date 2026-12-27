"""It is a horse and it is only walking.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nobodyhadthoughttoask"
SEED = 3460
NAME = "It Was Not Trotting and They Could Not Get Any Nearer"
DESCRIPTION = "There was a little hill, and if you sat on it, then either somebody hit you or you saw something wonderful. So he went and sat on it. And there was a lady going past, on a big white horse, and she had got a gold dress on. And it was only walking. And he said, go and ask who she is. And somebody ran down, and she had gone by. So he ran after her. And the more he ran the further off she was, and she was still only walking. And they went and got the fastest horse that there was. And he went as fast as it could go, and she was the same, she was just up there in front. And they did it all again the next day. And the day after that he went himself. And he went so fast that he thought the horse was going to drop. And she was not hurrying at all. And he was all out of breath, and he shouted. He said, please will you stop. And she did. And she said, of course I will, and it would have been a lot better for the horse if you had asked me that before. And she put her veil back. And she had come to see him. And she had three birds, and when they sang it did not matter how long you had been there."
SUBJECT = "Rhiannon in the first branch of the Mabinogi: Pwyll, Prince of Dyfed, on the mound of Arberth sees a lady on a pale horse whom no rider can overtake until he asks her to stop, Gwawl, the birds of Rhiannon."
ORIGIN = {
    "maker": "the other side, and she had come to see him",
    "today": "they have been going flat out for three days",
    "needs": "somebody with some manners",
}
HORSE, HIM, GOLD = W.TEAMS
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
    def nag(c, k, dom, part, g=-1):                                          # a small one, galloping
        c = np.array(c, float); q_ = lambda x, y, z=0: c + P(g * x * k, y * k, z * k); ball(c, (92 * k, 46 * k, 40 * k), dom, part, 26 * k ** 0.5, 12); tube(w, [q_(70, 20), q_(128, 74), q_(150, 92)], [34 * k, 24 * k, 20 * k], dom, part, 7, 30 * k ** 0.5); tube(w, [q_(146, 94), q_(200, 66)], [21 * k, 12 * k], dom, part, 6, 28 * k ** 0.5); [tube(w, [q_(a, -24, z), q_(b, -70, z), q_(d, -100, z)], [15 * k, 10 * k, 8 * k], dom, part, 5, 30 * k ** 0.5, lambda t, k_: W.BLUE if t > 0.85 else dom) for a, b, d, z in ((62, 120, 170, 18), (62, 104, 140, -18), (-66, -110, -166, 18), (-66, -128, -190, -18))]; tube(w, [q_(-88, 14), q_(-140, 34), q_(-196, 20)], [11 * k, 13 * k, 6 * k], W.BLUE, part, 5, 32 * k ** 0.5)
    rows(P(40, 0, 0), (650, 520, 500), 78, 17, "she was still only walking", lambda q, m, i: W.BLUE if (m * 3 + i * 5) % 23 == 0 else HIM if q[1] > 0.45 and abs(q[0] - 0.05) < 0.34 else HORSE, lambda q: not (q[2] < 0 and math.hypot(q[0] * 650 + 40, q[1] * 520) < 440) and np.linalg.norm(q * np.array([650, 520, 500]) + P(40, 0, 0)) > 452 and q[0] * 650 < 640)      # a big white horse
    for i in range(46): a = math.tau * i / 46; fill(w, P(math.cos(a) * 466, math.sin(a) * 456, -470 + 90 * abs(math.cos(a)) ** 3 + 90 * abs(math.sin(a)) ** 3), -Z, P(-math.sin(a), math.cos(a), 0), (50, 34, 58), W.BLUE if i % 2 else HIM, "she was still only walking", 446, 1130)
    nk = [P(-440, 230, 0), P(-600, 440, 0), P(-690, 620, 0), P(-716, 720, 0)]; tube(w, nk, [215, 165, 128, 112], HORSE, "on a big white horse", 18, 66, lambda t, k: W.BLUE if (k * 3 + int(t * 9)) % 13 == 0 else HORSE)
    tube(w, [P(-690, 730, 0), P(-800, 610, 0), P(-900, 470, 0), P(-930, 420, 0)], [120, 98, 68, 62], HORSE, "on a big white horse", 14, 48, lambda t, k: W.BLUE if t > 0.88 else HIM if 0.42 < t < 0.5 or 0.8 < t < 0.86 else HORSE); ball(P(-920, 412, 0), (60, 56, 58), HORSE, "on a big white horse", 27, 12); [fill(w, P(-664 + 6 * m, 830 + 44 * m, 58 * g), P(-1, 0.2, 0), UP, (44 - 13 * m, 16, 48), W.BLUE if m == 1 else HORSE, "on a big white horse", 446, 1130) for g in (-1, 1) for m in range(3)]; [ball(P(-780, 676, 102 * g), 24, HIM, "on a big white horse", 14, 14) for g in (-1, 1)]
    for m in range(11): t = m / 10; p = P(-560 - 60 * t + 170 * (1 - t), 420 + 420 * t, 0) + P(60, 40, 0); [fill(w, p + P(36 * v, 20 * v, 44 * u), Z, P(0.9, -0.5 - 0.3 * u, 0), (36, 20, 100), W.BLUE if (m + v + u) % 2 else GOLD, "on a big white horse", 446, 1130) for v in (0, 1) for u in (-1, 1) if 455 < np.linalg.norm(p) < 1060]
    for x0, x1, x2, z in ((-360, -470, -430, -230), (-330, -300, -210, 230), (430, 400, 500, -230), (470, 560, 640, 230)): tube(w, [P(x0, -330, z), P(x1, -620, z), P(x2 - 20, -840, z), P(x2 - 40, -900, z)], [130, 76, 56, 66], HORSE, "she was still only walking", 12, 56, lambda t, k: W.BLUE if 0.8 < t < 0.93 else HIM if t >= 0.93 else HORSE)
    [tube(w, [P(650, 180, z), P(790, 120, z * 1.6), P(850, -120, z * 2), P(830, -380, z * 2.4)], [32, 44, 40, 14], GOLD if z else W.BLUE, "she was still only walking", 7, 52, lambda t, k, z=z: W.BLUE if (k + int(t * 8)) % 4 == 0 else GOLD) for z in (-34, 0, 34)]
    ld = P(90, 590, -40); sit(w, ld, W.unit(P(-0.5, 0, -1)), GOLD, 2.7, ((0.8, 0.9), (1.1, 1.0)), "she had got a gold dress on"); [fill(w, P(-60 + 62 * x, 560 - 52 * m, -330 - 44 * m), W.unit(P(0, 0.4, -1)), UP, (56, 14, 50), W.BLUE if (x + m) % 3 == 0 else GOLD, "she had got a gold dress on", 446, 1130) for x in range(6) for m in range(3)]; hv = ld + UP * 335; [fill(w, hv + P(60 + 54 * m, 40 - 20 * m + 16 * math.sin(m), 34 * v), P(0.3, 1, 0), X, (32, 10, 50), W.BLUE if (m + v) % 2 else GOLD, "and she put her veil back", 446, 1130) for m in range(8) for v in (-1, 0, 1) if np.linalg.norm(hv + P(60 + 54 * m, 40, 0)) < 1080]
    c = P(520, -700, -560); nag(c, 1.25, HIM, "he went so fast that he thought the horse was going to drop"); man(w, c + P(10, 44, 0), UP, W.unit(P(-1, 0, -0.2)), HIM, 0.95, ((1.6, 1.2), (1.2, 1.9)), 0.2, hat=GOLD, part="he went so fast that he thought the horse was going to drop"); [fill(w, c + P(290 + 60 * m, -110 + 22 * math.sin(m * 2), 30 * v), UP, X, (26, 22, 46), W.BLUE if m % 2 else GOLD, "he went so fast that he thought the horse was going to drop", 446, 1130) for m in range(3) for v in (-1, 1) if np.linalg.norm(c + P(290 + 60 * m, -110, 30 * v)) < 1090]
    md = P(-420, -940, -520); rows(md, (230, 170, 200), 50, 15, "there was a little hill", lambda q, m, i: W.BLUE if m % 4 == 3 else HORSE, lambda q: q[1] > 0 and np.linalg.norm(md + q * 200) < 1110); sit(w, md + UP * 196, W.unit(P(0.6, 0, -1)), HIM, 1.3, ((1.1, 1.3), (0.9, 0.9)), "there was a little hill")
    for n in range(3): b = P(330 + 170 * n, 880 - 110 * n, -260 + 60 * n); ball(b, (44, 32, 30), GOLD, "she had three birds", 18, 11); ball(b + P(-44, 26, 0), 21, GOLD, "she had three birds", 13, 10); [fill(w, b + P(10 + 20 * m, 20 + 20 * m, g * (40 + 38 * m)), UP + P(0, 0, -0.5 * g), X, (50 - 12 * m, 9, 38), W.BLUE if m == 1 else GOLD, "she had three birds", 446, 1130) for g in (-1, 1) for m in range(3)]
    for x in range(-12, 13): [fill(w, P(x * 88, -975, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else GOLD if (x + z) % 2 else HIM, "he went and sat on it", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -975, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "on a big white horse", "she had got a gold dress on", "he went so fast that he thought the horse was going to drop", "there was a little hill", "she had three birds")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "horse": eye([-240, 160, -1840], [-120, 0, 0], 68),
    "rider": eye([760, -380, -1560], [140, -360, 0], 70),
    "lady": eye([-900, 760, -1240], [-80, 280, 0], 74),
}
PARTS = {"nucleus": "Horses", "membrane": "Horseshoes", "cytoplasm": ("Feather", "even"), "sky": "Sierra"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Hare", "Time", 2))]
HIVES = []
