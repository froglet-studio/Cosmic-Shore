"""He had kept it for seven years in case anybody asked.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hebroughtitinajar"
SEED = 3238
NAME = "They Had a War About It"
DESCRIPTION = "He was a captain and he was coming home with some sugar, and some other people stopped him and they got on his ship. And they said that he had been pinching things. And they looked everywhere and they could not find anything, and one of them was so cross that he cut his ear off. And he said, you can take that to your king. So he did keep it. He put it in a jar. And he went home, and nothing happened, and it was seven years. And then all the important people were having an argument about whether to have a war, and somebody remembered him and they said, go and get him. And he came in and he had got it with him in the jar, and he held it up. That is what they say. And they had a war, and it was a real one, it went on for nine years, and it has got the name of his ear. And somebody said that if you had looked under his wig he had still got both of them."
SUBJECT = "The War of Jenkins' Ear: Captain Robert Jenkins showing his pickled ear in a jar to Parliament in 1738, cut off by a Spanish coastguard on the brig Rebecca in 1731; one enormous human ear, the wigs and the ships"
ORIGIN = {
    "maker": "a man with a sword who could not find any sugar",
    "today": "it has been in there for seven years",
    "needs": "the rest of him",
}
COAT, SEA, EAR = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    hx = [(-330, -300, -330), (-430, -140, -330), (-520, 60, -200), (-520, 330, -120), (-370, 600, -70), (-60, 740, -50), (280, 700, -60), (510, 500, -90), (590, 200, -110), (530, -120, -130), (400, -390, -130), (260, -600, -140), (60, -730, -150), (-150, -700, -170), (-290, -540, -220)]
    tube(w, [P(*p) for p in hx], [54, 66, 78, 88, 94, 96, 96, 92, 86, 80, 78, 96, 118, 104, 66], EAR, "he held it up", 15, 52, lambda t, g: W.BLUE if g % 5 == 0 else EAR)      # he held it up
    ah = [(120, 520, -240), (330, 390, -290), (430, 160, -300), (390, -100, -310), (270, -330, -320), (90, -470, -300), (-110, -480, -290)]
    tube(w, [P(*p) for p in ah], [40, 56, 62, 60, 60, 58, 44], EAR, "he held it up", 11, 46, lambda t, g: W.BLUE if g % 4 == 0 else EAR)
    for i in range(420):                                                     # the hollow of it
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 420; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < 0.10: continue
        fill(w, q * P(500, 560, 480), q, W.tangent_pair(q)[0], (74, 20, 74), W.BLUE if i % 9 == 0 else EAR, "he held it up", 446, 1130)
    ball(P(-470, -180, -390), (70, 96, 60), EAR, "he held it up", 38, 14, lambda q: W.BLUE if q[0] > 0.7 else EAR)
    for i in range(20):                                                      # it was in a jar
        a = math.tau * i / 20; v = P(math.cos(a), 0, math.sin(a))
        for m in range(3): fill(w, v * (470 + 36 * m) * P(1.35, 0, 1) + UP * (-790 - 40 * m), v + UP * 0.2, P(-v[2], 0, v[0]), (38, 24, math.tau * (560 + 40 * m) / 20 * 0.94), W.BLUE if m == 1 else SEA, "he put it in a jar", 446, 1130)
        for m in range(2): fill(w, v * (430 - 90 * m) + UP * (900 + 44 * m), UP + v * (0.3 if m == 0 else 0), P(-v[2], 0, v[0]), (86, 34, math.tau * (430 - 90 * m) / 20 * 0.92), COAT if i % 4 else W.BLUE, "he put it in a jar", 446, 1130)
        if v[2] > 0.2 and i % 2 == 0:
            for m in range(9): p = v * 780 * P(1, 0, 0.9) + UP * (-600 + 150 * m); fill(w, p, v, UP, (22, 14, 120), W.BLUE, "he put it in a jar", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for i in range(28): a = 0.1 + (math.pi - 0.2) * ((i * 0.618) % 1); p = P(math.cos(a) * 700, -640 + 45 * i, math.sin(a) * 660); ball(p, 26 + 12 * (i % 3), SEA, "he put it in a jar", 20, 13) if 560 < np.linalg.norm(p) < 1060 else None
    for row in range(2):                                                     # all the important people were having an argument
        for i in range(9 - row):
            a = -math.pi / 2 + (i - (8 - row) / 2) * 0.215; R = 760 + 130 * row; c = P(math.cos(a) * R, -770 + 70 * row, math.sin(a) * R); c = c * min(1, 1030 / np.linalg.norm(c)); f = W.unit(P(-c[0], 0, -c[2]))
            if row == 0 and i == 4: continue
            sit(w, c, f, COAT if (i + row) % 2 else SEA, 1.05, ((0.8, 1.2 if i % 3 == 0 else 0.4), (0.7, 0.5)), "all the important people were having an argument"); s = np.cross(UP, f)
            for g in (-1, 1):
                for m in range(3): fill(w, c + UP * (150 - 26 * m) * 1.05 + s * g * (46 + 5 * m) - f * 4, s * g, UP, (44, 18, 24), W.BLUE, "if you had looked under his wig", 446, 1130)
    c = P(0, -850, -560); man(w, c, UP, -Z, COAT, 1.75, ((0.3, 1.4), (0.3, 1.4)), 0.05, hat=SEA, part="he was a captain")      # he was a captain
    for g in (-1, 1): fill(w, c + P(g * 60, 326, -20), X * g, UP, (60, 24, 80), W.BLUE, "if you had looked under his wig", 446, 1130)
    jr = c + P(0, 470, -30)
    for i in range(10): a = math.tau * i / 10; [fill(w, jr + P(math.cos(a) * 44, 32 * m - 32, math.sin(a) * 44), P(math.cos(a), 0, math.sin(a)), UP, (24, 13, 30), W.BLUE if i % 2 else SEA, "he put it in a jar", 446, 1130) for m in range(3)]
    fill(w, jr + UP * 62, UP, X, (84, 20, 84), COAT, "he put it in a jar", 446, 1130)
    def ship(c, f, k, dm):                                                   # some other people stopped him
        s = np.cross(UP, f)
        for i in range(-5, 6):
            for m in range(3):
                for g in (-1, 1): fill(w, c + f * 38 * k * i + UP * (1.6 * i * i + 34 * m) * k + s * g * (50 - 1.4 * i * i + 6 * m) * k, s * g, f, (31 * k, 15, 36 * k), W.BLUE if m == 1 and i % 2 else COAT if m == 2 else dm, "some other people stopped him and they got on his ship", 446, 1130)
        for j, hh in ((-3, 4), (0, 5), (3, 4)):
            b = c + f * 38 * k * j + UP * 100 * k; rod(b, b + UP * 62 * hh * k, 15, COAT, "some other people stopped him and they got on his ship", 48)
            for m in range(hh - 1):
                for g in (-1, 0, 1): fill(w, b + UP * (40 + 58 * m) * k + f * (40 + 12 * (g == 0)) * k + s * g * (46 - 6 * m) * k, f, UP, ((44 - 6 * m) * k, 13, 53 * k), W.BLUE if (m + g) % 3 else dm, "some other people stopped him and they got on his ship", 446, 1130)
    ship(P(-800, 130, -330), W.unit(P(0.5, 0, -0.75)), 1.0, SEA); ship(P(820, 180, -330), W.unit(P(-0.6, 0, -0.7)), 1.0, EAR)
    for e in (-1, 1):
        for i in range(-6, 7):
            for k in range(-2, 3): p = P(e * 815 + 52 * i, 96 + 18 * math.sin(i * 1.1 + k), -330 + 54 * k); fill(w, p, UP + X * 0.4 * math.cos(i * 1.1 + k), X, (50, 14, 50), W.BLUE if (i + k) % 4 == 0 else SEA, "he was coming home with some sugar", 446, 1130) if 690 < np.linalg.norm(p) < 1112 else None
    sw = P(-760, 640, -330); d = W.unit(P(0.75, 0.10, -0.1))                 # he cut his ear off
    for i in range(6): fill(w, sw + d * 48 * i + UP * 3 * i * i, Z, d + UP * 0.12 * i, (44 - 4 * i, 14, 46), W.BLUE, "he was so cross that he cut his ear off", 446, 1130) if np.linalg.norm(sw + d * 48 * i) > 560 else None
    for i in range(8): a = math.tau * i / 8; fill(w, sw - d * 40 + UP * math.cos(a) * 50 + Z * math.sin(a) * 40, -d, UP * -math.sin(a) + Z * math.cos(a), (30, 16, 34), COAT, "he was so cross that he cut his ear off", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was a captain", "if you had looked under his wig", "all the important people were having an argument", "limb", "some other people stopped him and they got on his ship", "he was so cross that he cut his ear off", "he put it in a jar", "he held it up", "he was coming home with some sugar")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "captain": eye([200, -420, -1280], [0, -560, -300], 82),
    "ships": eye([-1090, 380, -480], [-200, 100, -100], 92),
    "ear": eye([700, 480, -900], [60, 60, -100], 86),
}
PARTS = {"nucleus": "Piggybank", "membrane": "Buoys", "cytoplasm": ("Bubbles", "even"), "sky": "Galleries"}
FLORA = [
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "BubbleCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Megaptera", "Time", 2), ("HorseshoeCrab", "Space", 4), ("Tursiops", "Mass", 2), ("Cowfish", "Charge", 4), ("Puffin", "Charge", 4))]
HIVES = []
