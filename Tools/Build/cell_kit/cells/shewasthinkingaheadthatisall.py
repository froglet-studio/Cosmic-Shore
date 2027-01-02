"""It is a barrel and there is an axe over it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "shewasthinkingaheadthatisall"
SEED = 3445
NAME = "They Had All Gone Down to See Where the Beer Was"
DESCRIPTION = "She was very clever, everybody said so, her dad had told him. And he had come for his dinner, to see if he liked her. And they said, go down and get the beer. And she took the jug, and she sat down in front of the barrel so that she did not hurt her back. And while it was running she looked up. And there was an axe. And it was stuck in the beam, somebody had left it there. And she thought, if we get married, and if we have a little boy, and he gets big, and we send him down here for the beer, that will come down on his head. And she cried. And they sent the maid down to see where she was, and she told the maid, and the maid cried. And they sent the boy down, and he sat down as well. And then her mum went. And then her dad. And they were all in a row. And the beer was going all over the floor. And he was up there on his own with a knife and fork. And so he went down. And he said, what is it. And they all pointed. And nobody had got up to move it. And he said, well, I do not need anybody who thinks more than that. And he took her by the hand and he married her."
SUBJECT = "Clever Elsie, Die kluge Else, Brothers Grimm tale number 34: Hans the suitor, the cellar and the beer barrel, the pickaxe left in the wall above, the whole family weeps for a child not yet born."
ORIGIN = {
    "maker": "her dad, he is very proud of her",
    "today": "she has only gone down to get the beer",
    "needs": "moving, it would only take a minute",
}
BARREL, FAMILY, AXE = W.TEAMS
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
    for m in range(13):                                                       # she sat down in front of the barrel
        z = -330 + 84 * m; t = (m - 6) / 6; R = 610 - 110 * t * t; k = 44; hoop = m in (1, 4, 8, 11)
        for i in range(k):
            a = math.tau * i / k; p = P(math.cos(a) * (R + 14 * hoop), 20 + math.sin(a) * (R + 14 * hoop), z)
            if np.linalg.norm(p) < 1090: fill(w, p, P(math.cos(a), math.sin(a), 0), Z, (math.tau * R / k * (0.99 if hoop else 0.93), 20, 81), (FAMILY if i % 11 else W.BLUE) if hoop else W.BLUE if (i * 5 + m) % 31 == 0 else BARREL, "it was running", 446, 1130)
    for i in range(48): a = math.tau * i / 48; fill(w, P(math.cos(a) * 520, 20 + math.sin(a) * 520, -400), P(math.cos(a) * 0.2, math.sin(a) * 0.2, -1), P(-math.sin(a), math.cos(a), 0), (78, 40, 62), W.BLUE if i % 3 == 0 else BARREL, "it was running", 446, 1130)
    for x in range(-6, 7):                                                    # half of the front was off
        for y in range(1, 3): p = P(x * 74, -452 + 0 * x - 0 * y + 46 * (y - 1), -440); fill(w, p, -Z, UP, (68, 24, 44), W.BLUE if x % 4 == 0 else BARREL, "it was running", 446, 1130) if math.hypot(p[0], p[1] - 20) < 505 else None
    tp = P(0, -440, -480); tube(w, [tp, tp + P(0, 0, -90), tp + P(0, -10, -140), tp + P(0, -70, -150)], [36, 32, 30, 26], AXE, "while it was running", 9, 34, lambda t, k: W.BLUE if k == 1 else AXE); [fill(w, tp + P(34 * v, 56, -70), Z, X, (22, 26, 32), AXE, "while it was running", 446, 1130) for v in (-1, 0, 1)]
    [fill(w, P(12 * math.sin(m) + 20 * v, -540 - 58 * m, -632), -Z, UP, (18, 13, 55), W.BLUE if (m + v) % 2 else AXE, "the beer was going all over the floor", 446, 1130) for m in range(6) for v in (-1, 0, 1)]
    for r in range(7): R = 60 * r + 20; k = max(4, round(math.tau * R / 62)); [fill(w, P(math.cos(a) * R * 1.5, -905, -610 + math.sin(a) * R * 0.7), UP, X, (58, 14, 58), W.BLUE if r in (2, 5) or (i + r) % 5 == 0 else AXE, "the beer was going all over the floor", 446, 1130) for i, a in enumerate([math.tau * z / k for z in range(k)]) if np.linalg.norm(P(math.cos(a) * R * 1.5, -905, -610 + math.sin(a) * R * 0.7)) < 1100]
    ax = P(-30, 830, -330)                                                    # and there was an axe
    for x in range(-9, 10): [fill(w, P(x * 84, 905 - 0.00016 * (x * 84) ** 2 + v * 50, -160), P(0, v, -1) if v else -Z, X, (56, 90, 81), W.BLUE if x % 5 == 0 else FAMILY, "it was stuck in the beam", 446, 1130) for v in (0,) for q in (0,) if np.linalg.norm(P(x * 84, 905 - 0.00016 * (x * 84) ** 2, -160)) < 1090]
    hd = P(-60, 760, -420); [fill(w, hd + P(-150 + 50 * x, (60 - 13 * x) * y * 0.5, 0), P(0, 0.1 * y, -1), UP, (47, 26 + 7 * x, (60 - 13 * x) * 0.94 if x < 4 else 30), W.BLUE if x < 1 else AXE, "and there was an axe", 446, 1130) for x in range(6) for y in ((-3, -1, 1, 3) if x < 3 else (-2, 0, 2))]; tube(w, [hd + P(100, 90, 0), hd + P(130, -60, 0), hd + P(230, -190, -20), hd + P(330, -270, -40)], [34, 32, 30, 36], AXE, "and there was an axe", 9, 46, lambda t, k: W.BLUE if k % 5 == 4 else AXE) if 0 else tube(w, [hd + P(110, 130, -10), hd + P(110, -10, -10), hd + P(116, -170, -14), hd + P(130, -320, -20)], [32, 32, 30, 40], FAMILY, "and there was an axe", 9, 46, lambda t, k: W.BLUE if k % 5 == 4 else FAMILY)
    who = ((-560, FAMILY, 2.5, AXE), (-330, AXE, 2.2, W.BLUE), (330, FAMILY, 2.0, W.BLUE), (560, AXE, 2.6, FAMILY))
    for x, d_, k, ht in who: p = P(x * 0.96, -750, -455 + 0.0002 * x * x); [fill(w, p + P(48 * u, -40, 48 * v), UP, X, (46, 34, 46), W.BLUE if (u + v) % 2 else BARREL, "they were all in a row", 446, 1130) for u in (-1, 0, 1) for v in (-1, 0, 1)]; [rod(p + P(60 * u, -60, 50 * v), p + P(66 * u, -170, 56 * v), 22, BARREL, "they were all in a row", 40) for u in (-1, 1) for v in (-1, 1)]; sit(w, p, W.unit(P(-0.25 * np.sign(x), 0, -1)), d_, k, ((0.6, 1.15), (0.6, 1.15)), "they were all in a row"); hh = p + UP * 122 * k; [fill(w, hh + P(math.cos(q) * 25 * k, 12 * k, math.sin(q) * 25 * k), P(math.cos(q), 0.5, math.sin(q)), UP, (17 * k, 13, 17 * k), ht, "they were all in a row", 446, 1130) for q in [math.tau * z / 9 for z in range(9)]]; [fill(w, hh + P(20 * v, -20 - 40 * m, -36 * k), -Z, UP, (13, 11, 27), W.BLUE, "and the maid cried", 446, 1130) for v in (-1, 1) for m in range(3)]
    el = P(-110, -905, -640); sit(w, el + UP * 60, W.unit(P(0.5, 0, 0.7)), BARREL, 1.9, ((0.7, 2.0), (0.8, 0.5)), "she was thinking"); [fill(w, P(130 + 40 * math.cos(q), -880 + 40 * h, -600 + 40 * math.sin(q)), P(math.cos(q), 0, math.sin(q)), UP, (30, 11, 38), W.BLUE if h == 1 else FAMILY, "she took the jug", 446, 1130) for h in range(3) for q in [math.tau * z / 9 for z in range(9)]]
    for n in range(10): c = P(870 - 14 * n, -800 + 84 * n, 420 - 78 * n); [fill(w, c + P(0, 0, 0) + X * 74 * v, UP, X, (80, 40, 71), W.BLUE if n % 3 == 0 and v == 0 else AXE, "so he went down", 446, 1130) for v in (-1, 0, 1) if np.linalg.norm(c + X * 74 * v) < 1095]
    hs = P(815, -80, -260); man(w, hs + P(0, 26, 0), UP, W.unit(P(-0.6, 0, -0.7)), BARREL, 1.7, ((0.8, 2.0), (1.0, 1.6)), 0.5, hat=W.BLUE, part="he was on his own with a knife and fork") if np.linalg.norm(hs) < 1000 else None
    for g in (-1, 1): [[fill(w, P(g * (780 + 60 * u), -780 + 86 * h, 560 - 0 * h), P(-g, 0, -0.5), UP, (82, 34, 82), W.BLUE if (h * 3 + u) % 8 == 0 else FAMILY, "they had all gone down", 446, 1130) for u in (0, 1) if np.linalg.norm(P(g * (780 + 60 * u), -780 + 86 * h, 560)) < 1095] for h in range(13)]
    for x in range(-12, 13): [fill(w, P(x * 88, -965, z * 88), UP, X, (83, 13, 83), W.BLUE if (x + z * 2) % 5 == 0 else FAMILY if (x + z) % 2 else AXE, "down there for the beer", 446, 1130) for z in range(-11, 12) if np.linalg.norm(P(x * 88, -965, z * 88)) < 1100]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and there was an axe", "she was thinking", "she took the jug", "he was on his own with a knife and fork", "and the maid cried", "they were all in a row", "while it was running", "it was stuck in the beam")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "axe": eye([-300, 520, -1500], [-40, 260, 0], 72),
    "row": eye([60, -520, -1660], [0, -480, 0], 72),
    "stairs": eye([1040, 200, -1080], [200, -100, 0], 84),
}
PARTS = {"nucleus": "Suds", "membrane": "Bottles", "cytoplasm": ("Cork", "even"), "sky": "Undercroft"}
FLORA = [
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pipa", "Time", 4), ("Carassius", "Mass", 4), ("Chelodina", "Charge", 4), ("Paddlefish", "Space", 4), ("Pike", "Space", 2))]
HIVES = []
