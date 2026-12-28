"""There is a light on in that one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewasonlythreeinches"
SEED = 3228
NAME = "One of the Bamboos Has Got a Light On"
DESCRIPTION = "He was old and he cut bamboo, that was his job, and one day one of them was shining. It was shining out of the middle of it. So he cut it, and there was a girl inside, and she was as big as your thumb. And they had not got any children so they kept her. They put her in a basket. And after that, when he cut a bamboo, sometimes there was gold in it. And she got big in three months. And everybody wanted to marry her, and she did not want to, so she gave them all things to do. She said, bring me the bowl that is made out of stone, and bring me a branch that has got jewels on it, and bring me the coat of a mouse that lives in the fire. And they all cheated. And she used to look at the moon and cry. And then she told them. She said, that is where I am from, and they are coming to get me on the fifteenth. And there were two thousand soldiers on the roof. And it did not make any difference, it was so bright that they all just sat down. And they put a coat on her, and it made her forget."
SUBJECT = "The Tale of the Bamboo Cutter, Princess Kaguya found shining in a bamboo stalk, impossible gifts, returns to the moon, Japanese folk tale"
ORIGIN = {
    "maker": "somewhere a very long way up",
    "today": "there is a light on in it",
    "needs": "her to remember them",
}
MOON, BAMBOO, GOLD = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    def stem(cx, cz, r, y0, y1, cut, part, big, dm=BAMBOO):                              # one of them was shining
        y = y0; m = 0; st = 58 if big else 62
        while y < y1:
            n = max(7, round(math.tau * r / (76 if big else 40)))
            for i in range(n):
                a = math.tau * (i + (0 if big else 0.5 * (m % 2))) / n; v = P(math.cos(a), 0, math.sin(a)); node = m % (7 if big else 5) == 0
                p = P(cx, 0, cz) + v * (r + (26 if node and big else 0)) + UP * y
                if cut and v[2] < 0.15 and y > -330 + 210 * v[0] and y < 500 + 160 * v[0]: continue
                if 455 < np.linalg.norm(p) < 1112: fill(w, p, v, UP, (math.tau * r / n * 0.92, 34 if node else 15 if big else 18, st * 0.93), (W.BLUE if i % 2 else GOLD) if node and big else W.BLUE if node or (i * 5 + m) % 13 == 0 else dm, part, 446, 1130)
            y += st; m += 1
    stem(0, 0, 520, -860, 980, True, "one of the bamboos had got a light on", True)
    for i in range(40):                                                      # so he cut it
        a = math.pi + math.pi * (i + 0.5) / 40; v = P(math.cos(a), 0, math.sin(a))
        for (y, g) in ((-330 + 210 * v[0], 1), (500 + 160 * v[0], -1)): fill(w, v * 522 + UP * (y + 20 * g), UP * g - v * 0.2, v, (42, 24, 96), W.BLUE if i % 2 else GOLD, "so he cut it", 446, 1130)
    for i in range(26):                                                      # it was shining out of the middle of it
        a = math.pi + math.pi * (i + 0.5) / 26; el = 0.55 * math.sin(2.4 * i); v = W.unit(P(math.cos(a), 0.1 + el, math.sin(a)))
        for k in range(3 + i % 3):
            p = v * (600 + 62 * k)
            if abs(p[1]) < 360 and np.linalg.norm(p) < 1112: fill(w, p, np.cross(v, UP), v, (24 - 3 * k, 14, 48), W.BLUE if k % 2 else GOLD, "it was shining out of the middle of it", 446, 1130)
    c = P(0, -400, -450); f = W.unit(P(0.12, 0, -1)); s = np.cross(UP, f)       # there was a girl inside
    for m in range(4):
        r = 220 - 40 * m; n = round(math.tau * r / 50)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = f * math.cos(a) * 0.62 + s * math.sin(a); p = c + v * r + UP * (22 * m - 20)
            if np.linalg.norm(p) > 500: fill(w, p, UP + v * 0.4, v, (46, 16, 58), W.BLUE if i % 3 == 0 else MOON if m % 2 else GOLD, "there was a girl inside", 446, 1130)
    h = sit(w, c + UP * 50 - Z * 30, f, MOON, 1.75, ((0.7, 0.6), (0.6, 0.4)), "there was a girl inside")
    for i in range(7):
        for m in range(8):
            a = math.pi * (0.35 + 1.3 * i / 6); v = f * math.cos(a) + s * math.sin(a); p = h + v * (46 + 9 * m) + UP * (40 - 34 * m)
            if np.linalg.norm(p) > 455: fill(w, p, v, UP, (30 + 4 * m, 14, 33), W.BLUE if m == 7 else BAMBOO if False else MOON, "there was a girl inside", 446, 1130)
    for (nb, (x, z, r, y1)) in enumerate(((-760, -230, 62, 760), (-820, 280, 70, 640), (-560, 660, 66, 700), (-60, 860, 74, 640), (520, 700, 62, 720), (840, 260, 70, 620), (790, -250, 58, 740), (-430, -760, 46, -300))):      # he was old and he cut bamboo, that was his job
        stem(x, z, r, -900, y1, False, "he cut bamboo and that was his job", False, (GOLD, BAMBOO, MOON)[nb % 3])
        for k in range(4):
            y = y1 - 90 - 210 * k
            for g in (-1, 1):
                a = 1.7 * k + x + (0 if g > 0 else 2.2); d = P(math.cos(a), 0.45, math.sin(a)); root = P(x, y, z) + P(math.cos(a), 0, math.sin(a)) * r
                for j in range(4):
                    p = root + d * (34 + 44 * j)
                    if 560 < np.linalg.norm(p) < 1100:
                        fill(w, p, UP, d, (13, 13, 43), GOLD, "he cut bamboo and that was his job", 446, 1130)
                        for q in (-1, 1): e = W.unit(np.cross(UP, d) * q + d * 0.8 - UP * 0.5); pp = p + e * 50; fill(w, pp, np.cross(e, d), e, (22, 13, 72), W.BLUE if j == 3 else BAMBOO, "he cut bamboo and that was his job", 446, 1130) if np.linalg.norm(pp) < 1112 else None
    c = P(560, -860, -520); f = W.unit(P(-0.8, 0, 0.35)); man(w, c, UP, f, BAMBOO, 1.6, ((0.4, 1.2), (0.6, 0.9)), 0.1, hat=W.BLUE, part="he was old")
    ax = c + UP * 330 + f * 60; rod(ax, ax + UP * 150 - f * 20, 17, GOLD, "so he cut it", 40); fill(w, ax + UP * 150 + f * 40, np.cross(UP, f), f, (62, 14, 100), W.BLUE, "so he cut it", 446, 1130)
    gp = P(-330, -850, -640)                                                 # bring me a branch that has got jewels on it
    for m in range(4): fill(w, gp + P(8 * m * m * 0.5, 50 * m, 0), Z, UP, (20, 20, 48), GOLD, "she gave them all things to do", 446, 1130)
    for j in range(7): a = 1.1 * j; q = gp + P(20 + math.cos(a) * 80, 120 + 22 * j, math.sin(a) * 60); ball(q, 20, (MOON, W.BLUE, GOLD)[j % 3], "she gave them all things to do", 8, 13)
    for m in range(3):
        for i in range(12): a = math.tau * i / 12; r = 50 + 24 * m; fill(w, P(180 + math.cos(a) * r, -880 + 32 * m, -720 + math.sin(a) * r), P(math.cos(a), -0.7, math.sin(a)), UP + P(math.cos(a), 0, math.sin(a)) * 0.7, (math.tau * r / 12 * 0.9, 14, 34), W.BLUE if m == 2 else MOON, "she gave them all things to do", 446, 1130)
    for n in range(5):                                                       # they are coming to get me, on clouds
        cc = P(-420 + 220 * n, 820 + 60 * math.sin(2 * n), -430 + 70 * abs(n - 2)); cc = cc * min(1, 990 / np.linalg.norm(cc))
        for j in range(4): ball(cc + P(-84 + 56 * j, 14 * math.sin(3 * j + n), 14 * (j % 2)), (46, 30, 44), MOON, "they were coming to get her", 18, 13, lambda q: W.BLUE if q[1] < -0.5 else MOON)
        if n % 2 == 0 or n == 1: T.limb(w, [cc + UP * 40, cc + UP * 96], 20, W.BLUE, 28); ball(cc + UP * 122, 20, W.BLUE, "they were coming to get her", 8, 13)
    for i in range(-14, 15):
        for k in range(-14, 13):
            p = P(66 * i, -935, 66 * k)
            if np.linalg.norm(p) < 1112 and (i + 2 * k) % 4: fill(w, p, UP, X, (62, 13, 62), W.BLUE if (i + k) % 5 == 0 else MOON if i % 3 == 0 else BAMBOO, "the floor was all leaves", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was a girl inside", "it was shining out of the middle of it", "so he cut it", "he was old", "limb", "she gave them all things to do", "they were coming to get her", "one of the bamboos had got a light on", "he cut bamboo and that was his job", "the floor was all leaves")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "her": eye([200, -260, -1290], [0, -260, -200], 78),
    "him": eye([1020, -420, -740], [200, -420, -200], 90),
    "clouds": eye([-560, 760, -960], [0, 300, 0], 98),
}
PARTS = {"nucleus": "Torchlady", "membrane": "Pines", "cytoplasm": ("Leaf", "even"), "sky": "Bringingalamp"}
FLORA = [
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Weta", "Space", 4), ("Stegosaur", "Charge", 2), ("Tyrannosaurus", "Mass", 2), ("Leopard", "Charge", 2), ("Ammon", "Time", 3))]
HIVES = []
