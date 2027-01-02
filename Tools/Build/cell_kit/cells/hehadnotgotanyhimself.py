"""It is a stork and it has got another one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadnotgotanyhimself"
SEED = 3376
NAME = "That Is Another One for Number Nine"
DESCRIPTION = "He was a lawyer and he had not got any children, and he liked a joke. He used to leave a dollar on the pavement and hide, and see who picked it up. And then he died. And they read his will out, and there was a holiday house in it, and he had left it to three men who could not stand each other. And he had left some shares in a racecourse to the people who said that racing was wicked. And then they got to the end bit. And it said, and all of the rest is for the lady in this town who has the most babies in the next ten years. And they read it again. And they said, he can not do that. And they went to a judge, and the judge said, yes he can. So everybody waited. And the times were very hard and nobody had got any work, and it was a great deal of money. And it was in the newspaper, like the football, with a list. And there was a lady who had got nine, and there was another lady who had got nine as well. And it went on for ten years. And on the last day everybody came to court, and they had all had a wash. And it was a draw. It was nine, and nine, and nine, and nine. So they cut it in four. And they all got a house. And nobody ever did find out if that was the joke."
SUBJECT = "The Great Stork Derby, Toronto 1926 to 1936: the will of Charles Vance Millar, practical joker lawyer, fortune to the mother with the most babies in ten years, four way tie at nine."
ORIGIN = {
    "maker": "a lawyer who liked a joke",
    "today": "there is only one more day",
    "needs": "everybody to be a good sport",
}
STORK, SHAWL, HOUSE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for h in range(8):                                                        # and she had got nine
        el = math.radians(-84 + 14 * h); 
        k = max(6, round(math.tau * 520 * math.cos(el) / 78))
        for i in range(k): a = math.tau * (i + 0.5 * (h % 2)) / k; v = P(math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)); cut = v[2] < -0.45 and v[1] > -0.35; fill(w, v * (520 + 10 * math.sin(a * 6 + h)), v, P(-math.sin(a), 0, math.cos(a)), (122, 17, math.tau * 520 * math.cos(el) / k * 0.94), W.BLUE if (i + h) % 6 == 0 or h == 7 else SHAWL, "that is another one", 446, 1130) if not cut else None
    kn = P(0, 640, 0)
    for i in range(10): a = math.tau * i / 10; v = P(math.cos(a), 0, math.sin(a)); [fill(w, v * (505 * (1 - t) ** 0.75 + 34) + UP * (170 + 440 * t), v + UP * 0.8, UP - v * 1.0, (64 * (1 - t) + 34, 17, 92), W.BLUE if i % 5 == 0 else SHAWL, "that is another one", 446, 1130) for t in (0.12, 0.3, 0.48, 0.66, 0.84)]
    ball(kn, 66, SHAWL, "that is another one", 32, 14); [tube(w, [kn, kn + P(g * 110, 60, -30), kn + P(g * 200, 0, -50)], [22, 44, 14], SHAWL, "that is another one", 6, 40, lambda t, k: W.BLUE if t > 0.8 else SHAWL) for g in (-1, 1)]
    bd = P(720, 330, 90)                                                      # it is a stork
    tube(w, [bd + P(-190, 90, -20), bd + P(-80, 50, 0), bd, bd + P(130, -70, 10), bd + P(230, -150, 20)], [70, 138, 156, 112, 34], STORK, "it is a stork", 16, 50, lambda t, k: W.BLUE if k % 3 == 1 and t < 0.6 else STORK)
    tube(w, [bd + P(-180, 100, -20), P(500, 610, 30), P(440, 740, 10), P(300, 800, 0)], [66, 46, 40, 50], STORK, "it is a stork", 10, 40, lambda t, k: W.BLUE if k % 4 == 0 else STORK)
    hd = P(250, 800, 0); ball(hd, 74, STORK, "it is a stork", 28, 13); tube(w, [hd - X * 50, hd + P(-150, -70, 0), P(20, 660, 0)], [38, 26, 10], SHAWL, "it is a stork", 8, 38); [ball(hd + P(-22, 20, 66 * g), 17, W.BLUE, "it is a stork", 14, 11) for g in (-1, 1)]
    for g in (-1, 1):
        for r in range(4): [fill(w, bd + P(-60 + 62 * m, 40 - 44 * r - 10 * m, g * (150 - 6 * r)), Z * g + UP * 0.2, P(1, -0.45, 0), (46, 15, 80), W.BLUE if r == 0 else HOUSE if r == 3 else STORK, "it is a stork", 446, 1130) for m in range(5)]
    tube(w, [bd + P(0, -130, -40), P(742, -60, 40), P(716, -330, 40)], [32, 20, 18], SHAWL, "it has got one leg up", 7, 46); tube(w, [bd + P(40, -130, 60), P(690, 30, 130), P(800, -60, 130)], [32, 20, 16], SHAWL, "it has got one leg up", 7, 46)
    for h in range(9):                                                        # it is a chimney
        for i in range(16): side = i // 4; t = ((i % 4) - 1.5) * 56; o = 112 + (24 if h == 8 else 0); c = P(720, -930 + 68 * h, 40); p = c + (P(t, 0, -o) if side == 0 else P(o, 0, t) if side == 1 else P(-t, 0, o) if side == 2 else P(-o, 0, -t)); fill(w, p, (-Z, X, Z, -X)[side], UP, (53, 20, 64), W.BLUE if h == 8 or (i + h * 2) % 9 == 0 else HOUSE, "number nine", 446, 1130) if np.linalg.norm(p) < 1108 else None
    for n in range(4):                                                        # it was nine, and nine, and nine, and nine
        cx = -600 + 330 * n; cz = -470 - 90 * math.sin(math.pi * (n + 0.5) / 4); dm = (HOUSE, STORK)[n % 2]; b = P(cx, -870, cz)
        if n == 3: b = P(420, -870, -520)
        man(w, b, UP, -Z, dm, 1.45, ((0.7, 0.9), (0.7, 0.9)), 0.1, part="it was nine and nine and nine and nine"); [fill(w, b + UP * (92 - 26 * m) + P(math.cos(a), 0, math.sin(a)) * (52 + 15 * m), P(math.cos(a), 0.3, math.sin(a)), UP, (44 + 6 * m, 13, 27), W.BLUE if m == 3 else dm, "it was nine and nine and nine and nine", 446, 1130) for m in range(4) for a in [math.tau * z / 9 for z in range(9)]]
        for q in range(9): r, cc = divmod(q, 3); p = b + P(-92 + 92 * cc + 0, -26 - 6 * r, -130 - 62 * r); ball(p + UP * 26, 25, SHAWL, "they had all had a wash", 19, 11, lambda v: W.BLUE if v[2] < -0.5 else SHAWL); fill(w, p - UP * 10 + Z * 10, UP, X, (44, 20, 62), dm, "they had all had a wash", 446, 1130)
    for i in range(230): a = i * W.GOLDEN; r = 900 * math.sqrt((i + 0.5) / 230); p = P(math.cos(a) * r, -930 - 0.00006 * r * r, math.sin(a) * r); fill(w, p, UP, P(math.cos(a), 0, math.sin(a)), (80, 18, 80), W.BLUE if i % 4 == 0 else HOUSE, "on the last day", 446, 1130) if np.linalg.norm(p) < 1108 else None
    for n in range(3): b = P(-840 + 60 * n, -800, 100 + 260 * n); [fill(w, b + UP * (30 + 62 * h) + P(math.cos(a), 0, math.sin(a)) * (118 if h < 4 else 118 - 44 * (h - 3)), P(math.cos(a), 0 if h < 4 else 1, math.sin(a)), UP, (70 if h < 4 else 50, 18, 58), W.BLUE if h == 2 and i % 3 == 0 else SHAWL if h > 3 else HOUSE, "they all got a house", 446, 1130) for h in range(6) for i, a in enumerate([math.tau * z / 10 for z in range(10)]) if np.linalg.norm(b + UP * (30 + 62 * h) + P(math.cos(a), 0, math.sin(a)) * 118) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was nine and nine and nine and nine", "they had all had a wash", "limb", "it has got one leg up", "it is a stork", "number nine", "that is another one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "nines": eye([-60, -480, -1560], [0, -740, 0], 60),
    "stork": eye([700, 520, -1240], [260, 300, 0], 84),
    "side": eye([-1120, 260, -900], [0, 0, 0], 86),
}
PARTS = {"nucleus": "Ducks", "membrane": "Onelegtogo", "cytoplasm": ("Envelope", "even"), "sky": "Rooftops"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Hare", "Time", 3))]
HIVES = []
