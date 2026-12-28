"""There is a boy under the sofa. Yes. Again. The same one.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "helivedinthechimneyandheatethequeensdinner"
SEED = 4025
NAME = "He Got In Three Times and After That They Built a Wall"
DESCRIPTION = "It is a sofa and it is a queen's one, and there is a boy under it. And he was fourteen and he was all over soot. And he got over the wall of the palace, and nobody saw, and he went up a chimney and he lived there. And he came out at night. And he ate the potatoes and the cheese, and he read the books, and he sat on the throne. And he said that he had heard the baby crying. And the queen's nurse heard a noise, and they looked under the sofa. And they said, what are you doing. And he said, I want to write a book. And they let him go. And he did it again. And they let him go. And he did it again and he was having some cold meat. And so they put him on a boat and he kept on getting off it. And in the end he went to Australia and he sold pies. And there were three more policemen after that."
SUBJECT = "The Boy Jones, Edward Jones, Buckingham Palace intruder 1838 to 1841, found under Queen Victoria's sofa"
ORIGIN = {
    "maker": "a boy, all you can see of him is his nose",
    "today": "sooty, she said, it is sooty, there is a hand",
    "needs": "a pie, and a job, and a bath, in that order",
}
SOFA, BOY, PALACE = W.TEAMS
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
    # that is the sofa, it is a queen's one, and the core is sitting on it, and look underneath
    PS = "it was the queen's best sofa and there was a boy under it"; FY = -800
    for i in range(17):
        x = (i - 8) * 88
        for j_ in range(6): z = -300 + 88 * j_; q = P(x, -452 + 12 * math.cos(i * 1.57), z); fill(w, q, UP, Z, (83, 40, 83), W.BLUE if (i + j_) % 4 == 0 else SOFA, PS, 446, 1130) if 500 < np.linalg.norm(q) < 1085 else None
        for m in range(8): y = -380 + 88 * m; top = 200 + 130 * math.cos(x / 280) ; q = P(x, y, 230 + 16 * m); fill(w, q, W.unit(P(0, 0.18, -1)), UP, (83, 34, 83), W.BLUE if (i + 2 * m) % 5 == 0 else SOFA, PS, 446, 1130) if y < top and 500 < np.linalg.norm(q) < 1085 else None
        top = 200 + 130 * math.cos(x / 280); q = P(x, top + 40, 260); fill(w, q, UP, W.unit(P(1, -130 / 280 * math.sin(x / 280), 0)), (66, 44, 92), W.BLUE if i % 4 == 0 else PALACE, PS, 446, 1130) if 500 < np.linalg.norm(q) < 1085 else None
        fill(w, P(x, -510, -350), -Z, X, (52, 24, 83), W.BLUE if i % 3 == 0 else PALACE, PS, 446, 1130) if np.linalg.norm(P(x, -510, -350)) < 1085 else None
    for e in (-1, 1): [fill(w, P(e * 720 + math.cos(b) * 74 * e, -300 + math.sin(b) * 74, -310 + 90 * g), P(math.cos(b) * e, math.sin(b), 0), Z, (48, 18, 85), W.BLUE if g == 0 else SOFA, PS, 446, 1130) for n in range(10) for b in [math.tau * n / 10] for g in range(6)]; [tube(w, [P(e * 680, -540, z), P(e * 700, -660, z - 20), P(e * 680, FY + 20, z)], [32, 24, 34], PALACE, PS, 7, 60, th=13) for z in (-320, 120)]
    # that is him, he is on his tummy, and he is all over soot, and he has got some cheese and some potatoes
    PB = "he had got a cold potato and he was going to write a book"; c = P(200, FY + 90, -300); fl = W.unit(P(-0.5, 0, -0.86)); man(w, c, fl, P(0, -1, 0), BOY, 1.75, ((0.2, 2.1), (0.9, 1.6)), 0.2, part=PB); h = c + fl * 350 + UP * 24; hd(h, 50, W.unit(P(-0.2, 0.25, -1)), W.BLUE, BOY, PB, False); [ball(P(x, FY + 34, z), P(36, 28, 32), C, PB, 15, 12) for (x, z, C) in ((-230, -780, PALACE), (-150, -800, PALACE), (-300, -740, W.BLUE))]; [fill(w, P(210 + 30 * g, FY + 30 + 16 * g, -770), W.unit(P(-0.4, 1, 0)), Z, (74 - 14 * g, 22, 70), W.BLUE if g == 1 else PALACE, PB, 446, 1130) for g in range(3)]
    # and that is the nurse, she has got a candle, and she heard something, and that is the chimney he came down
    PN = "she heard a noise and she looked and he said good evening"; c = P(560, FY + 12, -640); f = W.unit(P(-0.85, -0.0, -0.1))
    for m in range(6): R = 150 - 18 * m; k = max(7, round(math.tau * R / 60)); [fill(w, c + UP * (34 + 52 * m) + P(math.cos(b), 0, math.sin(b)) * R, W.unit(P(math.cos(b), 0.35, math.sin(b))), W.unit(P(-0.35 * math.cos(b), 1, -0.35 * math.sin(b))), (math.tau * R / k * 0.9, 13, 50), W.BLUE if m == 0 or (n % 5 == 0) else PALACE, PN, 446, 1130) for n in range(k) for b in [math.tau * (n + 0.5 * (m % 2)) / k]]
    hd(c + UP * 402, 50, W.unit(f - UP * 0.4), W.BLUE, SOFA, PN, True); [fill(w, c + UP * (452 + 22 * g), UP, f, (92 - 34 * g, 15, 92 - 34 * g), W.BLUE, PN, 446, 1130) for g in range(2)]; s = P(-f[2], 0, f[0]); tube(w, [c + UP * 310, c + UP * 280 + f * 110, c + UP * 320 + f * 200], [22, 19, 15], PALACE, PN, 6, 48, th=12); cd = c + UP * 370 + f * 214; tube(w, [cd - UP * 30, cd + UP * 50], [13, 12], W.BLUE, PN, 6, 38, th=10); [fill(w, cd + UP * (84 + 24 * g), f, UP, (26 - 9 * g, 13, 28), SOFA, PN, 446, 1130) for g in range(2)]
    PC = "that is the chimney and he lived in it for a bit"
    for m in range(12):
        y = FY + 60 + 88 * m; hole = m < 4
        for (x, z, n_) in [(-760 + 86 * g, 560, -Z) for g in range(4)] + [(-810, 600 + 86 * g, -X) for g in range(3)] + [(-450, 600 + 86 * g, X) for g in range(3)]:
            if hole and n_[2] != 0 and -700 < x < -540: continue
            q = P(x, y, z - 60); fill(w, q, n_, UP, (81, 15, 83), W.BLUE if (m * 3 + int(x)) % 7 == 0 else BOY if m > 7 or hole else PALACE, PC, 446, 1130) if np.linalg.norm(q) < 1085 else None
    for i in range(30): b = i * W.GOLDEN; r = 40 + 170 * ((i * 0.7549) % 1); q = P(-620 + math.cos(b) * r, FY + 24 + 12 * (i % 3), 380 + math.sin(b) * r); fill(w, q, W.unit(P(0.2 * math.sin(i), 1, 0)), P(math.cos(i), 0, math.sin(i)), (44, 12, 52), BOY, PC, 446, 1130)
    for (x, z) in ((480, 640), (150, 760), (740, 330)): [fill(w, P(x, y, z), W.unit(P(-x, 0, -z)), UP, (170, 15, 82), W.BLUE if m in (0, 5) else SOFA if m % 2 else PALACE, "that is a queen and she is in a frame and she saw it all", 446, 1130) for m in range(6) for y in [-120 + 88 * m] if np.linalg.norm(P(x, y, z)) < 1060]
    floors.lay(w, "plait", FY - 6, "that is the carpet and those are his feet marks on it", BOY, PALACE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had got a cold potato and he was going to write a book", "she heard a noise and she looked and he said good evening", "it was the queens best sofa and there was a boy under it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sofa": eye([-60, 60, -1950], [0, -40, 0], 84),
    "boy": eye([-250, -450, -1950], [80, -690, -500], 40),
    "nurse": eye([-300, -150, -1900], [380, -520, -560], 44),
}
PARTS = {"nucleus": "Bells", "membrane": "Festmasks", "cytoplasm": ("Ash", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aubergine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Grapevine", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Seal", "Mass", 2), ("Skua", "Space", 3), ("Solaster", "Charge", 4), ("Zanclus", "Time", 4), ("Delphinapterus", "Space", 2))]
HIVES = []
