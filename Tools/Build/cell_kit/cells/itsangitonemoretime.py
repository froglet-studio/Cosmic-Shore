"""It is a bird and it has got a millstone on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itsangitonemoretime"
SEED = 3393
NAME = "He Wore It Round His Neck Like a Collar"
DESCRIPTION = "There was a boy, and his mum was under the tree in the garden. And his dad got another wife, and she did not like him. And one day he was not there any more, and she said that he had gone to stay with his uncle. And his little sister knew that he had not. So she got her best scarf, and she got what there was of him, and she put it under the tree. And the tree moved about, like somebody clapping. And there was a mist, and there was a fire in the mist, and a bird came out of it, and it was the most beautiful bird that you ever saw. And it sang. And it sang on top of the man who does gold, and he ran out with one slipper on. And he said, sing that again. And it said, I do not do it twice for nothing. So he gave it a gold chain. And it sang on top of the shoe man, and it got some red shoes. And it went to the mill. And there were twenty men there, cutting a stone, and they went click, clack. And it sang, and one of them stopped, and two of them stopped, and then they all did. And they said, again. And it said, give me the stone then. And they all got hold of it, and they said, heave. And the bird put its head through the hole. And it flew home, with a chain in this foot and the shoes in that foot. And his dad went out, and he got the chain. And his sister went out, and she got the shoes. And she went out as well. And then they all went in and had their dinner, and there were three of them, and he was one."
SUBJECT = "The Juniper Tree, Von dem Machandelboom, Grimm fairy tale: the murdered boy becomes a singing bird, gold chain from the goldsmith, red shoes, the millstone dropped on the stepmother, Marlene."
ORIGIN = {
    "maker": "twenty men, and they all said heave",
    "today": "it is going home with it",
    "needs": "to be let in for dinner",
}
BIRD, MILL, RED = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    c0 = P(0, -10, 0); n0 = W.unit(P(0, 0.62, -0.78)); a0 = X; b0 = np.cross(n0, a0)                 # it put its head through the hole
    for r in range(4):
        R = 474 + 84 * r; k = round(math.tau * R / 88)
        for i in range(k):
            a = math.tau * (i + 0.5 * (r % 2)) / k; e = a0 * math.cos(a) + b0 * math.sin(a); d = np.cross(n0, e); fur = (int(a / math.tau * 60) + r) % 6 == 0
            for q in (-1, 1): fill(w, c0 + e * R + n0 * 64 * q, n0 * q, e, (math.tau * R / k * 0.96, 18, 81), W.BLUE if fur else MILL, "it wore it round its neck", 446, 1130)
    for R, k in ((432, 32), (772, 54)): [fill(w, c0 + (a0 * math.cos(a) + b0 * math.sin(a)) * R + n0 * 34 * q, (a0 * math.cos(a) + b0 * math.sin(a)) * (1 if R > 600 else -1), n0, (math.tau * R / k * 0.95, 18, 64), RED if R < 600 else W.BLUE if i % 5 == 0 else MILL, "it wore it round its neck", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) for q in (-1, 1)]
    nk = [P(0, 430, 60), P(0, 560, 0), P(0, 690, -100), P(0, 760, -190)]; tube(w, nk, [190, 160, 146, 130], BIRD, "it put its head through the hole", 16, 50, lambda t, k: RED if k % 3 == 1 else BIRD, 17)
    hd = P(0, 790, -230); ball(hd, (150, 138, 158), BIRD, "the most beautiful bird that you ever saw", 40, 15, lambda q: RED if q[1] > 0.55 and abs(q[0]) < 0.5 else W.BLUE if abs(q[1] - 0.02) < 0.12 else BIRD)
    for g in (-1, 1): e = hd + P(g * 96, 34, -112); disc(e, P(g * 0.55, 0.1, -1), 46, W.BLUE, "the most beautiful bird that you ever saw", 22, 13); disc(e + P(g * 10, 2, -18), P(g * 0.55, 0.1, -1), 22, MILL, "the most beautiful bird that you ever saw", 16, 12)
    for g in (-1, 1): [fill(w, hd + P(0, g * (30 - 8 * m) - 24 + (10 if g > 0 else -34) * m * 0.4, -168 - 40 * m), P(0, g, -0.35), P(0, -0.3 * g, -1), (66 - 15 * m, 16, 42), RED, "the most beautiful bird that you ever saw", 446, 1130) for m in range(4)]
    for m in range(5): t = (m - 2) * 0.30; [fill(w, hd + P(math.sin(t) * (150 + 46 * q), math.cos(t) * (140 + 44 * q), 40 + 34 * q), P(0, 0.2, -1), P(math.sin(t), math.cos(t), 0.4), (18 if q < 2 else 42, 14, 44), W.BLUE if q == 2 else RED, "the most beautiful bird that you ever saw", 446, 1130) for q in range(3) if np.linalg.norm(hd + P(math.sin(t) * (150 + 46 * q), math.cos(t) * (140 + 44 * q), 40 + 34 * q)) < 1100]
    for g in (-1, 1):                                                         # like somebody clapping
        for m in range(15):
            u = m / 14; rt = P(g * (210 + 420 * u), 480 - 40 * u - 190 * u * u, 30 + 60 * u); a = math.radians(74 - 92 * u); d = P(g * math.cos(a), math.sin(a) - 0.25, 0.1); d = W.unit(d); L = 520 - 90 * abs(u - 0.3)
            for q in range(9):
                p = rt + d * L * (q + 0.5) / 9
                if np.linalg.norm(p) > 1100: break
                fill(w, p, W.unit(P(0, 0.25, -1)), d, (46 - 2.6 * q + (6 if q in (3, 4) else 0), 17, L / 9 * 0.95), W.BLUE if q == 8 or (q + m) % 7 == 0 else RED if q in (0, 5) else BIRD, "like somebody clapping", 446, 1130)
        for q in range(11): t = q / 10; p = P(g * (190 + 470 * t), 490 - 30 * t - 190 * t * t, 60 + 60 * t); fill(w, p, W.unit(P(0, 0.5, -1)), P(g, 0.3 - 0.4 * t, 0), (86 - 30 * t, 34, 52), BIRD if q % 3 else W.BLUE, "like somebody clapping", 446, 1130)
    by = [P(0, -430, 170), P(0, -540, 150), P(0, -640, 110), P(0, -720, 60)]; tube(w, by, [330, 270, 180, 96], BIRD, "it had a chain in this foot and the shoes in that foot", 22, 60, lambda t, k: RED if k % 3 == 1 else BIRD, 18)
    for m in range(9): t = (m - 4) / 4; d = W.unit(P(0.62 * t, -0.8, 0.75)); [fill(w, P(60 * t, -560, 280) + d * (40 + 62 * q), W.unit(P(0, -0.75, -0.8)), d, (40 + 3 * q, 16, 59), W.BLUE if q == 5 else RED if (q + m) % 4 == 0 else BIRD, "it had a chain in this foot and the shoes in that foot", 446, 1130) for q in range(7) if np.linalg.norm(P(60 * t, -560, 280) + d * (40 + 62 * q)) < 1095]
    for g in (-1, 1):
        ft = P(g * 230, -690, -260); tube(w, [P(g * 120, -520, 40), P(g * 190, -600, -120), ft], [44, 26, 20], RED, "limb", 8, 38); [tube(w, [ft, ft + P(34 * z, -30, -56), ft + P(40 * z, -84, -66)], [15, 14, 8], RED, "limb", 6, 28) for z in (-1, 0, 1)]
    for i in range(20): a = math.tau * i / 20; fill(w, P(-230, -850, -310) + P(math.cos(a) * 74, math.sin(a) * 118, 20 * math.sin(2 * a)), P(0, 0, -1) if i % 2 else P(math.cos(a), math.sin(a), 0), P(-math.sin(a) * 74, math.cos(a) * 118, 0), (22, 20, 36), W.BLUE if i % 4 == 0 else MILL, "a gold chain", 446, 1130)
    for g in (-1, 1): c = P(230 + 66 * g, -860, -330 - 20 * g); ball(c + P(0, 0, -50), (42, 34, 74), RED, "some red shoes", 24, 12); [fill(w, c + P(math.cos(q) * 32, 34, 36 + math.sin(q) * 32), P(math.cos(q), 0, math.sin(q)), UP, (28, 13, 40), W.BLUE, "some red shoes", 446, 1130) for q in [math.tau * z / 7 for z in range(7)]]; rod(c + P(0, 30, -20), P(230, -770, -300), 12, W.BLUE, "some red shoes", 30)
    tr = P(-690, -900, -330)                                                  # his mum was under the tree in the garden
    tube(w, [tr + P(0, -40, 0), tr + P(16, 90, 0), tr + P(-10, 200, 10)], [46, 32, 24], RED, "his mum was under the tree in the garden", 8, 46, lambda t, k: W.BLUE if k == 2 else RED); ball(tr + P(0, 280, 10), (118, 150, 112), MILL, "his mum was under the tree in the garden", 44, 16, lambda q: W.BLUE if (q[1] * 5) % 1 < 0.2 else RED if (q[0] * 7 + q[2] * 5) % 2 < 0.3 else MILL)
    hs = P(660, -890, -300)
    for h in range(4): [fill(w, hs + P(sx * 116 if q % 2 == 0 else t, 30 + 56 * h, t if q % 2 == 0 else sx * 92), P(sx, 0, 0) if q % 2 == 0 else P(0, 0, sx), UP, (56, 16, 53), W.BLUE if (h + int(t)) % 4 == 0 else MILL, "they all went in and had their dinner", 446, 1130) for q in range(2) for sx in (-1, 1) for t in ((-60, 0, 60) if q == 0 else (-88, -30, 30, 88)) if not (q == 1 and sx < 0 and abs(t) < 40 and h < 3)]
    for g in (-1, 1): [fill(w, hs + P(g * (18 + 38 * m), 330 - 34 * m, -90 + 60 * z), P(g * 0.7, 0.75, 0), P(g, -0.85, 0), (56, 16, 48), W.BLUE if (m + z) % 4 == 0 else RED, "they all went in and had their dinner", 446, 1130) for m in range(4) for z in range(4)]
    for n, c in enumerate((P(500, -880, -560), P(390, -900, -590), P(-440, -900, -560))): man(w, c, UP, W.unit(P(-c[0], 0, -500)), (RED, MILL, RED)[n], (1.15, 0.8, 1.0)[n], ((1.2, 1.6), (1.2, 1.6)), 0.0, part="and they said heave")
    for i in range(170): a = i * W.GOLDEN; r = 880 * math.sqrt((i + 0.5) / 170); p = P(math.cos(a) * r, -950 + 14 * math.sin(i), math.sin(a) * r); fill(w, p, UP, P(math.cos(i), 0, math.sin(i)), (88, 14, 84), W.BLUE if i % 4 == 0 else MILL if i % 3 else RED, "in the garden", 446, 1130) if np.linalg.norm(p) < 1108 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the most beautiful bird that you ever saw", "some red shoes", "a gold chain", "it put its head through the hole", "it wore it round its neck", "limb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "head": eye([-760, 900, -1240], [0, 380, 0], 78),
    "feet": eye([240, -640, -1600], [0, -700, 0], 62),
    "side": eye([1180, 240, -700], [0, 0, 0], 90),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Baretrees", "cytoplasm": ("Feather", "streams"), "sky": "Quarterpast"}
FLORA = [
    {"species": "Strawberry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Grasshopper", "Time", 3), ("Paradisaea", "Mass", 4), ("Butterfly", "Space", 3), ("Cicada", "Charge", 5), ("Lampris", "Space", 4))]
HIVES = []
