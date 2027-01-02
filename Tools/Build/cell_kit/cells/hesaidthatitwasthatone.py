"""It is a cave and it is all candles.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesaidthatitwasthatone"
SEED = 3359
NAME = "Do Not Breathe on That One"
DESCRIPTION = "A man had thirteen children, and he had run out of people to be the godfather. So he went and he stood on the road. And somebody came along who was very thin, and he said, I will do it, I treat everybody the same. And when the boy was big he gave him a present, and it was a job. He said, you can be a doctor. If you can see me stood at their head, you can give them this, and they will be better. And if I am at the feet then they are mine, and do not try anything. And it went well and he got rich. And then it was a princess, and he was stood at the feet. And the doctor thought, he is my godfather, he will only be a bit cross. And he turned the bed round. And there was a hand on his arm and it was ever so cold. And he took him down under the ground, and there were thousands of them, and they were all lit, and some of them were tall and some were nearly gone. And every time that one went out another one came on. And he said, are they people. And he said, yes. And he said, show me mine, I bet it is a big one. And it was a little bit of wax in a puddle. And he said, put me a new one on, go on, please. And his godfather got a big new one down, and he reached over. And he was a bit clumsy."
SUBJECT = "Godfather Death, Brothers Grimm: the physician who tricks Death by turning the sick bed round, the underground cave of life candles, a hooded skeleton with a scythe, thirteenth child, king's daughter."
ORIGIN = {
    "maker": "somebody who treats everybody the same",
    "today": "it is lit",
    "needs": "not to be breathed on",
}
WAX, CLOAK, FLAME = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    def candle(c, R, L, lit, dom, part, drip=0):
        n = max(7, round(math.tau * R / 44)); k = max(1, round(L / 62))
        for h in range(k): [fill(w, c + UP * L * (h + 0.5) / k + P(math.cos(a), 0, math.sin(a)) * (R + (7 if h == k - 1 else 0)), P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / n * 0.92, 13, L / k * 0.93), W.BLUE if h == k - 1 or (i * 3 + h * 5) % 11 == drip else dom, part, 446, 1130) for i, a in enumerate([math.tau * z / n for z in range(n)])]
        fill(w, c + UP * (L - 8), UP, X, (R * 1.2, 11, R * 1.2), dom, part, 446, 1130)
        if lit: t = c + UP * (L + 20); [fill(w, t + UP * y + P(math.cos(b), 0, math.sin(b)) * r, P(math.cos(b), 0.2, math.sin(b)), UP, (r * 1.25 + 9, 12, 26), W.BLUE if y < 10 else FLAME, "they were all lit", 446, 1130) for y, r in ((0, 9), (26, 15), (52, 8)) for b in [math.tau * z / 4 for z in range(4)]]
    for h in range(8):                                                        # that is the big one
        R = 340 + (30 if h == 0 else 0) + 12 * math.sin(h * 1.7); y = -440 - 62 * h; k = round(math.tau * R / 66); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a), 0.3 if h == 0 else 0, math.sin(a)), UP, (math.tau * R / k * 0.93, 24, 58), W.BLUE if h == 0 else WAX, "a big new one", 446, 1130) for a in [math.tau * z / k for z in range(k)]]
    for i, L in enumerate((6, 3, 7, 4, 2, 5, 7, 3, 4, 6, 2)): a = math.tau * i / 11 + 0.3; e = P(math.cos(a), 0, math.sin(a)); [fill(w, e * 374 - UP * (430 + 48 * m), e, UP, (54 + (12 if m == L - 1 else 0), 26, 45), W.BLUE if m % 3 == 1 else WAX, "a big new one", 446, 1130) for m in range(L)]
    for i in range(16):                                                       # it was the flame, right round
        a = math.tau * i / 16; e = P(math.cos(a), 0, math.sin(a)); s = P(-e[2], 0, e[0]); hf = 0.34 if e[2] < -0.3 else 1.0; pts = [e * 420 - UP * 330, e * 530 - UP * 130, e * (570 if hf == 1 else 550) + s * 30 + UP * 60 * hf, e * 470 + s * 70 + UP * (420 * hf), e * 250 + s * 80 + UP * (700 * hf + 40), e * 50 + UP * 980]
        if hf < 1: pts = pts[:3]
        tube(w, pts, [40, 62, 60, 48, 34, 18][: len(pts)], FLAME, "it goes right up", 7, 52, lambda t, k, i=i: W.BLUE if (k + i) % 5 == 0 else FLAME)
    for n in range(74):                                                       # there were thousands of them
        a = n * W.GOLDEN; r = 470 + 480 * math.sqrt((n * 0.7549) % 1); e = P(math.cos(a), 0, math.sin(a)); y = -880 + 330 * max(0, (r - 600) / 350) * (1 if e[2] > -0.35 else 0.25); L = 70 + 380 * ((n * 0.5698) % 1) ** 1.7 * (1 if e[2] > -0.35 else 0.42); c = e * r + UP * y
        if (abs(c[0]) < 330 and c[2] < -430) or np.linalg.norm(c) > 1085 or np.linalg.norm(c + UP * (L + 80)) > 1100: continue
        candle(c, 27 + 17 * ((n * 0.618) % 1), L, n % 7 != 3, WAX if n % 3 else CLOAK, "some of them were tall and some were nearly gone", n % 11)
    c = P(-190, -905, -590); f = P(0.9, 0, -0.42); k0 = 2.0; man(w, c, UP, f, CLOAK, k0, ((0.7, 1.5), (1.3, 0.3)), 0.1, part="he treats everybody the same"); s = W.unit(np.cross(UP, f))      # he reached over, and he was a bit clumsy
    for h in range(9): R = 50 + 11 * h; k = round(math.tau * R / 38); [fill(w, c + UP * (322 - 38 * h) + P(math.cos(a) * R, 0, math.sin(a) * R), P(math.cos(a), 0.2, math.sin(a)), UP, (35, 13, 40), W.BLUE if h == 8 else CLOAK, "he treats everybody the same", 446, 1130) for a in [math.tau * z / k for z in range(k)]]
    hd = c + UP * 182 * k0; ball(hd + UP * 10 - W.unit(f) * 14, 80, CLOAK, "he treats everybody the same", 31, 13, None, lambda q: q @ W.unit(f) < 0.45); [fill(w, hd + W.unit(f) * 58 + s * g * 20 + UP * 8, W.unit(f), UP, (20, 13, 24), FLAME, "he treats everybody the same", 446, 1130) for g in (-1, 1)]
    c = P(200, -905, -590); man(w, c, UP, P(-1, 0, -0.2), WAX, 1.6, ((1.1, 0.7), (1.0, 0.5)), 0.2, part="show me mine"); candle(P(20, -905, -640), 34, 38, True, FLAME, "a little bit of wax in a puddle"); disc(P(20, -915, -640), UP, 92, WAX, "a little bit of wax in a puddle", 34, 11, lambda t: W.BLUE if t < 0.7 else WAX)
    for r in range(6): R = 420 + 88 * r; k = round(math.tau * R / 96); [fill(w, P(math.cos(a) * R, -935 + (330 * max(0, (R - 600) / 350) * (1 if math.sin(a) > -0.35 else 0.25) - 20 if R > 600 else 0), math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (82, 26, math.tau * R / k * 0.92), W.BLUE if (i + r) % 5 == 0 else CLOAK, "under the ground", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)])]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a little bit of wax in a puddle", "they were all lit", "limb", "he treats everybody the same", "show me mine", "a big new one")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "them": eye([-60, -520, -1500], [0, -720, 0], 58),
    "side": eye([1080, 60, -1040], [0, -260, 0], 84),
    "above": eye([-560, 620, -1160], [0, -240, 0], 84),
}
PARTS = {"nucleus": "Hearts", "membrane": "Stalactites", "cytoplasm": ("Bauble", "even"), "sky": "Well"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Mass", 2), ("Chelodina", "Charge", 4), ("Dytiscus", "Time", 4), ("Salamander", "Space", 4), ("Platypus", "Mass", 1))]
HIVES = []
