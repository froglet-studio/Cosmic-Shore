"""It is a bridge and it is the sharp side up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadtakenhisshoesoff"
SEED = 3487
NAME = "He Took His Shoes Off First and He Said That It Was Grip"
DESCRIPTION = "Somebody had gone off with the queen, and he had gone after her. And he had lost his horse, and he had had to have a ride in a cart, and people had laughed. And he got to a river. And it was black, and it was going very fast, and it made a noise. And there was a bridge. And it was a sword. It was one sword, and it was as long as two spears, and it was the sharp side up. And there were two lions on the other side, and they were on chains. And his friends said, do not. They said, you might as well try to get back inside your mum. And he sat down and he took his shoes off, and he took his gloves off as well. And he said that he would stick on better. And he went on his hands and his knees. And it cut his hands, and it cut his knees, and it cut his feet. And he looked at the window, and he did not look at anything else. And he got there. And he sat down on the grass and he had a look for the lions. And there were not any lions. And there never had been. It was only somebody being clever. And there was a lady at the window, and she had seen all of it. And she asked him why he had stopped to think about the cart."
SUBJECT = "Lancelot crosses the Sword Bridge to rescue Guinevere from Meleagant in Chretien de Troyes, The Knight of the Cart: a great blade laid over a black torrent, two illusory lions at the far end, Gorre."
ORIGIN = {
    "maker": "somebody who was being clever",
    "today": "he is half way and he has not looked down",
    "needs": "somebody to have checked about the lions",
}
CLIFF, RIVER, SWORD = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for g in (-1, 1):                                                         # there was a river, and it was a long way down
        for r in range(15):
            for i in range(12):
                y = -860 + 118 * r; z = -440 + 88 * i + 44 * (r % 2); x = g * (640 + 56 * math.sin(r * 1.7 + g) + 40 * math.sin(i * 1.3 + r) + 60 * (r < 3))
                p = P(x, y, z)
                if y > 380 + 40 * math.sin(i * 1.9) or not 470 < np.linalg.norm(p) < 1080: continue
                fill(w, p, P(-g, 0.2 * math.sin(i + r), 0.25 * math.sin(i * 1.3 + r)), UP, (82, 9, 112), W.BLUE if (i * 5 + r * 7) % 19 == 0 else RIVER if r < 2 and i % 2 else CLIFF, "you might as well try to get back inside your mum", 446, 1130)
        for i in range(8): [fill(w, P(g * (640 + 80 * u), 396 + 8 * (i % 2), -340 + 88 * i), UP, Z, (76, 18, 82), W.BLUE if (i + u) % 4 == 0 else CLIFF, "you might as well try to get back inside your mum", 446, 1130) for u in range(4)]
    for s_ in range(9):                                                       # and it was black, and it was going very fast
        x0 = -480 + 120 * s_
        for j in range(17):
            z = -780 + 92 * j; y = -690 + 58 * math.sin(j * 0.75 + s_ * 1.1) - 0.00016 * (x0 * x0); p = P(x0 + 34 * math.sin(j * 0.6 + s_), y, z)
            fill(w, p, P(0, 1, -0.4 * math.cos(j * 0.75 + s_ * 1.1)), P(0.2 * math.cos(j * 0.6 + s_), 0.3 * math.cos(j * 0.75 + s_ * 1.1), 1), (98, 16, 84), W.BLUE if math.sin(j * 0.75 + s_ * 1.1) > 0.8 else RIVER, "it was going very fast", 446, 1130)
    for n in range(15): a = math.radians(196 + 148 * n / 14); p = P(math.cos(a) * 600, math.sin(a) * 560 + 20 * (n % 2), -430); [fill(w, p + P(math.cos(a), math.sin(a), 0) * 40 * m, P(0, 0.4, -1), P(math.cos(a + 0.5 * m), math.sin(a + 0.5 * m), 0), (58 - 12 * m, 15, 64), W.BLUE if m == 0 else RIVER, "it was going very fast", 446, 1130) for m in range(3)]
    for j in range(25):                                                       # and it was a sword, and it was the sharp side up
        x = -760 + 58 * j; h_ = 74 if x > -640 else 74 * max(0.15, (x + 800) / 160)
        for g in (-1, 1): fill(w, P(x, 490 - 6 * abs(j - 12) * 0.3, 22 * g), P(0, 0.35, g), X, (h_ * 1.5, 13, 54), W.BLUE if j % 6 == 0 else SWORD, "it was the sharp side up", 446, 1130)
        fill(w, P(x, 560, 0), Z, X, (22, 12, 54), W.BLUE, "it was the sharp side up", 446, 1130)
    tube(w, [P(700, 490, -230), P(700, 505, 0), P(700, 490, 230)], [36, 46, 36], SWORD, "it was the sharp side up", 10, 46, lambda t, k: W.BLUE if abs(t - 0.5) > 0.42 else SWORD); tube(w, [P(740, 500, 0), P(960, 500, 0)], [34, 30], SWORD, "it was the sharp side up", 9, 34, lambda t, k: W.BLUE if int(t * 7) % 2 else SWORD); ball(P(1005, 500, 0), 52, W.BLUE, "it was the sharp side up", 28, 12)
    B = lambda x, y, z=0: P(-60 + x, 590 + y, z - 10)                         # and he went on his hands and his knees
    tube(w, [B(-150, 150), B(0, 190), B(150, 170)], [84, 92, 78], CLIFF, "he went on his hands and his knees", 13, 46, lambda t, k: W.BLUE if (k * 3 + int(t * 9) * 4) % 7 == 0 else CLIFF)
    for z, d in ((-64, 40), (64, -30)):
        tube(w, [B(130, 150, z), B(180 + d, 60, z), B(196 + d, -22, z * 0.7)], [38, 32, 28], CLIFF, "he went on his hands and his knees", 8, 38, lambda t, k: W.BLUE if t > 0.8 else CLIFF)
        tube(w, [B(-140, 130, z), B(-90 - d, 10, z), B(-240 - d, -8, z), B(-300 - d, 30, z)], [48, 40, 30, 24], CLIFF, "he went on his hands and his knees", 8, 38, lambda t, k: W.BLUE if t > 0.85 else CLIFF)
    hd(B(270, 240, -20), 76, P(0.8, 0.1, -0.7), CLIFF, SWORD, "he looked at the window"); tube(w, [B(-60, 270), B(-200, 300, 20), B(-360, 250, 50)], [30, 60, 90], SWORD, "he looked at the window", 9, 50, lambda t, k: W.BLUE if k % 3 == 0 else SWORD)
    tw = P(800, 420, 60)                                                      # and there was a lady at the window
    for h in range(7):
        for i in range(12): a = math.tau * (i + 0.5 * (h % 2)) / 12; p = P(840 + 120 * math.cos(a), 560 + 64 * h, 300 + 120 * math.sin(a)); fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (56, 15, 58), W.BLUE if h == 6 and i % 2 else W.BLUE if (i * 3 + h) % 13 == 0 else SWORD, "there was a lady at the window", 446, 1130) if np.linalg.norm(p) < 1120 else None
    [beast(w, P(520 + 170 * n, 430, -250 - 60 * n), UP, W.unit(P(-1, 0, -0.35)), RIVER, 1.25, part="there were not any lions") for n in (0, 1)]
    [tube(w, [P(-690, 440, -250 + 70 * n), P(-650, 440, -290 + 70 * n), P(-610, 432, -300 + 70 * n)], [26, 30, 16], W.BLUE if n else CLIFF, "he took his shoes off", 7, 34) for n in (0, 1)]; [man(w, P(-800 + 110 * n, 410, 60 + 70 * n), UP, W.unit(P(1, 0, -0.5)), RIVER, 1.5, ((1.0, 1.9), (0.8, 0.8)), 0.2, hat=W.BLUE, part="his friends said do not") for n in (0, 1)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he went on his hands and his knees", "he looked at the window", "it was the sharp side up", "there were not any lions", "his friends said do not", "he took his shoes off")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bridge": eye([0, 220, -1900], [0, 80, 0], 72),
    "knight": eye([420, 900, -1200], [0, 520, 0], 66),
    "water": eye([-260, -300, -1500], [0, 120, 0], 84),
}
PARTS = {"nucleus": "Holdthedoor", "membrane": "Swords", "cytoplasm": ("Drop", "even"), "sky": "Castles"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Argyroneta", "Charge", 4), ("Pipa", "Time", 4), ("Chelodina", "Mass", 4), ("Phoenicopterus", "Space", 4), ("Hydrochoerus", "Time", 4))]
HIVES = []
