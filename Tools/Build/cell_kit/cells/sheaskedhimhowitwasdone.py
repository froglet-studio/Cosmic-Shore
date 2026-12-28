"""It is an old man and he is in the tree.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheaskedhimhowitwasdone"
SEED = 3332
NAME = "He Could See the Whole of It Coming"
DESCRIPTION = "He knew everything that was going to happen. He had told the king about the sword, and about the lady, and about the end. And he knew about this one as well. He said, there is a girl, and she is going to put me in a tree, and I am going to show her how. And they said, well, do not show her then. And he said, no. And he went and he showed her. And she was called Nimue, and he was very old, and he followed her all about, and she was fed up with it. And she said, do the one with the river. And she wrote it down. And she said, how would you shut somebody up, so that there was no rope and no wall. And he knew what it was for. And they sat down under a hawthorn, and it was all out, and he had his head on her knee and she did his hair. And he went to sleep. And she got up, and she had her scarf, and she walked round him and round the tree. Nine times. And she said all of it right. And when he woke up it was a tower, and it was only made of air. And the bark came up over him, as if it was a blanket. And he said, that was very good. And the king had a war on, and he said, where is he. And if you go in there, and it is a windy day, you can hear somebody giving advice."
SUBJECT = "Merlin imprisoned in a hawthorn tree by Nimue, or Vivien, in the forest of Broceliande: the old wizard's bearded face in the bark, her veil wound nine times round, the spell he taught her"
ORIGIN = {
    "maker": "a girl who wrote it down",
    "today": "he is still giving advice",
    "needs": "not to have shown her",
}
SCARF, LEAF, BARK = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    on = lambda x, y, r=486: P(x, y, -math.sqrt(max(0.0, r * r - x * x - y * y)))      # he is in the tree
    for i in range(34):                                                       # the bark came up over him as if it was a blanket
        a = math.radians(-146 + 292 * i / 33); v = P(math.sin(a), 0, math.cos(a)); 
        for j in range(-11, 8):
            y = j * 78 + 22 * math.sin(i * 1.7); R = 560 + 0.00055 * (y + 60) ** 2 * (1 if y < 0 else 0.4) + 26 * math.cos(i * 2.2)
            if abs(math.degrees(a)) > 118 and -330 < y < 300: continue
            p = v * R + UP * y
            if np.linalg.norm(p) < 1105: fill(w, p, v, UP + np.cross(UP, v) * 0.12 * math.sin(j + i), (68, 32, 75), W.BLUE if (3 * i + j) % 12 == 0 else BARK, "he had been put in a tree", 446, 1130)
    for g in (-1, 1):
        for m in range(7): p = on(g * (70 + 42 * m), 150 + 44 * math.sin(m * 0.55) - 10 * m, 500); [fill(w, p + UP * 24 * q, p, P(g, 0.4 - 0.16 * m, 0), (24, 34, 42), W.BLUE if q else BARK, "he could see the whole of it", 446, 1130) for q in (0, 1)]
        for a in range(9): b = math.tau * a / 9; p = on(g * 170 + math.cos(b) * 58, 56 + math.sin(b) * 32, 490); fill(w, p, p, P(-math.sin(b) * 58, math.cos(b) * 32, 0), (18, 18, 33), BARK, "he could see the whole of it", 446, 1130)
        p = on(g * 165, 54, 494); fill(w, p, p, UP, (32, 20, 34), LEAF, "he could see the whole of it", 446, 1130)
        for m in range(6): p = on(g * (30 + 46 * m), -168 - 9 * m * m + 26 * m, 502); fill(w, p, p, P(g, 0.5 - 0.35 * m, 0), (40 - 3 * m, 30, 45), W.BLUE, "that was very good he said", 446, 1130)
    for m in range(6): p = on(0, 120 - 44 * m, 504 + 10 * m); fill(w, p, p, UP, (32 + 8 * m, 40, 42), BARK, "he could see the whole of it", 446, 1130)
    for i in range(-9, 10):                                                   # his beard goes all the way down
        x0 = i * 34; tp = on(x0, -226 - 0.0012 * x0 * x0, 500); q1 = P(x0 * 1.25, -420, -430 + 0.0008 * x0 * x0); q2 = P(x0 * 1.2 + 30 * math.sin(i), -640, -520); q3 = P(x0 * 0.7 + 60 * math.sin(i * 1.3), -850 - 6 * (9 - abs(i)), -560 - 20 * math.cos(i))
        pts = [tp, q1, q2, q3]
        for a, b in zip(pts, pts[1:]): L = np.linalg.norm(b - a); k = max(1, round(L / 52)); [fill(w, a + (b - a) * (m + 0.5) / k, P(0, 0.1, -1), b - a, (28, 16 + 6 * (i % 2), L / k * 0.9), LEAF if (i + m) % 6 == 0 else W.BLUE, "that was very good he said", 446, 1130) for m in range(k)]
    for t0 in range(9):                                                       # nine times
        y0 = (-780, -690, -600, -510, 330, 410, 490, 570, 650)[t0]; k = 58
        for i in range(k):
            a = math.tau * i / k; R = 700 + (0.0005 * (y0 + 60) ** 2 if y0 < 0 else 0) ; p = P(math.sin(a) * R, y0 + 40 * i / k + 14 * math.sin(3 * a + t0), -math.cos(a) * R)
            if np.linalg.norm(p) < 1115: fill(w, p, P(math.sin(a), 0.2, -math.cos(a)), P(math.cos(a), 0.06, math.sin(a)), (40, 14, math.tau * R / k * 0.94), W.BLUE if (i + t0) % 7 == 0 else SCARF, "she had her scarf and she walked round him", 446, 1130)
    for i in range(24):                                                       # it was all out
        a = i * W.GOLDEN; v = P(math.sin(a) * 0.8, 0.62 + 0.3 * ((i * 0.618) % 1), math.cos(a) * 0.8); v = W.unit(v); b0 = v * 640; b1 = v * 820 + P(math.sin(i) * 60, 20, math.cos(i) * 60); tube(w, [b0, (b0 + b1) / 2 + UP * 24, b1], [30, 20, 12], BARK, "they sat down under a hawthorn", 6, 40, lambda t, k: BARK)
        for q in W.fibonacci(16): c = b1 + q * P(96, 62, 96); fill(w, c, q + UP * 0.4, W.tangent_pair(q)[0], (48, 13, 48), LEAF if q[1] < 0.55 else W.BLUE, "it was all out", 446, 1130) if np.linalg.norm(c) < 1100 else None
    c = P(640, -790, -440); man(w, c, UP, P(-0.4, 0, -0.9), SCARF, 1.5, ((0.8, 1.3), (1.0, 0.6)), 0.4, part="she wrote it down")
    for m in range(4): [fill(w, c + UP * (182 * 1.5 + 24 - 46 * m) + P(0.4, 0, 0.9) * (50 + 4 * m) + P(0.9, 0, -0.4) * 26 * q, P(0.4, 0.2, 0.9), UP, (25, 14, 44), LEAF, "she wrote it down", 446, 1130) for q in (-1, 0, 1)]
    a0 = c + P(-30, 290, -40); [fill(w, a0 + (P(520, -540, -560) - a0) * 0 + P(-60 * m, -20 * m + 26 * math.sin(m), -30 * m), P(0, 0.3, -1), P(-1, -0.3, -0.4), (36, 13, 66), W.BLUE if m == 3 else SCARF, "she had her scarf and she walked round him", 446, 1130) for m in range(5)]
    for i in range(80): a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 80); p = P(math.cos(a) * r, -905, math.sin(a) * r * 0.8); fill(w, p, UP, X, (96, 24, 96), W.BLUE if i % 5 == 0 else LEAF, "they sat down", 446, 1130) if np.linalg.norm(p) < 1112 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he could see the whole of it", "that was very good he said", "she wrote it down", "limb", "she had her scarf and she walked round him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "face": eye([-300, 40, -1330], [0, 0, 0], 62),
    "girl": eye([1000, -420, -1160], [340, -480, 0], 76),
    "above": eye([-760, 640, -1000], [0, 60, 0], 84),
}
PARTS = {"nucleus": "Bringitback", "membrane": "Blossom", "cytoplasm": ("Petal", "even"), "sky": "Woodland"}
FLORA = [
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Charge", 4), ("Crayfish", "Mass", 4), ("Lacewing", "Space", 5), ("Betta", "Time", 4), ("Aix", "Mass", 4))]
HIVES = []
