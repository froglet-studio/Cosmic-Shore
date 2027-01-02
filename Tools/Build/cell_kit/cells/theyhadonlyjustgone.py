"""It is a tree and somebody has written dig on it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyhadonlyjustgone"
SEED = 3324
NAME = "The Fire Was Still Warm"
DESCRIPTION = "They wanted to walk across the whole of it, from the bottom to the top, because nobody had. And they had twenty-seven camels and a dinner gong and a bath. And everybody in the town came out to wave. And they kept leaving things behind to make it lighter. And in the end it was four of them, and they left the rest by a creek, and they said, wait for us for three months. And they got nearly all the way to the sea, and it was mangroves, so they could not see it, they could only taste it. And then they had to walk back. And they ate the camels. And one of them died, and it took a whole day to dig the hole, because they were so weak. And that was the day that mattered. Because they got back to the creek at night, and they shouted. And it was all quiet. And there was a tree, and somebody had cut it with a knife, and it said, dig. So they dug. And there was a box, and there was a letter, and it had that day on it. They had waited for four months and they had gone that morning. And then they put the letter back, and they covered it up so that nobody would steal it, and they forgot to put a new mark on. So when the others came back to look, they thought that nobody had been. And only one of them got home. Some people by the creek had been giving him fish."
SUBJECT = "The Burke and Wills expedition across Australia and the Dig Tree at Cooper Creek, 1861: the blazed coolibah, the camels, the buried camel trunk and letter, the depot party left that same morning"
ORIGIN = {
    "maker": "four men with a knife, in April",
    "today": "it says it on the tree",
    "needs": "to have looked yesterday",
}
SPADE, BARK, CAMEL = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    ell = lambda x, y: math.hypot(x / 560, (y - 10) / 600)                     # somebody had cut it with a knife
    for i in range(-13, 14):
        for j in range(-13, 12):
            x = i * 68 + 14 * math.sin(j * 0.6 + i); y = j * 74 + (37 if i % 2 else 0) - 20; e = ell(x, y)
            if e < 1.12 or abs(x) > 900 or math.hypot(x, y) > 1105: continue
            z = -30 + 0.00072 * x * x - 60 * math.exp(-((e - 1.1) * 4) ** 2) + 26 * math.cos(i * 2.1); p = P(x, y, z)
            if abs(x) < 390 and -900 < y < -590: continue
            fill(w, p, P(-0.0014 * x * -1, 0.05 * math.sin(j), -1), P(0.12 * math.cos(j * 0.6 + i), 1, 0), (62, 13, 71), W.BLUE if (3 * i + j) % 13 == 0 else BARK, "there was a tree", 446, 1130)
    for r, e0 in enumerate((0.84, 0.94, 1.03)):                               # it has been trying to shut it
        k = (40, 46, 50)[r]
        for i in range(k): a = math.tau * i / k; p = P(math.cos(a) * 560 * e0, math.sin(a) * 600 * e0 + 10, -120 - 40 * math.sin(math.pi * (r + 0.7) / 3)); q = P(-math.sin(a) * 560, math.cos(a) * 600, 0); fill(w, p, P(math.cos(a) * (r - 1) * 0.8, math.sin(a) * (r - 1) * 0.8, -1), q, (56, 22, np.linalg.norm(q) * e0 * math.tau / k * 0.93), W.BLUE if r == 1 and i % 3 == 0 else CAMEL if r == 0 else BARK, "it would like to shut", 446, 1130)
    let = {"D": ("1110", "1001", "1001", "1001", "1110"), "I": ("111", "010", "010", "010", "111"), "G": ("0111", "1000", "1011", "1001", "0111")}
    x0 = -330
    for ch in "DIG":
        for r, row in enumerate(let[ch]): [fill(w, P(x0 + 58 * q, -620 - 58 * r, -290 - 0.35 * 58 * r), P(0, 0.35, -1), UP, (55, 44, 55), SPADE, "and it said dig", 446, 1130) for q in range(len(row)) if row[q] == "1"]
        x0 += 58 * (len(let[ch]) + 1)
    for i in range(-6, 7): [fill(w, P(i * 62, -612 - 62 * r, -190 - 20 * r), P(0, 0.35, -1), UP, (57, 16, 57), W.BLUE, "and it said dig", 446, 1130) for r in range(5)]
    pt = P(0, -905, -560)                                                     # so they dug
    for r in range(3): R = 150 + 70 * r; k = round(math.tau * R / 70); [fill(w, pt + P(math.cos(a) * R * 1.5, -20 + 30 * r * (1 if r < 2 else 0.6), math.sin(a) * R * 0.5), UP - P(math.cos(a), 0, math.sin(a)) * 0.6, P(-math.sin(a), 0, math.cos(a)), (66, 24, 66), CAMEL if (i + r) % 3 else W.BLUE, "so they dug", 446, 1130) for i, a in enumerate([math.tau * (j + 0.4 * r) / k for j in range(k)]) if np.linalg.norm(pt + P(math.cos(a) * R * 1.5, 0, math.sin(a) * R * 0.5)) < 1115]
    bx = pt + P(30, 6, 0)
    for n, u, v0, hw in ((UP, X, Z, (100, 50)), (-Z, X, UP, (100, 44)), (X, Z, UP, (50, 44)), (-X, Z, UP, (50, 44))):
        d = 44 if n is UP else 50 if abs(n[2]) else 100; [fill(w, bx + n * d + u * (a * hw[0] * 0.5) + v0 * (b * hw[1] * 0.5) + UP * 30, n, u, (hw[1] * 0.92, 14, hw[0] * 0.92), W.BLUE if a == b else SPADE, "there was a box", 446, 1130) for a in (-1, 1) for b in (-1, 1)]
    for x, f0 in ((-600, 1), (570, -1)): c = P(x, -780, -400); man(w, c, UP, P(f0, 0, -0.4), SPADE, 1.5, ((1.1, -0.1), (1.0, 0.2)), 0.4, part="and one died and it took all day"); h0 = c + P(f0 * 60, 190, -30); rod(h0, h0 + P(f0 * 70, -190, -10), 13, W.BLUE, "and one died and it took all day", 40); [fill(w, h0 + P(f0 * (78 + 6 * m), -204 - 24 * m, -12), P(0.3, 0, -1), UP, (48 - 8 * m, 14, 23), SPADE, "and one died and it took all day", 446, 1130) for m in range(3)]
    n = 0                                                                     # they had twenty-seven camels
    for i in range(27):
        a = math.radians(196 - 212 * i / 26); R = 830 + 0 * i; p = P(math.cos(a) * R, math.sin(a) * R * 0.74 + 20, -330)
        if np.linalg.norm(p) > 1000: p = p * 1000 / np.linalg.norm(p)
        u = P(math.cos(a), math.sin(a), 0); f = P(math.sin(a), -math.cos(a), 0)
        if i in (3, 5, 8, 9, 11, 12, 14, 15, 17, 18, 20, 21, 22, 24, 25): fill(w, p + u * 6, u, f, (30, 14, 44), W.BLUE, "they ate the camels", 446, 1130); continue
        beast(w, p, u, f, CAMEL, 0.62, 104, (54, 66), 14, 34, ((-14, -20), (-18, -50)), None, None, "they had twenty seven camels")
        for q in W.fibonacci(12): fill(w, p + u * 98 + q * 24, q, W.tangent_pair(q)[0], (24, 13, 24), W.BLUE if q @ u > 0.6 else CAMEL, "they had twenty seven camels", 446, 1130)
    for g in (-1, 1):                                                         # the roots
        for m in range(4): a = P(g * (420 + 120 * m), -760 + 30 * m, -40); tube(w, [a, a + P(g * 40, -90, -160), a + P(g * (60 + 20 * m), -150, -330 + 40 * m)], [58, 44, 26], BARK, "it goes a long way down", 9, 48, lambda t, k: W.BLUE if k % 5 == 0 else BARK)
    for m in range(5): c = P(760 - 6 * m, -560 + 26 * m, -520); [fill(w, c + P(math.cos(b) * (52 - 9 * m), 0, math.sin(b) * (52 - 9 * m)), P(math.cos(b), 0.4, math.sin(b)), UP, (26, 13, 32), SPADE if m % 2 else CAMEL, "the fire was still warm", 446, 1130) for b in [math.tau * i / 7 + m for i in range(7)]]
    disc(P(760, -590, -520), UP, 96, W.BLUE, "the fire was still warm", 34, 18, lambda t: W.BLUE if t < 0.7 else CAMEL)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and it said dig", "there was a box", "they had twenty seven camels", "limb", "and one died and it took all day", "the fire was still warm", "they ate the camels")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "dig": eye([-160, -520, -1360], [0, -640, 0], 60),
    "camels": eye([900, 560, -1100], [380, 220, 0], 82),
    "side": eye([-1080, 0, -900], [-100, -80, 0], 84),
}
PARTS = {"nucleus": "Pumice", "membrane": "Contours", "cytoplasm": ("Digging", "even"), "sky": "Nothingbutcoppers"}
FLORA = [
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Boojum", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "DragonTree", "element": "Time", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.8},
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Porcupine", "Space", 3), ("Chiton", "Charge", 4), ("SpinyLobster", "Time", 4), ("Cyanea", "Mass", 4), ("Cordylus", "Mass", 4))]
HIVES = []
