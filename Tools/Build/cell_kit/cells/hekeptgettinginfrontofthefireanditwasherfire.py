"""It is a picture and he is showing her how to do the sky.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hekeptgettinginfrontofthefireanditwasherfire"
SEED = 3605
NAME = "Somebody Told Him to Stand Over There and He Went Back"
DESCRIPTION = "There was a man and he was one of twenty one. And he was very round and he had very little glasses, and his nose was as big as that, he said, and he said it before you did. And he did parrots, and he did mountains. And the Queen got his book, and it had got mountains in it, and she said, I want him to come and teach me. And he went, and it was twelve lessons, and she was only twenty seven. And he showed her how you do a tree, and how you do far away. And she did it, and hers was not bad. And he liked to stand in front of the fire, because he was always cold. And you are not allowed to do that, not if she is in the room, you are not allowed to have your back to it. And a man came, and he said, would you just come and look at this over here, sir. And he went over and he looked at it. And then he went back and stood in front of the fire. And they did it four times. And she got out her best jewels to show him, and he said, oh, how did you get all these. And she said, I inherited them, Mr Lear. And he had not done the one with the owl yet."
SUBJECT = "Edward Lear giving Queen Victoria twelve drawing lessons at Osborne House and Buckingham Palace in the summer of 1846, standing on the hearthrug before the fire and asking where she got her jewels."
ORIGIN = {
    "maker": "a queen who had got his book",
    "today": "she is putting a tree in",
    "needs": "him to come away from the fire",
}
PAPER, HIM, QUEEN = W.TEAMS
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
    for i in range(-8, 9):                                                    # and it had got mountains in it: the core is the sun that she has done
        for j in range(-6, 7):
            x = 92 * i; y = 92 * j + 60; edge = abs(i) == 8 or abs(j) == 6
            if math.hypot(x, y) < 520 and not edge: continue
            hill = y < -190 + 190 * math.sin(x * 0.0062 + 0.8) - 60 * math.cos(x * 0.013); far = y < 40 + 150 * math.sin(x * 0.009 - 1.0); p = P(x, y, -60 - (50 if edge else 0)); (fill(w, p, P(0, 0, -1), X if edge and abs(j) == 6 else UP, (88, 26 if edge else 30, 90), QUEEN if edge else W.BLUE if (i * 3 + j) % 6 == 0 else PAPER if hill else HIM if far else PAPER if (i + j) % 2 == 0 else W.BLUE, "hers was not bad", 446, 1130) if np.linalg.norm(p) < 1106 else None)
    for e in (-1, 1): tube(w, [P(e * 230, 640, 90), P(e * 520, -400, 130), P(e * 610, -860, 60)], [36, 36, 36], QUEEN, "he showed her how you do a tree", 7, 60, lambda t, k: W.BLUE if k % 6 == 0 else QUEEN)
    for i in range(-6, 7): fill(w, P(100 * i, -560, -160), UP, X, (94, 46, 94), W.BLUE if i % 4 == 0 else QUEEN, "he showed her how you do a tree", 446, 1130)
    for m in range(5): c = P(610, -330 + 92 * m, -170); [fill(w, c + P(math.cos(q) * (112 - 21 * m), 0, math.sin(q) * (60 - 10 * m)), P(math.cos(q), 0.8, math.sin(q)), P(-math.sin(q), 0, math.cos(q)), (74, 18, 76 - 12 * m), PAPER if z % 3 else W.BLUE, "he showed her how you do a tree", 446, 1130) for z in range(7) for q in [math.tau * z / 7]]
    lr = P(-520, -860, -510)                                                  # and he was very round and he had very little glasses
    [tube(w, [lr + P(e * 66, 0, 0), lr + P(e * 66, 170, 0)], [44, 50], W.BLUE, "he was very round and he had very little glasses", 8, 46, lambda t, k: HIM if k < 1 else W.BLUE) for e in (-1, 1)]; ball(lr + UP * 330, (196, 190, 160), HIM, "he was very round and he had very little glasses", 50, 18, lambda q: W.BLUE if abs(q[0]) < 0.13 and q[2] < 0 else HIM)
    hl = lr + UP * 580; f = W.unit(P(0.35, 0.05, -0.9)); hd(hl, 96, f, W.BLUE, HIM, "he was very round and he had very little glasses"); ball(hl + f * 118 - UP * 8, 42, HIM, "his nose was as big as that", 22, 13); [fill(w, hl + f * 104 + np.cross(UP, f) * 44 * e + UP * 28, f, UP, (52, 14, 52), PAPER, "he was very round and he had very little glasses", 446, 1130) for e in (-1, 1)]
    for v in range(-3, 4): [fill(w, hl + f * (78 - 5 * m) + W.unit(np.cross(UP, f)) * (30 * v) - UP * (70 + 46 * m - 6 * abs(v)), f, UP + X * 0.12 * v, (28, 22, 46), W.BLUE if (v + m) % 4 == 0 else HIM, "he was very round and he had very little glasses", 446, 1130) for m in range(4 - abs(v) // 2)]
    [tube(w, [lr + UP * 440 + P(180 * e, 0, 0), lr + UP * 390 + P(270 * e, 0, -60), lr + UP * (430 if e > 0 else 300) + P((390 if e > 0 else 210) * 1.0 * e, 0, -110)], [52, 44, 34], HIM, "he was very round and he had very little glasses", 8, 46, lambda t, k: W.BLUE if t > 0.88 else HIM) for e in (-1, 1)]
    fr = P(-880, -360, -120)                                                  # and he liked to stand in front of the fire
    for r in range(8): [fill(w, fr + P(0, -300 + 92 * r, -190 + 190 * v), P(1, 0, -0.4), UP, (170, 34, 86), W.BLUE if r == 7 else QUEEN, "it was her fire", 446, 1130) for v in (0, 1, 2) if (v != 1 or r > 4) and np.linalg.norm(fr + P(0, -300 + 92 * r, -190 + 190 * v)) < 1100]
    for n in range(9): b = fr + P(40, -270, -90 + 22 * n); [fill(w, b + P(0, 46 * m, 8 * math.sin(m + n)), P(1, 0, -0.5), P(0, 1, 0.4 * math.sin(m * 1.4 + n)), (34 - 7 * m, 20, 50), W.BLUE if m == 0 else HIM if m % 2 else PAPER, "it was her fire", 446, 1130) for m in range(3 + n % 2) if np.linalg.norm(b + UP * 46 * m) < 1100]
    q0 = P(430, -760, -520); sit(w, q0, W.unit(P(-0.4, 0.1, -0.9)), QUEEN, 2.1, ((1.3, 2.4), (1.2, 1.2)), "she was only twenty seven"); hq = q0 + UP * 296; hd(hq, 72, P(-0.4, 0.1, -0.9), W.BLUE, QUEEN, "she was only twenty seven", 1.2); [fill(w, hq + P(math.cos(a) * 46, 88, math.sin(a) * 46), P(math.cos(a), 0, math.sin(a)), UP, (32, 16, 50 if z % 2 else 30), PAPER if z % 2 else W.BLUE, "she was only twenty seven", 446, 1130) for z in range(8) for a in [math.tau * z / 8]]
    for r in range(4): [fill(w, q0 + P(math.cos(a) * (150 + 34 * r), -30 - 54 * r, math.sin(a) * (130 + 26 * r)), P(math.cos(a), 0.5, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (66, 18, (150 + 34 * r) * 0.42), W.BLUE if (z + r) % 5 == 0 else QUEEN, "she was only twenty seven", 446, 1130) for z in range(14) for a in [math.tau * z / 14] if np.linalg.norm(q0 + P(math.cos(a) * (150 + 34 * r), -50 - 54 * r, math.sin(a) * (130 + 26 * r))) < 1104]
    mn = P(60, -900, -440); man(w, mn, UP, W.unit(P(-0.9, 0, -0.3)), PAPER, 1.7, ((1.7, 1.2), (1.2, 1.1)), 0.3, part="would you just come and look at this over here sir"); hd(mn + UP * 330, 54, P(-0.9, 0, -0.4), W.BLUE, PAPER, "would you just come and look at this over here sir")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "his nose was as big as that", "he was very round and he had very little glasses", "she was only twenty seven", "would you just come and look at this over here sir", "it was her fire")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "picture": eye([0, 120, -2050], [0, 10, 0], 82),
    "him": eye([-660, -160, -1560], [-300, -240, -80], 68),
    "her": eye([560, -260, -1560], [200, -200, -40], 70),
}
PARTS = {"nucleus": "Sunheads", "membrane": "Owls", "cytoplasm": ("Pencil", "even"), "sky": "Galleries"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "WindPine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Time", 2), ("Leopard", "Mass", 1), ("Stag", "Time", 2), ("Hobby", "Time", 3), ("Diplodocus", "Charge", 2))]
HIVES = []
