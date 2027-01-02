"""He went on top of the moon and that was only the first bit.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theskywasfullofbirds"
SEED = 3247
NAME = "It Had Been at Home All the Time"
DESCRIPTION = "It was their little girl next door who was poorly, and a fairy came in and she said, she will not get better unless you get her the bluebird. The blue one that is happiness. And there were two of them, a boy and a girl, and they had not got any presents that year. And she gave him a hat with a diamond on it, and if you turn it round you can see what is inside of things. And the bread was a person, and so was the sugar, and the dog could talk. And they went off to look. They went where the dead grandmas and grandads are, and it was nice, they only wake up when you think about them. And they went to the night's house, and there were hundreds of blue ones in there. And they caught them, armfuls, and when they came out in the light they were all dead. And they went all over. And they woke up and it was morning, and there was their own one, in the cage in the kitchen, and it was quite blue. And it flew off."
SUBJECT = "The Blue Bird by Maurice Maeterlinck: Tyltyl and Mytyl looking for the Blue Bird of Happiness with the fairy's diamond hat, Bread, Sugar and the Dog, the Palace of Night full of blue birds, and the bird in the cage at home"
ORIGIN = {
    "maker": "two children who had looked everywhere else",
    "today": "it has just gone out of the window",
    "needs": "to be looked at a bit sooner",
}
CAGE, BIRD, NIGHT = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for i in range(340):                                                     # it was quite blue
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 340; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < -0.30 and math.hypot(q[0] / 0.80, q[1] / 0.76) < 1: continue
        fill(w, q * P(500, 520, 510), q, -UP + q * q[1], (68, 18, 78), W.BLUE if i % 10 == 0 or q[1] < -0.8 else BIRD, "it was quite blue", 446, 1130)
    hd = P(-330, 660, -190); f = W.unit(P(-0.75, 0.25, -0.55)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)      # its head
    tube(w, [P(-220, 480, -120), P(-290, 570, -160)], [230, 200], BIRD, "it was quite blue", 17, 46, lambda t, g: W.BLUE if g % 6 == 0 else BIRD)
    for q in W.fibonacci(150): fill(w, hd + q * 178, q, W.tangent_pair(q)[0], (52, 17, 52), W.BLUE if q @ f > 0.55 and q[1] < 0 else NIGHT if abs(q[1] - 0.15) < 0.09 and q @ f > 0 else BIRD, "it was quite blue", 446, 1130) if np.linalg.norm(hd + q * 178) < 1112 and np.linalg.norm(hd + q * 178) > 560 else None
    for m in range(4): fill(w, hd + f * (188 + 34 * m) - u * 6 * m, u, f, (66 - 17 * m, 52 - 12 * m, 36), CAGE, "it was quite blue", 446, 1130)
    for g in (-1, 1): ball(hd + f * 118 + s * g * 122 + u * 44, 30, W.BLUE, "it was quite blue", 15, 13, lambda q: NIGHT if q @ f > 0.3 else W.BLUE)
    for i in range(5): fill(w, hd - f * (30 + 34 * i) + u * (188 + 22 * i), s, -f + u * 0.9, (40, 16, 70), W.BLUE if i == 4 else BIRD, "it was quite blue", 446, 1130) if np.linalg.norm(hd - f * 170 + u * 270) < 1112 else None
    for e in (-1, 1):                                                        # and it flew off
        for r in range(5):
            nf = 14
            for i in range(nf):
                t = i / (nf - 1); root = P(e * (420 + 430 * t), 190 + 330 * math.sin(1.7 * t), 40 + 26 * r - 80 * t); d = W.unit(P(e * (0.35 + 0.8 * t), -0.85 + 1.5 * t, 0.10))
                for k in range(2 + (r > 1) + (r > 3)):
                    p = root + d * (30 + 62 * r * 0.55 + 60 * k)
                    if 510 < np.linalg.norm(p) < 1112: fill(w, p, -Z + UP * 0.2, d, (58 - 3 * r, 14, 60), W.BLUE if k == 1 + (r > 1) + (r > 3) else NIGHT if r == 2 else BIRD, "it flew off", 446, 1130)
    for i in range(9):                                                       # its tail
        a = (i - 4) * 0.15
        for m in range(8): p = P(330 + 62 * m * math.cos(0.7) + 50 * math.sin(a) * m * 0.3, -420 - 46 * m, 180 + 20 * m) + P(math.sin(a), math.sin(a) * 0.8, 0) * (22 * m + 40); fill(w, p, -Z + X * 0.2 * (-1) ** i, P(0.8 + a, -0.65 + a, 0.2), (38 + 2 * m, 14, 74), W.BLUE if m == 7 or i == 4 else NIGHT if i % 3 == 0 else BIRD, "it flew off", 446, 1130) if 510 < np.linalg.norm(p) < 1112 else None
    cg = P(-330, -640, -560)                                                 # there was their own one, in the cage in the kitchen
    for i in range(20):
        a = math.tau * i / 20; v = P(math.cos(a), 0, math.sin(a))
        for m in range(3): fill(w, cg + v * 170 + UP * (-150 + 74 * m), v, UP, (14, 14, 72), W.BLUE if i % 5 == 0 else CAGE, "it was in the cage in the kitchen", 446, 1130) if not (i in (13, 14, 15, 16) and m < 2) else None
        for m in range(3): b = 0.25 + 0.42 * m; fill(w, cg + v * 170 * math.cos(b) + UP * (60 + 130 * math.sin(b)), v * math.cos(b) + UP * math.sin(b), UP * math.cos(b) - v * math.sin(b), (13, 13, 66), CAGE, "it was in the cage in the kitchen", 446, 1130) if i % 2 == 0 else None
        for (y, rr) in ((-190, 1.0), (70, 1.0)): fill(w, cg + v * 174 * rr + UP * y, UP, P(-v[2], 0, v[0]), (34, 26, 52), CAGE, "it was in the cage in the kitchen", 446, 1130)
    for i in range(3):
        for k in range(3): fill(w, cg + P(56 + 40 * i, -130 + 52 * k, -190 - 26 * i), P(0.6, 0, -0.8), UP, (13, 13, 50), CAGE, "it was in the cage in the kitchen", 446, 1130)
    for (x, z, dm, hh) in ((90, -700, NIGHT, 1.45), (290, -640, CAGE, 1.25)):      # there were two of them, a boy and a girl
        c = P(x, -880, z); f2 = W.unit(P(-0.4, 0, -0.5)); man(w, c, UP, f2, dm, hh, ((0.4, 1.4), (0.5, 1.3)), 0.1, hat=W.BLUE, part="there were two of them, a boy and a girl")
        if x < 200:
            q = c + UP * 236 * hh + f2 * 46                                  # she gave him a hat with a diamond on it
            for g in range(6): a = math.tau * g / 6; v = np.cross(UP, f2) * math.cos(a) + UP * math.sin(a); fill(w, q + v * 17, f2 + v * 0.7, v, (18, 14, 24), CAGE if g % 2 else W.BLUE, "she gave him a hat with a diamond on it", 446, 1130)
    dg = P(480, -870, -540); beast(w, dg, UP, W.unit(P(-0.8, 0, -0.4)), CAGE, 0.9, legs=44, neck=(26, 40), ears=22, nose=34, tail=((-14, 16), (-12, 44)), horns=None, trim=W.BLUE, part="the dog could talk", head_turn=0.0)
    br = P(600, -740, -390)                                                  # the bread was a person
    for m in range(4): fill(w, br + UP * 54 * m, W.unit(P(-0.5, 0, -0.8)), UP, (120 + 16 * (m == 3), 74, 52), W.BLUE if m == 3 else CAGE, "the bread was a person and so was the sugar", 446, 1130)
    for g in (-1, 1): T.limb(w, [br + P(70 * g, 120, -20), br + P(120 * g, 70, -60)], 14, CAGE, 26); T.limb(w, [br + P(34 * g, -30, 0), br + P(36 * g, -84, -8)], 16, CAGE, 26); fill(w, br + P(22 * g - 22, 130, -46), P(-0.5, 0, -0.8), UP, (13, 14, 18), NIGHT, "the bread was a person and so was the sugar", 446, 1130)
    for n in range(64):                                                      # there were hundreds of blue ones in there
        t = n / 63; a = 0.35 + 5.2 * math.pi * t; r = 800 + 170 * math.sin(4 * t); y = -560 + 1340 * t; q = P(math.cos(a) * r * 0.9, y, math.sin(a) * r * 0.9); nn = np.linalg.norm(q); q = q * min(1, 1060 / nn)
        if q[2] < -250 and abs(q[0]) < 640 or np.linalg.norm(q) < 720: continue
        f2 = W.unit(P(-math.sin(a), 0.35, math.cos(a))); s2 = W.unit(np.cross(UP, f2)); fill(w, q, UP, f2, (24, 24, 62), BIRD if n % 4 else NIGHT, "there were hundreds of blue ones in there", 446, 1130)
        for g in (-1, 1): fill(w, q + s2 * g * 38 + UP * 14 * (1 if n % 2 else -1), UP - s2 * g * 0.5 * (1 if n % 2 else -1), s2 * g - f2 * 0.3, (32, 13, 52), W.BLUE if n % 3 == 0 else NIGHT, "there were hundreds of blue ones in there", 446, 1130)
    for i in range(-14, 15):
        for k in range(-14, 13):
            p = P(66 * i, -960, 66 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (62, 16, 62), W.BLUE if (i + k) % 6 == 0 else NIGHT if (i + k) % 2 else CAGE, "it had been at home all the time", 446, 1130)
    for (x, y) in ((-1, 0),):                                                # and the window was open
        for e in (-1, 1):
            for m in range(9): fill(w, P(e * 700, -760 + 130 * m * 0.9, 560), -Z, UP, (60, 40, 112), W.BLUE if m % 4 == 0 else CAGE, "it had been at home all the time", 446, 1130) if np.linalg.norm(P(e * 700, -760 + 117 * m, 560)) < 1108 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she gave him a hat with a diamond on it", "there were two of them, a boy and a girl", "it was in the cage in the kitchen", "the bread was a person and so was the sugar", "the dog could talk", "limb", "it was quite blue", "there were hundreds of blue ones in there", "it flew off", "it had been at home all the time")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "children": eye([60, -520, -1300], [0, -560, -300], 82),
    "head": eye([-900, 560, -780], [-160, 260, -50], 90),
    "wing": eye([1080, 220, -480], [260, 80, 0], 96),
}
PARTS = {"nucleus": "Bud", "membrane": "Onetopofanother", "cytoplasm": ("Feather", "streams"), "sky": "Eyepieces"}
FLORA = [
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raccoon", "Charge", 3), ("Actias", "Mass", 4), ("SeaAngel", "Time", 4), ("Deinopis", "Space", 4), ("Cockroach", "Time", 4))]
HIVES = []
