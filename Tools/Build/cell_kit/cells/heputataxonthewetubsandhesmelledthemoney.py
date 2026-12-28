"""That will be a penny for the pot. Yes, that pot.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "heputataxonthewetubsandhesmelledthemoney"
SEED = 4160
NAME = "He Held It Under His Nose and He Said Does It Smell"
DESCRIPTION = "It is a street in Rome and there is a big pot on the corner, and the men go in it. And then somebody comes with a cart and takes it away, because they need it, for the washing. And they put the clothes in a tub and they put the wee in, and they get in and they stamp on it, and it comes out lovely and white. And there was an emperor and he had not got any money, because the one before had spent it all on a gold house. And he looked out of the window and he saw the pots. And he said, I will have a tax on that. And his boy said, dad, that is disgusting. And the emperor got a gold coin and he held it up to his nose, and he said, does that smell? And his boy said, no. And he said, well, it came from the pots. And they said it ever after, money does not smell. And they built the biggest place there is for watching things in, and it was partly out of that. And in Paris they had little green round ones to go in, and they called them after him, and he would have been cross, or he would have charged. And the washing men paid. And they sang, and they stamped. And everybody in the whole city was ever so clean, and nobody asked."
SUBJECT = "Vespasian urine tax, pecunia non olet, Roman fullers laundry, fullonica"
ORIGIN = {
    "maker": "the emperor's gold coin, smell it, go on",
    "today": "stamp, splash, tra la, stamp, clink, sniff",
    "needs": "a peg for the reader's nose",
}
ROMAN, POT, TOGA = W.TEAMS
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
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    # that is the emperor, that is his nose, he has got the coin up to it, and the core is the coin
    FY = -800; PE = "that is the emperor and he is having a sniff"
    h = P(560, 500, 60); ball(h, P(270, 290, 260), POT, PE, 74, 15); [fill(w, P(330 - 30 * g, 480 - 34 * g, -30), W.unit(P(-1, 0.4, 0)), UP, (96 - 6 * g, 80, 62), POT if g < 2 else W.BLUE, PE, 446, 1130) for g in range(3) if np.linalg.norm(P(330 - 30 * g, 480 - 34 * g, -30)) > 512]
    [fill(w, h + P(-190, 64, -190 + 0 * g) + P(20 * g, 0, 0), W.unit(P(-0.7, 0.1, -0.7)), UP, (92 - 34 * g, 18, 50), W.BLUE if g == 0 else TOGA, PE, 446, 1130) for g in range(1)]; fill(w, h + P(-206, 62, -214), W.unit(P(-0.7, 0.1, -0.7)), UP, (36, 18, 40), TOGA, PE, 446, 1130); [fill(w, h + P(-180 - 6 * g, -150, -160 + 60 * g), W.unit(P(-0.8, -0.2, -0.4)), Z, (30, 20, 56), TOGA, PE, 446, 1130) for g in range(3)]
    for i in range(20): b = math.tau * i / 20; q = h + P(math.cos(b) * 292, 140 + 40 * math.sin(b * 0.5), math.sin(b) * 284); [fill(w, q + UP * 40 * e, W.unit(P(math.cos(b), 0.3, math.sin(b))), W.unit(P(-math.sin(b) * 0.7, 0.8 * e, math.cos(b) * 0.7)), (34, 13, 84), TOGA if i % 2 else W.BLUE, "and that is his crown and it is leaves", 446, 1130) for e in (-1, 1) if np.linalg.norm(q + UP * 40 * e) < 1094]
    tube(w, [P(720, -520, 160), P(720, -300, 130), P(700, -60, 110), P(640, 120, 90)], [250, 260, 250, 190], TOGA, PE, 15, 92, lambda t, k: W.BLUE if k % 5 == 0 else TOGA, th=14)
    tube(w, [P(560, -160, -210), P(330, -420, -340), P(60, -520, -330), P(-170, -500, -230)], [90, 82, 70, 56], POT, "that is his hand and he is holding up the coin", 9, 84, lambda t, k: W.BLUE if t < 0.12 else POT, th=13); [tube(w, [P(-190 - 0 * j, -500, -210 + 60 * j), P(-400, -430 + 10 * j, -190 + 110 * j), P(-490, -240 + 20 * j, -130 + 110 * j)], [32, 30, 24], POT, "that is his hand and he is holding up the coin", 5, 60, lambda t, k: W.BLUE if t > 0.9 else POT, th=12) for j in range(3)]
    # those are the pots, that is the cart, those are the washing men, they are in the tubs up to their knees
    PP = "those are the pots and you can guess"
    for i in range(7):
        a = math.radians((176, 200, 222, 246, 150, 122, 96)[i]); c = P(math.cos(a) * 790, FY + 14, math.sin(a) * 790); [fill(w, c + UP * (44 + 62 * g) + P(math.cos(b), 0, math.sin(b)) * R, W.unit(P(math.cos(b), 0.3 if g > 2 else -0.2, math.sin(b))), UP, (math.tau * R / 9 * 0.88, 13, 58), W.BLUE if (n + g) % 6 == 0 else ROMAN if i % 2 else POT, PP, 446, 1130) for (g, R) in enumerate((58, 84, 90, 70, 46)) for n in range(9) for b in [math.tau * n / 9]]
    PW = "and those are the washing men and they are singing"
    for (x, z) in ((-280, -700), (20, -780), (320, -690), (-480, -440), (600, -470)):
        c = P(x, FY + 14, z); [fill(w, c + UP * 46 + P(math.cos(b), 0, math.sin(b)) * 112, P(math.cos(b), 0, math.sin(b)), UP, (66, 14, 82), W.BLUE if n % 3 == 0 else ROMAN, PW, 446, 1130) for n in range(10) for b in [math.tau * n / 10]]; f = W.unit(P(-0.2, 0, -1)); man(w, c + UP * 14, UP, f, TOGA if x % 200 else ROMAN, 1.5, ((0.5, 2.4), (0.5, 2.4)), 0.4, part=PW); hd(c + UP * 308, 43, f, W.BLUE, ROMAN, PW, False)
    for i in range(24): x = -760 + 66 * i; y = 260 - 0.00022 * (x + 0) ** 2 - 0; q = P(x, y - 420, 640); fill(w, q + UP * 0, W.unit(P(0.1 * math.sin(i), 0.1, -1)), UP, (62, 12, 120), W.BLUE if i % 3 else ROMAN, "and that is the washing and it has come up lovely", 446, 1130) if 510 < np.linalg.norm(q) < 1080 else None

    floors.lay(w, "scales", FY - 6, "that is the street in Rome", TOGA, ROMAN)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and those are the washing men and they are singing", "and that is his crown and it is leaves", "that is his hand and he is holding up the coin")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "sniff": eye([-160, 160, -1950], [60, 40, 0], 92),
    "washing": eye([-60, -250, -1950], [0, -620, -720], 54),
    "nose": eye([-900, 600, -1500], [420, 460, 0], 46),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Signals", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WeaverBird", "Charge", 4), ("Dryocopus", "Space", 4), ("Corgi", "Mass", 4), ("Poodle", "Time", 4), ("Dachshund", "Mass", 4))]
HIVES = []
