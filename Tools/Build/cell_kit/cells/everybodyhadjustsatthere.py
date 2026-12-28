"""He is a king and he has been fishing since you were born.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "everybodyhadjustsatthere"
SEED = 3414
NAME = "He Had Been Brought Up Not to Ask Things"
DESCRIPTION = "He met a man in a boat, and he was fishing, and he had a hat with peacock on it. And he said, you can stop at mine tonight, go up by the cleft in the rock. And there was a castle and it had not been there. And they gave him a red cloak. And the man was there, and he was the king, and he was lying down by the fire, because he could not stand up and he could not sit. And he had been like that for years. He had got hurt in the leg, and nothing would grow. All of his land had stopped. And they had their dinner. And while they were having it, a boy walked through with a spear, and there was one drop of blood running down it. And nobody said anything. And then two came with candles. And then a girl came, and she had a dish, and it was so bright that all the candles went out. And she went through a door. And she came back for every course. And he thought, I should like to ask about that. And he had a teacher, and he had said to him, you talk too much, it is rude. So he thought, I will ask in the morning. And the king gave him a sword, and he looked at him, and he waited. And in the morning there was nobody there. And his horse was saddled. And the bridge came up while he was still on it. And there was a girl under a tree and she said, did you ask who it was for. And he said, no. And she said, it was only the one question. He would have got up. It would have rained."
SUBJECT = "The Fisher King, Perceval by Chretien de Troyes and Parzival: the wounded king of the wasteland, the grail procession, the bleeding lance, the question he failed to ask."
ORIGIN = {
    "maker": "a boy who had been told not to be rude",
    "today": "a dish has just gone past again",
    "needs": "somebody to ask",
}
CLOAK, HALL, GRAIL = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    for h in range(4):                                                        # she had a dish, and it was so bright that all the candles went out
        R = 470 + 80 * h; y = -300 + 78 * h - 60 * 0; k = round(math.tau * R / 84); [fill(w, P(math.cos(a) * R, y, math.sin(a) * R), P(math.cos(a), -0.8, math.sin(a)), P(math.cos(a), 0.9, math.sin(a)), (math.tau * R / k * 0.95, 24, 106), W.BLUE if (i + h) % 6 == 0 else GRAIL if h % 2 == 0 or i % 3 else CLOAK, "she had a dish", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R, y, math.sin(a) * R)) > 460]
    for i in range(52): a = math.tau * i / 52; e = P(math.cos(a), 0, math.sin(a)); fill(w, e * 762 - UP * 4, UP + e * 0.4, P(-math.sin(a), 0, math.cos(a)), (60, 34, 86), W.BLUE if i % 2 else GRAIL, "she had a dish", 446, 1130); ball(e * 742 + UP * -84, 24, CLOAK if i % 4 else W.BLUE, "she had a dish", 18, 13) if i % 2 == 0 else None
    for r in range(3): R = 446 - 110 * r; k = max(6, round(math.tau * R / 84)); [fill(w, P(math.cos(a) * R, -400 - 34 * r, math.sin(a) * R), -UP + P(math.cos(a), 0, math.sin(a)) * 0.4, P(math.cos(a), 0, math.sin(a)), (math.tau * R / k * 0.95, 22, 104), GRAIL if (i + r) % 4 else W.BLUE, "she had a dish", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R, -400 - 34 * r, math.sin(a) * R)) > 440]
    for h in range(7): R = 120 - 60 * math.sin(math.pi * h / 6) + 150 * max(0, (h - 4) / 2) ** 2; [fill(w, P(math.cos(a) * R, -520 - 58 * h, math.sin(a) * R), P(math.cos(a), 0.3 if h > 4 else 0, math.sin(a)), UP, (math.tau * R / 14 * 0.94, 18, 55), W.BLUE if h == 3 else GRAIL, "she had a dish", 446, 1130) for a in [math.tau * z / 14 for z in range(14)]]
    for i in range(30):                                                       # and all the candles went out
        a = math.tau * i / 30; e = P(math.cos(a), math.sin(a), 0)
        if e[1] < 0.05: continue
        [fill(w, e * (500 + 74 * q) + Z * (30 - 26 * q), -Z, e, (34 - 5 * q + (12 if i % 2 else 0), 15, 70), W.BLUE if q == 5 or (q == 2 and i % 2) else GRAIL, "it was so bright", 446, 1130) for q in range(4 + 3 * (i % 2)) if np.linalg.norm(e * (500 + 74 * q)) < 1090]
    for g in (-1, 1):                                                         # there was a castle and it had not been there
        for d in range(3):
            c = P(g * (820 - 90 * d), 0, -60 + 300 * d); [fill(w, c + UP * (-820 + 92 * h) + P(math.cos(q), 0, math.sin(q)) * 62, P(math.cos(q), 0, math.sin(q)), UP, (45, 18, 89), W.BLUE if h in (1, 11) else HALL, "there was a castle and it had not been there", 446, 1130) for h in range(14) for q in [math.tau * z / 8 for z in range(8)] if np.linalg.norm(c + UP * (-820 + 92 * h) + P(math.cos(q), 0, math.sin(q)) * 62) < 1095]
    for d in range(3):
        for i in range(17): a = math.pi * (i + 0.5) / 17; p = P(math.cos(a) * (820 - 90 * d), 400 + math.sin(a) * (460 - 40 * d), -60 + 300 * d); fill(w, p, P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (64, 40, 118), W.BLUE if i % 4 == 0 else HALL if i % 2 else CLOAK, "there was a castle and it had not been there", 446, 1130) if np.linalg.norm(p) < 1095 else None
    bd = P(-470, -760, -500)                                                  # he could not stand up and he could not sit
    for x in range(6): [fill(w, bd + P(-200 + 78 * x, 0 + 8 * math.sin(x + z), -80 + 78 * z), UP, X, (75, 40, 75), W.BLUE if (x + z) % 3 == 0 else CLOAK, "he was lying down by the fire", 446, 1130) for z in range(3) if np.linalg.norm(bd + P(-200 + 78 * x, 0, -80 + 78 * z)) < 1095]
    tube(w, [bd + P(-60, 66, 0), bd + P(40, 70, 0), bd + P(150, 62, 0), bd + P(230, 50, -10)], [56, 60, 46, 30], CLOAK, "he was lying down by the fire", 11, 40, lambda t, k: W.BLUE if k == 3 else CLOAK); hd = bd + P(-126, 128, -10); ball(hd, 56, HALL, "he had a hat with peacock on it", 25, 13, lambda q: W.BLUE if q[1] < -0.3 else HALL); [fill(w, hd + P(math.cos(a) * 50, 46, math.sin(a) * 50), P(math.cos(a), 0, math.sin(a)), UP, (28, 13, 44), GRAIL if z % 2 else W.BLUE, "he had a hat with peacock on it", 446, 1130) for z, a in enumerate([math.tau * v / 10 for v in range(10)])]; [fill(w, hd + P(-60 - 34 * m, 80 + 40 * m - 6 * m * m, 10), P(0, 0, -1), P(-0.7, 0.8 - 0.25 * m, 0), (30 + 8 * m, 12, 44), W.BLUE if m == 3 else HALL, "he had a hat with peacock on it", 446, 1130) for m in range(4)]
    rod(bd + P(100, 90, -60), bd + P(330, 330, -120), 13, GRAIL, "he has been fishing since you were born", 44); [fill(w, bd + P(330, 300 - 44 * m, -120), Z, UP, (8, 8, 40), W.BLUE, "he has been fishing since you were born", 446, 1130) for m in range(6)]; ball(bd + P(330, 20, -120), (30, 52, 22), HALL, "he has been fishing since you were born", 20, 12)
    def walker(p, dom, k, f=X): tube(w, [p, p + UP * 90 * k, p + UP * 190 * k, p + UP * 260 * k], [84 * k, 60 * k, 44 * k, 36 * k], dom, "a boy walked through with a spear", 11, 40, lambda t, q: W.BLUE if q == 0 else dom); ball(p + UP * 306 * k, 44 * k, GRAIL, "a boy walked through with a spear", 22, 12, lambda q: dom if q[2] > 0 or q[1] > 0.5 else GRAIL)
    p1 = P(90, -930, -600); walker(p1, HALL, 1.0); rod(p1 + P(56, 60, -30), p1 + P(56, 560, -30), 15, HALL, "there was one drop of blood running down it", 46); [fill(w, p1 + P(56, 590 + 44 * m, -30), -Z, UP, (54 - 24 * m, 14, 42), W.BLUE, "there was one drop of blood running down it", 446, 1130) for m in range(2)]; ball(p1 + P(56, 420, -46), (15, 22, 13), CLOAK, "there was one drop of blood running down it", 11, 10)
    for n in range(2): p2 = P(300 + 170 * n, -920, -560 + 60 * n); walker(p2, CLOAK, 0.92); cs = p2 + P(-70, 200, -50); rod(cs, cs + UP * 100, 21, W.BLUE, "and then two came with candles", 34); [ball(cs + UP * (130 + 34 * m) + X * 10 * m, 11 + 5 * m, HALL, "and then two came with candles", 12, 10) for m in range(3)]
    bo = P(640, -760, -240); sit(w, bo, W.unit(P(-1, 0, -0.4)), CLOAK, 1.35, ((0.4, 0.2), (0.7, 0.4)), "he thought I will ask in the morning")
    for x in range(-12, 13): [fill(w, P(x * 86, -950, z * 86), UP, X, (81, 15, 81), W.BLUE if (x + z * 2) % 5 == 0 else HALL if (x + z) % 2 else CLOAK, "nothing would grow", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 86, -950, z * 86)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was one drop of blood running down it", "he had a hat with peacock on it", "he has been fishing since you were born", "and then two came with candles", "a boy walked through with a spear", "he was lying down by the fire", "he thought I will ask in the morning")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "king": eye([-260, -480, -1660], [-140, -640, 0], 60),
    "dish": eye([720, 640, -1180], [0, -120, 0], 82),
    "side": eye([-1180, 120, -700], [0, 0, 0], 92),
}
PARTS = {"nucleus": "Fountains", "membrane": "Swords", "cytoplasm": ("Fishhook", "streams"), "sky": "Cloister"}
FLORA = [
    {"species": "GooseBarnacle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fritillary", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Padina", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.48},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Torpedo", "Mass", 4), ("SandDollar", "Charge", 4), ("Shark", "Space", 2), ("Haliclystus", "Time", 4), ("Chiton", "Space", 4))]
HIVES = []
