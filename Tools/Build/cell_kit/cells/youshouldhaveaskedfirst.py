"""She only had six and that is six months.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youshouldhaveaskedfirst"
SEED = 3230
NAME = "That Is Why There Is a Winter"
DESCRIPTION = "She was picking flowers and there was a really good one, and she pulled it and it would not come, and then it did come, and the hole got bigger. And it kept on getting bigger. And there were four black horses in it, and somebody driving. And he grabbed her and the ground shut. And there was only one of her flowers left on the top. And her mum looked everywhere. She had got two torches and she lit them in a volcano, and she did not stop to eat. And she was the one who made things grow. So nothing did. It all went brown and the snow came, and people were asking her, please. And down there, there was a table with everything on it, and she did not have any. She was very good. She did not touch any of it. And she was so hungry. And there was a fruit, that one with the red beads in it, and she had six. Just six beads. And that is why she has to go back, it is a month for every one. And when she comes up her mum is so pleased that it is spring. And if she had only had one, then it would only be January."
SUBJECT = "Persephone taken by Hades in his chariot of black horses, Demeter searching with torches, six pomegranate seeds, reason for winter"
ORIGIN = {
    "maker": "a flower that would not come up",
    "today": "she has had six of them",
    "needs": "her mum to stop looking",
}
GROW, HORSE, FRUIT = W.TEAMS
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


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None):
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u, e), part, 448.0, 1150.0)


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
    for i in range(330):                                                     # there was a fruit, that one with the red beads in it
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 330; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        d0 = math.hypot(q[0] / 0.74, (q[1] - 0.02) / 0.70)
        if q[2] < 0 and d0 < 1 + 0.12 * math.sin(7 * math.atan2(q[1], q[0])): continue
        fill(w, q * 505, q, W.tangent_pair(q)[0], (72, 18, 72), W.BLUE if i % 10 == 0 else FRUIT, "there was a fruit", 446, 1130)
    for i in range(12):
        a = math.tau * i / 12
        for m in range(3): fill(w, P(math.cos(a) * (120 + 24 * m), 520 + 46 * m, math.sin(a) * (120 + 24 * m)), P(math.cos(a), -0.4, math.sin(a)), UP + P(math.cos(a), 0, math.sin(a)) * 0.5, (58 - 16 * m, 18, 48), W.BLUE if m == 2 else FRUIT, "there was a fruit", 446, 1130)
    for i in range(26):                                                      # and she had six
        a = math.tau * i / 26; k = 1 + 0.10 * (i % 2); p = P(math.cos(a) * 372 * k, 8 + math.sin(a) * 352 * k, -330); 
        if np.linalg.norm(p) > 470: ball(p, 34, FRUIT if i % 4 else W.BLUE, "the red beads in it", 15, 13)
    for i in range(6): 
        a = -math.pi / 2 + (i - 2.5) * 0.17; c = P(math.cos(a) * 640, -330 + 0 * i, math.sin(a) * 640); ball(c, (30, 38, 30), FRUIT, "she had six, just six beads", 16, 14); fill(w, c - UP * 46, UP, X, (64, 13, 64), W.BLUE, "she had six, just six beads", 446, 1130)
    def tree(side):                                                          # half of it is summer and half is winter
        for n in range(7):
            a = (0.25 + 0.36 * n) if side > 0 else math.pi - (0.25 + 0.36 * n) ; a = side * 0 + a
            base = P(side * 60, 560, 220 + 30 * n * 0.3); e = P(side * (260 + 90 * n * 0.9), 960 - 70 * n - 6 * n * n, 330 - 130 * n * 0.9)
            pts = [P(side * 40, 520, 240), (base + e) / 2 + UP * 90, e]; pts = [p * min(1, 1030 / np.linalg.norm(p)) * (1 if np.linalg.norm(p) > 560 else 560 / np.linalg.norm(p)) for p in pts]
            tube(w, pts, [44, 34, 18], HORSE if side < 0 else GROW, "it all went brown and the snow came" if side < 0 else "she was the one who made things grow", 7, 48, lambda t, g: W.BLUE if (g < 3 and side < 0) or g == 6 else HORSE if side < 0 else GROW)
            for j in range(13):
                t = 0.35 + 0.65 * j / 12; p = pts[1] * (1 - t) * 1.0 + pts[2] * t; b = j * 2.4; o = P(math.cos(b), 0.3 + math.sin(b), math.sin(1.3 * b)); o = W.unit(o); q = p + o * (52 + 34 * (j % 3))
                if not 560 < np.linalg.norm(q) < 1105: continue
                if side > 0: fill(w, q, np.cross(o, X) + UP * 0.2, o, (34, 13, 62), W.BLUE if j % 5 == 0 else GROW, "she was the one who made things grow", 446, 1130)
                elif j % 3 == 0: fill(w, q, np.cross(o, X) + UP * 0.2, o, (14, 13, 74), HORSE if j % 2 else W.BLUE, "it all went brown and the snow came", 446, 1130)
            if side > 0 and n % 2 == 0: ball(pts[2] - UP * 60, 32, FRUIT, "she was the one who made things grow", 14, 13)
    tree(1); tree(-1)
    for i in range(70):                                                      # and the snow
        a = 2.0 + 2.5 * ((i * 0.7549) % 1); r = 640 + 330 * ((i * 0.5698) % 1); p = P(math.cos(a) * r, -330 + 1000 * ((i * 0.618) % 1), math.sin(a) * r * -1 if False else math.sin(a) * r)
        if p[0] < -200 and 560 < np.linalg.norm(p) < 1090:
            for g in range(3): fill(w, p, Z, UP * math.cos(g * math.pi / 3) + X * math.sin(g * math.pi / 3), (13, 13, 52), W.BLUE if g else HORSE, "it all went brown and the snow came", 446, 1130)
    for m in range(8):                                                       # the hole got bigger
        r = 560 + 62 * m; n = round(math.tau * r / 70)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); crack = 60 * math.sin(9 * a) + 40 * math.sin(4 * a + 1)
            if r < 640 + crack: continue
            y = -420 - 12 * m + (90 if r < 740 + crack else 0) * (1 if True else 0); p = v * r + UP * y
            if v[2] < -0.30 + 0.1 * math.sin(7 * a): continue
            if 540 < np.linalg.norm(p) < 1112: fill(w, p, UP + v * (0 if r > 740 + crack else -0.6), v, (math.tau * r / n * 0.92, 30, 60), W.BLUE if v[0] < -0.05 and (i + m) % 4 else HORSE if v[0] < -0.05 else GROW if (i + 2 * m) % 7 else FRUIT, "the ground, and it shut", 446, 1130)
    for n in range(16):                                                      # she was picking flowers
        a = -1.2 + 2.3 * n / 15; r = 830 + 90 * (n % 2); b = P(math.cos(a) * r, -500, math.sin(a) * r); b = b * min(1, 990 / np.linalg.norm(b))
        fill(w, b + UP * 56, Z, UP, (13, 13, 84), GROW, "she was picking flowers", 446, 1130)
        for g in range(6): c = math.tau * g / 6; fill(w, b + UP * 108 + P(math.cos(c), 0.2, math.sin(c)) * 24, UP, P(math.cos(c), 0.3, math.sin(c)), (22, 13, 36), W.BLUE if g % 2 else FRUIT if n % 2 else GROW, "she was picking flowers", 446, 1130)
    for n, (x, z, dx) in enumerate(((-650, -390, -0.85), (-240, -640, -0.75), (240, -640, 0.75), (650, -390, 0.85))):      # there were four black horses in it
        c = P(x, -520 - 130 * (n in (1, 2)), z); f = W.unit(P(dx, 0.5, -0.28)); u = W.unit(UP - f * (f @ UP) * 1.0)
        beast(w, c, u, f, HORSE, 1.6, legs=58, neck=(40, 46), ears=14, nose=36, tail=((-18, -10), (-26, -60)), horns=None, trim=W.BLUE, part="there were four black horses in it", head_turn=0.0)
        s = np.cross(u, f); tube(w, [c + f * 60 + s * 30, c * 0.6 + P(0, -760, -60) * 0.4, P(0, -760, -160)], [13, 13, 13], FRUIT, "somebody driving", 4, 52, lambda t, g: FRUIT if g % 2 else W.BLUE)
    ch = P(0, -820, -160)
    for i in range(12): a = math.pi + math.pi * i / 11; [fill(w, ch + P(math.cos(a) * 170, 50 * m - 40, math.sin(a) * 120), P(math.cos(a), 0, math.sin(a)), UP, (50, 22, 48), W.BLUE if (i + m) % 4 == 0 else FRUIT, "somebody driving", 446, 1130) for m in range(3)]
    man(w, ch + P(-60, -30, 0), UP, -Z, HORSE, 1.5, ((0.9, 0.9), (0.9, 0.8)), 0.1, hat=FRUIT, part="somebody driving")
    for e in (-1, 1):                                                        # she had got two torches and she lit them in a volcano
        b = P(840 + 40 * e, -380, -330 - 150 * e) if e > 0 else P(760, -390, -470)
        b = b * min(1, 1000 / np.linalg.norm(b)); 
        if e > 0: man(w, P(800, -410, -330) * 0.98, UP, W.unit(P(-0.6, 0, -0.6)), GROW, 1.5, ((0.4, 1.4), (0.4, 1.4)), 0.3, hat=W.BLUE, part="her mum looked everywhere")
    for g in (-1, 1):
        q = P(770 + 70 * g, 10, -420 - 50 * g); q = q * min(1, 960 / np.linalg.norm(q)); fill(w, q, Z, UP, (20, 20, 100), GROW, "she had got two torches", 446, 1130)
        for i in range(7): a = math.tau * i / 7; fill(w, q + UP * 92 + P(math.cos(a), 0, math.sin(a)) * 20, P(math.cos(a), 0, math.sin(a)), UP, (20, 13, 84 if i % 2 else 56), FRUIT if i % 2 else W.BLUE, "she had got two torches", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she had six, just six beads", "the red beads in it", "somebody driving", "there were four black horses in it", "her mum looked everywhere", "she had got two torches", "limb", "there was a fruit", "she was the one who made things grow", "she was picking flowers", "it all went brown and the snow came", "the ground, and it shut")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "horses": eye([-360, -420, -1290], [0, -560, -300], 86),
    "summer": eye([1020, 360, -520], [240, 160, 0], 98),
    "winter": eye([-980, 480, -480], [-240, 200, 60], 98),
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Autumn", "cytoplasm": ("Petal", "even"), "sky": "Overhang"}
FLORA = [
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colinus", "Mass", 4), ("Stag", "Time", 2), ("LeafInsect", "Charge", 4), ("Wasp", "Space", 4), ("StagBeetle", "Time", 4))]
HIVES = []
