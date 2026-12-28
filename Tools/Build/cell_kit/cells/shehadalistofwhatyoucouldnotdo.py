"""It is a boat and it is all hers and so are the other ones.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shehadalistofwhatyoucouldnotdo"
SEED = 3573
NAME = "She Had So Many Boats That They Gave Her What She Wanted"
DESCRIPTION = "She had married a pirate, and he said, what would you like, and she said, half. And he had some boats. And then there was a storm and that was the end of him. And everybody looked at her. And she said, right. And there got to be four hundred boats, and then there got to be a lot more, and there was a red lot and there was a black lot and there was a white one. And the big ones had vegetables growing on the back. And it was seventy thousand people, and that is more than most kings have got. And there were rules. And you had to write down everything that you pinched, and it went in a big shed, and you got two out of every ten. And you were not allowed to be horrible to anybody from the village who sold you rice. And if you ran off then you lost an ear. And the emperor sent his boats, and she kept them. And he sent the English, and he sent the Portuguese. And it was nine years. And then she went to see the governor, and she did not take a sword, she took seventeen ladies and some children. And she sat down. And she said, I will stop if I can keep the money. And they said, yes please. And she opened a place where you could play cards, and she lived to be nearly seventy."
SUBJECT = "Zheng Yi Sao, also called Ching Shih, commander of the Red Flag Fleet and its confederation of junks on the South China coast, 1807 to 1810; her code of laws, and her negotiated surrender to the governor general in Canton."
ORIGIN = {
    "maker": "a storm, and that was the end of him",
    "today": "she has gone to see the governor with some ladies",
    "needs": "him to say yes please",
}
SAIL, SEA, HULL = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for g, (x0, y0, H, W0, tilt, z0) in enumerate(((-560, -330, 1050, 470, 0.10, -60), (560, -330, 960, 440, -0.10, -40), (0, 505, 440, 640, 0.0, 120))):   # and it was all hers
        rows = 9 if g < 2 else 4
        for r in range(rows):
            u = r / (rows - 1); wd = W0 * (0.72 + 0.36 * math.sin(u * 2.4)) if g < 2 else W0 * (0.9 - 0.25 * u); n = max(3, round(wd / 84))
            for i in range(n):
                s = (i + 0.5) / n; out = (s if x0 > 0 else 1 - s); x = x0 + (s - 0.5) * wd + tilt * -300 * u; y = y0 + H * u - 70 * (out if g < 2 else 2 * abs(s - 0.5)) ** 1.5 * (1 if g < 2 else 1); z = z0 - 60 * math.sin(s * math.pi); p = P(x, y, z)
                if np.linalg.norm(p) < 490: p = p * 490 / np.linalg.norm(p)
                if np.linalg.norm(p) < 1105: fill(w, p, P(0.3 * (s - 0.5), 0, -1), P(1, -0.2 * (s - 0.5), 0), (H / rows * 0.86, 14, wd / n * 0.95), W.BLUE if (i + r) % 6 == 0 else SAIL, "there was a red lot", 446, 1130); fill(w, p + P(0, H / rows * 0.5, -16), P(0, 0, -1), X, (15, 19, wd / n * 0.98), W.BLUE if r % 2 else HULL, "there was a red lot", 446, 1130) if np.linalg.norm(p + P(0, H / rows * 0.5, 0)) < 1105 and np.linalg.norm(p + P(0, H / rows * 0.5, 0)) > 485 else None
    for i in range(-11, 12):                                                  # and the big ones had vegetables growing on the back
        x = i * 84; wd = 330 * (1 - 0.35 * (abs(x) / 930) ** 3); sh = 0.00030 * x * x * (1.25 if x > 0 else 0.8)
        for m in range(5):
            for g in (-1, 1): p = P(x * (1 - 0.035 * m), -470 + sh - 78 * m, g * (wd - 30 * m) - 40); (fill(w, p, P(0, -0.3, g), X, (72, 24, 82), W.BLUE if m == 1 and i % 2 else SAIL if m == 0 else HULL, "it was a boat and it was all hers", 446, 1130) if 485 < np.linalg.norm(p) < 1105 else None)
        for j in range(-3, 4): p = P(x, -490 + sh, 84 * j - 40); (fill(w, p, UP, X, (78, 16, 80), W.BLUE if (i + j) % 7 == 0 else HULL, "it was a boat and it was all hers", 446, 1130) if abs(84 * j) < wd and 485 < np.linalg.norm(p) < 1105 else None)
    for n in range(12): c = P(690 + 60 * (n % 4), -300 + 56 * (n % 4) * 0.7, -200 + 110 * (n // 4)); ([fill(w, c + P(math.cos(q) * 26, 34, math.sin(q) * 26), P(math.cos(q), 0.6, math.sin(q)), UP, (30, 11, 60), W.BLUE if z == 0 else SEA, "the big ones had vegetables growing on the back", 446, 1130) for z in range(5) for q in [math.tau * z / 5]] if np.linalg.norm(c) < 1040 else None)
    ey = P(-770, -400, -330); disc(ey, P(-0.3, 0, -1), 80, W.BLUE, "it was a boat and it was all hers", 30, 20, lambda t: SEA if t < 0.45 else W.BLUE)
    sh_ = P(-120, -470, -400)                                                 # and she sat down
    [fill(w, sh_ + P(62 * i, -26, 60 * j), UP, X, (58, 30, 56), W.BLUE if (i + j) % 2 else SAIL, "she sat down", 446, 1130) for i in (-1, 0, 1) for j in (-1, 0, 1)]; [fill(w, sh_ + P(62 * i, 20 + 60 * m, 96), P(0, 0, -1), UP, (58, 20, 56), W.BLUE if m == 4 else SAIL, "she sat down", 446, 1130) for i in (-1, 0, 1) for m in range(5) if np.linalg.norm(sh_ + P(62 * i, 20 + 60 * m, 96)) > 485]; sit(w, sh_, W.unit(P(0.2, 0, -1)), HULL, 2.4, ((1.1, 1.0), (1.2, 1.5)), "she sat down"); hs = sh_ + P(6, 330, -30); hd(hs, 80, P(0.15, 0.05, -1), W.BLUE, SEA, "she sat down"); [ball(hs + P(60 * e, 84, 10), 40, SEA, "she sat down", 21, 12) for e in (-1, 1)]; [rod(hs + P(20 * e, 96, -10), hs + P(150 * e, 140, -10), 11, HULL, "she sat down", 36) for e in (-1, 1)]
    ls = P(330, -420, -480); [fill(w, ls + P(58 * i, -40 * m, -8 * m), P(0, 0.1, -1), UP, (54, 13, 37), W.BLUE if m % 2 else SAIL if i == 0 else HULL, "there were rules", 446, 1130) for i in (-1, 0, 1) for m in range(8) if np.linalg.norm(ls + P(58 * i, -40 * m, -8 * m)) > 485]; [rod(ls + P(-100, 40 - 340 * v, 0), ls + P(100, 40 - 340 * v, 0), 28, HULL, "there were rules", 48) for v in (0, 1)]
    for n in range(13):                                                       # and there got to be four hundred
        a = math.radians(200 + 27.5 * n * 0 + 0) + 0; q = 2.399 * n; R = 830 + 50 * (n % 3); c = P(math.cos(q) * R, -800 + 26 * (n % 2), math.sin(q) * R * 0.75)
        if not np.linalg.norm(c) < 1130 or np.linalg.norm(c) > 1150: c = c * 1010 / np.linalg.norm(c)
        dd = (SAIL, HULL, W.BLUE)[n % 3]; [fill(w, c + P(40 * i, 0.006 * (40 * i) ** 2, 0), P(0, 0, -1), X, (32, 48, 38), HULL, "there got to be four hundred boats", 446, 1130) for i in (-1, 0, 1)]; [fill(w, c + P(-8 + 6 * m, 44 + 34 * m, 0), P(0, 0, -1), X, (31, 11, 92 - 14 * m), dd if m % 2 == 0 else W.BLUE, "there got to be four hundred boats", 446, 1130) for m in range(3) if np.linalg.norm(c + UP * (60 + 34 * m)) < 1115]
    for r in range(11):
        for i in range(-11, 12):
            x = i * 92; z = -780 + 152 * r; y = -880 + 34 * math.sin(i * 0.8 - r * 1.2); p = P(x, y, z)
            if np.linalg.norm(p) < 1110: fill(w, p, P(-0.3 * math.cos(i * 0.8 - r * 1.2), 1, -0.25), X, (124, 14, 88), W.BLUE if math.sin(i * 0.8 - r * 1.2) > 0.72 else SEA, "the emperor sent his boats and she kept them", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she sat down", "there were rules", "the big ones had vegetables growing on the back", "there got to be four hundred boats", "it was a boat and it was all hers", "there was a red lot")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "junk": eye([0, 140, -2050], [0, 20, 0], 78),
    "her": eye([-420, -80, -1550], [-80, -120, -40], 66),
    "fleet": eye([780, -120, -1480], [180, -120, 0], 76),
}
PARTS = {"nucleus": "Lightship", "membrane": "Rigging", "cytoplasm": ("Coin", "even"), "sky": "Dockside"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 3), ("Swift", "Space", 2))]
HIVES = []
