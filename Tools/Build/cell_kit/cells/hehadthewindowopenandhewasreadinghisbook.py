"""It is quite fresh, but you do get used to it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadthewindowopenandhewasreadinghisbook"
SEED = 3943
NAME = "He Had It Every Morning and It Was Only Air"
DESCRIPTION = "It is a bath and there is not any water. And he said that people were frightened of cold air, and that it was silly, and that you get a cold off other people, in a room with the window shut. And so every day he got up, and he took off all of his things, and he opened the window. And he sat there, for an hour, and he read, or he wrote a letter. And then he got back into bed and he had the loveliest sleep. And he had to share a bed at an inn once, with another man who was going to be president. And they had a row about the window. And he told him all about it, about the cold air, and he went on so long that the other one fell asleep. And so it was open."
SUBJECT = "Benjamin Franklin's air baths, sitting without clothes at an open window, John Adams and the inn at New Brunswick 1776"
ORIGIN = {
    "maker": "a clever man, he has not got anything on, do not look",
    "today": "shut the window, no, he will only open it",
    "needs": "a cold potato, he says it is good for you",
}
WINDOW, CURTAIN, CHAIR = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # it is a window and it is wide open, and the core is the cold, and it is coming in
    for e in (-1, 1):
        for m in range(14): [fill(w, P(e * (500 + ox), -560 + 92 * m, oz), P(0, 0, 1 if oz > 0 else -1), UP, (64, 24, 86), W.BLUE if (m + int(ox > 0)) % 6 == 0 else WINDOW, "it was open as far as it would go", 446, 1130) for ox in (-34, 34) for oz in (-60, 60) if 474 < np.linalg.norm(P(e * (500 + ox), -560 + 92 * m, oz)) < 1100]
        # that is a shutter, it is folded right back
        for i in range(4):
            for m in range(13):
                q = P(e * (590 + 74 * i), -520 + 92 * m, -110 - 74 * i)
                if np.linalg.norm(q) < 1095: fill(w, q, W.unit(P(e * 0.7, 0, -0.7)), UP, (92, 17, 84), W.BLUE if (i + m) % 5 == 0 else CHAIR if i in (0, 3) or m % 4 == 0 else WINDOW, "it was open as far as it would go", 446, 1130)
    for y in (-600, 700): [fill(w, P((i - 6) * 88, y, oz), P(0, 0, 1 if oz > 0 else -1), X, (92, 24, 82), W.BLUE if i % 4 == 0 else WINDOW, "it was open as far as it would go", 446, 1130) for i in range(13) for oz in (-60, 60) if np.linalg.norm(P((i - 6) * 88, y, oz)) < 1095]
    # those are the curtains, and they are blowing right in
    for e in (-1, 1):
        for i in range(8):
            for m in range(12):
                t = m / 11; bl = 330 * math.sin(t * 2.2) ** 1.5; x = e * (585 - 40 * i + 0.30 * bl * (0.4 + 0.1 * i) - 30 * math.sin(m * 0.9)); z = -150 - bl * (0.6 + 0.09 * i) - 26 * math.cos(i * 1.6 + m * 0.5); q = P(x, 640 - 95 * m, z)
                if np.linalg.norm(q) < 480 or np.linalg.norm(q) > 1090: continue
                fill(w, q, W.unit(P(0.5 * math.sin(i * 1.6), 0.45 * math.cos(t * 3), -1)), W.unit(P(0.1 * e, -1, -0.6 * math.cos(t * 2.4))), (44, 11, 90), W.BLUE if i % 4 == 0 else CURTAIN, "it was ever so cold and he said that it was lovely", 446, 1130)
    # there is the wind, and you can see it, it is in stripes
    for j_ in range(9):
        b = math.tau * j_ / 9; R = 300 + 40 * (j_ % 2)
        for m in range(12): t = m / 11; q = P(math.cos(b + 0.9 * t) * (R + 230 * t), math.sin(b + 0.9 * t) * (R + 200 * t) + 60, 620 - 1150 * t); (fill(w, q, W.unit(P(math.cos(b + 0.9 * t), math.sin(b + 0.9 * t), 0.2)), W.unit(P(-math.sin(b + 0.9 * t) * 0.45, math.cos(b + 0.9 * t) * 0.45, -1)), (24, 12, 86), W.BLUE if m % 2 else CURTAIN, "it was only air", 446, 1130) if 480 < np.linalg.norm(q) < 1080 else None)
    # that is him, he is in his chair and he has got a book and he has not got anything else
    FY = -700; c = P(-330, FY + 120, -640); f = W.unit(P(0.8, 0, -0.5)); s_ = P(-f[2], 0, f[0]); PH = "he sat there for an hour and he had not got anything on"
    [fill(w, c + s_ * (i - 1) * 78 + f * (j_ - 1) * 78, UP, f, (72, 21, 72), W.BLUE if (i + j_) % 4 == 0 else CHAIR, "and that is his best chair", 446, 1130) for i in range(3) for j_ in range(3)]; [fill(w, c - f * 126 + s_ * (i - 1) * 78 + UP * (40 + 78 * j_), f, UP, (72, 21, 72), W.BLUE if (i + 2 * j_) % 5 == 0 else CHAIR, "and that is his best chair", 446, 1130) for i in range(3) for j_ in range(5)]; [rod(c + s_ * e * 96 + f * g * 96 - UP * 20, c + s_ * e * 96 + f * g * 96 - UP * 104, 24, CHAIR, "and that is his best chair", 42) for e in (-1, 1) for g in (-1, 1)]
    sit(w, c + UP * 30, f, WINDOW, 1.95, ((1.0, 1.4), (1.0, 1.4)), PH); h = c + UP * 274; hd(h, 54, f, W.BLUE, CURTAIN, PH, True); [fill(w, h + f * 58 + s_ * e * 26 + UP * 8 + (s_ * math.cos(b) + UP * math.sin(b)) * 20, f, s_ * math.cos(b) + UP * math.sin(b), (17, 13, 13), CHAIR, PH, 446, 1130) for e in (-1, 1) for b in [math.tau * n / 6 for n in range(6)]]; [fill(w, c + UP * 190 + f * 170 + s_ * e * 44, W.unit(-f + s_ * e * 0.5 + UP * 0.4), UP, (80, 17, 104), W.BLUE if e > 0 else CHAIR, PH, 446, 1130) for e in (-1, 1)]
    # that is his bed, and there is another man in it, and he has got the covers up
    c = P(430, FY + 90, -480); [fill(w, c + P((i - 1.5) * 88, 0, (j_ - 2) * 88), UP, X, (82, 40, 82), W.BLUE if (i + j_) % 4 == 0 else CURTAIN, "and the other one wanted it shut", 446, 1130) for i in range(4) for j_ in range(5)]; [fill(w, c + P(math.cos(b) * 100, 40 + math.sin(b) * 90, (j_ - 1.0) * 84 + 70), P(math.cos(b), math.sin(b), 0), Z, (math.pi * 95 / 6 * 0.88, 15, 78), W.BLUE if (n + j_) % 3 == 0 else CURTAIN, "and the other one wanted it shut", 446, 1130) for j_ in range(3) for n in range(7) for b in [math.pi * n / 6]]; hd(c + P(0, 74, -140), 50, W.unit(P(0, 1, -0.4)), W.BLUE, CHAIR, "and the other one wanted it shut", False); [fill(w, c + P((i - 1.5) * 88, 74 + 80 * j_, -224), -Z, UP, (82, 21, 74), CHAIR if (i + j_) % 3 else W.BLUE, "and the other one wanted it shut", 446, 1130) for i in range(4) for j_ in range(2)]
    for r in range(10): R = 60 + 92 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (86, 13, math.tau * R / k * 0.9), W.BLUE if (n + r) % 6 == 0 else CHAIR if (n + r) % 2 else CURTAIN, "it was on the floor, all of his things", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY - 20, math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he sat there for an hour and he had not got anything on", "and the other one wanted it shut", "and that is his best chair", "it was only air")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "window": eye([0, 250, -1950], [0, 20, 0], 68),
    "him": eye([150, -150, -1850], [-300, -440, -640], 42),
    "bed": eye([300, 250, -1750], [430, -560, -480], 44),
}
PARTS = {"nucleus": "Druse", "membrane": "Kites", "cytoplasm": ("Leaf", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Rhamphorhynchus", "Time", 4), ("Yi", "Space", 4), ("Spoonwing", "Charge", 4), ("Mammuthus", "Mass", 2), ("Owl", "Space", 2))]
HIVES = []
