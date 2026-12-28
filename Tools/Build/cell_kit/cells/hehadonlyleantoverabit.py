"""It is a horse and he must not get off it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadonlyleantoverabit"
SEED = 3410
NAME = "He Said It Had Been Three Weeks at the Most"
DESCRIPTION = "A lady came over the sea on a white horse and it did not get its feet wet. And she had a gold crown on and she said, which one of you is him. And he got up behind her. And they went right out over the top of the waves, and there was a deer going the other way, and a dog after it. And they came to a place where nobody got old. And there was honey, and there was always somebody playing something. And he was there for three weeks. And he said, I would just like to go and see my dad. And she looked at him. And she said, you can have the horse, but do not get off it. She said it three times. Do not put one foot on the ground. And he said, no, all right. And he came up the beach, and it was all different. The house had grass on it. And the people were very small. And he said, where is everybody. And they said, who. And he told them the names. And an old one said, I think there was a story about somebody called that. And there were some men in a valley, a lot of them, and they had a big stone and they could not shift it, and it was going to come down on them. And he said, here, let me. And he leant down out of the saddle and he got one hand under it and he threw it. And there was a strap. And it was gold, and it broke. And the horse looked round. And he was in the air for a little while. And he was three hundred years old before he had finished falling off."
SUBJECT = "Oisin and Niamh in Tir na nOg, Irish legend of the Fianna: the white horse Enbarr over the sea, the broken girth, touches the ground and ages three hundred years, Saint Patrick."
ORIGIN = {
    "maker": "a lady with a gold crown on",
    "today": "he is in the air for a little while",
    "needs": "somebody to say that they knew his dad",
}
HORSE, SEA, GOLD = W.TEAMS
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
    ax = W.unit(P(1, 0.10, -0.10)); hu = W.unit(UP - ax * (UP @ ax)); hs = np.cross(ax, hu)                                    # the horse looked round
    for m in range(15):
        t = -1 + 2 * (m + 0.5) / 15; r = math.sqrt(max(0.05, 1 - t * t)) ** 0.7; k = max(10, round(math.tau * 540 * r / 84))
        for i in range(k):
            a = math.tau * (i + 0.5 * (m % 2)) / k; o = hu * math.sin(a) * 0.96 + hs * math.cos(a) * 0.92; p = ax * t * 760 + o * 540 * r
            if (o * r)[2] < -0.1 and abs(math.sin(a)) < 0.80 and abs(t) < 0.56: continue
            sad = abs(t + 0.02) < 0.24 and math.sin(a) > 0.2
            fill(w, p, W.unit(o + ax * t * 0.5), ax, (math.tau * 540 * r / k * 0.95, 20, 96), GOLD if sad else W.BLUE if (i * 3 + m * 5) % 14 == 0 else HORSE, "you can have the horse but do not get off it", 446, 1130) if 440 < np.linalg.norm(p) < 1095 else None
    for i in range(32): a = math.tau * i / 32; e = P(math.cos(a), math.sin(a), 0); fill(w, P(0, 0, -330) + e * P(480, 452, 0), W.unit(-Z + e * 0.3), e, (84, 30, 68), W.BLUE if i % 4 == 0 else SEA, "you can have the horse but do not get off it", 446, 1130)
    nk = [P(560, 240, -60), P(660, 420, -130), P(670, 580, -200), P(630, 690, -260)]; tube(w, nk, [190, 140, 108, 92], HORSE, "the horse looked round", 14, 50, lambda t, k: W.BLUE if k == 2 else HORSE, 17); hd = P(670, 720, -290); f = W.unit(P(0.82, -0.53, -0.20)); s_ = W.unit(np.cross(UP, f)); up = np.cross(f, s_)
    tube(w, [hd - f * 30, hd + f * 80, hd + f * 190, hd + f * 300], [98, 88, 60, 52], HORSE, "the horse looked round", 12, 36, lambda t, k: GOLD if k in (3, 7) else W.BLUE if t > 0.92 else HORSE, 15); disc(hd + f * 312, f, 46, W.BLUE, "the horse looked round", 22, 13)
    for g in (-1, 1): [fill(w, hd - f * 16 + s_ * g * (46 + 8 * m) + up * (96 + 48 * m), f, up, (60 - 20 * m, 17, 50), HORSE, "the horse looked round", 446, 1130) for m in range(3)]; ball(hd + f * 66 + s_ * g * 84 + up * 34, 22, SEA, "the horse looked round", 14, 12)
    for m in range(15): t = m / 14; p = nk[0] * (1 - t) ** 2 + P(480, 560, -60) * 2 * t * (1 - t) + P(560, 790, -230) * t * t; p = p + UP * 40; [fill(w, p + P(-40 - 40 * q, 20 - 22 * q, 20 * q), P(-0.3, 0, -1), W.unit(P(-0.7, 0.2 - 0.4 * q, 0.2)), (32, 17, 50), W.BLUE if (m + q) % 3 == 0 else GOLD, "the horse looked round", 446, 1130) for q in range(3) if np.linalg.norm(p + P(-40 - 40 * q, 20 - 22 * q, 20 * q)) < 1100]
    for x, z, sw, bd_ in ((560, -260, 1, 1), (470, 260, 1.3, 1), (-520, -230, -0.6, 0), (-600, 240, -1.0, 0)): b = P(x, -330, z); tube(w, [b, b + P(110 * sw, -160, -20), b + P((60 if bd_ else 170) * sw, -330, -20), b + P((-40 if bd_ else 210) * sw, -440, -10)], [104, 66, 44, 50], HORSE, "it did not get its feet wet", 11, 46, lambda t, k: GOLD if t > 0.88 else HORSE)
    for q in range(6): z = (q - 2.5) * 26; tube(w, [P(-740, 120, z), P(-880, 200, z * 2), P(-960, 60, z * 3), P(-950, -160, z * 3.6), P(-900, -330, z * 4)], [22, 38, 40, 30, 10], GOLD, "the horse looked round", 7, 50, lambda t, k, q=q: W.BLUE if (k + q) % 4 == 0 else GOLD)
    mc = P(-330, -170, -700); a1 = W.unit(P(-0.6, 0.72, -0.1))                                         # there was a strap and it broke
    sd = P(-60, 520, -200); [fill(w, sd + P(x * 74, -abs(x) * 26 + 20, z * 74), UP + P(0.3 * x, 0, 0), X, (71, 34, 71), W.BLUE if abs(x) == 2 else GOLD, "there was a strap and it broke", 446, 1130) for x in range(-2, 3) for z in range(-1, 3)]; [fill(w, P(-90 + 12 * m * m, 420 - 74 * m, -430 - 22 * m + 5 * m * m), P(0.3, 0.2, -1), W.unit(P(-0.24 * m, 1, 0.2)), (46, 15, 72), W.BLUE if m == 5 else GOLD, "there was a strap and it broke", 446, 1130) for m in range(6) if np.linalg.norm(P(-90 + 12 * m * m, 420 - 74 * m, -430 - 22 * m)) > 480]
    c = P(-230, -330, -630); u1 = W.unit(P(-0.80, -0.50, -0.1)); k = 1.9; man(w, c - u1 * 60, u1, W.unit(P(0.4, -0.7, -0.6)), SEA, k, ((0.9, 1.6), (1.2, 1.4)), 0.9, hat=None, part="he was in the air for a little while")
    hdm = c - u1 * 60 + u1 * 182 * k; [tube(w, [hdm + P((z - 2) * 16, -20, -30), hdm + P((z - 2) * 26 + 50, 60, -40), hdm + P((z - 2) * 36 + 110, 170, -30)], [15, 14, 7], W.BLUE, "he was three hundred years old", 5, 36) for z in range(5)]
    st = P(230, -770, -560); ball(st, (128, 92, 100), SEA, "they had a big stone and they could not shift it", 44, 18, lambda q: W.BLUE if (q[0] * 5 + q[1] * 3) % 2 < 0.35 else GOLD if q[1] < -0.6 else SEA)
    for n in range(7): a = math.radians(200 + 26 * n); p = P(230 + math.cos(a) * 250, -905, -540 + math.sin(a) * 200); man(w, p, UP, W.unit(st - p), (GOLD, SEA, HORSE)[n % 3], 0.8, ((1.2, 1.8), (1.2, 1.8)), 0.4, part="and the people were very small") if np.linalg.norm(p + UP * 180) < 1090 and np.linalg.norm(p) < 1120 else None
    for r in range(9):                                                        # out over the top of the waves
        for i in range(26):
            x = -1000 + 80 * i; z = 640 - 0 - 100 * r + 0; y = -830 + 70 * math.sin(x * 0.0085 + r * 0.9) + 20 * math.sin(x * 0.02); z = 620 - 104 * r
            if z < -240: continue
            n = W.unit(P(-0.6 * math.cos(x * 0.0085 + r * 0.9), 1, -0.2)); p = P(x, y, z); crest = math.sin(x * 0.0085 + r * 0.9) > 0.72; [fill(w, p + UP * 46 * q + X * 30 * q, n if q == 0 else W.unit(P(-0.6, 0.5, -0.4)), P(1, 0.6 * math.cos(x * 0.0085 + r * 0.9), 0), (96, 18, 77), W.BLUE if q else SEA if (i + r) % 6 else W.BLUE, "out over the top of the waves", 446, 1130) for q in range(2 if crest else 1) if np.linalg.norm(p + UP * 46 * q) < 1095]
    for i in range(120): a = i * W.GOLDEN; r = 900 * math.sqrt((i + 0.5) / 120); p = P(math.cos(a) * r, -935, math.sin(a) * r); fill(w, p, UP, P(math.cos(i), 0, math.sin(i)), (88, 16, 78), W.BLUE if i % 4 == 0 else GOLD if i % 3 else SEA, "he came up the beach", 446, 1130) if p[2] < -260 and np.linalg.norm(p) < 1100 else None
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the horse looked round", "he was three hundred years old", "he was in the air for a little while", "there was a strap and it broke", "they had a big stone and they could not shift it", "and the people were very small", "it did not get its feet wet")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "fall": eye([-420, -300, -1660], [-160, -320, 0], 64),
    "head": eye([900, 560, -1300], [360, 260, 0], 74),
    "above": eye([-700, 900, -940], [0, 0, 0], 88),
}
PARTS = {"nucleus": "Horses", "membrane": "Breakers", "cytoplasm": ("Clover", "streams"), "sky": "Fjord"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cypress", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Megaptera", "Time", 2), ("SlipperLobster", "Mass", 4), ("BoxJelly", "Charge", 4), ("Amphiprion", "Space", 4), ("Thunnus", "Time", 4))]
HIVES = []
