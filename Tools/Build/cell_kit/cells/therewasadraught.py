"""She said do not look, and he is going to look.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasadraught"
SEED = 3220
NAME = "She Had Only Asked Him One Thing"
DESCRIPTION = "There was a bird in the snow and it had got an arrow in it, and he took it out. And that was all, he went home. And then there was a knock and it was a lady, and she was lost, and she stopped there and they got married. And they had not got any money. And she said, I can make some cloth, but you must not look. And she went behind the screen, and it went clack, clack, clack, for three days. And when she came out she was thinner. And the cloth was so beautiful, it was like it had got a light in it. And he sold it. And he said, can you do another one. And she did. And he said, can you do another one. And she said, just one. And he could hear it going, and it was slower. And he looked. He made a little hole in the paper. And it was a bird, and she was pulling out her own feathers, and she was putting them in. And she had hardly got any left. And she looked round. And I do not think it was the looking. I think it was when he said, can you do another one."
SUBJECT = "The Crane Wife, Tsuru no Ongaeshi, Japanese folk tale, crane weaves cloth from her own feathers at the loom behind the paper screen"
ORIGIN = {
    "maker": "an arrow, and somebody who took it out",
    "today": "she is pulling out her own feathers",
    "needs": "him not to say it again",
}
CRANE, LOOM, HOUSE = W.TEAMS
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
    for i in range(330):                                                     # and it was a bird
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 330; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < -0.40 and abs(q[0]) < 0.72 and abs(q[1]) < 0.78: continue
        if q[0] < -0.1 and (i * 5) % 7 < 3 and q[2] < 0.5: continue           # she had hardly got any left
        fill(w, q * P(500, 480, 560), q, P(0, -0.9, 0.5) - q * (q @ P(0, -0.9, 0.5)), (62, 14, 78), W.BLUE if i % 3 == 0 else CRANE, "it was a bird", 446, 1130)
    nk = [P(190, 440, -250), P(400, 600, -330), P(470, 800, -400), P(300, 900, -480), P(90, 800, -560), P(-20, 620, -600)]
    tube(w, nk, [104, 74, 56, 50, 50, 48], CRANE, "she looked round", 10, 44, lambda t, g: LOOM if 1.6 < t < 3.4 and g % 2 == 0 else W.BLUE if g % 3 == 0 else CRANE)
    h = P(-60, 560, -620); f = W.unit(P(-0.45, -0.85, -0.05)); s = W.unit(np.cross(Z, f)); u = np.cross(f, s)
    ball(h, (64, 74, 60), CRANE, "she looked round", 26, 14, lambda q: HOUSE if q[1] > 0.55 else W.BLUE if q[2] < -0.5 else CRANE)
    for i in range(6): fill(w, h + f * (70 + 38 * i), Z, f, (36 - 5 * i, 30 - 3 * i, 37), W.BLUE if i % 3 else LOOM, "she was pulling out her own feathers", 446, 1130)
    fill(w, h + P(-26, 16, -62), -Z, X, (18, 18, 18), LOOM, "she looked round", 446, 1130)
    fe = h + f * 300                                                         # and she was putting them in
    for i in range(7):
        for g in (-1, 1): fill(w, fe + P(-34 * i, -26 * i, -8) + P(-0.6 * g, 0.8 * g, 0) * 22, -Z, P(-0.8, -0.6, 0) + P(-0.6, 0.8, 0) * 0.6 * g, (18, 13, 44), W.BLUE if i % 2 else CRANE, "she was pulling out her own feathers", 446, 1130)
    for e in (-1, 1):                                                        # her wings
        for r in range(3):
            nf = 11
            for i in range(nf):
                if e < 0 and (i * 3 + r) % 4 == 1: continue
                t = i / (nf - 1); root = P(e * (430 + 270 * t), 260 + 300 * t - 40 * r, 90 + 150 * t + 34 * r)
                d = W.unit(P(e * (0.25 + 0.75 * t), -1.0 + 1.0 * t, 0.12))
                for k in range(3 + r):
                    p = root + d * (30 + 66 * k)
                    if 500 < np.linalg.norm(p) < 1112: fill(w, p, P(-0.15 * e, 0, -1), d, (56, 13, 64), LOOM if r == 2 and k > 2 else W.BLUE if k == 0 or i % 4 == 0 else CRANE, "she had hardly got any left", 446, 1130)
    for e in (-1, 1):                                                        # legs
        l = [P(e * 170, -440, 60), P(e * 210, -640, -40), P(e * 170, -880, -130)]
        tube(w, l, [44, 30, 26], LOOM, "it was a bird", 7, 44, lambda t, g: W.BLUE if 0.85 < t < 1.15 else LOOM)
        for k in range(-1, 2):
            for i in range(3): fill(w, l[-1] + P(34 * k * (i + 1) * 0.7, -14, -44 * (i + 1)), UP, P(0.7 * k, 0, -1), (22, 18, 42), LOOM, "it was a bird", 446, 1130)
    for i in range(-6, 7):                                                   # she went behind the screen, and it went clack clack clack
        for m in range(17):
            p = P(44 * i, -330 - 34 * m, -470 - 22 * m)
            if 480 < np.linalg.norm(p) < 1112:
                pat = (abs(i) + m) % 6 == 0
                fill(w, p, UP * 0.55 - Z, UP + Z * 0.6, (40, 14, 36), W.BLUE if m % 4 == 0 else CRANE if pat else LOOM, "the cloth was so beautiful", 446, 1130)
    for i in range(-12, 13):
        for m in range(3): fill(w, P(22 * i, -210 + 52 * m - 40, -455 + 0 * m - 14 * (i % 2)), -Z, UP, (12.5, 14, 48), W.BLUE if i % 2 else LOOM, "it went clack clack clack", 446, 1130)
    for e in (-1, 1):
        for m in range(19): 
            p = P(e * 335, -880 + 56 * m, -480)
            if 480 < np.linalg.norm(p) < 1112 and m < 17: fill(w, p, X * e, UP, (52, 40, 53), W.BLUE if m % 6 == 0 else LOOM, "it went clack clack clack", 446, 1130)
        for k in range(5): fill(w, P(e * 335, -640, -540 - 56 * k), X * e, Z, (46, 38, 54), LOOM if k % 2 else W.BLUE, "it went clack clack clack", 446, 1130) if np.linalg.norm(P(335, -640, -540 - 56 * k)) < 1090 else None
    for m, y in enumerate((-230, -300)):
        for i in range(-6, 7): fill(w, P(52 * i, y, -505 - 10 * m), -Z, X, (30, 34, 50), W.BLUE if i % 4 == 0 else LOOM, "it went clack clack clack", 446, 1130)
    def sc(e, j, i, m):                                                      # the paper
        x0 = e * (560 + 40 * j) ; a = -math.pi / 2 + e * (0.86 + 0.40 * j + 0.076 * i); R = 860 if (j % 2) else 800
        return P(math.cos(a) * R, -800 + 62 * m, math.sin(a) * R)
    for e in (1, -1):
        for j in range(3):
            for i in range(5):
                for m in range(19):
                    p = sc(e, j, i, m); q = np.linalg.norm(p)
                    if q > 1112: continue
                    hole = e > 0 and j == 0 and i == 2 and m in (7, 8)
                    if hole: continue
                    fr = i in (0, 4) or m % 6 == 0; pic = (not fr) and ((i + m) % 5 == 0)
                    fill(w, p, P(p[0], 0, p[2]), UP, (60, 26 if fr else 13, 60), HOUSE if fr else LOOM if pic and j else W.BLUE if (i + m) % 2 else HOUSE, "you must not look", 446, 1130)
    c = P(800, -780, -560) * 1.0; c = c * (1060 / np.linalg.norm(c)); f3 = W.unit(P(-0.8, 0, 0.35))      # he made a little hole in the paper
    man(w, c, UP, f3, HOUSE, 1.75, ((0.7, 1.0), (0.6, 0.9)), 0.2, hat=W.BLUE, part="and he looked")
    for i in range(60):                                                      # there was a bird in the snow
        a = i * W.GOLDEN; r = 640 + 330 * ((i * 0.5698) % 1); p = P(math.cos(a) * r, 860 - 1400 * ((i * 0.7549) % 1), math.sin(a) * r)
        if 560 < np.linalg.norm(p) < 1100 and p[2] > -200:
            x, y = W.tangent_pair(W.unit(p)); fill(w, p, W.unit(p), x * math.cos(i) + y * math.sin(i), (15, 13, 74), CRANE if i % 2 else W.BLUE, "there were feathers everywhere", 446, 1130)
    for i in range(-14, 15):
        for k in range(-14, 13):
            p = P(66 * i, -925, 66 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, Z, (62, 14, 62), W.BLUE if (i + 14) % 4 == 0 or k % 5 == 0 else HOUSE, "she stopped there and they got married", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she was pulling out her own feathers", "she looked round", "and he looked", "limb", "the cloth was so beautiful", "it went clack clack clack", "it was a bird", "she had hardly got any left", "you must not look", "there were feathers everywhere", "she stopped there and they got married")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-420, 520, -1180], [0, 460, -300], 80),
    "cloth": eye([60, -320, -1290], [0, -540, -300], 82),
    "him": eye([1100, -260, -160], [200, -80, -200], 94),
}
PARTS = {"nucleus": "Swings", "membrane": "Everyeye", "cytoplasm": ("Snowflake", "even"), "sky": "Winterroom"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Skunk", "Mass", 2), ("Smilodon", "Time", 2), ("Sloth", "Mass", 2), ("Caprella", "Charge", 4), ("Buceros", "Space", 4))]
HIVES = []
