"""It is a dragon and it is going to get a drink.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadgotuptheresomehow"
SEED = 3370
NAME = "He Never Asked How Much of Him There Was"
DESCRIPTION = "He used to be a man. And he had a brother, and their dad got a lot of gold, and he did not want to share it. So he put it in a heap and he lay on it. And he lay on it for that long that he went like that. And his brother found a boy, and he was a strong boy, and he said, you want to be famous. And he made him a sword, and he hit the anvil with it, and it broke. And he made him another one. And the third one went through the anvil. And he said, now, every morning he goes for a drink, he has always gone the same way, and there is a groove. So you dig a hole in it, and you get in the hole, and you wait until he goes over. And an old man came past with one eye. And he said, how many holes have you dug. And he said, one. And he said, I would dig a few more, for it to run into, or you will drown. And he had not thought of that. His friend had not said. And so he got in. And in the morning the ground shook, and there was a lot of puffing, and it spat all over the place. And it went dark. And it was going over him, and it was going over him, and there was so much of it. And he waited until he could hear a heart. And he pushed up as hard as he could. And it all stopped. And a very old voice said, who is down there."
SUBJECT = "Sigurd kills the dragon Fafnir from a pit, Volsunga saga: Regin the smith, the sword Gram reforged, the trail to the water, Odin's advice to dig several trenches, the hoard of gold, the dragon's heart."
ORIGIN = {
    "maker": "his own dad's gold",
    "today": "it has gone dark",
    "needs": "a lot more holes",
}
SCALE, GROUND, GOLD = W.TEAMS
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
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, 16, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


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
    path = [P(-420, -720, -640), P(-760, -640, -470), P(-960, -430, -130), P(-900, -60, 170), P(-700, 330, 200), P(-380, 600, 90), P(0, 690, 0), P(380, 600, -60), P(690, 330, -140), P(800, 0, -330), P(690, -290, -530), P(500, -470, -680)]      # there was so much of it
    rad = [22, 52, 88, 124, 152, 172, 178, 170, 150, 122, 98, 92]
    tube(w, path, rad, SCALE, "there was so much of it", 17, 58, lambda t, k: W.BLUE if k % 4 == 0 else SCALE)
    for m in range(26):                                                       # and it was going over him
        t = m / 25 * (len(path) - 1.001); i = int(t); u = t - i; p = path[i] * (1 - u) + path[i + 1] * u; R = rad[i] * (1 - u) + rad[i + 1] * u; v = W.unit(p * P(1, 1, 0.3)); d = W.unit(path[i + 1] - path[i]); [fill(w, p + v * (R + 26 + 38 * q), np.cross(v, d), v, (60 - 24 * q, 20, 40), GOLD if q else W.BLUE, "and it was going over him", 446, 1130) for q in range(2) if np.linalg.norm(p + v * (R + 60)) < 1110]
        if 7 < m < 21: [fill(w, p - v * (R - 8 + 10) , -v, d, (150 - 34 * q, 34, 40), GOLD, "you could hear a heart", 446, 1130) for q in (0,)]
    hd = P(440, -560, -760); f = W.unit(P(-0.75, -0.35, -0.35)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)      # every morning he goes for a drink
    ball(hd, (108, 88, 104), SCALE, "he goes for a drink", 40, 15); tube(w, [hd + f * 70, hd + f * 170, hd + f * 260], [78, 60, 46], SCALE, "he goes for a drink", 11, 42, lambda t, k: W.BLUE if k == 2 else SCALE)
    for g in (-1, 1): fill(w, hd + s * g * 74 + u * 62 + f * 40, s * g + u * 0.4 + f * 0.4, f, (38, 24, 46), GOLD, "he goes for a drink", 446, 1130); tube(w, [hd + s * g * 60 + u * 70 - f * 40, hd + s * g * 110 + u * 160 - f * 120, hd + s * g * 100 + u * 250 - f * 130], [28, 20, 11], GOLD, "he goes for a drink", 6, 40, lambda t, k: W.BLUE if k % 2 else GOLD); [fill(w, hd + f * (150 + 34 * q) + s * g * 52 - u * 44, s * g, u, (15, 13, 36), W.BLUE, "he goes for a drink", 446, 1130) for q in range(4)]
    for g, x, z in ((-1, -640, 330), (1, 640, -30)): tube(w, [P(x, 330, z), P(x * 1.25, 60, z - 40), P(x * 1.1, -190, z - 100), P(x * 1.12, -330, z - 160)] if g < 0 else [P(560, 400, 140), P(780, 160, 260), P(700, -190, 230), P(720, -420, 160)], [92, 72, 52, 44], SCALE, "he goes for a drink", 10, 50, lambda t, k: GOLD if t > 0.9 else W.BLUE if k % 4 == 2 else SCALE)
    gy = lambda x, z: -770 + 0.0002 * (x * x) * 0.5 + 22 * math.sin(x * 0.014 + z * 0.01)      # so you dig a hole in it and you get in the hole
    pits = ((0, -430, 170), (-300, -560, 90), (300, -330, 90), (-180, -180, 84))
    for x in range(-12, 13):
        for z in range(-11, 9):
            p = P(x * 78, gy(x * 78, z * 78), z * 78)
            if any(math.hypot(p[0] - a, p[2] - b) < R for a, b, R in pits) or np.linalg.norm(p) > 1108: continue
            fill(w, p, P(0.2 * math.sin(x * 2 + z), 1, 0.2 * math.cos(z * 3 + x)), X, (74, 13, 74), W.BLUE if (x * 2 + z * 3) % 9 == 0 else GROUND, "there was a groove", 446, 1130)
    for a, b, R in pits: k = round(math.tau * R / 52); [fill(w, P(a + math.cos(q) * R, gy(a, b) + 14 - 58 * h, b + math.sin(q) * R), P(-math.cos(q), 0.6 if h == 0 else 0, -math.sin(q)), UP, (48, 20, 54), W.BLUE if h == 0 else GROUND, "you get in the hole", 446, 1130) for h in range(3) for q in [math.tau * z / k for z in range(k)]]
    c = P(0, -960, -440); k0 = 2.0; man(w, c, UP, P(0.1, 0, -1), GOLD, k0, ((0.35, 1.35), (0.35, 1.35)), 0.3, part="the third one went through the anvil"); sw = c + P(0, 420, -60); d = W.unit(P(0, 1, 0.10)); [fill(w, sw + X * 38 * q, -Z, X, (24, 24, 35), W.BLUE, "the third one went through the anvil", 446, 1130) for q in (-2, -1, 0, 1, 2)]; [fill(w, sw + d * (30 + 50 * m), -Z, d, (38 - 5 * max(0, m - 1) * 1.5, 15, 47), GOLD if m % 2 else W.BLUE, "the third one went through the anvil", 446, 1130) for m in range(5) if np.linalg.norm(sw + d * (30 + 50 * m)) > 452]
    for i in range(150): a = i * W.GOLDEN; r = 330 * math.sqrt((i + 0.5) / 150); p = P(-430 + math.cos(a) * r * 1.2, gy(-430, 330) + 40 + 230 * (1 - r / 330), 430 + math.sin(a) * r * 0.9); fill(w, p, P(math.cos(a) * 0.6 + 0.4 * math.sin(i * 3), 1, math.sin(a) * 0.6 + 0.4 * math.cos(i * 2)), P(math.cos(i), 0, math.sin(i)), (46, 26, 46), W.BLUE if i % 7 == 0 else GOLD, "his dad got a lot of gold", 446, 1130) if np.linalg.norm(p) < 1100 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the third one went through the anvil", "he goes for a drink", "limb", "and it was going over him", "you could hear a heart", "his dad got a lot of gold")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "him": eye([-60, -420, -1540], [0, -600, 0], 62),
    "head": eye([1080, -160, -1120], [260, -260, 0], 78),
    "above": eye([-760, 640, -1020], [0, -100, 0], 86),
}
PARTS = {"nucleus": "Nearlydone", "membrane": "Thistles", "cytoplasm": ("Axe", "even"), "sky": "Woodland"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phyllosoma", "Space", 4), ("Platypus", "Charge", 3), ("Anteater", "Mass", 4), ("Hylobates", "Time", 4), ("Echidna", "Mass", 3))]
HIVES = []
