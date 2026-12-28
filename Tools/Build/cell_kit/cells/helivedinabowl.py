"""He had done his needle and his bowl and now it was his go.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "helivedinabowl"
SEED = 3243
NAME = "He Went to the City in a Bowl"
DESCRIPTION = "They had wanted one for a long time and they had said, even if it is only a little one. And it was one inch. And he did not get any more. So when he was big, but he was not big, he said, I am going to be a soldier. And his mum gave him a needle for a sword, and a bit of straw to keep it in, and he had a rice bowl for a boat, and he rowed it with a chopstick. And it was a long way, and he got to a lord's house, and he shouted, and the lord nearly trod on him. And he looked after the lord's daughter. And there was a demon on the road, a great big one, and it wanted her, and it picked him up and it swallowed him. And he had still got his needle. So he went all round the inside of it, poking. And it spat him out and it ran off, and it left its hammer behind. And it was a magic one. And she hit the floor with it and she said, get big. And he did."
SUBJECT = "Issun-boshi, the one-inch boy: sailing to the capital in a rice bowl with a chopstick oar and a needle for a sword, swallowed by an oni, the lucky mallet and the lord's daughter; Japanese fairy tale"
ORIGIN = {
    "maker": "a demon that swallowed the wrong one",
    "today": "he is still poking",
    "needs": "to have thought about it first",
}
SILK, RIVER, ONI = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for i in range(340):                                                     # there was a demon on the road
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 340; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < -0.10 and math.hypot(q[0] / 0.86, (q[1] + 0.12) / 0.78) < 1: continue
        fill(w, q * P(540, 560, 520), q, UP - q * q[1], (74, 20, 76), W.BLUE if i % 12 == 0 else ONI, "it was a demon and it was a great big one", 446, 1130)
    for i in range(40):                                                      # a mouth
        a = math.tau * i / 40; v = P(math.cos(a), math.sin(a), 0); p = P(v[0] * 455, v[1] * 408 - 56, -300 - 40 * abs(v[1])); fill(w, p, v * 0.4 - Z, P(-v[1], v[0], 0), (66, 40, 66), W.BLUE if i % 8 == 0 else SILK, "it picked him up and it swallowed him", 446, 1130)
    for i in range(11):                                                      # with teeth in it
        x = 66 * (i - 5); big = i in (1, 9)
        for m in range(3 if big else 1): fill(w, P(x, 318 - 2.6 * (i - 5) ** 2 - 60 * m, -350 - 13 * m), -Z, UP, ((56 - 16 * m), 34, 62 if big else 70), W.BLUE, "it picked him up and it swallowed him", 446, 1130)
        for m in range(4 if big else 1): fill(w, P(x, -430 + 2.6 * (i - 5) ** 2 + 60 * m, -350 - 13 * m), -Z, UP, ((58 - 13 * m), 36, 62 if big else 66), W.BLUE, "it picked him up and it swallowed him", 446, 1130)
    for e in (-1, 1):                                                        # eyes
        c = P(e * 230, 560, -330); ball(c, (96, 82, 66), W.BLUE, "it was a demon and it was a great big one", 32, 14, lambda q: RIVER if math.hypot(q[0] - 0.25 * -e, q[1]) < 0.34 and q[2] < 0 else W.BLUE)
        for i in range(8): fill(w, c + P(e * (-110 + 34 * i), 84 + 13 * i + 14 * math.sin(i), -30), -Z, X + UP * e * 0.5, (46, 36, 40), SILK if i % 3 else ONI, "it was a demon and it was a great big one", 446, 1130)
        for m in range(8):                                                   # horns
            t = m / 7; p = P(e * (250 + 120 * math.sin(t * 2.2)), 700 + 330 * t, -110); r = 78 * (1 - t) + 13
            for i in range(8): a = math.tau * i / 8; v = P(math.cos(a), 0.2, math.sin(a)); fill(w, p + v * r, v, UP + X * e * 0.4 * math.cos(t * 2.2), (math.tau * r / 8 * 0.95, 14, 46), W.BLUE if m % 3 == 2 else RIVER, "it was a demon and it was a great big one", 446, 1130) if np.linalg.norm(p + v * r) < 1112 else None
        for i in range(4): a = math.tau * i / 9; fill(w, P(e * (40 + 20 * i), 390 - 8 * i * i, -480 + 13 * i), -Z, X, (44 - 6 * i, 40, 30), ONI if i < 3 else SILK, "it was a demon and it was a great big one", 446, 1130)
        for m in range(4): fill(w, P(e * (590 + 50 * m), 330 + 40 * m, 0), -Z, UP * 0.7 + X * e, (120 - 26 * m, 34, 62), W.BLUE if m == 3 else ONI, "it was a demon and it was a great big one", 446, 1130)
    for i in range(130):                                                     # hair like a hedge
        g = i * W.GOLDEN; y = 0.30 + 0.70 * (i + 0.5) / 130; r = math.sqrt(1 - y * y); q = P(math.cos(g) * r, y, math.sin(g) * r)
        if q[2] < -0.55 and q[1] < 0.8: continue
        for k in range(2): fill(w, q * P(575 + 60 * k, 600 + 60 * k, 555 + 60 * k), np.cross(q, X + Z * 0.3), q + P(0.4 * math.sin(3 * i), 0, 0.4 * math.cos(3 * i)), (52 - 18 * k, 18, 66), W.BLUE if k and i % 3 == 0 else SILK, "it was a demon and it was a great big one", 446, 1130)
    c = P(110, -400, -480); man(w, c + UP * 30, UP, W.unit(P(-0.55, 0, -0.6)), SILK, 1.45, ((0.5, 1.4), (0.6, 0.3)), 0.35, hat=RIVER, part="he went all the way round the inside of it poking")      # and he had still got his needle
    nd = c + P(-60, 250, -70); d = W.unit(P(-0.7, 0.75, 0)); rod(nd - d * 30, nd + d * 270, 17, W.BLUE, "he had still got his needle", 50)
    for i in range(7): a = math.tau * i / 7; fill(w, nd - d * 46 + (UP * d[0] * -1 + X * d[1]) * math.cos(a) * 24 + Z * math.sin(a) * 13 - d * 20 * math.sin(a), -Z, d * math.cos(a) + X * math.sin(a), (13, 13, 22), RIVER, "he had still got his needle", 446, 1130)
    bw = P(-460, -760, -540)                                                 # he had a rice bowl for a boat
    for m in range(5):
        r = 80 + 44 * m ** 0.8; n = round(math.tau * r / 50)
        for i in range(n): a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); fill(w, bw + v * r + UP * (-70 + 42 * m), v - UP * 0.4, UP + v * 0.4, (math.tau * r / n * 0.95, 16, 44), W.BLUE if m == 4 else SILK if (i // 2 + m) % 4 == 0 else RIVER, "he had a rice bowl for a boat", 446, 1130)
    for g in (-1, 1): rod(bw + P(60 * g, 130, -40), bw + P(260 * g - 50, -80, -150 + 260 * (g < 0)), 20, ONI, "he rowed it with a chopstick", 48, 4)
    ln = P(470, -790, -500); f = W.unit(P(-0.5, 0, -0.8)); h = sit(w, ln, f, SILK, 1.6, ((0.6, 0.8), (0.6, 0.6)), "the lord had got a daughter")      # the lord's daughter
    s = np.cross(UP, f)
    for i in range(7):
        for m in range(8): a = math.pi * (0.4 + 1.2 * i / 6); v = f * math.cos(a) + s * math.sin(a); fill(w, h + v * (44 + 10 * m) + UP * (36 - 34 * m), v, UP, (27 + 4 * m, 14, 33), W.BLUE if m == 7 else RIVER, "the lord had got a daughter", 446, 1130)
    for m in range(3):
        for i in range(13): a = math.tau * i / 13; r = 100 + 40 * m; fill(w, ln + P(math.cos(a) * r, -14 - 30 * m, math.sin(a) * r), UP + P(math.cos(a), 0, math.sin(a)) * 0.5, P(math.cos(a), -0.5, math.sin(a)), (math.tau * r / 13 * 0.95, 14, 46), W.BLUE if m == 2 else SILK if (i + m) % 3 else ONI, "the lord had got a daughter", 446, 1130)
    ml = P(720, -190, -470)                                                  # it left its hammer behind
    for m in range(5):
        r = 84 + 14 * (1 - abs(m - 2) / 2)
        for i in range(12): a = math.tau * i / 12; v = UP * math.cos(a) + Z * math.sin(a); fill(w, ml + X * 44 * (m - 2) + v * r, v, X, (math.tau * r / 12 * 0.94, 18, 42), W.BLUE if m in (1, 3) else SILK if i % 4 == 0 else ONI, "it left its hammer behind", 446, 1130)
    for e in (-1, 1):
        for g in range(6): a = math.tau * g / 6; fill(w, ml + X * e * 116 + (UP * math.cos(a) + Z * math.sin(a)) * 42, X * e, UP * math.cos(a) + Z * math.sin(a), (40, 14, 56), W.BLUE if g % 2 else SILK, "it left its hammer behind", 446, 1130)
    rod(ml - UP * 100, ml - UP * 330, 34, RIVER, "it left its hammer behind", 50, 3)
    for i in range(-15, 16):                                                 # and it was a long way
        for k in range(-15, 16):
            x, z = 64 * i, 64 * k; p = P(x, -870 + 22 * math.sin(0.016 * x + 0.5 * math.sin(0.01 * z)) , z)
            if np.linalg.norm(p) < 1112 and abs(x + 200 * math.sin(0.005 * z)) < 760: fill(w, p, UP - X * 0.35 * math.cos(0.016 * x), Z, (60, 16, 62), W.BLUE if (i * 2 + k) % 6 == 0 else RIVER, "it was a long way", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had still got his needle", "he went all the way round the inside of it poking", "he had a rice bowl for a boat", "he rowed it with a chopstick", "the lord had got a daughter", "it left its hammer behind", "limb", "it picked him up and it swallowed him", "it was a demon and it was a great big one", "it was a long way")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "boy": eye([-260, -260, -1290], [40, -260, -200], 74),
    "bowl": eye([-900, -400, -1060], [-200, -480, -200], 84),
    "mallet": eye([1060, 140, -760], [200, 0, -100], 92),
}
PARTS = {"nucleus": "Shears", "membrane": "Starbursts", "cytoplasm": ("Cherries", "even"), "sky": "Seamstress"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.3},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("AngelShark", "Time", 4), ("Murex", "Space", 4), ("Scallop", "Charge", 4), ("Trilobite", "Charge", 4), ("FeatherStar", "Mass", 4))]
HIVES = []
