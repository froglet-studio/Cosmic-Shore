"""It is a hat and it has come down on the wedding.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasnothisanditneverhadbeen"
SEED = 3431
NAME = "It Had Feathers on It as Big as a Wood"
DESCRIPTION = "It was the morning of the wedding, and everybody was in the chapel, and he was late. And his father sent somebody to get him, and the man came running back, and he could not speak, and he pointed. And they all went out into the yard. And there was a helmet. It was a hundred times too big for anybody. And it had come down on top of him. And nobody had seen it come. And it had got black feathers on it, and they were waving about, and there was no wind. And a boy from the village said, that is like the one on the statue in the church. And they went and looked, and the statue had not got its hat on. And the father was so cross that he shut the boy up under it. And after that there was a foot on the big stairs, in armour, and it was only the one foot. And there was a hand on the banister. And it took a hundred men to carry the sword. And somebody walked out of a picture and shook his head and shut the door. And he should have thought about it, because it was not his castle."
SUBJECT = "The Castle of Otranto by Horace Walpole, 1764, the first Gothic novel: a gigantic plumed helmet crushes Conrad in the courtyard, Manfred, Theodore, Alfonso the Good, the giant foot in the gallery."
ORIGIN = {
    "maker": "a statue in the church, and it wants it back",
    "today": "it has come down in the yard and nobody saw it",
    "needs": "him to give the castle back",
}
HELM, YARD, GUEST = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def cc(q, m, i): return W.BLUE if (m * 5 + i * 3) % 21 == 0 else GUEST if m == 3 else HELM
    rows(P(0, 30, 30), (680, 740, 680), 80, 24, "nobody had seen it come", cc, lambda q: q[1] > -0.80 and not (q[2] < 0 and math.hypot(q[0] / 0.62, (q[1] + 0.12) / 0.50) < 1))
    for i in range(44): a = math.tau * i / 44; fill(w, P(math.cos(a) * 440, -58 + math.sin(a) * 392, -560 + 0.0006 * (math.cos(a) * 440) ** 2 + 30 * abs(math.sin(a))), W.unit(P(math.cos(a) * 0.5, math.sin(a) * 0.4, -1)), P(-math.sin(a), math.cos(a), 0), (58, 30, 56), W.BLUE if i % 2 else YARD, "a hundred times too big for anybody", 446, 1130)
    for h in range(4):                                                        # the visor
        for i in range(17): a = math.radians(-64 + 8 * i); R = 706 - 34 * h; fill(w, P(math.sin(a) * R * 0.98, 440 + 72 * h - 60 * (1 - math.cos(a)), 20 - math.cos(a) * R), P(math.sin(a), 0.3, -math.cos(a)), P(0.1 * math.sin(a), 1, 0.2), (92, 24, 58), W.BLUE if h == 1 and i % 2 else YARD if h == 3 else HELM, "a hundred times too big for anybody", 446, 1130) if not (h == 1 and i % 4 == 1) else None
    for g in (-1, 1): disc(P(g * 742, 330, -120), P(g, 0, -0.5), 96, YARD, "a hundred times too big for anybody", 36, 22, lambda t: W.BLUE if 0.3 < t < 0.7 else YARD)
    for i in range(24): a = math.radians(-46 + 9 * i); fill(w, P(0, 30 + math.cos(a) * 800, 30 + math.sin(a) * 740), P(0, math.cos(a), math.sin(a)), P(0, -math.sin(a), math.cos(a)), (64, 84, 110), W.BLUE if i % 3 == 0 else YARD, "a hundred times too big for anybody", 446, 1130) if i < 19 else None
    for n in range(9):                                                        # it had got black feathers on it, and they were waving about
        g = (n - 4) / 4; b = P(40 * g, 850, 60); e = [b, b + P(210 * g, 120 - 40 * abs(g), 60), b + P(470 * g, 60 - 150 * abs(g), 170 + 60 * math.sin(n)), b + P(690 * g, -200 - 180 * abs(g), 280 + 80 * math.sin(n * 2)), b + P(760 * g + 60 * math.sin(n), -470 - 160 * abs(g), 330)]; tube(w, [q * min(1, 1060 / np.linalg.norm(q)) for q in e], [34, 74, 88, 70, 20], GUEST, "black feathers on it", 9, 54, lambda t, k, n=n: W.BLUE if (k + n) % 5 == 0 else GUEST)
    ft = P(-640, -800, -380); tube(w, [ft + P(40, 300, 140), ft + P(20, 160, 110), ft + P(0, 30, 60)], [116, 104, 110], HELM, "it was only the one foot", 13, 46, lambda t, k: W.BLUE if k % 3 == 1 else HELM); [tube(w, [ft + P(0, 0, 60 - 70 * m), ft + P(0, -14 - 6 * m, 60 - 70 * m - 64)], [112 - 18 * m, 96 - 18 * m], YARD if m % 2 else HELM, "it was only the one foot", 12, 60) for m in range(4)]
    for st in range(5): [fill(w, P(-640 + 70 * x, -910 - 0 * st, 0) * 0 + P(-900 + 78 * x + 26 * st, -930 + 52 * (4 - st), -120 + 80 * st), UP, X, (76, 46, 76), W.BLUE if (x + st) % 5 == 0 else YARD, "a foot on the big stairs", 446, 1130) for x in range(5) if np.linalg.norm(P(-900 + 78 * x + 26 * st, -930 + 52 * (4 - st), -120 + 80 * st)) < 1095]
    hn = P(690, -600, -330); tube(w, [hn + P(90, 300, 160), hn + P(50, 170, 90), hn + P(10, 60, 20)], [104, 92, 84], HELM, "a hand on the banister", 12, 46, lambda t, k: W.BLUE if k == 2 else YARD if k == 4 else HELM); [tube(w, [hn + P(-60 + 42 * z, 30, -40), hn + P(-74 + 46 * z, 10, -110), hn + P(-74 + 46 * z, -70, -120)], [28, 26, 20], HELM, "a hand on the banister", 7, 36, lambda t, k: W.BLUE if k % 2 else HELM) for z in range(4)]; rod(P(330, -640, -530), P(860, -640, -330), 46, YARD, "a hand on the banister", 60, 4); [rod(P(380 + 90 * z, -680, -512 + 34 * z), P(380 + 90 * z, -900, -512 + 34 * z), 28, YARD, "a hand on the banister", 50) for z in range(5)]
    br = P(-190, -930, -590); tube(w, [br, br + UP * 90, br + UP * 190, br + UP * 270], [128, 86, 46, 40], W.BLUE, "it was the morning of the wedding", 14, 42, lambda t, k: GUEST if k == 1 else W.BLUE); ball(br + UP * 320, 46, YARD, "it was the morning of the wedding", 22, 12); [fill(w, br + UP * (330 - 60 * m) + P(0, 0, 60 + 16 * m), Z, UP, (100 + 20 * m, 10, 58), W.BLUE, "it was the morning of the wedding", 446, 1130) for m in range(4)]
    for n in range(6): x = 0 + 105 * n - 30; p = P(x, -930, -640 + 26 * n); man(w, p, UP, W.unit(P(-0.3, 0, 1)), (GUEST, YARD, HELM)[n % 3], 1.3 + 0.1 * (n % 2), ((1.5, 1.7), (1.3, 1.9 if n % 2 else 0.6)), 0.6, hat=(W.BLUE if n % 2 else GUEST), part="they all went out into the yard") if n < 4 else None
    for n in range(23):                                                       # it was not his castle
        a = math.radians(6 + 168 * n / 22); c = P(math.cos(a) * 900, 0, math.sin(a) * 860); tw = n % 11 == 0; [fill(w, c + UP * (-880 + 84 * h), P(-math.cos(a), 0, -math.sin(a)), UP, (118, 40, 81), W.BLUE if (n * 3 + h * 5) % 13 == 0 else YARD, "it was not his castle", 446, 1130) for h in range((11 if tw else 6) + (n % 2)) if np.linalg.norm(c + UP * (-880 + 84 * h)) < 1100]
    for x in range(-12, 13): [fill(w, P(x * 88, -960, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else YARD if (x + z) % 2 else GUEST, "it had come down on top of him", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -960, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a hand on the banister", "it was the morning of the wedding", "it was only the one foot", "they all went out into the yard", "a foot on the big stairs", "black feathers on it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "yard": eye([-120, -540, -1660], [0, -480, 0], 66),
    "side": eye([1160, 320, -800], [0, 80, 0], 90),
    "plume": eye([-900, 620, -1180], [0, 180, 0], 80),
}
PARTS = {"nucleus": "Shields", "membrane": "Casements", "cytoplasm": ("Feather", "even"), "sky": "Castles"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Maidenhair", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Sloth", "Mass", 2), ("Ailurus", "Space", 4), ("Quetzalcoatlus", "Charge", 2), ("Aphrodita", "Time", 4), ("Draco", "Mass", 4))]
HIVES = []
