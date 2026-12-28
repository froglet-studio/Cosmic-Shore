"""He has had his breakfast, and it was a herring.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hecouldnotdouphisbootsandnowhecould"
SEED = 3812
NAME = "He Wrote It All Down and He Gave It Away for Nothing"
DESCRIPTION = "There was a man who did funerals, and he did them for dukes, and he did one for the king. And he was very wide. And he was not tall. And he had to go down the stairs backwards, because of his knees. And he could not do up his boots. And he could not hear. And he had been to all of the doctors, and one said to go rowing, so he went rowing, and it made him hungry. And one said sea air, and one said riding, and he had fifty Turkish baths. And he was just the same. And then there was one who was really for ears. And he looked in, and he said, what do you eat. And he said, well. Bread, and butter, and sugar, and beer, and potatoes. And that was all of them. And the ear man said, not those, then. And so he had a herring for his breakfast. And he had four glasses of claret with his dinner. And he had a rusk, and it was only to dip in something. And in a year he could see his feet. And he put on his old trousers, and he could get another suit on inside them, and there is a drawing. And he could hear as well. It had been pressing on it. And he was so pleased that he wrote a letter to everybody, and he had it printed, and he gave it away at the door. And they sold sixty three thousand. And people did not say, are you on a diet. They said, are you banting? And that was his name. And he gave the money to a hospital. And he had made so many boxes. And he only just fitted in his."
SUBJECT = "William Banting, undertaker, and his Letter on Corpulence of 1863, the first best selling diet."
ORIGIN = {
    "maker": "a man who made boxes for dukes",
    "today": "he can see his feet, he has not seen them since 1840",
    "needs": "a herring, and could you pass the claret",
}
BOXES, WOOL, SHOP = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    # he was very wide, and the core is his tummy
    def suit(m, n): return W.BLUE if n % 9 == 0 else WOOL
    for m in range(13):
        ph = math.radians(26 + 128 * m / 12); k = max(8, round(38 * math.sin(ph)))
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(math.cos(a) * math.sin(ph), math.cos(ph), math.sin(a) * math.sin(ph)); q = o * P(620, 590, 560) + P(0, 20, 40)
            fr = -o[2]
            if fr > 0.72 and abs(o[1]) < 0.62: continue
            fill(w, q, W.unit(o), P(-math.sin(a), 0, math.cos(a)), (120, 9, math.tau * 600 * math.sin(ph) / k * 0.92), W.BLUE if n % 8 == 0 else WOOL, "he was very wide", 446, 1130)
    for i in range(5): fill(w, P(0, 500 - 0 * i, -440) + P((i - 2) * 66, -6 * (i - 2) ** 2, 9 * (i - 2) ** 2), W.unit(P(0.08 * (i - 2), 0.4, -1)), UP, (60, 15, 60), SHOP if i % 2 else W.BLUE, "he did one for the king", 446, 1130)
    hc = P(0, 760, -60); hd(hc, 150, -Z, W.BLUE, W.BLUE, "and he could not hear"); [ball(hc + P(168 * e, 0, 10), P(30, 44, 26), SHOP, "and he could not hear", 20, 10) for e in (-1, 1)]; [fill(w, hc + P(26 * e * (1 + i), -52 - 14 * i, -152 + 14 * i), W.unit(P(0.3 * e, 0, -1)), X, (28, 14, 32), WOOL, "and he could not hear", 446, 1130) for e in (-1, 1) for i in range(3)]; tube(w, [hc + UP * 130, hc + UP * 146, hc + UP * 300], [200, 130, 138], SHOP, "he did funerals and he did them for dukes", 18, 52, lambda t, k: W.BLUE if 0.2 < t < 0.42 else SHOP)
    for e in (-1, 1): tube(w, [P(560 * e, 330, -30), P(790 * e, 110, -170), P(760 * e, -130, -380)], [112, 100, 74], WOOL, "he was very wide", 13, 60, lambda t, k: W.BLUE if t > 0.9 or k == 3 else WOOL, th=10); ball(P(740 * e, -210, -430), 62, W.BLUE, "he was very wide", 28, 10); tube(w, [P(250 * e, -560, 0), P(270 * e, -700, -40), P(280 * e, -830, -60)], [124, 104, 90], WOOL, "he could not do up his boots", 13, 58, lambda t, k: W.BLUE if k == 3 else WOOL, th=10); [fill(w, P(280 * e + 46 * i, -880, -130 - 54 * j_), UP, X, (43, 34, 50), SHOP, "he could not do up his boots", 446, 1130) for i in (-1, 0, 1) for j_ in range(4)]; tube(w, [P(280 * e, -830, -270), P(280 * e + 40, -800, -290), P(280 * e - 40, -800, -290), P(280 * e, -830, -270)], [9, 9, 9, 9], BOXES, "he could not do up his boots", 4, 26)
    # he had a herring for his breakfast
    t0 = P(-560, -590, -520); [fill(w, t0 + P(68 * i, 0, 68 * j_), UP, X, (64, 16, 64), W.BLUE if (i + j_) % 2 else BOXES, "he had a herring for his breakfast", 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0, 1)]; rod(t0 - UP * 16, t0 - UP * 230, 26, BOXES, "he had a herring for his breakfast", 50); disc(t0 + UP * 18, UP, 84, W.BLUE, "he had a herring for his breakfast", 27, 11); tube(w, [t0 + P(-66, 38, 0), t0 + P(-30, 40, -8), t0 + P(24, 40, 0), t0 + P(58, 38, 8)], [9, 24, 20, 6], SHOP, "he had a herring for his breakfast", 7, 24, lambda t, k: BOXES if k % 3 == 0 else SHOP); [fill(w, t0 + P(74, 40, 8 + 16 * e), UP, W.unit(P(1, 0, 0.6 * e)), (14, 9, 34), SHOP, "he had a herring for his breakfast", 446, 1130) for e in (-1, 1)]
    for i in range(4): c = t0 + P(-76 + 50 * i, 10, 82); rod(c, c + UP * 50, 9, W.BLUE, "he had four glasses of claret", 25); tube(w, [c + UP * 54, c + UP * 74, c + UP * 110], [11, 24, 20], SHOP, "he had four glasses of claret", 6, 26, lambda t, k: W.BLUE if t > 0.7 else SHOP)
    # and there was one who was really for ears
    b = P(640, -720, -480); g = W.unit(P(-0.75, 0, -0.65)); s_ = np.cross(UP, g); man(w, b, UP, g, SHOP, 1.75, ((1.3, 2.2), (0.7, 0.8)), 0.3, part="there was one who was really for ears"); h = b + UP * 343; hd(h, 54, g, W.BLUE, BOXES, "there was one who was really for ears"); q = b + g * 130 + UP * 300 - s_ * 70; tube(w, [q, q + (g + UP * 0.4) * 50, q + (g + UP * 0.4) * 110], [10, 18, 56], BOXES, "there was one who was really for ears", 9, 34, lambda t, k: W.BLUE if t > 0.85 else BOXES); [fill(w, b + P(62 * i, -14, 62 * j_), UP, X, (58, 14, 58), BOXES, "there was one who was really for ears", 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0, 1)]
    # and he had made so many boxes, they are all round
    for i in range(13):
        a = math.radians(-14 + 208 * i / 12); o = P(math.cos(a), 0, math.sin(a)); s2 = P(-math.sin(a), 0, math.cos(a)); c = o * 880; hh = (-330, -300, -352)[i % 3]
        for m in range(8):
            y = hh - 330 + 86 * m; wd = (120, 140, 160, 182, 204, 214, 190, 150)[m] * 0.94
            q = c + UP * y
            if np.linalg.norm(q) > 1080: continue
            for u in range(3): fill(w, q + s2 * wd * (u - 1) / 3, -o, UP, (wd / 3 * 0.92, 15, 80), W.BLUE if (u == 1 and m in (3, 5)) or (m == 4 and u != 1 and i % 2) else BOXES, "and he had made so many boxes", 446, 1130)
        q = c + UP * (hh - 330 + 86 * 6.1) - o * 26; fill(w, q, -o, UP, (54, 11, 34), SHOP, "and he had made so many boxes", 446, 1130)
    for r in range(4): R = 380 + 122 * r; k = round(math.tau * R / 122); [fill(w, P(math.cos(a) * R, -920 if math.sin(a) < 0.1 else -760, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (116, 10, math.tau * R / k * 0.92), W.BLUE if (n + r) % 6 == 0 else (SHOP, BOXES)[(r + n // 2) % 2], "he had to go down the stairs backwards", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 920 if math.sin(a) < 0.1 else 760) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and he could not hear", "he had a herring for his breakfast", "he had four glasses of claret", "there was one who was really for ears")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "herring": eye([-500, -250, -1650], [-550, -560, -520], 40),
    "ears": eye([500, -200, -1700], [580, -500, -460], 44),
    "face": eye([150, 750, -1650], [0, 780, -60], 48),
}
PARTS = {"nucleus": "Bells", "membrane": "Cartwheels", "cytoplasm": ("Fork", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Chilli", "element": "Charge", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Grapevine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gharial", "Space", 2), ("Apalone", "Charge", 4), ("Phoenicopterus", "Mass", 4), ("Caddis", "Time", 4), ("Dytiscus", "Charge", 4))]
HIVES = []
