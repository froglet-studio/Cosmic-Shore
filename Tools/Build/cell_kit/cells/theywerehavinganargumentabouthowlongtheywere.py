"""The leaves. Not the stalks. Yes. RAW. Have you got a bib?
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "theywerehavinganargumentabouthowlongtheywere"
SEED = 4049
NAME = "He Said Mine Is Longer and If It Is Not I Will Eat It"
DESCRIPTION = "It is a nettle and it is as tall as a house, and there is a man and he is eating it. And there were two farmers in a pub, and they were arguing about who had got the longest nettles. And one of them said, mine is fifteen foot six, and if anybody has got a longer one then I will eat it. And somebody went and got his. And it was. And so he had to. And now they do it every summer. And there are lots of nettles, all cut the same, and they are two feet long, and you pull off the leaves and you eat them. And you have got an hour. And you must not be sick. And then they measure how many bare stalks you have got, and the record is as long as six buses, no, as three. And your tongue goes black. And you have to fold the leaf over so that it does not know. And you are allowed a drink. And a man from Belgium did it with his mouth all numb and they told him off."
SUBJECT = "World Nettle Eating Championship, Bottle Inn, Marshwood Dorset, Alex Williams, fifteen foot six nettle"
ORIGIN = {
    "maker": "another farmer, he has just gone home to get something",
    "today": "it is not so bad if you roll it up, look, ow",
    "needs": "a big drink, and a longer one than that",
}
NETTLE, FARMER, TABLE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # those are the nettles, they are the longest ones, they go right over the top of the core, and they have got teeth on the leaves
    PN = "it was fifteen foot six and he said it was the longest"; FY = -800
    def leaf(p, d, n_, L, C, part): s = W.unit(np.cross(n_, d)); [fill(w, p + d * L * (g + 0.5) / 4 + s * e * L * wd * 0.5 - n_ * 20 * (g / 3) ** 2, W.unit(n_ + s * e * 0.35), W.unit(d + s * e * 0.18), (L * wd * 0.84, 13, L / 4 * 0.86), W.BLUE if g == 0 else C, part, 446, 1130) for g, wd in enumerate((0.30, 0.42, 0.34, 0.18)) for e in (-1, 1)]; [fill(w, p + d * L * (g + 0.6) / 4 + s * e * (L * wd + 26), n_, W.unit(d * 0.5 + s * e), (22, 11, 40), C, part, 446, 1130) for g, wd in enumerate((0.36, 0.45, 0.36)) for e in (-1, 1)]
    for (s_, z0) in ((-1, -60), (1, 60)):
        pts = [P(s_ * 760, FY + 20, z0), P(s_ * 730, -300, z0), P(s_ * 680, 100, z0), P(s_ * 560, 460, z0), P(s_ * 330, 720, z0), P(s_ * 40, 830 + 50 * s_, z0)]; tube(w, pts, [44, 42, 38, 34, 28, 20], FARMER if s_ > 0 else NETTLE, PN, 6, 78, lambda t, k, s_=s_: W.BLUE if k % 6 == 0 else FARMER if s_ > 0 else NETTLE, th=13)
        for m in range(6):
            t = 0.75 + m * 0.68; i0 = min(4, int(t)); q = pts[i0] + (pts[i0 + 1] - pts[i0]) * (t - i0); ax = W.unit(pts[i0 + 1] - pts[i0]); sd = W.unit(np.cross(ax, Z)); L = 370 - 22 * m
            for e in (-1, 1):
                d = W.unit(sd * e + ax * 0.45 - Z * 0.15) if m % 2 == 0 else W.unit(Z * e + ax * 0.45 + W.unit(P(q[0], 0, 0)) * 0.5); n_ = -Z if m % 2 == 0 else W.unit(np.cross(d, ax)); n_ = W.unit(n_ - d * float(np.dot(n_, d))); LL = L * (0.55 if m % 2 == 0 and float(np.dot(d, q)) < 0 else 1); tip = q + d * (LL + 40)
                if 520 < np.linalg.norm(tip) < 1130 and tip[1] > FY + 60: leaf(q + d * 44, d, n_, LL, (FARMER if s_ > 0 else NETTLE), "do not touch it, they have got little hairs on")
    # that is the table, and they are all eating them, they have got green tongues, and there is a man with a tape
    PT_ = "they pull off the leaves and they eat them for a whole hour"
    for i in range(11): [fill(w, P((i - 5) * 82, FY + 150, -760 + 78 * j + 0.0002 * ((i - 5) * 82) ** 2 * 1), UP, X, (73, 15, 77), W.BLUE if (i + j) % 3 == 0 else TABLE, PT_, 446, 1130) for j in range(2)]
    [fill(w, P(x, FY + 34 + 74 * m, -720), -Z, UP, (30, 30, 69), TABLE, PT_, 446, 1130) for x in (-390, 0, 390) for m in range(2)]
    for i in range(5):
        c = P((i - 2) * 170, FY + 12, -600); f = P(0, 0, -1); C = (FARMER, TABLE, NETTLE)[i % 3]; man(w, c, UP, f, C, 1.6, ((0.7, 1.65), (0.6, 1.0)), 0.0, part=PT_); hd(c + UP * 314, 44, f, W.BLUE, (TABLE, FARMER, FARMER)[i % 3], PT_, i == 3); st = c + UP * 262 + f * 116 + P(28, 0, 0); [fill(w, st + P(0, 40 * g - 20, -8), f, UP, (13, 13, 36), NETTLE, PT_, 446, 1130) for g in range(3)]; [fill(w, st + P(e * 30, 40 * g, -14), W.unit(P(0, 0.5, -1)), W.unit(P(e, 0.5, 0)), (30, 9, 42), NETTLE, PT_, 446, 1130) for g in range(2) for e in (-1, 1)]
    for i in range(6): x = (i - 2.5) * 140; [fill(w, P(x + 13 * h, FY + 172 + 13 * (h % 2), -772), UP, W.unit(P(0.12 * h, 0, 1)), (10, 10, 62), W.BLUE if h % 2 else NETTLE, "those are the stalks and they measure them all at the end", 446, 1130) for h in range(-2, 3)]
    PF = "he said if yours is longer than mine I will eat it"; c = P(-690, FY + 12, -520); f = W.unit(P(0.4, 0, -0.9)); man(w, c, UP, f, FARMER, 1.8, ((0.4, 2.0), (0.3, 0.9)), 0.1, part=PF) if np.linalg.norm(c) < 1165 else None; h = c + UP * 353; hd(h, 50, f, W.BLUE, TABLE, PF, False); [fill(w, h + UP * (44 + 26 * g), UP, f, (120 - 54 * g, 16, 126 - 54 * g), FARMER if g else W.BLUE, PF, 446, 1130) for g in range(2)]
    c = P(660, FY + 14, -490); f = W.unit(P(-0.5, 0, -0.8)); man(w, c, UP, f, TABLE, 1.8, ((0.5, 2.0), (0.4, 0.4)), 0.1, part="he has got the tape and he is very fair"); hd(c + UP * 353, 50, f, W.BLUE, FARMER, "he has got the tape and he is very fair", False)

    for i in range(7):
        a = math.radians(28 + (152 - (28)) * i / max(1, 7 - 1)); c = P(math.cos(a) * 850, FY + 10, math.sin(a) * 850); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); C = (TABLE, FARMER)[i % len((TABLE, FARMER))]
        if np.linalg.norm(c) < 1150: man(w, c, UP, f, C, 1.4, ((0.2, 0.3), (0.7, 1.9)), 0.15, part="everybody said ow and he had not even started"); hd(c + UP * 1.4 * 196, 27 * 1.4, W.unit(f + UP * 0.3), W.BLUE, (TABLE, FARMER)[(i + 1) % len((TABLE, FARMER))], "everybody said ow and he had not even started", i % 3 == 0)

    floors.lay(w, "rug", FY - 6, "it was behind the pub and it was ever so hot", NETTLE, TABLE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was fifteen foot six and he said it was the longest", "do not touch it, they have got little hairs on", "they pull off the leaves and they eat them for a whole hour")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "nettles": eye([-60, 100, -1950], [0, 40, 0], 86),
    "table": eye([-150, -200, -1950], [0, -560, -640], 46),
    "leaf": eye([1150, 500, -1300], [560, 250, 0], 50),
}
PARTS = {"nucleus": "Molecule", "membrane": "Kites", "cytoplasm": ("Spore", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Baobab", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CenturyPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Boojum", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "DesertRose", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bactrianus", "Space", 2), ("Litocranius", "Time", 4), ("Solifuge", "Mass", 4), ("FrilledLizard", "Charge", 3), ("Cordylus", "Charge", 4))]
HIVES = []
