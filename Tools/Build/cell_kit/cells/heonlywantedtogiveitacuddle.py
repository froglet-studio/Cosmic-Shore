"""It is the moon and he wants to give it a cuddle.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "heonlywantedtogiveitacuddle"
SEED = 3464
NAME = "He Leaned Out to Get the Moon and He Nearly Had It"
DESCRIPTION = "He wrote poems, and he was the best one that there has ever been. And he did it better when he had had a drink. And the emperor sent for him, and he could not come, he was asleep in the wine shop. And they got him there in the end, and they put some water on his face, and he did it in one go. And he made the most important man in the palace take his boots off for him. So he did not last very long there. And he went off, and he went up and down the rivers. And he had this one about how he was drinking by himself, so he asked the moon to have one, and there was him and the moon and his shadow, and that made three. And one night he was out in a little boat. And it was very still, and he had had a few. And he looked over the side and there it was. And it was right there in the water, and it was huge. And it looked cold. So he leaned out, and he put his arms round it. And that is all anybody knows about it. And some people say that he went off on a whale. And the moon was still up there when they looked, and it was in the river as well."
SUBJECT = "Li Bai, Tang dynasty poet, who is said to have drowned reaching from his boat to embrace the reflection of the moon in the Yangtze at Caishiji: Drinking Alone by Moonlight, Gao Lishi's boots."
ORIGIN = {
    "maker": "nobody knows, but he had asked it for a drink",
    "today": "he has very nearly got it",
    "needs": "somebody to sit on the other side of the boat",
}
MOON, POET, WATER = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    rows(P(0, 0, 0), (500, 480, 500), 74, 15, "it was right there in the water", lambda q, m, i: W.BLUE if min(np.linalg.norm(q - W.unit(P(*c))) - r for c, r in (((-0.6, -0.5, -0.6), 0.24), ((0.5, -0.7, -0.5), 0.3), ((0.1, -0.95, 0.2), 0.26), ((0.9, -0.3, 0.3), 0.25), ((-0.8, -0.4, 0.5), 0.3))) < 0 else MOON, lambda q: q[1] < -0.12 and not (q[2] < 0 and q[1] > -0.42 - 0.0 and abs(q[0]) < 0.72))
    for r in range(6):                                                        # it was very still
        R = 540 + 72 * r; k = round(math.tau * R / 96)
        for i in range(k):
            a = math.tau * (i + 0.5 * (r % 2)) / k; p = P(math.cos(a) * R, -50 + 14 * math.cos(r * 1.9) + 0.42 * min(0, math.sin(a) * R), math.sin(a) * R)
            if (abs(p[0]) < 330 and p[2] > 420) or (i * 3 + r) % 7 == 0: continue
            fill(w, p, P(0.25 * math.cos(a) * math.sin(r * 1.9), 1, (-0.42 if p[2] < 0 else 0) + 0.25 * math.sin(a) * math.sin(r * 1.9)), P(-math.sin(a), 0, math.cos(a)), (56, 14, 88), MOON if abs(math.atan2(p[0], -p[2])) < 0.2 and r % 2 == 0 else W.BLUE if r % 3 == 1 and i % 2 else WATER, "it was very still", 446, 1130)
    hd = P(0, 610, 210); rows(hd, (150, 160, 145), 42, 14, "he had had a few", lambda q, m, i: W.BLUE if q[1] > 0.62 else POET if q[2] > -0.1 or q[1] > 0.3 else W.BLUE if (m + i) % 5 == 0 else POET)      # he leaned out
    [ball(hd + P(56 * g, 20, -146), (20, 9, 16), MOON, "he had had a few", 11, 11) for g in (-1, 1)]; [fill(w, hd + P(math.cos(q) * 60, -46 + math.sin(q) * 40, -148), -Z, P(-math.sin(q), math.cos(q), 0), (15, 14, 28), MOON, "he had had a few", 446, 1130) for q in [math.radians(200 + 20 * z) for z in range(8)]]; ball(hd + P(0, 186, 20), 52, POET, "he had had a few", 27, 13); rod(hd + P(-96, 176, 20), hd + P(96, 200, 20), 14, MOON, "he had had a few"); [fill(w, hd + P(20 * v, -180 - 0 * v - 46 * m, -120 - 0 * m), -Z, UP, (18, 13, 48), W.BLUE, "he had had a few", 446, 1130) for v in (-1, 0, 1) for m in range(1) if np.linalg.norm(hd + P(0, -180, -120)) > 440]
    for g in (-1, 1):                                                         # and he put his arms round it
        tube(w, [P(210 * g, 500, 330), P(430 * g, 380, 190), P(590 * g, 150, -40), P(560 * g, -10, -290)], [120, 128, 136, 150], POET, "he put his arms round it", 17, 62, lambda t, k: W.BLUE if t > 0.86 else MOON if k % 6 == 0 and int(t * 12) % 2 else POET); tube(w, [P(545 * g, -10, -310), P(420 * g, -80, -440), P(300 * g, -120, -510)], [52, 50, 46], POET, "he put his arms round it", 9, 44); [tube(w, [P(300 * g, -120 + 34 * v, -512), P(200 * g, -128 + 44 * v, -520), P(130 * g, -140 + 48 * v, -500)], [19, 17, 11], W.BLUE if v == 1 else POET, "he put his arms round it", 6, 36) for v in (-1, 0, 1, 2)]
    for x in range(-6, 7):                                                    # a little boat
        for m in range(5):
            y = 120 + 62 * m + 0.00062 * (x * 82) ** 2; z = 520 + 26 * m; [fill(w, P(x * 82, y, z + 0 * g), P(0, -0.35, -1), X, (54, 20, 78), W.BLUE if m == 4 else WATER if (x + m) % 6 == 0 else POET, "he was out in a little boat", 446, 1130) for g in (0,) if np.linalg.norm(P(x * 82, y, z)) < 1085]; y2 = 120 + 62 * m + 0.00062 * (x * 82) ** 2; fill(w, P(x * 82, y2, 860 - 26 * (4 - m) - 60 * (abs(x) > 4)), P(0, -0.35, 1), X, (54, 20, 78), W.BLUE if m == 4 else POET, "he was out in a little boat", 446, 1130) if np.linalg.norm(P(x * 82, y2, 860)) < 1085 else None
    jr = P(390, 540, 600); ball(jr, (72, 86, 72), WATER, "he had one that was about a drink", 34, 13); tube(w, [jr + UP * 80, jr + UP * 130], [36, 48], W.BLUE, "he had one that was about a drink", 8, 30)
    c = P(-640, 740, 160); disc(c, P(0.4, -0.3, -1), 170, MOON, "the moon was still up there when they looked", 46, 15, lambda t: W.BLUE if 0.3 < t < 0.5 else MOON)
    for g in (-1, 1): [fill(w, P(700 + g * (30 + 58 * m), -20 + 130 + 44 * m - 12 * m * m, -420), P(0, 0.4, -1), P(g, 0.6 - 0.3 * m, 0), (92 - 16 * m, 20, 66), W.BLUE if m == 3 else WATER, "some people say that he went off on a whale", 446, 1130) for m in range(4)]
    tube(w, [P(700, -30, -420), P(700, 60, -420), P(700, 130, -420)], [70, 50, 34], WATER, "some people say that he went off on a whale", 9, 46)
    for n in range(26): a = n * W.GOLDEN; r = 560 + 420 * ((n * 0.7549) % 1); p = P(math.cos(a) * r, -330 - 380 * ((n * 0.5698) % 1), math.sin(a) * r); (tube(w, [p, p + P(50, 8, 0), p + P(110, 0, 10), p + P(150, 0, 0)], [10, 27, 21, 6], WATER if n % 3 else MOON, "it looked cold down there", 6, 32, lambda t, k: W.BLUE if k == 0 else None or (WATER if True else 0)) if np.linalg.norm(p) < 1000 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put his arms round it", "he had had a few", "it was right there in the water", "the moon was still up there when they looked", "some people say that he went off on a whale")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hug": eye([0, 330, -1720], [0, 110, 0], 66),
    "boat": eye([-1150, 900, 1250], [0, 200, 0], 70),
    "under": eye([500, -780, -1240], [0, -60, 0], 78),
}
PARTS = {"nucleus": "Moon", "membrane": "Lilypads", "cytoplasm": ("Drop", "even"), "sky": "Sierra"}
FLORA = [
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GhostOrchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
    {"species": "BleedingHeart", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Orthocone", "Mass", 4), ("BarnOwl", "Time", 4), ("MoonMoth", "Charge", 4), ("Triops", "Space", 4), ("Firefish", "Time", 4))]
HIVES = []
