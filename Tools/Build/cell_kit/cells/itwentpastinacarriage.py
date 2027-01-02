"""It is a man's face and there is a flat bit in the middle.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwentpastinacarriage"
SEED = 3303
NAME = "It Said That It Did Not Know Him"
DESCRIPTION = "A barber was having his breakfast, and it was hot bread and an onion, and he cut the roll in half and there was a nose in it. And he knew whose it was. He shaves it on Wednesdays and Sundays. So he wrapped it up in a rag and he dropped it off a bridge, and a policeman saw him. And across the town a major woke up and he wanted to look at a spot, and he looked in the mirror, and there was nothing there. It was just flat, like a pancake. And he went out with a hanky over it. And a carriage stopped, and somebody jumped out in a gold uniform with a sword and a hat with a feather. And it was his nose. And it was more important than he was. And he found it in church, and he said, excuse me, but you are my nose. And it said, you are mistaken, I am myself. And then it went off. And he tried to put a notice in the newspaper, and the man offered him some snuff. And a policeman brought it back in a bit of paper. And it would not stick. It kept going plop on the table. And then one morning he woke up and it was back on. And nobody knows why. And he bought himself a medal."
SUBJECT = "The Nose by Nikolai Gogol: Major Kovalyov's face gone flat, his nose riding past in a carriage in a gold uniform, the nose found baked in a bread roll by the barber, Saint Petersburg"
ORIGIN = {
    "maker": "nobody, he just woke up like that",
    "today": "it is on its way to church",
    "needs": "a hanky",
}
FACE, COAT, BREAD = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    R0 = P(610, 740, 590)                                                      # and there was nothing there
    for h in range(27):
        y = -1 + 2 * (h + 0.5) / 27; rr = math.sqrt(1 - y * y); k = max(5, round(math.tau * rr * 600 / 76))
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; q = P(math.cos(a) * rr, y, math.sin(a) * rr); p = q * R0; n = W.unit(q / R0)
            if q[2] > 0.35 and h % 1 == 0 and q[1] < 0.2: continue
            if q[2] < 0 and math.hypot(p[0], p[1]) < 405: continue
            if q[2] < 0 and (abs(abs(p[0]) - 330) < 104 and abs(p[1] - 330) < 62): continue
            hair = q[1] > 0.66 or (q[2] > -0.42 and q[1] > -0.1); wh = abs(p[0]) > 440 and -460 < p[1] < 190 and q[2] < 0.1
            fill(w, p, n, UP - n * n[1], (72, 26, 52), W.BLUE if (hair or wh) and (h + i) % 5 == 0 else BREAD if hair or wh else W.BLUE if (h * 3 + i) % 11 == 0 else FACE, "it was just flat like a pancake", 446, 1130)
    for g in (-1, 1):                                                         # and he looked in the mirror
        e = P(330 * g, 330, -420); disc(e, W.unit(P(0.35 * g, 0.2, -1)), 92, W.BLUE, "and he looked in the mirror", 28, 16, lambda t: COAT if t < 0.5 else W.BLUE); [fill(w, e + P(26 * m, 118 - 1.8 * m * m + 7 * m * g, -26), -Z, P(1, 0.27 * g - 0.14 * m, 0), (24, 34, 27), BREAD, "and he looked in the mirror", 446, 1130) for m in range(-4, 5)]
        for m in range(9): t = m / 8; p = P(g * (40 + 280 * t), -478 - 20 * math.sin(t * 3) + 74 * t * t, -430 + 90 * t); [fill(w, p + UP * 24 * q, -Z, P(1, g * (0.5 * t - 0.2), 0), (22, 40, 40), BREAD if q or m % 3 else W.BLUE, "he had got a very good moustache", 446, 1130) for q in (-1, 0, 1) if m < 7 or q == 0]
        [fill(w, P(g * (632 + 24 * math.sin(m)), 140 - 46 * m, -20 + 0 * m), X * g, UP, (90 - 6 * abs(m - 2), 44, 42), FACE if m % 4 else W.BLUE, "it was just flat like a pancake", 446, 1130) for m in range(5)]
    for m in range(-4, 5): fill(w, P(m * 34, -596 + 1.4 * m * m, -400), -Z, X, (24, 34, 32), COAT, "it was just flat like a pancake", 446, 1130)
    def nose(c, k, dm, u=UP, f=-Z):
        s = W.unit(np.cross(u, f))
        for m in range(9): t = m / 8; [fill(w, c + (u * (150 - 190 * t) + f * (18 + 88 * t ** 1.5) * max(0, math.cos(b)) + s * math.sin(b) * (26 + 44 * t) + f * -20) * k, f * max(0.15, math.cos(b)) + s * math.sin(b), u, (40 * k * (0.5 + 0.5 * t), 16, 23 * k), W.BLUE if m == 8 else dm, "and it was his nose", 446, 1130) for b in (-1.35, -0.7, 0, 0.7, 1.35)]
        for g in (-1, 1): [fill(w, c + (s * g * 62 + u * -34 + f * 26 + (s * g * math.sin(b) + u * math.cos(b)) * 30) * k, s * g * math.sin(b) + u * math.cos(b), f, (28 * k, 14, 62 * k), dm, "and it was his nose", 446, 1130) for b in [math.tau * j / 6 for j in range(6)]]
    cr = P(480, -640, -520)                                                   # a carriage stopped
    for i in range(-4, 5): [fill(w, cr + P(i * 62, 0.0 * i + (18 if abs(i) == 4 else 0), z), UP, X, (62, 34, 58), COAT if abs(i) % 2 else W.BLUE, "and a carriage stopped", 446, 1130) for z in (-66, 0, 66)]
    for i in range(7): [fill(w, cr + P(230, 38 + 46 * j, -90 + 30 * i), -X, UP, (28, 28, 42), COAT if j < 3 else W.BLUE, "and a carriage stopped", 446, 1130) for j in range(5)]
    for x in (-190, 190):
        for z in (-128, 128): hb = cr + P(x, -90, z); [fill(w, hb + P(math.cos(a), math.sin(a), 0) * 104, P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (30, 28, 41), W.BLUE if i % 4 == 0 else COAT, "and a carriage stopped", 446, 1130) for i, a in enumerate([math.tau * j / 15 for j in range(15)])]; [fill(w, hb + P(math.cos(a), math.sin(a), 0) * 50, -Z, P(math.cos(a), math.sin(a), 0), (13, 18, 72), BREAD, "and a carriage stopped", 446, 1130) for a in [math.tau * j / 8 for j in range(8)]]
    nc = cr + P(60, 210, 0); nose(nc, 1.35, FACE, UP, W.unit(P(-0.75, 0, -0.66)))
    for r in range(3): [fill(w, nc + UP * (-86 - 34 * r) + P(math.cos(a), 0, math.sin(a)) * (88 + 16 * r), P(math.cos(a), 0.2, math.sin(a)), UP, (44, 24, 32), W.BLUE if r == 0 else COAT if i % 3 else BREAD, "in a gold uniform", 446, 1130) for i, a in enumerate([math.tau * j / 12 for j in range(12)])]
    for i in range(9): a = (i - 4) * 0.36; fill(w, nc + P(math.sin(a) * 150, 196 + 74 * math.cos(a) * 0.9, 0), P(math.sin(a), math.cos(a), 0), P(math.cos(a), -math.sin(a), 0), (100, 30, 50), W.BLUE if i == 4 else COAT, "a hat with a feather", 446, 1130)
    for m in range(7): fill(w, nc + P(26 + 30 * m, 300 + 34 * m - 5 * m * m, 0), -Z, P(1, 1 - 0.3 * m, 0), (44 - 4 * m, 16, 42), W.BLUE if m % 2 else BREAD, "a hat with a feather", 446, 1130)
    beast(w, cr + P(-430, -200, 0), UP, W.unit(P(-1, 0, 0.12)), COAT, 1.05, legs=96, neck=(92, 84), ears=26, nose=56, trim=W.BLUE, part="and a carriage stopped")
    rl = P(-560, -560, -480)                                                  # there was a nose in it
    for g in (-1, 1): [fill(w, rl + P(q[0] * 190, q[1] * 78 + g * (70 if g > 0 else 0) - (0 if g > 0 else 20), q[2] * 130 + (40 if g > 0 else 0)), q / P(190, 78, 130), W.tangent_pair(W.unit(q / P(190, 78, 130)))[0], (50, 22, 50), W.BLUE if q[1] * g > 0.93 else BREAD, "there was a nose in it", 446, 1130) for q in W.fibonacci(66) if q[1] * g > -0.12]
    for i in range(18): a = math.tau * i / 18; fill(w, rl + P(math.cos(a) * 130, 16, math.sin(a) * 84), UP, P(-math.sin(a), 0, math.cos(a)), (62, 16, 40), W.BLUE, "there was a nose in it", 446, 1130)
    nose(rl + P(0, 56, -150), 0.72, FACE, W.unit(P(0, 0.7, 0.7)), W.unit(P(0, 0.7, -0.7)))
    man(w, P(-860, -720, -230), UP, W.unit(P(0.8, 0, -0.5)), BREAD, 1.55, ((1.7, 0.5), (1.5, 0.6)), 0.1, hat=None, part="a barber was having his breakfast")
    for j in range(5): b = W.unit(P(math.cos(j * 1.25 + 1), 0, math.sin(j * 1.25 + 1))); fill(w, P(-380, -720, -640) + b * 26 + UP * 14, b, UP, (34, 24, 52), W.BLUE if j % 2 else BREAD, "hot bread and an onion", 446, 1130)
    for g in (-1, 1): man(w, P(170 * g - 60, -900, 330), UP, Z, COAT, 1.2, ((0.4, 0.5), (1.9, 0.6)), 0.3, hat=W.BLUE, part="and a policeman saw him")
    for i in range(-9, 10): [fill(w, P(i * 92, -850 - 1.0 * i * i, z), UP, X, (88, 30, 84), W.BLUE if i % 4 == 0 else COAT if (i + z // 90) % 2 else FACE, "he dropped it off a bridge", 446, 1130) for z in range(-540, 200, 90) if np.linalg.norm(P(i * 92, -850 - i * i, z)) < 1095]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and it was his nose", "there was a nose in it", "a hat with a feather", "in a gold uniform", "and a carriage stopped", "and he looked in the mirror", "he had got a very good moustache", "a barber was having his breakfast", "hot bread and an onion", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "carriage": eye([760, -360, -1200], [360, -460, -200], 80),
    "roll": eye([-760, -330, -1080], [-440, -520, -200], 80),
    "side": eye([1080, 260, -420], [0, 40, 0], 88),
}
PARTS = {"nucleus": "Moon", "membrane": "Tapestry", "cytoplasm": ("Button", "even"), "sky": "Domes"}
FLORA = [
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "DragonTree", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chameleon", "Charge", 2), ("Sloth", "Mass", 2), ("Platypus", "Mass", 1), ("Porcupine", "Time", 1), ("Mouse", "Mass", 4))]
HIVES = []
