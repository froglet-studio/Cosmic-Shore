"""It is a hill and you go round it the wrong way.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "burdellenhadrunroundthechurch"
SEED = 3478
NAME = "Go Round It Three Times and Not the Way a Clock Does"
DESCRIPTION = "They were playing football by the church, and he kicked it, and it went right over. And she went to get it. And she went round the wrong way, and she did not come back. And they looked everywhere. And the big brother went to ask the wizard, and he told him what to do. But he did not do it right, and he did not come back. And the next one went, and he did not. So it was only the little one now, and his mum did not want him to go. And the wizard said, there is one thing to do and there is one thing not to do. And he went and he asked the horse man, and the cow man, and the hen wife. And there was a round green hill, with steps on, like rings, right up to the top. And he went round it three times, the wrong way. And every time he said, open, door. And it did. And it was warm in there, and there was no sun, but it was like it had just gone down. And there was a big hall. And there was a lamp made out of a pearl. And she was sitting there and she was combing her hair. And she got him some bread and milk. And he was so hungry. And he had got it up to his mouth. And he looked at her. And he put it down on the floor."
SUBJECT = "Childe Rowland, an English fairy tale from Joseph Jacobs: Burd Ellen is carried off to the Dark Tower of the King of Elfland by running round the church widdershins, Merlin's advice, the terraced green hill, open door."
ORIGIN = {
    "maker": "the King of Elfland, and he does not like visitors",
    "today": "he has not touched his bread and milk",
    "needs": "somebody to get the ball back",
}
TOWER, HILL, ROWLAND = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    N = 9                                                                     # a round green hill, with steps on, like rings
    for m in range(N):
        y = -640 + 128 * m; R = np.interp(y, [-640, -200, 150, 400], [860, 740, 610, 470]); 
        for q, (rr, yy, n_, dim) in enumerate(((R, y, 0, (78, 8, 112)), (R - 50, y + 62, 1, (78, 8, 92)))):
            k = round(math.tau * rr / 84)
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; p = P(math.cos(a) * rr, yy, math.sin(a) * rr)
                if (p[2] < 0 and abs(p[0]) < 440 and -440 < yy < 430 and math.hypot(p[0], max(0, yy - 0)) < 450) or not 458 < np.linalg.norm(p) < 1090: continue
                fill(w, p, P(math.cos(a), 0.12, math.sin(a)) if not n_ else UP, UP if not n_ else P(-math.sin(a), 0, math.cos(a)) * 0 + P(math.cos(a), 0, math.sin(a)), dim, W.BLUE if n_ and i % 4 == 0 else ROWLAND if n_ and (i - 3 * m) % 17 == 0 else TOWER if not n_ and (i * 3 + m) % 13 == 0 else HILL, "a round green hill, with steps on", 446, 1130) if yy < 480 else None
    for r in (0, 1):
        k = 34; [fill(w, P(math.cos(a) * (452 + 58 * r), math.sin(a) * (452 + 58 * r), -640 + 60 * r), P(0.4 * r * math.cos(a), 0.4 * r * math.sin(a), -1), P(-math.sin(a), math.cos(a), 0), (52, 60, 72 + 8 * r), W.BLUE if (i + r) % 3 == 0 else TOWER, "he said open, door", 446, 1130) for i, a in enumerate([math.radians(-34 + 248 * z / (k - 1)) for z in range(k)])]
    for g in (-1, 1): [fill(w, P(g * (640 + 66 * v), -330 + 80 * h, -650 + 0 * v - 50 * v), P(-0.5 * g, 0, -1), UP, (62, 24, 76), W.BLUE if v == 1 and h == 4 else ROWLAND if h % 4 == 0 else TOWER, "he said open, door", 446, 1130) for v in (0, 1, 2) for h in range(9 - v) if np.linalg.norm(P(g * (640 + 66 * v), -330 + 80 * h, -650 - 50 * v)) < 1090]
    for h in range(6): R = 210 - 6 * h; [fill(w, P(math.cos(a) * R, 530 + 74 * h, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), UP, (70, 18, 70), W.BLUE if h == 3 and i % 4 == 0 else ROWLAND if (i + h) % 7 == 0 else TOWER, "it was the dark tower", 446, 1130) for i, a in enumerate([math.tau * (z + 0.5 * (h % 2)) / 17 for z in range(17)])]
    [fill(w, P(math.cos(a) * 216, 984, math.sin(a) * 216), P(math.cos(a), 0, math.sin(a)), UP, (52, 30, 74), W.BLUE if i % 2 else TOWER, "it was the dark tower", 446, 1130) for i, a in enumerate([math.tau * z / 9 for z in range(9)])]
    for n in range(44): a = -n * math.tau * 2.6 / 44 - 0.6; t = n / 43; y = -560 + 900 * t; R = np.interp(y, [-640, -200, 150, 400], [860, 740, 610, 470]) + 74; p = P(math.cos(a) * R, y, math.sin(a) * R); (fill(w, p, UP + P(math.cos(a), 0, math.sin(a)) * 0.6, P(math.sin(a), 0.1, -math.cos(a)), (30, 13, 62), ROWLAND, "he went round it three times, the wrong way", 446, 1130) if 460 < np.linalg.norm(p) < 1090 and not (p[2] < 0 and abs(p[0]) < 470 and y > -480) else None)
    be = P(-330, -560, -560); sit(w, be, W.unit(P(0.5, 0, -1)), TOWER, 2.0, ((0.9, 2.0), (1.0, 1.0)), "she was combing her hair"); [fill(w, be + P(-44 + 0 * v, 250 - 52 * m, 30 + 14 * v), P(-1, 0.2, 0), P(0.1 * math.sin(m), -1, 0), (34, 11, 56), W.BLUE if m % 3 == 0 else ROWLAND, "she was combing her hair", 446, 1130) for v in (-1, 0, 1) for m in range(6)]
    rl = P(300, -640, -600); man(w, rl, UP, W.unit(P(-0.7, 0, -0.6)), ROWLAND, 2.1, ((1.2, 1.1), (0.6, 0.7)), 0.2, part="it was only the little one now"); rod(rl + P(60, 210, 40), rl + P(100, 20, 110), 22, W.BLUE, "it was only the little one now"); bw = P(60, -690, -640); [fill(w, bw + P(math.cos(q) * (34 + 26 * h), 32 * h, math.sin(q) * (34 + 26 * h)), P(math.cos(q), -0.7, math.sin(q)), UP, (30 + 16 * h, 11, 42), W.BLUE if i % 2 else TOWER, "some bread and milk", 446, 1130) for h in range(2) for i, q in enumerate([math.tau * z / 9 for z in range(9)])]; ball(bw + UP * 50, (44, 16, 44), W.BLUE, "some bread and milk", 24, 10)
    lm = P(0, 430, -500); rod(lm + UP * 60, lm + UP * 150, 11, W.BLUE, "there was a lamp made out of a pearl"); ball(lm, 58, W.BLUE, "there was a lamp made out of a pearl", 26, 13); [fill(w, lm + P(math.cos(q) * 84, math.sin(q) * 84, 0), P(math.cos(q), math.sin(q), 0), Z, (22, 13, 40), ROWLAND, "there was a lamp made out of a pearl", 446, 1130) for q in [math.tau * z / 10 for z in range(10)]]
    beast(w, P(-640, -905, -340), UP, X, ROWLAND, 1.5, part="he asked the horse man, and the cow man, and the hen wife"); beast(w, P(640, -905, -360), UP, P(-1, 0, 0), W.BLUE, 1.4, part="he asked the horse man, and the cow man, and the hen wife"); ft = P(560, 700, -420); ball(ft, 60, ROWLAND, "he kicked it, and it went right over", 29, 13, lambda q: W.BLUE if min(abs(q[0]), abs(q[1])) < 0.16 else ROWLAND); [fill(w, ft + P(60 + 56 * m, -40 - 50 * m, 0), Z, P(1, -0.9, 0), (14, 10, 50), W.BLUE, "he kicked it, and it went right over", 446, 1130) for m in range(3)]
    for x in range(-12, 13): [fill(w, P(x * 88, -985, z * 88), UP, X, (83, 11, 83), W.BLUE if (x + z * 2) % 5 == 0 else HILL if (x + z) % 2 else ROWLAND, "they were playing football by the church", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -985, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she was combing her hair", "it was only the little one now", "some bread and milk", "he went round it three times, the wrong way", "he kicked it, and it went right over", "it was the dark tower")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hill": eye([0, 160, -1920], [0, 40, 0], 70),
    "door": eye([120, -300, -1560], [0, -240, 0], 66),
    "round": eye([1180, 480, -1080], [0, 0, 0], 82),
}
PARTS = {"nucleus": "Lamp", "membrane": "Rooftops", "cytoplasm": ("Clover", "even"), "sky": "Trilithons"}
FLORA = [
    {"species": "ScaleTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Paradisaea", "Space", 4), ("Monitor", "Mass", 4), ("ViolinBeetle", "Charge", 4), ("Myrmeleon", "Time", 4), ("Fox", "Time", 2))]
HIVES = []
