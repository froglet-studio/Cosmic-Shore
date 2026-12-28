"""She is knitting and it has got names in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheneverdropsastitch"
SEED = 3312
NAME = "You Would Not Want to Be in Her Jumper"
DESCRIPTION = "She has got a wine shop, and she sits in it, and she knits. And she never looks at you. And if she puts a rose in her hat, everybody stops talking, because it means that there is a spy. And her husband said, will you remember all of them. And she said, it is in here. It is all in stitches, and nobody can read it but me. And it is a list. And there was a marquis and he ran over a little boy in his carriage, and he threw a coin out. And he is in it. And once a big barrel fell off a cart outside and it broke, and everybody got down in the road and they drank it out of the cracks, and it made their mouths all red. And then they pulled the prison down. And after that there was a big frame with a blade in it, and she got a chair at the front. And they brought them in carts, and it went bang, and they all counted. And they never missed one. They were still knitting. And there was a man who should have been in it and another man got in the cart for him, because he looked just like him, and he loved the wife. And he said that it was the best thing that he had ever done. And that day there was an empty chair."
SUBJECT = "A Tale of Two Cities by Charles Dickens: Madame Defarge knitting the register of names at the foot of the guillotine, the broken wine cask in Saint Antoine, the tumbrils, Sydney Carton in another man's place"
ORIGIN = {
    "maker": "a lot of sheep",
    "today": "there is a rose in her hat",
    "needs": "a very long memory",
}
WOOL, FRAME, WINE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for n in range(9):                                                        # it is all in stitches
        ax = W.unit(P(math.sin(n * 1.3 + 0.4), 0.55 * math.cos(n * 2.1), math.cos(n * 1.3 + 0.4))); a1, b1 = W.tangent_pair(ax); R = 470 + 13 * n; k = round(math.tau * R / 86)
        for i in range(k):
            a = math.tau * i / k; v = a1 * math.cos(a) + b1 * math.sin(a); p = v * R + ax * (60 * math.sin(n * 2.0))
            if v[2] < -0.55 and math.hypot(p[0], p[1]) < 340: continue
            fill(w, p, v, -a1 * math.sin(a) + b1 * math.cos(a), (46, 24, 81), W.BLUE if n % 4 == 1 else WOOL, "it is a ball of wool", 446, 1130) if np.linalg.norm(p) > 452 else None
    A = P(-860, 560, -330); B = P(-60, 610, -480)                             # nobody can read it but me
    for g, (a0, b0) in enumerate(((P(-960, 480, -330), P(120, 700, -470)), (P(-420, 860, -330), P(-60, 420, -560)))): d = W.unit(b0 - a0); L = np.linalg.norm(b0 - a0); k = round(L / 60); [fill(w, a0 + d * 60 * (m + 0.5), W.tangent_pair(d)[0], d, (30, 30, 57), W.BLUE if m % 6 == 0 else FRAME, "she is knitting", 446, 1130) for m in range(k) if 452 < np.linalg.norm(a0 + d * 60 * (m + 0.5)) < 1090]; ball(a0, 40, WINE, "she is knitting", 26, 14) if np.linalg.norm(a0) < 1080 else None
    for j in range(17):
        for i in range(13):
            x = -830 + 58 * i; top = 500 + 0.20 * (x + 860); y = top - 40 - 68 * j; z = -390 - 0.10 * (x + 860) - 34 * math.sin(j * 0.55 + i * 0.2) + (0.0008 * max(0, -y) ** 2 * 0.0)
            if math.hypot(x, y) < 452 and abs(z) < 440: z = -460
            nm = (j % 4 == 2 and (i * 7 + j * 3) % 5 not in (0, 3)); dm = WINE if nm else W.BLUE if j % 4 == 0 and i % 2 else WOOL
            [fill(w, P(x + 14 * e, y, z), -Z + X * 0.12 * e, UP + X * 0.55 * e, (29, 24, 70), dm, "it is a list" if nm else "nobody can read it but me", 446, 1130) for e in (-1, 1) if np.linalg.norm(P(x, y, z)) < 1095 and x < -300 + 8 * j]
    for m in range(34): t = m / 33; p = P(-250 - 40 * math.sin(t * 9), -560 - 190 * math.sin(math.pi * t), -470) * (1 - t) + P(330, -430, -420) * t + UP * -120 * math.sin(math.pi * t); fill(w, p, W.tangent_pair(W.unit(p))[0], P(1, 0.3 * math.cos(t * 9), 0), (18, 18, 27), WOOL, "it is a ball of wool", 446, 1130) if np.linalg.norm(p) > 460 else None
    gx = P(690, 0, -60)                                                       # and it went bang and they all counted
    for g in (-1, 1): [fill(w, gx + P(g * 176, -780 + 80 * m, 0), -Z, UP, (54, 64, 76), W.BLUE if m % 6 == 3 else FRAME, "there was a big frame with a blade in it", 446, 1130) for m in range(20) if 452 < np.linalg.norm(gx + P(g * 176, -780 + 80 * m, 0)) < 1100]
    [fill(w, gx + P(58 * i, 800, 0), UP, X, (76, 64, 55), W.BLUE if i % 3 == 0 else FRAME, "there was a big frame with a blade in it", 446, 1130) for i in range(-3, 4) if np.linalg.norm(gx + P(58 * i, 800, 0)) < 1100]
    for i in range(-3, 4): [fill(w, gx + P(44 * i, 560 - 50 * r + 0 * i, -10), -Z, UP, (41, 26, 47), W.BLUE if r > 1 else WINE, "there was a big frame with a blade in it", 446, 1130) for r in range(6) if 50 * r < 210 + 26 * i]
    [fill(w, gx + P(0, 640 + 40 * m, 0), -Z, UP, (12, 12, 36), W.BLUE, "there was a big frame with a blade in it", 446, 1130) for m in range(4) if np.linalg.norm(gx + P(0, 640 + 40 * m, 0)) < 1090]
    for i in range(-3, 4): [fill(w, gx + P(44 * i, -430 - 46 * r, -16), -Z, UP, (41, 40, 43), FRAME if r else W.BLUE, "there was a big frame with a blade in it", 446, 1130) for r in range(5) if math.hypot(44 * i, 46 * r - 0) > 60]
    for i in range(-4, 5): [fill(w, gx + P(74 * i, -800, 90 * j), UP, X, (86, 26, 70), W.BLUE if (i + j) % 4 == 0 else FRAME, "and she got a chair at the front", 446, 1130) for j in range(-5, 5) if 452 < np.linalg.norm(gx + P(74 * i, -800, 90 * j)) < 1095]
    c = P(150, -800, -680); f = W.unit(P(-0.1, 0, -1)); sit(w, c, f, WINE, 2.0, ((1.1, 0.5), (1.1, 0.5)), "and she never looks at you"); hd = c + UP * 440
    for q in W.fibonacci(12): fill(w, hd + P(46, 60, -40) + q * 26, q, W.tangent_pair(q)[0], (28, 13, 28), WINE if q[1] > 0 else W.BLUE, "if she puts a rose in her hat", 446, 1130)
    for n in range(4): c = P(-160 - 130 * n, -840, -560 + 50 * n); sit(w, c * min(1, 1080 / np.linalg.norm(c)), W.unit(P(0.6, 0, -0.8)), (FRAME, WOOL)[n % 2], 1.3, ((1.1, 0.5), (1.1, 0.5)), "they were still knitting")
    bl = P(-560, -760, 330)                                                   # a big barrel fell off a cart
    for m in range(7):
        t = m / 6 * 2 - 1; R = 150 - 40 * t * t; [fill(w, bl + P(t * 200, math.cos(q) * R, math.sin(q) * R), P(0, math.cos(q), math.sin(q)), X, (math.tau * R / 13 * 0.9, 24, 60), W.BLUE if m in (1, 5) else FRAME, "a big barrel fell off a cart", 446, 1130) for q in [math.tau * j / 13 for j in range(13)] if not (m > 3 and math.cos(q) < -0.5)]
    for i in range(120): a = i * W.GOLDEN; r = 940 * math.sqrt((i + 0.5) / 120); p = P(math.cos(a) * r, -905 + 8 * math.sin(i * 2), math.sin(a) * r); fill(w, p, UP, P(math.cos(a), 0, math.sin(a)), (84, 20, 80), WINE if p[0] < 60 else W.BLUE if i % 3 else FRAME, "they drank it out of the cracks", 446, 1130) if np.linalg.norm(p) < 1105 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it is a list", "there was a big frame with a blade in it", "if she puts a rose in her hat", "and she never looks at you", "they were still knitting", "a big barrel fell off a cart", "she is knitting", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "list": eye([-700, 60, -1300], [-420, -20, -200], 80),
    "frame": eye([1080, 200, -840], [380, -60, 0], 86),
    "chair": eye([120, -420, -1300], [60, -480, 0], 78),
}
PARTS = {"nucleus": "Knittingball", "membrane": "Knitting", "cytoplasm": ("Needles", "even"), "sky": "Seamstress"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("LaceBug", "Mass", 4), ("Cassida", "Mass", 3), ("Pseudobiceros", "Space", 4), ("Peafowl", "Charge", 4), ("Lampris", "Time", 4))]
HIVES = []
