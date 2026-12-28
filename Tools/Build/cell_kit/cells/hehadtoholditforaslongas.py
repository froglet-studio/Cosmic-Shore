"""He is upside down and it is full of water.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadtoholditforaslongas"
SEED = 3268
NAME = "You Try and Hold Yours for as Long as He Does"
DESCRIPTION = "It was a box, and it was glass at the front, so that you could see. And they filled it up with water, right up to the top, with buckets. And they locked his feet into the lid, and then they picked up the lid, with him on it, and they turned him over and they put him in on his head. And they did up all of the padlocks. And he said, take a breath when I do. So everybody did, the whole theatre, thousands of them. And there was a man standing next to it with an axe, just in case. And they pulled the curtains, and the band played a song about the bottom of the sea. And after a minute everybody had breathed out. And it went on. And there were people standing on their seats. And the man with the axe picked it up. It was two minutes, and there was a lady who had fainted. And then he came out from the curtains and he was dripping wet, and he was smiling. And they looked at the box, and it was still full, and it was still locked. He never told anybody. He said that it was easy to get out. The hard bit was making it look hard."
SUBJECT = "Harry Houdini's Chinese Water Torture Cell, 1912: the escapologist hanging upside down by the ankles in stocks in a glass-fronted tank of water with padlocks and chains, the assistant with an axe, the curtained cabinet, the band and the packed theatre holding its breath"
ORIGIN = {
    "maker": "a man who did not like to be shut in",
    "today": "two minutes and eleven seconds",
    "needs": "a very good reason",
}
VELVET, WATER, BRASS = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for sx in (-1, 1):                                                       # it was glass at the front so that you could see
        for sz in (-1, 1):
            for m in range(25): fill(w, P(sx * 590, -820 + 66 * m, sz * 360), P(sx, 0, sz), UP, (52, 52, 63), W.BLUE if m % 6 == 0 else BRASS, "it was a box and it was glass at the front", 446, 1130) if np.linalg.norm(P(sx * 590, -820 + 66 * m, sz * 360)) < 1090 else None
    for y in (-850, 790):
        for g in (0, 1):
            Y = y + 44 * g * (1 if y > 0 else -1)
            for i in range(-9, 10): [fill(w, P(62 * i, Y, z), UP, X, (56, 40, 59), W.BLUE if i % 5 == 0 else BRASS, "it was a box and it was glass at the front", 446, 1130) for z in (-360, 360) if np.linalg.norm(P(62 * i, Y, z)) < 1104]
            for k in range(-5, 6): [fill(w, P(x, Y, 62 * k), UP, Z, (56, 40, 59), W.BLUE if k % 4 == 0 else BRASS, "it was a box and it was glass at the front", 446, 1130) for x in (-590, 590) if np.linalg.norm(P(x, Y, 62 * k)) < 1104]
    for m in range(-12, 13):                                                 # and they filled it up with water
        for k in range(-4, 5): [fill(w, P(sx * 560, 62 * m, 70 * k), X * sx, UP, (62, 14, 56), W.BLUE if (m * 2 + k) % 7 == 0 else WATER, "they filled it up with water", 446, 1130) for sx in (-1, 1) if (m + k) % 2 == 0]
        for i in range(-7, 8): fill(w, P(72 * i, 62 * m, 420), Z, UP, (64, 15, 56), W.BLUE if (m * 2 + i) % 7 == 0 else WATER, "they filled it up with water", 446, 1130) if (m + i) % 2 == 0 and abs(m) < 12 else None
    for i in range(-7, 8):
        for k in range(-4, 5): p = P(72 * i, -790, 72 * k); fill(w, p, UP, X, (68, 18, 68), W.BLUE if (i + k) % 4 == 0 else WATER, "they filled it up with water", 446, 1130); q = P(72 * i, 740 + 13 * math.sin(i + k), 72 * k); fill(w, q, UP + X * 0.2 * math.cos(i + k), X, (68, 15, 68), W.BLUE if (i + k) % 3 == 0 else WATER, "they filled it up with water", 446, 1130) if abs(i) > 2 and np.linalg.norm(q) < 1100 else None
    for q in W.fibonacci(330):                                               # he is upside down and it is full of water
        if q[2] < -0.42 and math.hypot(q[0] / 0.86, q[1] / 0.86) < 1: continue
        if abs(q[1]) > 0.93: continue
        fill(w, q * P(470, 480, 450), q, UP - q * q[1], (68, 24, 68), W.BLUE if q[1] > 0.80 or abs(q[0]) < 0.05 else VELVET, "he is upside down", 446, 1130)
    for e in (-1, 1):                                                        # they locked his feet into the lid
        tube(w, [P(e * 150, 470, 0), P(e * 140, 600, -20), P(e * 100, 730, 0)], [110, 84, 62], VELVET, "they locked his feet into the lid", 13, 50, lambda t, g: W.BLUE if g % 6 == 0 else VELVET); ball(P(e * 96, 880, -30), (54, 40, 92), W.BLUE, "they locked his feet into the lid", 32, 14)
        ar = [P(e * 440, -200, -60), P(e * 500, -440, -200), P(e * 330, -560, -330), P(e * 70, -500, -430)]; tube(w, ar, [84, 72, 60, 44], VELVET, "he is upside down", 12, 46, lambda t, g: W.BLUE if t > 0.80 else VELVET)      # hands chained
        for i in range(9): a = math.tau * i / 9; fill(w, P(e * 70 + e * 56 * math.cos(a), -500 + 56 * math.sin(a), -470), -Z, P(-math.sin(a), math.cos(a), 0), (16, 20, 38), BRASS, "they did up all of the padlocks", 446, 1130)
    for i in range(6): fill(w, P(-60 + 24 * i, -590 - 9 * (2.5 - abs(i - 2.5)), -470), -Z if i % 2 else UP, X, (24, 14, 24), BRASS, "they did up all of the padlocks", 446, 1130)
    for i in range(-7, 8):                                                   # the lid
        for k in (-1, 0, 1): fill(w, P(66 * i, 800, 66 * k), UP, X, (62, 44, 62), BRASS if (i + k) % 3 else W.BLUE, "they locked his feet into the lid", 446, 1130) if abs(i) not in (1, 2) or k else None
    h = P(0, -620, -60)                                                      # he said take a breath when I do
    ball(h, (108, 130, 112), W.BLUE, "he said take a breath when I do", 42, 15, lambda q: VELVET if q[1] < -0.52 or (q[2] > 0.2 and q[1] < 0.3) else W.BLUE)
    for g in (-1, 1): [fill(w, h + P(42 * g + 17 * math.cos(b), -10 + 13 * math.sin(b), -112), -Z, P(-math.sin(b), math.cos(b), 0), (12, 16, 17), WATER, "he said take a breath when I do", 446, 1130) for b in [math.tau * j / 6 for j in range(6)]]; fill(w, h + P(42 * g, -46, -106), -Z, X, (14, 18, 46), VELVET, "he said take a breath when I do", 446, 1130)
    for i in range(9): b = math.tau * i / 9; fill(w, h + P(20 * math.cos(b), 56 + 13 * math.sin(b), -110), -Z, P(-math.sin(b), math.cos(b), 0), (13, 18, 15), BRASS, "he said take a breath when I do", 446, 1130)
    for i in range(24): a = 2.4 * i; t = (i * 0.618) % 1; ball(P(math.cos(a) * (490 - 10 * (i % 3)), -560 + 1200 * t, -260 + 110 * math.sin(a)), 15 + 11 * (i % 3), W.BLUE if i % 2 else WATER, "it went on and it went on", 14, 13)
    for (x, y) in ((-590, 420), (590, 420), (-590, -420), (590, -420)):      # padlocks
        c = P(x, y, -420); [fill(w, c + P(38 * i, -28 + 40 * m, 0), -Z, UP, (36, 34, 38), W.BLUE if (i, m) == (0, 0) else VELVET, "they did up all of the padlocks", 446, 1130) for i in (-1, 0, 1) for m in (0, 1)]; [fill(w, c + P(36 * math.cos(b), 44 + 44 * math.sin(b), 0), -Z, P(-math.sin(b), math.cos(b), 0), (15, 20, 26), W.BLUE, "they did up all of the padlocks", 446, 1130) for b in [math.pi * j / 6 for j in range(7)]]
    for e in (-1, 1):                                                        # and they pulled the curtains
        for i in range(7):
            for m in range(20): p = P(e * (700 + 52 * i), 740 - 76 * m, -60 + 44 * math.sin(1.7 * i) + 60 * (i % 2)); fill(w, p, -Z + X * 0.7 * math.cos(1.7 * i), UP, (50, 18, 73), W.BLUE if m == 0 or m == 19 else BRASS if m in (9, 10) and i < 5 else VELVET, "they pulled the curtains", 446, 1130) if np.linalg.norm(p) < 1104 else None
    ax = P(-420, -900, -560); f = W.unit(P(0.6, 0, 0.3)); man(w, ax, UP, W.unit(P(0.5, 0, 0.7)), WATER, 1.35, ((0.9, 1.4), (0.9, 1.4)), 0.12, hat=BRASS, part="there was a man standing next to it with an axe"); rod(ax + P(60, 180, -70), ax + P(150, 420, -90), 17, W.BLUE, "there was a man standing next to it with an axe", 42); [fill(w, ax + P(150 + 38 * i, 420 + 0 * i, -92), -Z, UP, (36, 18, 50 + 24 * i), BRASS if i < 2 else W.BLUE, "there was a man standing next to it with an axe", 446, 1130) for i in range(3)]
    for r in range(3):                                                       # there were people standing on their seats
        for n in range(9): x = -400 + 100 * n + 50 * (r % 2); c = P(x, -960 + 0 * r, -330 + 0 * r - 30); a = -math.pi / 2 + 0.17 * (n - 4); R = 330 + 90 * r; c = P(math.cos(a) * R, -1010 + 30 * r, math.sin(a) * R); ball(c + UP * 40, 30, W.BLUE if (n + r) % 3 == 0 else (VELVET, WATER, BRASS)[(n + r) % 3], "and there were people standing on their seats", 18, 13) if np.linalg.norm(c) < 1085 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said take a breath when I do", "they did up all of the padlocks", "there was a man standing next to it with an axe", "they locked his feet into the lid", "he is upside down", "limb", "it was a box and it was glass at the front", "it went on and it went on", "they filled it up with water", "they pulled the curtains", "and there were people standing on their seats")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "head": eye([-260, -640, -1240], [0, -420, 0], 82),
    "feet": eye([420, 900, -720], [0, 420, 0], 88),
    "axe": eye([-1010, -420, -780], [-200, -400, -100], 86),
}
PARTS = {"nucleus": "Padlocks", "membrane": "Compasses", "cytoplasm": ("Upsidedownday", "even"), "sky": "Aquarium"}
FLORA = [
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Haliclystus", "Space", 4), ("FanWorm", "Mass", 4), ("Centrocercus", "Charge", 4), ("Chimaera", "Time", 4), ("BoxJelly", "Charge", 4))]
HIVES = []
