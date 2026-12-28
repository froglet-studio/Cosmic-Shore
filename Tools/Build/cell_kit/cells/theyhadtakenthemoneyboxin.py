"""It is a castle and all of the ladies are in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadtakenthemoneyboxin"
SEED = 3456
NAME = "They Said Not Until You Have Stopped the War"
DESCRIPTION = "There had been a war on for twenty years, and everybody was sick of it, and the men would not stop. So she had a meeting, and she said, girls, I have had an idea. And they said, anything, we will do anything. And she told them what it was. And they said, could we not just walk through a fire. And then they all swore on it, on a big cup of wine. And the old ones went up the hill, and they went in where the money was kept, and they shut the gates. And the old men came up with some logs, to smoke them out. And it took them ages, and their backs hurt. And the old ladies had got buckets, and they tipped them on their heads. And somebody came from the government. And she said, it is just like when you have got a tangle in your wool. You put it on the spindles and you pull it a bit this way and a bit that way. And they gave him the wool to hold, and they put a veil on him. And some of the girls were trying to get out, and one of them said that she had left something on the bed. And after a week the men were walking about bent over. And they signed it. And there was a dance."
SUBJECT = "Lysistrata by Aristophanes, 411 BC: the women of Athens and Sparta refuse their husbands and seize the Acropolis and the treasury until the men make peace, the old men with torches, the magistrate, the wool metaphor."
ORIGIN = {
    "maker": "the old ladies, they went up first and they shut the gate",
    "today": "they have been in there for a week",
    "needs": "two people who will sign it",
}
STONE, LADIES, MEN = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    N = 16                                                                    # they went in where the money was kept
    for n in range(N):
        a = math.radians(-90 + 360 * (n + 0.5) / N); c = P(math.cos(a) * 640, 0, math.sin(a) * 640); fr = math.sin(a) < -0.6
        for h in range(13):
            y = -440 + 76 * h; k = 9; R = 60 - 1.0 * h; [fill(w, c + UP * y + P(math.cos(q), 0, math.sin(q)) * R, P(math.cos(q), 0, math.sin(q)), UP, (39, 7, 73), W.BLUE if h in (0, 12) or (n % 2 and i % 3 == 0) else MEN if n % 4 == 0 else LADIES if n % 4 == 2 else STONE, "they shut the gates", 446, 1130) for i, q in enumerate([math.tau * z / k for z in range(k)])] if not (fr and abs(c[0]) < 200) else None
    for r, y, th in ((700, -510, 50), (760, -570, 50), (820, -630, 50)): k = round(math.tau * r / 92); [fill(w, P(math.cos(a) * r, y, math.sin(a) * r), P(math.cos(a), 0.5, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (74, th * 0.16, 88), W.BLUE if i % 6 == 0 else MEN if y == -570 and i % 2 else STONE, "the old ones went up the hill", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    for h in range(3): R = 700 - 6 * h; k = 48; [fill(w, P(math.cos(a) * R, 570 + 76 * h, math.sin(a) * R), P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / k * 0.94, 9, 72), (LADIES if i % 3 == 0 else W.BLUE if i % 3 == 1 else STONE) if h == 1 else STONE, "it was a big roof", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(R, 570 + 76 * h, 0)) < 1090]
    for x in range(-6, 7):
        for h in range(4): p = P(x * 84, 800 + 62 * h, -330 - 330 * 0 + 0 * h); fill(w, p, -Z, X, (60, 10, 80), W.BLUE if h == 3 - abs(x) // 2 else LADIES if (x + h) % 3 == 0 else STONE, "it was a big roof", 446, 1130) if h <= 3 - abs(x) // 2 and np.linalg.norm(p) < 1090 else None
    for n, x in enumerate((-400, -190, 190, 400)):                            # the old ladies had got buckets
        g = 1 if x > 0 else -1; z = -math.sqrt(max(0, 760 ** 2 - x * x)) + 130; p = P(x, -470, z - 60); man(w, p, UP, W.unit(P(g, 0, -0.35)), LADIES, 1.6, ((0.95, 1.9), (0.95, 1.9)), 0.3, hat=W.BLUE, part="the old ladies had got buckets"); b_ = p + P(g * 132, 300, -40)
        [fill(w, b_ + P(g * 40 * t, 34 - 60 * 0 + 30 * math.cos(q), 0) + P(0, 0, 40 * math.sin(q)), P(0, math.cos(q), math.sin(q)), X, (28, 11, 36), MEN if i % 2 else W.BLUE, "the old ladies had got buckets", 446, 1130) for t in (0, 1) for i, q in enumerate([math.tau * z_ / 8 for z_ in range(8)])]
        [fill(w, b_ + P(g * (84 + 34 * math.sqrt(m) + 0 * v), 20 - 62 * m, 24 * v), X, UP, (20, 12, 56), W.BLUE if (m + v) % 2 else STONE, "they tipped them on their heads", 446, 1130) for m in range(9) for v in (-1, 1) if np.linalg.norm(b_ + P(g * 170, 20 - 62 * m, 0)) < 1085]
    for n in range(4): p = P(-360 + 240 * n, -915, -550 - 40 * (n % 2)); man(w, p, UP, W.unit(P(0.1, 0.4, 1)), MEN, 1.35, ((1.1, 0.8), (1.2, 1.9)), 0.3, hat=W.BLUE, part="the old men came up with some logs"); tube(w, [p + P(-110, 170, 40), p + P(110, 190, 40)], [32, 30], STONE, "the old men came up with some logs", 8, 48, lambda t, k: W.BLUE if k == 0 else STONE)
    wl = P(0, -400, -560); [fill(w, P(-20 + 26 * math.sin(m * 0.9), -330 - 58 * m, -560 - 22 * m), P(0, 0.3, -1), P(0.4 * math.cos(m * 0.9), -1, 0), (24, 20, 56), LADIES if m % 3 else W.BLUE, "a tangle in your wool", 446, 1130) for m in range(6)]; [ball(P(-20, -720 + 0 * v, -680), 66, LADIES, "a tangle in your wool", 24, 13, lambda q: W.BLUE if abs(math.sin(6 * q[1] + 3 * q[0])) < 0.3 else LADIES) for v in (0,)]
    for n in range(9): a = math.radians(14 + 19 * n); c = P(math.cos(a) * 960, -900, math.sin(a) * 900); [ball(c + UP * (60 + 100 * m) + P(20 * math.sin(m * 2 + n), 0, 0), 60 - 8 * m, W.BLUE if m == 2 else MEN, "to smoke them out", 36, 13) for m in range(2 + n % 2) if np.linalg.norm(c + UP * (60 + 100 * m)) < 1030]
    for x in range(-12, 13): [fill(w, P(x * 88, -965, z * 88), UP, X, (83, 14, 83), W.BLUE if (x + z * 2) % 5 == 0 else MEN if (x + z) % 2 else STONE, "there had been a war on for twenty years", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -965, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the old ladies had got buckets", "they tipped them on their heads", "the old men came up with some logs", "a tangle in your wool", "they shut the gates")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "gate": eye([80, -440, -1680], [0, -440, 0], 66),
    "buckets": eye([-620, -120, -1480], [-120, -260, 0], 70),
    "roof": eye([760, 780, -1060], [0, 60, 0], 82),
}
PARTS = {"nucleus": "Windings", "membrane": "Knitting", "cytoplasm": ("Key", "even"), "sky": "Foothills"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Bee", "Mass", 3), ("Swift", "Space", 3))]
HIVES = []
