"""He is telling off the sea.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "threehundredslaps"
SEED = 3218
NAME = "It Had Been Very Naughty"
DESCRIPTION = "He was a king and he had got the biggest army that there ever was, and it was so big it took seven days for it all to go past. And there was a bit of sea in the way. So they made a bridge, and it was made out of ropes, and there was a storm and it broke. And he was so cross. And he said, that sea has got to be smacked. And he meant it. They had to do it three hundred times, with whips. And they threw in some handcuffs. And they had to shout at it as well, they had to say, you are a horrible salty river and nobody is ever going to give you a present. And there were men stood there in a row in the water, and they were hitting it. And it was just being the sea. And then they did another bridge and they made it out of boats this time, all next to each other, hundreds of them, and he sat on a white chair to watch. And that one stayed up. And I bet he thought it was because of the smacking."
SUBJECT = "Xerxes has the Hellespont whipped three hundred lashes and throws fetters into the sea, bridge of boats, Herodotus"
ORIGIN = {
    "maker": "an army that takes seven days to go past",
    "today": "it is only being the sea",
    "needs": "somebody to say sorry to it",
}
SEA, BRIDGE, KING = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for i in range(-9, 10):                                                  # a big wave, bending over
        a = i / 9
        for m in range(26):
            u = m / 25; th = -1.75 + 3.55 * u; R = 575 + 40 * math.sin(2.2 * a + 5 * u)
            x = a * 640 * (1 - 0.25 * u * abs(a)); y = R * math.sin(th) + 40; z = R * math.cos(th) * 0.95
            p = P(x, y, z); q = np.linalg.norm(p)
            if 480 < q < 1112: fill(w, p, P(0.1 * a, math.sin(th), math.cos(th)), P(0, math.cos(th), -math.sin(th)), (58, 18, 76), W.BLUE if (i + 9) % 4 == 0 or m == 25 else SEA, "a big wave", 446, 1130)
        for m in range(4):                                                   # and the end of it, all in bits
            p = P(a * 480 + 14 * math.sin(m * 2 + i), 560 - 62 * m - 30 * abs(a), -330 - 34 * m + 20 * (i % 2))
            if 480 < np.linalg.norm(p) < 1112: fill(w, p, -Z, UP - X * 0.35 * a, (40 - 6 * m, 14, 58), W.BLUE if m > 0 else SEA, "it was just being the sea", 446, 1130)
    for m in range(9):
        R = 430 + 74 * m; n = round(math.tau * R / 80)
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; p = P(math.cos(a) * R, -560 - 24 * m + 22 * math.sin(5 * a + 0.8 * m), math.sin(a) * R)
            if 520 < np.linalg.norm(p) < 1112: fill(w, p, UP + P(math.cos(a), 0, math.sin(a)) * 0.3 * math.sin(0.8 * m), P(-math.sin(a), 0, math.cos(a)), (72, 16, math.tau * R / n * 0.9), W.BLUE if m % 3 == 2 else SEA, "there was a bit of sea in the way", 446, 1130)
    for e in (-1, 1):                                                        # and they threw in some handcuffs
        c = P(e * 330, -40, -545); n0 = W.unit(P(e * 0.35, 0.1, -1)); x, y = W.tangent_pair(n0)
        for r in (0, 1):
            for i in range(22):
                a = math.tau * i / 22; v = x * math.cos(a) + y * math.sin(a); fill(w, c + v * (178 + 34 * r), v if r else -v, np.cross(n0, v), (74, 26, math.tau * (178 + 34 * r) / 22 * 0.92), W.BLUE if i % 5 == 0 else KING, "they threw in some handcuffs", 446, 1130)
    for j in range(7):
        t = (j + 0.5) / 7; c = P(-120 + 240 * t, -40 - 70 * math.sin(math.pi * t), -640); o = UP if j % 2 else Z
        for g in range(8):
            a = math.tau * g / 8; fill(w, c + X * math.cos(a) * 32 + o * math.sin(a) * 22, X * math.cos(a) + o * math.sin(a), np.cross(X, o), (20, 14, 14), W.BLUE if g % 4 == 0 else KING, "they threw in some handcuffs", 446, 1130)
    for n in range(9):                                                       # there were men stood there in a row in the water
        a = -math.pi / 2 + (n - 4) * 0.26; c = P(math.cos(a) * 800, -790, math.sin(a) * 800); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); s = np.cross(UP, f)
        man(w, c, UP, f, BRIDGE if n % 2 else W.BLUE, 1.35, ((0.3, 1.5), (0.4, 0.3)), 0.4, hat=KING, part="they had to do it three hundred times")
        h = c + UP * 330 + f * 40 - s * 50; ph = 0.7 * n                      # with whips
        pts = [h + f * 60 * j * (0.75 + 0.2 * math.sin(ph)) + UP * (110 * math.sin(math.pi * j / 6 * 1.15 + 0.2)) + s * 26 * math.sin(j + ph) for j in range(7)]
        pts = [p for p in pts if np.linalg.norm(p) > 520]
        if len(pts) > 2: tube(w, pts, [16, 14, 13, 13, 13, 13, 13][:len(pts)], KING, "with whips", 5, 38, lambda t, g: W.BLUE if g % 2 else KING)
    kc = P(-640, 60, -470)                                                   # and he sat on a white chair to watch
    for m in range(13):
        for i in range(6):
            a = math.tau * i / 6; r = 78 + 7 * m; p = kc + P(math.cos(a) * r, -60 - 58 * m, math.sin(a) * r)
            if np.linalg.norm(p) < 1112: fill(w, p, P(math.cos(a), 0, math.sin(a)), UP, (r * 0.98, 30, 54), W.BLUE if (i + m) % 4 == 0 else BRIDGE if m % 3 == 0 else KING, "he sat on a white chair to watch", 446, 1130)
    f = W.unit(P(0.85, 0, -0.35)); s = np.cross(UP, f)
    for i in range(-1, 2):
        fill(w, kc + s * 46 * i - UP * 14, UP, f, (44, 24, 130), W.BLUE, "he sat on a white chair to watch", 446, 1130)
        for m in range(5): fill(w, kc + s * 46 * i - f * 64 + UP * (24 + 52 * m), f, UP, (44, 22, 50), W.BLUE if m % 2 == 0 else KING, "he sat on a white chair to watch", 446, 1130)
    h = sit(w, kc + UP * 14, f, KING, 1.6, ((1.0, 0.95), (0.6, 0.3)), "he was a king and he was so cross")
    for i in range(9):
        a = math.tau * i / 9; fill(w, h + UP * 66 + P(math.cos(a), 0, math.sin(a)) * 40, P(math.cos(a), 0, math.sin(a)), UP, (26, 13, 62), W.BLUE if i % 3 == 0 else BRIDGE, "he was a king and he was so cross", 446, 1130)
    for n in range(16):                                                      # they made it out of boats this time
        a = 0.02 + (math.pi - 0.04) * n / 15; c = P(math.cos(a) * 900, -500 , math.sin(a) * 900); q = np.linalg.norm(c); o = P(math.cos(a), 0, math.sin(a)); t0 = np.cross(UP, o)
        for i in range(-3, 4):
            t = i / 3.4; hw = 50 * math.sqrt(1 - t * t)
            for g in (-1, 1):
                p = c + o * 40 * i + t0 * hw * g + UP * (40 * abs(t) ** 3 - 40)
                if 480 < np.linalg.norm(p) < 1112: fill(w, p, t0 * g - UP * 0.4, o, (52, 15, 38), W.BLUE if i == 0 else BRIDGE, "they made it out of boats this time", 446, 1130)
        for k in range(-1, 2):
            p = c + UP * 26 + t0 * 58 * k; fill(w, p, UP, t0, (140, 18, 55), W.BLUE if k == 0 else BRIDGE, "they made it out of boats this time", 446, 1130)
        if n % 2: 
            for g in (-1, 0, 1): T.limb(w, [c + UP * 44 + t0 * 50 * g, c + UP * 110 + t0 * 50 * g], 17, KING, 30); ball(c + UP * 138 + t0 * 50 * g, 19, W.BLUE, "it took seven days for it all to go past", 9, 13)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was a king and he was so cross", "they threw in some handcuffs", "with whips", "they had to do it three hundred times", "limb", "he sat on a white chair to watch", "it took seven days for it all to go past", "they made it out of boats this time", "it was just being the sea", "a big wave", "there was a bit of sea in the way")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "king": eye([-320, 60, -1290], [-420, 20, -300], 84),
    "whips": eye([700, -420, -1040], [120, -420, -300], 90),
    "boats": eye([900, 560, 420], [0, -160, 100], 104),
}
PARTS = {"nucleus": "Hangingten", "membrane": "Swirl", "cytoplasm": ("Drop", "even"), "sky": "Inthecurl"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 4), ("Swift", "Space", 5), ("Lantern", "Charge", 2))]
HIVES = []
