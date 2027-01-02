"""It is a coat and it has got him in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ithadacatcollar"
SEED = 3341
NAME = "He Slept with It on the Chair"
DESCRIPTION = "He copied things out. That was his job, and he liked it. He had some letters that he liked best and when he got to one he used to smile. And nobody spoke to him, except to put bits of paper on his head and say that it was snowing. And his coat was so old that you could see through it. And he went to a tailor with one eye, and he said, can you put a patch on it. And he held it up to the window, and he said, there is nothing to sew it to. You want a new one. And it was eighty roubles. And he had not got eighty roubles. So he stopped having tea in the evening. And he did not light the candle. And he walked on his toes to save his shoes. And it was six months, and he was hungry, and he was so happy. He thought about it all day long. It was as if he had got married. And they went and they chose the cloth. And it had a collar, and it was cat, but if you were a long way off it was marten. And he wore it once. And there was a party for it at work. And he came home across a big square in the dark, and two men with moustaches said, that is my coat. And he went to see an important person, and he shouted at him. And he got ill. And after that there was a ghost on the bridge. And it had everybody's coats off them. And it had the important one's."
SUBJECT = "The Overcoat by Gogol: Akaky Akakievich the poor copying clerk of Saint Petersburg saves for a new overcoat with a cat-fur collar, is robbed of it, and comes back as a ghost pulling coats off people"
ORIGIN = {
    "maker": "a tailor with one eye, for eighty roubles",
    "today": "he has only worn it once",
    "needs": "to be left alone with it",
}
COAT, FUR, CITY = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    def coat(y): return 470 + 0.30 * max(0, 180 - y) + 34 * math.sin(max(0, -y) * 0.006)      # it was as if he had got married
    for h in range(-11, 6):
        y = h * 74; R = coat(y) if y > -60 else coat(y) + 30; R = min(R, 760)
        k = round(math.tau * R / 84)
        for i in range(k):
            a = math.tau * (i + 0.5 * (h % 2)) / k; a = (a + math.pi) % math.tau - math.pi; op = 0.50 if y > 60 else 0.50 - 0.0006 * (60 - y) if y > -420 else 0.30
            if abs(a) < op: continue
            rr = R * (1 + 0.04 * math.cos(8 * a) * (y < -200)); p = P(math.sin(a) * rr, y, -math.cos(a) * rr * 0.92)
            if 460 < np.linalg.norm(p) < 1105: fill(w, p, P(math.sin(a), 0.25, -math.cos(a)), UP + P(math.sin(a), 0, -math.cos(a)) * -0.3, (math.tau * R / k * 0.94, 22, 70), W.BLUE if (i + 3 * h) % 13 == 0 else COAT, "it is a coat", 446, 1130)
    for g in (-1, 1):
        for m in range(13):                                                   # the lapels go back
            y = 330 - 68 * m; a = g * (0.50 if y > 60 else 0.50 - 0.0006 * (60 - y)); R = coat(y) + 52; wd = 3 if m < 6 else 1
            for q in range(wd): aa = a + g * 0.13 * q; fill(w, P(math.sin(aa) * R, y - 16 * q, -math.cos(aa) * R * 0.92), P(math.sin(aa), 0.2, -math.cos(aa)), UP + X * g * 0.2, (62, 20, 64), FUR if wd == 3 and q == 1 else W.BLUE if q == 0 else COAT, "he chose the cloth", 446, 1130)
        for m in range(4): p = P(math.sin(g * 0.30) * 700, -190 - 130 * m, -math.cos(0.30) * 640) if False else P(g * (250 - 10 * m), -200 - 130 * m, -560 - 24 * m); disc(p, -Z, 36, FUR, "he chose the cloth", 22, 20, lambda t: W.BLUE if t < 0.3 else FUR)
        tube(w, [P(g * 460, 250, 0), P(g * 660, 130, -60), P(g * 830, -90, -150), P(g * 850, -330, -260)], [150, 136, 122, 118], COAT, "it is a coat", 16, 58, lambda t, k: W.BLUE if k % 6 == 5 else COAT)
        hn = P(g * 850, -380, -285); k = 15; [fill(w, hn + P(math.cos(b) * 134, 0, math.sin(b) * 134), P(math.cos(b), -0.2, math.sin(b)), UP, (54, 40, 74), FUR if i % 4 else W.BLUE, "it had got a collar and it was cat", 446, 1130) for i, b in enumerate([math.tau * z / k for z in range(k)])]
    for i in range(360):                                                      # it had got a collar and it was cat
        a = math.radians(-152 + 304 * ((i * 0.618) % 1)); b = math.tau * ((i * 0.7549) % 1); v = P(math.sin(a), 0, -math.cos(a)); c = v * 500 + UP * (440 - 70 * math.cos(a) * 1.0) ; q = v * math.cos(b) + UP * math.sin(b)
        fill(w, c + q * 104, q, UP * 0.8 + v * 0.5 + np.cross(UP, v) * 0.5 * math.sin(i), (32, 24, 62), W.BLUE if i % 6 == 0 else FUR, "it had got a collar and it was cat", 446, 1130) if np.linalg.norm(c + q * 104) > 456 else None
    n = 0
    for i in range(25):                                                       # he came home across a big square in the dark
        a = math.radians(-20 + 220 * i / 24); R = 960; hgt = 3 + (i * 7) % 4; c = P(math.cos(a) * R, -620, math.sin(a) * R * 0.88); f = P(-math.cos(a), 0, -math.sin(a))
        for y in range(hgt): p = c + UP * 72 * y; fill(w, p, f, UP, (92, 40, 68), CITY, "he came home across a big square", 446, 1130) if np.linalg.norm(p) < 1100 else None; [fill(w, p + f * 28 + np.cross(UP, f) * g * 22, f, UP, (22, 12, 36), W.BLUE if (i * y + g) % 3 else FUR, "he came home across a big square", 446, 1130) for g in (-1, 1) if np.linalg.norm(p) < 1100]
        p = c + UP * (72 * hgt - 6); fill(w, p, UP + f * 0.7, np.cross(UP, f), (70, 20, 96), CITY if i % 3 else W.BLUE, "he came home across a big square", 446, 1130) if np.linalg.norm(p) < 1100 else None
    for x, z, dom, kk, ff, st in ((-20, -640, W.BLUE, 1.15, P(0.2, 0, -1), 0.5), (-400, -690, CITY, 1.75, P(0.9, 0, -0.1), 0.6), (420, -650, CITY, 1.75, P(-0.9, 0, -0.1), 0.6)):
        c = P(x, -840, z); c = c * min(1, 1090 / np.linalg.norm(c)); man(w, c, UP, ff, FUR if dom is W.BLUE else dom, kk, ((1.4, 1.2), (1.4, 0.9)) if kk > 1.5 else ((0.3, 1.8), (0.3, 1.9)), st, part="that is my coat"); [fill(w, c + UP * 172 * kk + W.unit(ff) * 34 * kk + np.cross(UP, W.unit(ff)) * g * 24 * kk, ff, np.cross(UP, W.unit(ff)) * g + UP * 0.5, (14 * kk, 13, 34 * kk), COAT, "two men with moustaches", 446, 1130) for g in (-1, 1)] if kk > 1.5 else None
    for i in range(130): a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 130); p = P(math.cos(a) * r, -900, math.sin(a) * r * 0.85); fill(w, p, UP, X, (84, 20, 84), W.BLUE if i % 3 == 0 else CITY, "he came home across a big square", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "that is my coat", "two men with moustaches", "he chose the cloth", "limb", "it had got a collar and it was cat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([60, -540, -1440], [0, -640, 0], 64),
    "collar": eye([-640, 640, -1200], [0, 200, 0], 76),
    "sleeve": eye([1080, -40, -1060], [360, -120, 0], 84),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Gaslights", "cytoplasm": ("Quill", "even"), "sky": "Inorderoftail"}
FLORA = [
    {"species": "Frond", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.6},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Peacock", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lampris", "Time", 4), ("Spoonbill", "Space", 5), ("ViolinBeetle", "Mass", 4), ("Butterfly", "Time", 3), ("Macaw", "Time", 3))]
HIVES = []
