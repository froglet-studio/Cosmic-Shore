"""She is selling pots and there is a horse coming.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwashimthewholetime"
SEED = 3382
NAME = "She Said That His Chin Was Like a Beak"
DESCRIPTION = "They all stood in a row, all of the ones who wanted to marry her. And she went along the row. And one was too fat, and she said, he is a barrel. And one was too tall and one was too red. And there was one at the end and he was a king, and he was very nice really, and his chin was a bit crooked. And she laughed so much that she had to sit down. She said, he has got a chin like a thrush has got a beak. And everybody called him that afterwards. And her father was so cross that he said, you can have the next one who comes to the door. And it was a man with a fiddle and he had not got any shoes on. So off she went. And they went through a wood and it was lovely, and she said, whose is this. And he said, it is that king's. And it was the same with the field, and it was the same with the town. And she said, oh. And the house was so small that she thought it was for the pig. And she could not light the fire and she could not spin. So he got her some pots to sell, and she sat on the corner of the market with them all round her. And she was doing quite well. And a soldier came round the corner on a horse, and he was drunk, and he went straight through the middle. And there was not one left. And that was him. And the fiddle was him. And he told her at the wedding. And he said, and I am sorry about the pots. And his chin is still like that. She does not think that it is so bad, when you see it from the side."
SUBJECT = "King Thrushbeard, Brothers Grimm: the proud princess married to a beggar minstrel, crockery stall in the marketplace smashed by a drunken hussar who is the king with the crooked chin."
ORIGIN = {
    "maker": "a potter, and somebody with a fiddle",
    "today": "there is a horse coming",
    "needs": "one that is not broken",
}
POT, HORSE, GIRL = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    prof = [(-560, 300), (-480, 400), (-380, 490), (-260, 555), (-130, 590), (0, 600), (130, 580), (260, 530), (380, 440), (470, 360), (550, 350), (620, 410)]      # and he went straight through the middle
    for m, ((y0, r0), (y1, r1)) in enumerate(zip(prof, prof[1:])):
        R = (r0 + r1) / 2; k = max(14, round(math.tau * R / 88)); sl = (r1 - r0) / (y1 - y0)
        for i in range(k):
            a = math.tau * (i + 0.5 * (m % 2)) / k; e = P(math.cos(a), 0, math.sin(a)); p = e * R + UP * (y0 + y1) / 2; ang = (math.degrees(a) + 180) % 360 - 180; jag = 13 * math.sin(m * 2.4)
            if -125 + jag < ang < -62 + jag and 1 < m < 10: continue
            brk = max(0.0, 1 - abs(((ang - 48 + 180) % 360) - 180) / 58)
            q = p + (e * 330 + UP * 60 * math.sin(i * 2.1 + m)) * brk ** 1.2; nn = W.unit(e - UP * sl + (P(math.sin(i * 3 + m), math.cos(i * 2), math.sin(m * 3)) * 0.9 * brk))
            fill(w, q, nn, UP + e * sl, (math.tau * R / k * 0.95, 24, math.hypot(y1 - y0, r1 - r0) * 0.94), W.BLUE if m in (3, 7) else HORSE if m == 5 else POT, "straight through the middle", 446, 1130)
    for g in (1,): tube(w, [P(-430, 440, 60), P(-640, 480, 60), P(-760, 300, 60), P(-740, 90, 60), P(-600, -60, 60)], [50, 48, 46, 46, 50], POT, "straight through the middle", 10, 48, lambda t, k: W.BLUE if k % 4 == 0 else POT)
    hc = P(650, -500, -440); f = W.unit(P(-0.9, 0.34, -0.18)); u = W.unit(P(0.34, 0.95, 0)); beast(w, hc, u, f, HORSE, 2.15, legs=88, neck=(66, 80), ears=30, nose=46, tail=((-40, 14), (-84, -20)), trim=W.BLUE, part="there is a horse coming")      # and a soldier came round the corner
    s = np.cross(u, f); mc = hc + u * 270 + f * -10; man(w, mc, W.unit(u - f * 0.2), f, GIRL, 1.6, ((0.9, 0.5), (0.1, 1.4)), 0.4, part="that was him"); mh = mc + W.unit(u - f * 0.2) * 182 * 1.6; [fill(w, mh + W.unit(u - f * 0.2) * (46 + 34 * h) + (s * math.cos(a) + f * math.sin(a)) * 50, s * math.cos(a) + f * math.sin(a), u, (38, 14, 32), W.BLUE if h == 2 else POT, "that was him", 446, 1130) for h in range(4) for a in [math.tau * z / 8 for z in range(8)]]
    tube(w, [mh + f * 40 - u * 26, mh + f * 84 - u * 34, mh + f * 124 - u * 8, mh + f * 140 + u * 26], [26, 24, 17, 9], W.BLUE, "a chin like a beak", 7, 26); [fill(w, mc + W.unit(u - f * 0.2) * (110 + 28 * r) + f * 50, f, s, (15, 12, 84), W.BLUE, "that was him", 446, 1130) for r in range(4)]
    sw = mc + u * 330 - f * 10; 
    c = P(-400, -850, -480); sit(w, c + UP * 30, P(0.6, 0, -0.75), GIRL, 1.9, ((0.6, 1.4), (0.7, 1.3)), "she was doing quite well"); [fill(w, c + P(math.cos(a), 0, math.sin(a)) * (90 + 52 * m) + UP * (44 - 20 * m), P(math.cos(a), 1.2, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (54, 14, 58 + 16 * m), W.BLUE if m == 2 else GIRL, "she was doing quite well", 446, 1130) for m in range(3) for a in [math.tau * z / 12 for z in range(12)] if np.linalg.norm(c + P(math.cos(a), 0, math.sin(a)) * (90 + 52 * m)) < 1100]; hh = c + UP * (30 + 236); [fill(w, hh + UP * (46 + 14 * (i % 2)) + P(math.cos(a), 0, math.sin(a)) * 44, P(math.cos(a), 0, math.sin(a)), UP, (24, 12, 34 + 14 * (i % 2)), POT, "she was doing quite well", 446, 1130) for i, a in enumerate([math.tau * z / 10 for z in range(10)])]
    def jug(c, k, dm, tp, q):                                                 # so he got her some pots to sell
        ax = W.unit(tp); e1, e2 = W.tangent_pair(ax); pr = ((0, 30), (34, 52), (72, 58), (108, 40), (134, 34), (158, 46))
        for j, ((a0, r0), (a1, r1)) in enumerate(zip(pr, pr[1:])): R = (r0 + r1) / 2 * k; n = max(7, round(math.tau * R / 34)); [fill(w, c + ax * (a0 + a1) / 2 * k + (e1 * math.cos(a) + e2 * math.sin(a)) * R, e1 * math.cos(a) + e2 * math.sin(a), ax, (math.tau * R / n * 0.95, 12, 35 * k), W.BLUE if j == q else dm, "so he got her some pots to sell", 446, 1130) for a in [math.tau * z / n for z in range(n)]]
    for n in range(15):
        a = math.radians(140 + 118 * (n % 8) / 7); r = 640 + 210 * (n // 8); c = P(math.cos(a) * r, -915, math.sin(a) * r * 0.92)
        if np.linalg.norm(c) < 1075 and np.linalg.norm(c - P(-400, -850, -480)) > 230: jug(c, 1.1 + 0.35 * ((n * 0.618) % 1), (POT, GIRL, POT)[n % 3], UP, 1 + n % 4)
    for n in range(6): a = n * 1.1; jug(P(120 + 90 * n, -640 + 130 * math.sin(n * 2.1), -760 + 30 * n) if n < 3 else P(780, -260 + 230 * (n - 3), -330 + 180 * (n - 3)), 0.95, (POT, GIRL)[n % 2], P(math.sin(n * 2), 0.5, math.cos(n * 3)), 1 + n % 4)
    for i in range(70): a = math.radians(-62 + 120 * ((i * 0.618) % 1)); r = 700 + 300 * ((i * 0.7549) % 1); p = P(math.cos(a) * r, -760 + 900 * ((i * 0.5698) % 1), math.sin(a) * r); fill(w, p, P(math.cos(i * 2), math.sin(i), math.cos(i)), P(math.sin(i * 3), math.cos(i), 0.3), (52, 13, 44), W.BLUE if i % 4 == 0 else POT, "there was not one left", 446, 1130) if np.linalg.norm(p) < 1080 else None
    for x in range(-11, 12): [fill(w, P(x * 82 + 41 * (z % 2), -940, z * 82), UP, X, (77, 20, 77), W.BLUE if (x + 2 * z) % 5 == 0 else GIRL if (x + z) % 2 else HORSE, "on the corner of the market", 446, 1130) for z in range(-9, 10) if np.linalg.norm(P(x * 82 + 41, -940, z * 82)) < 1108]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a chin like a beak", "that was him", "there is a horse coming", "she was doing quite well", "limb", "so he got her some pots to sell", "there was not one left")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "market": eye([-80, -480, -1580], [0, -700, 0], 62),
    "horse": eye([820, 420, -1240], [160, -160, 0], 82),
    "side": eye([-1140, 260, -900], [0, -40, 0], 86),
}
PARTS = {"nucleus": "Crockery", "membrane": "Teapots", "cytoplasm": ("Sherd", "even"), "sky": "Steeples"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Lantern", "Charge", 3))]
HIVES = []
