"""It is a worm and he is playing it the bassoon.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theydidnotmindthepianounlessyouputthepotonit"
SEED = 3648
NAME = "He Asked Them What They Thought of It for Forty Years"
DESCRIPTION = "He was a very old man and he was the most famous one there was. And everybody wanted to know what the last book was going to be about. And it was about worms. And he had them in pots, and they were in the drawing room, and he sat up with them at night. And he wanted to know what they could hear. And he shouted at them. And they did not do anything. And he got his son to play the bassoon at them, very loud and as low as it goes. And they did not do anything. And his grandson blew a whistle. And his wife played the piano, and they did not look up. And then he put the pot on the piano. And she played one note. And they all shot down their holes. And he breathed on them. And he gave them cabbage, and he gave them carrots, and they liked carrots best. And he cut up lots of little bits of paper, and they were triangles, and they pulled them down the hole by the sharp end. And he thought, that is clever. And he had a big flat stone in the garden, and he measured it every year. And it was going down. And it was them, and they had buried half of the Romans. And it sold faster than the one about the monkeys."
SUBJECT = "Charles Darwin's last book on earthworms, 1881, his experiments playing bassoon, piano and whistle to worms in pots at Down House, the paper triangles and the worm stone."
ORIGIN = {
    "maker": "a very old man who was very patient",
    "today": "that was one note",
    "needs": "the carrots",
}
WORM, PIANO, PEOPLE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    pts = []                                                                  # and they all shot down their holes: one big one goes round the core and looks at you
    for k in range(64): t = k / 63; a = math.radians(-96 + 560 * t); R = 640 + 70 * math.sin(5 * t); pts.append(P(math.cos(a) * R, -560 + 1180 * t + 40 * math.sin(9 * t), math.sin(a) * R))
    tube(w, pts, [78 + 26 * math.sin(math.pi * min(1, k / 50)) - 52 * max(0, (k - 52) / 12) for k in range(64)], WORM, "they did not do anything at all", 12, 62, lambda t, k: W.BLUE if (int(t * 64) % 7 == 3) else (PEOPLE if 0.60 < t < 0.68 else WORM))
    hp = pts[-1]; [fill(w, hp + W.unit(pts[-1] - pts[-3]) * (24 + 22 * m), W.unit(P(0, 0.3, -1)), W.unit(pts[-1] - pts[-3]), (46 - 14 * m, 40 - 12 * m, 30), W.BLUE, "they did not do anything at all", 446, 1130) for m in range(3)]
    for i in range(26):                                                       # and his wife played the piano, and he put the pot on it
        x = -760 + 60 * i; c = P(x, -720 + 0.00020 * x * x, -520 + 0.00034 * x * x)
        if not np.linalg.norm(c) < 1085: continue
        [fill(w, c - Z * (20 + 74 * v) , UP, Z, (52, 24, 68), W.BLUE, "she played one note", 446, 1130) for v in range(2) if 500 < np.linalg.norm(c - Z * (20 + 74 * v)) < 1096]; (fill(w, c + X * 30 + UP * 32 + Z * 10, UP, Z, (30, 34, 84), PIANO, "she played one note", 446, 1130) if i % 7 not in (2, 6) else None); fill(w, c + Z * 80 + UP * 60, -Z, X, (110, 22, 56), PIANO, "she played one note", 446, 1130); fill(w, c - UP * 60 - Z * 100, -Z, X, (74, 24, 56), PIANO, "she played one note", 446, 1130) if np.linalg.norm(c - UP * 60 - Z * 100) < 1100 else None
    for e in (-1, 1):                                                         # the pots, in the drawing room
        c = P(700 * e, -260 + 60 * e, -330)
        for r in range(4): R = 96 + 14 * r; [fill(w, c + P(math.cos(q) * R, 62 * r, math.sin(q) * R), P(math.cos(q), -0.2, math.sin(q)), P(-math.sin(q), 0, math.cos(q)), (56, 20 if r < 3 else 34, math.tau * R / 14 * 0.92), W.BLUE if r == 3 and z_ % 2 else PEOPLE, "he had them in pots in the drawing room", 446, 1130) for z_ in range(14) for q in [math.tau * z_ / 14]]
        disc(c + UP * 190, UP, 104, PIANO, "he had them in pots in the drawing room", 40, 14); tube(w, [c + UP * 200, c + UP * 280 + X * 30, c + UP * 340 - X * 20 * e, c + UP * 330 - X * 90 * e], [30, 28, 26, 18], WORM, "he had them in pots in the drawing room", 7, 40, lambda t, k: W.BLUE if k % 4 == 0 else WORM)
        for n in range(4): p = c + P(-60 + 40 * n, 214, -70 + 20 * (n % 2)); fill(w, p, P(0, 0.3, -1), P(0.3 * (n - 1.5), 1, 0), (34, 11, 54), W.BLUE if n % 2 else PIANO, "he cut up bits of paper and they were triangles", 446, 1130)
    him = P(-560, 240, -560); sit(w, him, W.unit(P(0.7, -0.4, -0.5)), PEOPLE, 1.7, ((1.1, 1.0), (1.2, 1.2)), "he got his son to play the bassoon at them"); hd(him + UP * 238, 58, P(0.6, -0.3, -0.7), W.BLUE, W.BLUE, "he got his son to play the bassoon at them", 0.9); bs = him + W.unit(P(0.7, -0.4, -0.5)) * 120 + UP * 120; bd = W.unit(P(-0.25, 1, -0.2)); rod(bs - bd * 210, bs + bd * 330, 44, PIANO, "he got his son to play the bassoon at them", 60, 4); [fill(w, bs + bd * (330 + 24 * m), P(0, 0, -1), X, (24, 60 + 14 * m, 62 + 14 * m), W.BLUE if m else PEOPLE, "he got his son to play the bassoon at them", 446, 1130) for m in range(2)]
    dw = P(560, 330, -520); sit(w, dw, W.unit(P(-0.7, -0.3, -0.6)), PIANO, 1.7, ((1.2, 1.6), (1.1, 1.0)), "he sat up with them at night"); hh = dw + UP * 238; hd(hh, 64, P(-0.6, -0.3, -0.7), W.BLUE, W.BLUE, "he sat up with them at night", 0.6); [fill(w, hh + W.unit(P(-0.6, 0, -0.7)) * 62 + X * 26 * v - UP * (60 + 44 * m), W.unit(P(-0.6, 0, -0.7)), UP, (28, 18, 48), W.BLUE, "he sat up with them at night", 446, 1130) for v in (-1, 0, 1) for m in range(3 - abs(v))]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she played one note", "he got his son to play the bassoon at them", "he sat up with them at night", "he had them in pots in the drawing room", "he cut up bits of paper and they were triangles")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "worm": eye([0, 120, -2050], [0, -20, 0], 84),
    "keys": eye([260, -260, -1750], [0, -420, -200], 68),
    "him": eye([-240, 640, -1700], [0, 280, -200], 70),
}
PARTS = {"nucleus": "Pianos", "membrane": "Score", "cytoplasm": ("Note", "even"), "sky": "Seaside"}
FLORA = [
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "JugVine", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "TorchLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Grasshopper", "Space", 3), ("Tiger", "Mass", 2), ("Velociraptor", "Charge", 2), ("Corythosaurus", "Time", 2), ("Agapornis", "Space", 4))]
HIVES = []
