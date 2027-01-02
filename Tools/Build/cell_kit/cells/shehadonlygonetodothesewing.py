"""It is a hut and there is a cat in it and a lady who can not shoot.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadonlygonetodothesewing"
SEED = 3452
NAME = "She Shut Her Eyes and Then She Went to See What It Was"
DESCRIPTION = "They were going to go and live on an island, four men, and they wanted somebody to do the sewing. And she was frightened of guns, and she was frightened of bears. And she had a little boy who was poorly, and she wanted the money for him. And there was a cat, and the cat was called Vic. And they said, there will be lots to eat, and a ship will come in the summer. And the ship did not come. And three of them went off over the ice to get somebody, and nobody saw them again. And the other one was ill, and he shouted at her. And then there was only her and the cat. So she got the gun, and she put a tin up, and she had a go, and it knocked her over. And she had another go. And she made a thing to rest it on. And she got a fox. And then she got a seal. And she put a platform up over the bed so that she could see the bears before they saw her. And she made a boat out of a skin, and it blew away, so she made another one. And she sewed. And she wrote it all down. And it was two years. And there was a ship. And she had got a new coat on that she had made, with a fur collar, and she was smiling."
SUBJECT = "Ada Blackjack, the Inupiat seamstress left on Wrangel Island by the 1921 Arctic expedition organised by Vilhjalmur Stefansson: she learned to shoot and trap and lived alone with the cat Vic until rescue in 1923."
ORIGIN = {
    "maker": "four men, and three of them have gone for help",
    "today": "there is something on the roof",
    "needs": "for it to come a bit closer",
}
HUT, BEAR, SNOW = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for g in (-1, 1):                                                         # she put a platform up over the bed
        for m in range(-6, 7):
            for v in range(9): t = v / 8; p = P(g * (40 + 620 * t), 660 - 560 * t ** 1.1, m * 84 + 30); fill(w, p, P(g * 0.66, 0.75, 0), Z, (94, 9, 80), W.BLUE if v == 8 or (v * 5 + m) % 17 == 0 else SNOW if v < 3 or (v + m) % 6 == 0 else HUT, "they were going to go and live on an island", 446, 1130) if 455 < np.linalg.norm(p) < 1085 else None
        for m in range(-5, 7):
            for h in range(8): p = P(g * 560, 40 - 82 * h, m * 84 + 20); fill(w, p, P(g, 0, 0), Z, (76, 12, 81), W.BLUE if (h * 3 + m) % 13 == 0 else HUT if h % 2 else SNOW if h == 7 else HUT, "they were going to go and live on an island", 446, 1130) if 455 < np.linalg.norm(p) < 1085 else None
    for m in range(-7, 8):
        for h in range(16): p = P(m * 78, -560 + 78 * h, 570); fill(w, p, Z, X, (74, 10, 74), W.BLUE if (m * 5 + h * 3) % 19 == 0 else HUT, "they were going to go and live on an island", 446, 1130) if abs(p[0]) < 600 - max(0, p[1] - 60) * 1.0 and np.linalg.norm(p) < 1085 else None
    for i in range(23): t = i / 22 * 2 - 1; fill(w, P(620 * t, 690 - 600 * abs(t) ** 1.1, -470), P(0, 0, -1), P(1, -0.95 * np.sign(t) if i != 11 else 0, 0), (60, 40, 80), W.BLUE if i % 2 else HUT, "she wrote it all down", 446, 1130)
    for g in (-1, 1): [fill(w, P(g * 540, 20 - 78 * h, -470), -Z, UP, (74, 40, 74), W.BLUE if h % 3 == 0 else HUT, "she wrote it all down", 446, 1130) for h in range(8)]
    hd = P(-60, 800, -230); rows(hd, (270, 200, 230), 60, 18, "she could see the bears before they saw her", lambda q, m, i: BEAR, lambda q: 460 < np.linalg.norm(hd + q * P(270, 200, 230)) < 1095); mz = hd + P(-30, -70, -240); ball(mz, (120, 90, 110), W.BLUE, "she could see the bears before they saw her", 40, 15, lambda q: HUT if q[2] < -0.70 and q[1] > -0.1 else BEAR if q[1] > 0.3 else W.BLUE)
    for g in (-1, 1): ball(hd + P(-30 + 128 * g, 60, -222), 34, W.BLUE, "she could see the bears before they saw her", 18, 12, lambda q: HUT if math.hypot(q[0], q[1]) < 0.62 and q[2] < 0 else W.BLUE); ball(hd + P(200 * g, 150, 0), (74, 80, 50), BEAR, "she could see the bears before they saw her", 32, 14, lambda q: W.BLUE if q[2] < -0.6 else BEAR); pw = P(-60 + 330 * g, 500 - 40 * (g > 0), -470); ball(pw, (112, 78, 84), BEAR, "there is something on the roof", 38, 15); [tube(w, [pw + P(-72 + 36 * v, -40, -66), pw + P(-76 + 38 * v, -100, -84), pw + P(-72 + 36 * v, -140, -66)], [15, 13, 5], W.BLUE, "there is something on the roof", 5, 34) for v in range(5)]
    ad = P(220, -900, -590); man(w, ad, UP, W.unit(P(-0.5, 0.3, -1)), HUT, 2.2, ((1.3, 1.9), (1.35, 1.7)), 0.2, part="she shut her eyes"); hh = ad + UP * 400; [fill(w, hh + P(math.cos(q) * 96, 8 + math.sin(q) * 98, -4), P(math.cos(q), math.sin(q), -0.6), P(-math.sin(q), math.cos(q), 0), (40, 34, 44), W.BLUE, "she had got a new coat on", 446, 1130) for q in [math.tau * z / 13 for z in range(13)]]; gn = ad + P(-10, 330, -120); rod(gn, gn + W.unit(P(-0.75, 0.55, -0.1)) * 330, 22, SNOW, "she had a go, and it knocked her over", 46, 4); [rod(gn + P(-150, 110, -10), P(-150 * 0 + 60 + 60 * v, -900, -690 + 10 * v), 14, BEAR, "a thing to rest it on", 48) for v in (-1, 1)]
    ct = P(-250, -870, -600); ball(ct, (62, 74, 58), SNOW, "and the cat was called Vic", 25, 13, lambda q: W.BLUE if q[2] < -0.5 and q[1] < 0.5 else SNOW); ch = ct + P(0, 112, -14); ball(ch, (48, 42, 42), SNOW, "and the cat was called Vic", 20, 12); [fill(w, ch + P(30 * g, 46, 0), Z, UP, (26, 13, 34), W.BLUE, "and the cat was called Vic", 446, 1130) for g in (-1, 1)]; tube(w, [ct + P(56, -40, 0), ct + P(130, -30, 10), ct + P(156, 60, 10), ct + P(130, 130, 10)], [18, 19, 18, 13], SNOW, "and the cat was called Vic", 6, 34, lambda t, k: W.BLUE if k % 3 == 2 else SNOW)
    tn = P(-470, -880, -560); [fill(w, tn + UP * (20 + 50 * h) + P(math.cos(q) * 36, 0, math.sin(q) * 36), P(math.cos(q), 0, math.sin(q)), UP, (26, 11, 46), HUT if h else W.BLUE, "she put a tin up", 446, 1130) for h in range(2) for q in [math.tau * z / 8 for z in range(8)]]; rod(tn + UP * -60, tn, 60, SNOW, "she put a tin up", 60)
    sk = P(560, -900, -330); [fill(w, sk + P(60 * x, 9 * x * x + 34 * h, v * 80 * math.sqrt(max(0.05, 1 - (x / 3.5) ** 2))), P(0, -0.3, v), X, (36, 11, 58), W.BLUE if h else BEAR, "she made a boat out of a skin", 446, 1130) for x in range(-3, 4) for h in range(2) for v in (-1, 1)]
    for r in range(2, 13):
        R = 86 * r; k = round(math.tau * R / 88); [fill(w, P(math.cos(a) * R, -960 + 30 * math.sin(3 * a + r * 0.6), math.sin(a) * R), P(0.1 * math.cos(3 * a + r * 0.6), 1, 0), P(-math.sin(a), 0, math.cos(a)), (84, 22, 85), W.BLUE if (i + r) % 5 == 0 else BEAR if (i * 3 + r) % 11 == 0 else SNOW, "and the ship did not come", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R, -960, math.sin(a) * R)) < 1090]
    for n in range(12): p = P(-620 - 30 * (n % 2), -905, -330 + 100 * n); [ball(p + P(34 * g, 0, 40 * g), (20, 9, 28), W.BLUE, "nobody saw them again", 14, 9) for g in (-1, 1)] if np.linalg.norm(p) < 1085 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she shut her eyes", "she had got a new coat on", "she had a go, and it knocked her over", "and the cat was called Vic", "there is something on the roof", "she could see the bears before they saw her", "a thing to rest it on", "she put a tin up", "she wrote it all down")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "gun": eye([60, -480, -1660], [40, -560, 0], 64),
    "bear": eye([-420, 760, -1420], [-40, 260, 0], 74),
    "hut": eye([1120, 260, -920], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Lamp", "membrane": "Geese", "cytoplasm": ("Feather", "streams"), "sky": "Sierra"}
FLORA = [
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "TubeSponge", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chelmon", "Space", 4), ("Pelican", "Mass", 2), ("Euprymna", "Charge", 4), ("Cuttlefish", "Time", 2), ("Stingray", "Charge", 2))]
HIVES = []
