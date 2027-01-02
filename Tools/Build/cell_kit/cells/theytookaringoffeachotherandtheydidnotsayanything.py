"""It is a river and the letter says there is a city.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theytookaringoffeachotherandtheydidnotsayanything"
SEED = 3666
NAME = "He Said Do Not Come and Look for Me and They All Did"
DESCRIPTION = "He had got a map, and there was a bit in the middle with nothing on it. And he said, there is a city in there, and I am calling it Z. And everybody said, there is not. And he had been in there seven times. And he never got ill, and everybody who went with him got ill. And he had met a snake, and it was sixty two feet, and nobody believed him. And when somebody shot arrows at them he told his men to sing, and one of them played the accordion. And it worked. And he took his son, and his son's best friend, and they had two dogs, and one was called Pastor. And he sent a letter. And it said, you need not be afraid of any failure. And that was the last one. And it was a hundred years ago. And he had said, do not come and look for me. And a hundred people did. And there was a film star, and there was a man who had seen an advert in the paper, and somebody asked a medium. And they found a compass, and they found a tin. And then somebody flew over with a sort of light that can see through the trees. And there were roads, and there were squares, and there were ditches, and it was all quite straight. And it was where he said. And he had walked right over it."
SUBJECT = "Colonel Percy Fawcett, who vanished in the Mato Grosso in 1925 looking for the lost city of Z; the garden cities at Kuhikugu later seen by lidar beneath the forest."
ORIGIN = {
    "maker": "a map with a gap in it",
    "today": "he is standing on it",
    "needs": "somebody to look down",
}
CITY, HIM, TREE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it was just where he said: round squares with a bank, and roads as straight as a ruler, and it goes all round under the trees with the core in the middle of the biggest one
    y0 = -560
    for R, hh in ((560, 40), (640, 70), (720, 30)): k = round(math.tau * R / 86); [fill(w, P(math.cos(q) * R, y0 + hh - 0.10 * R, math.sin(q) * R), W.unit(UP + P(math.cos(q), 0, math.sin(q)) * (0.6 if hh == 30 else -0.4 if hh == 40 else 0)), P(-math.sin(q), 0, math.cos(q)), (82, 16, math.tau * R / k * 0.93), W.BLUE if hh == 70 and z_ % 3 == 0 else CITY, "there were squares and there were ditches and it was all quite straight", 446, 1130) for z_ in range(k) for q in [math.tau * z_ / k] if all(abs(math.sin((q - b_) / 2)) > 0.05 for b_ in (math.radians(270), math.radians(30), math.radians(150)))]
    for b_ in (270, 30, 150):
        o = P(math.cos(math.radians(b_)), 0, math.sin(math.radians(b_))); s2 = P(-o[2], 0, o[0]); [(fill(w, o * (270 + 92 * m) + s2 * 62 * v + UP * (y0 - 30 - 0.05 * (270 + 92 * m) + (26 if abs(v) == 1.5 else 0)), UP, o, (58, 13, 88), W.BLUE if abs(v) == 1.5 else CITY, "there were roads", 446, 1130) if 500 < np.linalg.norm(o * (270 + 92 * m) + UP * y0) < 1086 else None) for m in range(9) for v in (-1.5, -0.5, 0.5, 1.5)]
        c = o * 930 + UP * (y0 - 60)
    for i in range(22): a = i * W.GOLDEN; r = 60 * math.sqrt(i + 0.6) * 0.9; p = P(math.cos(a) * r, y0 - 40, math.sin(a) * r); (fill(w, p, UP, X, (88, 12, 88), CITY if i % 4 else W.BLUE, "there were squares and there were ditches and it was all quite straight", 446, 1130) if np.linalg.norm(p) > 500 else None)
    for n in range(8): a = math.radians(48 + 28 * n if n < 4 else 170 + 24 * n); b = P(math.cos(a) * 610, y0 - 10, math.sin(a) * 610) * P(0.72, 1, 0.72); (([fill(w, b + P(math.cos(q), 0, math.sin(q)) * (92 - 30 * m) + UP * 62 * m, W.unit(P(math.cos(q), 0.6 * (m > 0), math.sin(q))), UP, (math.tau * (92 - 30 * m) / 8 * 0.93, 13, 66), HIM if m == 0 else W.BLUE, "and people had lived there and there was a pot", 446, 1130) for m in range(3) for z_ in range(8) for q in [math.tau * z_ / 8]]) if np.linalg.norm(b) > 640 else None)
    # the trees over it, so that you could walk right over it and you would not know: big trunks at the sides and a roof of leaves
    for n, deg in enumerate((-18, 14, 62, 90, 118, 166, 198, 232, 308)):
        a = math.radians(deg); o = P(math.cos(a), 0, math.sin(a)); b = o * (850 - 40 * (n % 2)) + UP * (y0 - 60); H = 1050 + 90 * (n % 3) if deg not in (232, 308) else 880; tp = o * 640 + UP * (y0 + H)
        tube(w, [b, b + UP * H * 0.35 + o * 20, b * 0.96 + UP * H * 0.68, tp], [74, 50, 42, 34], HIM if n % 3 == 1 else TREE, "you could walk right over it and you would not know", 8, 82, lambda t, k, n=n: W.BLUE if k % 4 == 0 else HIM if n % 3 == 1 else TREE)
        for z_ in range(4): q = math.tau * z_ / 4 + n; r_ = b + P(math.cos(q), 0, math.sin(q)) * 120 - UP * 10; fill(w, r_ + UP * 40, W.unit(P(-math.sin(q), 0.1, math.cos(q))), W.unit(P(math.cos(q), -0.7, math.sin(q))), (74, 18, 130), TREE, "you could walk right over it and you would not know", 446, 1130) if np.linalg.norm(r_) < 1070 else None
    for i, d in enumerate(np.array(W.fibonacci(420))):
        if d[1] < 0.50 + 0.10 * math.sin(4 * math.atan2(d[2], d[0])): continue
        if (i * 0.7549) % 1 < 0.14: continue
        R = 860 + 90 * math.sin(2.7 * i); p = d * R; t1, t2 = W.tangent_pair(d); fill(w, p, W.unit(d + 0.5 * t1 * math.sin(i)), t1 * math.cos(i) + t2 * math.sin(i), (96, 11, 118), W.BLUE if i % 6 == 0 else TREE, "it was only trees and trees", 446, 1130)
    # him, and his son, and one of them had an accordion
    for n, (x, z, k, D_) in enumerate(((-330, -640, 1.7, HIM), (0, -690, 1.4, HIM), (310, -650, 1.4, CITY))):
        b = P(x, y0 - 130, z); f = W.unit(P(-0.35 * x / 300, 0.1, -1)); nm = ("he said do not come and look for me", "he had an accordion and it worked", "and it was his son and his son's best friend")[n]; man(w, b, UP, f, D_, k, ((1.4, 0.4), (0.9, 1.9)) if n == 0 else ((1.0, 0.8), (1.0, 0.8)), 0.3, part=nm); h = b + UP * k * 194; hd(h, 32 * k, f, W.BLUE, CITY if n < 2 else HIM, nm); disc(h + UP * 26 * k, UP, 52 * k, D_, nm, 30, 13); [fill(w, h + UP * (26 * k + 40) + P(math.cos(q), 0, math.sin(q)) * 34, P(math.cos(q), 0.3, math.sin(q)), UP, (34, 11, 40), D_, nm, 446, 1130) for q in [math.tau * z_ / 6 for z_ in range(6)]]
        if n == 1: [fill(w, b + UP * 215 + P(26 * m, 9 * abs(m) % 18, -110 - 8 * (m % 2)), W.unit(P(0.6 * (1 if m % 2 else -1), 0, -1)), UP, (28, 12, 110), W.BLUE if m % 2 else CITY, nm, 446, 1130) for m in range(-4, 5)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had an accordion and it worked", "he said do not come and look for me", "and it was his son and his son's best friend", "and people had lived there and there was a pot", "there were roads")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "city": eye([0, 120, -2050], [0, -20, 0], 86),
    "him": eye([-260, -240, -1750], [20, -420, -300], 60),
    "down": eye([330, 640, -1500], [0, -300, 0], 72),
}
PARTS = {"nucleus": "Meander", "membrane": "Beetles", "cytoplasm": ("Leaf", "even"), "sky": "Kelpbeds"}
FLORA = [
    {"species": "PassionFlower", "element": "Charge", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.3},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Grasshopper", "Charge", 4), ("Chelodina", "Time", 4), ("Cicada", "Time", 4), ("Triturus", "Space", 4), ("Apalone", "Mass", 4))]
HIVES = []
