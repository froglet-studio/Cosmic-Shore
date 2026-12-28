"""It goes round because it is blowing out of both its elbows.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasonlyforshowingpeople"
SEED = 3251
NAME = "He Did Not Think That It Was for Anything"
DESCRIPTION = "He made all sorts of things. He made a door for a temple that opened by itself when you lit the fire. He made a machine, and you put a coin in it and it gave you some holy water, and that was two thousand years ago. He made a whole theatre that did a play with nobody in it. And he made this one. It is a pot with a lid on, and there is a fire under it, and two pipes come up out of the lid, and there is a ball in between. And the ball has got two elbows. And the water boils and the steam goes up the pipes and into the ball, and it comes out of the elbows, one that way and one the other way. And it goes round. It goes round and round as fast as anything. It was a steam engine. He had done it. He could have had trains. And he looked at it, and he wrote down how you do it, and he put, this is a good one for parties. And he got on with something else. And it was one thousand seven hundred years."
SUBJECT = "Hero of Alexandria's aeolipile, the first steam engine, 1st century AD: a bronze ball spinning on two pipes over a covered cauldron and a fire, with bent jets blowing steam, and his coin-in-the-slot machine and temple doors"
ORIGIN = {
    "maker": "a man who had already done the doors",
    "today": "it is the only one going",
    "needs": "somebody to say, what about trains",
}
TEMPLE, BRONZE, STEAM = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for i in range(360):                                                     # there is a ball in between
        g = i * W.GOLDEN; y = 1 - 2 * (i + 0.5) / 360; r = math.sqrt(1 - y * y); q = P(y, math.cos(g) * r, math.sin(g) * r)
        if q[2] < -0.34 and math.hypot(q[0] / 0.80, q[1] / 0.80) < 1: continue
        fill(w, q * 505, q, X - q * q[0], (68, 13, 70), W.BLUE if i % 12 == 0 or abs(q[0]) < 0.05 else BRONZE, "there is a ball in between", 446, 1130)
    for i in range(30):                                                      # with a rim round where you see in
        a = math.tau * i / 30; fill(w, P(math.cos(a) * 412, math.sin(a) * 412, -310), P(math.cos(a), math.sin(a), -1), P(-math.sin(a), math.cos(a), 0), (54, 26, 82), W.BLUE if i % 5 == 0 else TEMPLE, "there is a ball in between", 446, 1130)
    for e in (-1, 1):                                                        # the ball has got two elbows
        tube(w, [P(0, e * 500, -60), P(0, e * 690, -60), P(e * 60, e * 770, -60), P(e * 230, e * 775, -60)] if e > 0 else [P(0, -500, -60), P(0, -640, -60), P(-60, -712, -60), P(-230, -716, -60)], [78, 66, 60, 44], BRONZE, "the ball has got two elbows", 12, 44, lambda t, g: W.BLUE if g % 4 == 0 or t > 2.8 else BRONZE)
        y0 = 775 if e > 0 else -716
        for i in range(64):                                                  # one that way and one the other way
            t = (i + 0.5) / 64; a = 2.4 * i; r = 30 + 150 * t; x = e * (270 + 640 * t); y = y0 - e * 330 * t * t; p = P(x, y + math.cos(a) * r, -60 + math.sin(a) * r)
            if 560 < np.linalg.norm(p) < 1108: fill(w, p, P(0.3 * e, math.cos(a), math.sin(a)), P(e, -e * 0.8 * t, 0.5 * math.sin(a)), (34 + 40 * t, 15, 50 + 26 * t), W.BLUE if i % 4 == 0 else STEAM, "it comes out of the elbows", 446, 1130)
        tube(w, [P(e * 740, -830, 40), P(e * 790, -480, 40), P(e * 780, -140, 30), P(e * 700, 0, 0), P(e * 540, 0, 0)], [54, 50, 50, 52, 46], TEMPLE, "two pipes come up out of the lid", 11, 50, lambda t, g: BRONZE if int(t * 5) % 5 == 0 else W.BLUE if g % 5 == 0 else TEMPLE)      # two pipes come up out of the lid
        for i in range(14): a = math.tau * i / 14; fill(w, P(e * 575, math.cos(a) * 88, math.sin(a) * 88), P(e, 0, 0), P(0, math.cos(a), math.sin(a)), (38, 34, 60), W.BLUE if i % 2 else BRONZE, "two pipes come up out of the lid", 446, 1130)
    for m in range(3):                                                       # it is a pot with a lid on
        r = 840 - 60 * m; n = 46
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a)); p = P(v[0] * r, -790 - 58 * m, v[2] * r * 0.72)
            if np.linalg.norm(p) < 1112: fill(w, p, v - UP * 0.3 * m, UP + v * 0.3 * m, (math.tau * r * 0.86 / n * 0.96, 14, 56), W.BLUE if (i + m) % 6 == 0 else BRONZE if m else TEMPLE, "it is a pot with a lid on", 446, 1130)
    for i in range(-12, 13):
        for k in range(-9, 10):
            x, z = 66 * i, 64 * k
            if (x / 800) ** 2 + (z / 570) ** 2 < 1 and (abs(x) > 130 or abs(z + 60) > 130): fill(w, P(x, -790 + 40 * (1 - (x / 800) ** 2 - (z / 570) ** 2), z), UP, X, (63, 13, 61), W.BLUE if (i + k) % 6 == 0 else TEMPLE if (abs(i) + abs(k)) % 4 == 0 else BRONZE, "it is a pot with a lid on", 446, 1130)
    for n in range(30):                                                      # there is a fire under it
        a = math.tau * n / 30; r = 430 + 70 * (n % 3); b = P(math.cos(a) * r, -965, math.sin(a) * r * 0.75)
        for g in range(3): c = math.tau * g / 3 + n; p = b + P(math.cos(c), 0, math.sin(c)) * 20 + UP * (16 * (n % 3)); fill(w, p, P(math.cos(c), 0, math.sin(c)), UP + X * 0.2 * math.sin(n), (30, 13, 74), STEAM if g == 2 else W.BLUE if g == 1 and n % 2 else TEMPLE, "there is a fire under it", 446, 1130) if np.linalg.norm(p) < 1105 else None
    c = P(-430, -690, -640); f = W.unit(P(0.5, 0, 0.7)); s = np.cross(UP, f); man(w, c, UP, f, STEAM, 1.65, ((0.6, 1.3), (0.8, 0.9)), 0.1, hat=W.BLUE, part="he wrote down how you do it")      # he looked at it and he wrote down how you do it
    for m in range(4):
        r = 74 + 13 * m
        for i in range(11): a = math.tau * (i + 0.5 * (m % 2)) / 11; v = f * math.cos(a) + s * math.sin(a); fill(w, c + v * r + UP * (210 - 52 * m), v, UP + v * -0.2, (math.tau * r / 11 * 0.95, 14, 50), W.BLUE if m == 3 or i % 4 == 0 else STEAM, "he wrote down how you do it", 446, 1130)
    fill(w, c + f * 190 + UP * 230, -f + UP * 0.6, s, (110, 13, 84), W.BLUE, "he wrote down how you do it", 446, 1130)
    for i in range(3): fill(w, c + f * 178 + UP * (252 - 22 * i), -f + UP * 0.6, s, (13, 13, 66), TEMPLE, "he wrote down how you do it", 446, 1130)
    vm = P(430, -640, -640)                                                  # you put a coin in it and it gave you some holy water
    for m in range(4):
        for g in range(8): a = math.tau * (g + 0.5) / 8; v = P(math.cos(a), 0, math.sin(a)); fill(w, vm + v * 90 + UP * 66 * m - UP * 60, v, UP, (72, 24, 63), W.BLUE if m == 3 else BRONZE if (g + m) % 4 == 0 else TEMPLE, "you put a coin in it", 446, 1130)
    fill(w, vm + UP * 230, UP, X, (170, 24, 170), BRONZE, "you put a coin in it", 446, 1130); fill(w, vm + UP * 262, Z, UP, (72, 16, 40), W.BLUE, "you put a coin in it", 446, 1130)
    for i in range(10): a = math.tau * i / 10; fill(w, vm + P(math.cos(a) * 24, 330 + math.sin(a) * 24, 0), -Z, P(math.cos(a), math.sin(a), 0), (17, 16, 26), BRONZE if i % 2 else W.BLUE, "you put a coin in it", 446, 1130)
    for m in range(3): fill(w, vm + P(-40, -20 - 40 * m, -126 - 5 * m * m), -Z, UP, (18, 13, 38), STEAM, "you put a coin in it", 446, 1130)
    for i in range(6):                                                       # he made a door for a temple that opened by itself
        x = 250 * (i - 2.5)
        for m in range(13):
            p = P(x * 0.94, -560 + 78 * m, 800 - 0.0002 * x * x)
            if np.linalg.norm(p) < 1105:
                for g in range(6): a = math.tau * g / 6; fill(w, p + P(math.cos(a), 0, math.sin(a)) * 40, P(math.cos(a), 0, math.sin(a)), UP, (40, 18, 74), W.BLUE if g % 3 == 0 else TEMPLE, "he made a door for a temple that opened by itself", 446, 1130) if np.linalg.norm(p + P(math.cos(a), 0, math.sin(a)) * 40) < 1108 else None
    for e in (-1, 1):
        for i in range(11): p = P(e * (30 + 62 * i), 745 - 21 * i, 760); fill(w, p, -Z, X - UP * 0.34 * e, (50, 70, 64), W.BLUE if i % 4 == 0 else TEMPLE, "he made a door for a temple that opened by itself", 446, 1130) if 600 < np.linalg.norm(p) < 1108 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he wrote down how you do it", "you put a coin in it", "limb", "the ball has got two elbows", "there is a ball in between", "two pipes come up out of the lid", "it comes out of the elbows", "it is a pot with a lid on", "there is a fire under it", "he made a door for a temple that opened by itself")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hero": eye([-480, -360, -1270], [-80, -380, -200], 82),
    "jet": eye([900, 640, -820], [160, 260, 0], 92),
    "coin": eye([780, -360, -1130], [200, -420, -200], 82),
}
PARTS = {"nucleus": "Barrelorgan", "membrane": "Steam", "cytoplasm": ("Drop", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ginkgo", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Corythosaurus", "Space", 2), ("Dryocopus", "Charge", 4), ("WeaverBird", "Mass", 4), ("Opisthocomus", "Time", 4), ("Parasaurolophus", "Charge", 2))]
HIVES = []
