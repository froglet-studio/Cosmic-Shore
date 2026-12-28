"""He is going down the wall and he is going down it head first.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hedoesnotusethestairs"
SEED = 3284
NAME = "It Is Better if You Shave in the Morning"
DESCRIPTION = "He only came about a house. The old man wanted to buy one, in London, and there were some papers to sign. And the old man was ever so polite. He carried the bags. And he had got cold hands, and he did not eat anything, he said that he had already had his. And there were no servants. And in the morning he was shaving, and somebody said good morning right behind him, and there was nobody in the mirror. And all of the doors were locked. So that night he leaned out of the window to get some air. And underneath him, in another window, there was a head. And it came out. And then all the rest of him came out, and he went down the wall. He went down it on his front, with his head at the bottom, and his cloak was all spread out round him like wings. And he held on to the stones with his fingers and his toes. Like a lizard does. And it was a thousand feet down. And the wolves were singing. And he had said, listen to them. And the next day there were three ladies, and they were not even ladies."
SUBJECT = "Dracula by Bram Stoker: Count Dracula crawling face down the castle wall like a lizard with his cloak spread like wings, Jonathan Harker watching from the window, the Transylvanian castle, wolves howling, bats"
ORIGIN = {
    "maker": "an architect, seven hundred years ago",
    "today": "he is about halfway",
    "needs": "a mirror",
}
LAMP, CLOAK, STONE = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for h in range(29):                                                       # it was a thousand feet down
        y = 1010 - 72 * h
        for i in range(-9, 10):
            x = (i + 0.5 * (h % 2)) * 76; z = 210 + 26 * math.sin(i * 1.7 + h * 0.9) + 0.00022 * x * x * 1.0; p = P(x, y, z); lim = 700 - 0.16 * y
            if math.hypot(x, y) < 452 or abs(x) > lim or np.linalg.norm(p) > 1090: continue
            fill(w, p, -Z + X * x * 0.0004, X, (66, 15, 71), W.BLUE if (i * 7 + h * 3) % 11 == 0 else LAMP if (i * 5 + h * 11) % 17 == 0 else STONE, "he held on to the stones", 446, 1130)
    for i in range(34): a = math.tau * i / 34; v = P(math.cos(a), math.sin(a), 0); [fill(w, v * (468 + 40 * m) + Z * (110 - 70 * m), v - Z * 0.5, P(-v[1], v[0], 0), (62, 34, 80 + 6 * m), W.BLUE if i % 5 == 0 and m else (LAMP, STONE)[m], "so he leaned out of the window", 446, 1130) for m in (0, 1)]
    for sx, hh in ((-1, 5), (1, 3)):                                          # there were quite a lot of towers
        o = P(sx * 560, 560, 330); [fill(w, o + P(math.cos(b) * 110, 62 * m, math.sin(b) * 110), P(math.cos(b), 0, math.sin(b)), UP, (82, 24, 58), LAMP if m == hh - 2 and j % 3 == 0 else W.BLUE if m == hh - 1 else STONE, "and all of the doors were locked", 446, 1130) for m in range(hh) for j, b in enumerate([math.tau * q / 8 for q in range(8)])]; [fill(w, o + P(math.cos(b) * (118 - 30 * m), 62 * hh + 46 * m, math.sin(b) * (118 - 30 * m)), P(math.cos(b), 0.6, math.sin(b)), UP - P(math.cos(b), 0, math.sin(b)) * 0.6, (88 - 22 * m, 18, 56), CLOAK if m % 2 == 0 else LAMP, "and all of the doors were locked", 446, 1130) for m in range(4) for b in [math.tau * q / 8 for q in range(8)]]
    ax = P(60, 0, 0)                                                          # his cloak was all spread out round him like wings
    for g in (-1, 1):
        for i in range(17):
            t = i / 16; a = 1.30 - 1.38 * t; R = 1 / math.hypot(math.cos(a), math.sin(a) / 0.46); d = P(g * math.cos(a), math.sin(a), 0); sc = R * (1 - 0.22 * abs(math.sin(t * math.pi * 3)))
            for m in range(9):
                r = (96 + 90 * m) * sc; p = P(30, -690, -10) + d * r + Z * (-50 * math.sin(math.pi * (m + 1) / 10) - 14 * math.cos(t * 19)); fill(w, p, -Z, d, (r * 0.0863 * 0.93, 26, 82 * sc), LAMP if m == 8 else W.BLUE if i in (5, 11) else CLOAK, "his cloak was all spread out round him like wings", 446, 1130) if np.linalg.norm(p) < 1105 and r * 0.08 > 9 else None
    c0 = P(30, -520, -90); c1 = P(30, -740, -230)                             # he went down it on his front with his head at the bottom
    tube(w, [c0, (c0 + c1) / 2 - Z * 30, c1], [56, 74, 70], STONE, "with his head at the bottom", 10, 40, lambda t, k: CLOAK if k % 2 else STONE)
    h = P(30, -800, -400); ball(h, (112, 136, 104), W.BLUE, "with his head at the bottom", 30, 14, lambda q: CLOAK if q[1] < -0.62 or q[2] > 0.3 else W.BLUE)
    for g in (-1, 1):
        ball(h + P(42 * g, -8, -98), 25, LAMP, "good morning", 11, 12); fill(w, h + P(44 * g, -56, -94), -Z, X + UP * g * 0.5, (18, 20, 56), CLOAK, "good morning", 446, 1130); fill(w, h + P(22 * g, 70, -90), -Z, UP, (18, 18, 56), LAMP, "good morning", 446, 1130); fill(w, h + P(128 * g, -14, 0), -Z, UP - X * g * 0.4, (28, 26, 92), W.BLUE, "good morning", 446, 1130)
        ar = [c1 + P(g * 60, 0, 0), P(30 + g * 330, -720, -300), P(30 + g * 400, -860, -300)]; tube(w, ar, [44, 36, 28], STONE, "like a lizard does", 8, 38, lambda t, k: CLOAK if k % 2 else STONE)
        for j in range(5): d = W.unit(P(0.5 * (j - 2), -1, -0.1)); [fill(w, ar[2] + d * (30 + 28 * m), -Z, d, (15 - 2 * m, 18, 27), LAMP if m == 2 else W.BLUE, "like a lizard does", 446, 1130) for m in range(3)]
        lg = [c0 + P(g * 40, 20, 0), P(30 + g * 180, -560, -230), P(30 + g * 150, -440, -260)]; tube(w, lg, [44, 34, 28], CLOAK, "like a lizard does", 8, 38, lambda t, k: STONE if k % 2 else CLOAK); fill(w, lg[2] + UP * 40, -Z, UP, (50, 40, 70), LAMP, "like a lizard does", 446, 1130)
    c = P(-330, 330, -90); c = P(-400, 300, -60); man(w, c, UP, W.unit(P(0.4, -0.2, -0.9)), LAMP, 1.35, ((1.4, 0.7), (2.1, 0.7)), 0.0, hat=None, part="he was shaving"); [fill(w, c + P(150, 250 + 0 * k, -120) + P(math.cos(b), math.sin(b), 0) * 44, -Z, P(-math.sin(b), math.cos(b), 0), (18, 16, 26), CLOAK, "and there was nobody in the mirror", 446, 1130) for k in (0,) for b in [math.tau * j / 10 for j in range(10)]]; fill(w, c + P(150, 250, -110), -Z, UP, (62, 12, 62), W.BLUE, "and there was nobody in the mirror", 446, 1130)
    for n, (x, z) in enumerate(((-700, 60), (690, 30), (-480, 480), (500, 470))): beast(w, P(x, -910 + 60 * (n % 2), z), UP, W.unit(P(-x, 0, 300)), (STONE, CLOAK)[n % 2], 0.62, neck=(40, 100), trim=LAMP, part="listen to them")
    for n in range(15):                                                       # and there were some bats
        a = n * W.GOLDEN; p = P(math.cos(a) * (620 + 24 * n), 60 + 66 * (n * 7 % 13) - 40, -240 - 34 * (n % 6)); p = p * min(1, 1040 / np.linalg.norm(p)); fill(w, p, -Z, UP, (26, 24, 44), LAMP, "and there were three ladies", 446, 1130); [fill(w, p + P(g * (28 + 32 * m), 14 * (1 - abs(m - 1)) - 6 * m, 0), -Z, X * g + UP * 0.5 * (1 - m), (44 - 11 * m, 13, 32), CLOAK, "and there were three ladies", 446, 1130) for g in (-1, 1) for m in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "good morning", "with his head at the bottom", "like a lizard does", "and there was nobody in the mirror", "he was shaving", "listen to them", "and there were three ladies", "his cloak was all spread out round him like wings", "limb", "so he leaned out of the window")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "count": eye([-300, -700, -1160], [20, -640, 0], 80),
    "up": eye([620, -820, -860], [0, -160, 0], 96),
    "window": eye([-760, 520, -900], [-160, 160, 0], 82),
}
PARTS = {"nucleus": "Vampire", "membrane": "Bats", "cytoplasm": ("Bat", "streams"), "sky": "Sierra"}
FLORA = [
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Cherry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bison", "Charge", 2), ("Sagittarius", "Time", 4), ("Stag", "Time", 2), ("Hornet", "Space", 4), ("Merops", "Mass", 4))]
HIVES = []
