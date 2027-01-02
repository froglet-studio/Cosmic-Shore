"""The cakes are on fire and he is thinking about boats.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "youhadonejob"
SEED = 3207
NAME = "She Did Not Know Who He Was"
DESCRIPTION = "He was a king but he was hiding. And it was all wet there, it was all reeds and mud, and he came to a house and there was a lady. And she did not know. She just thought that he was a man. And she said, you can stop here but you have to watch the cakes. And they were on the flat stone by the fire. And he said yes. And he sat down and he was mending his bow, and he was thinking about all the boats that were coming, with the dragons on the front, and what was he going to do. And there was a smell. And she came in and she shouted at him. She said, you are happy enough to eat them but you can not be bothered to turn them over. And he said, sorry. And he did not say that he was the king. He could have said. And then he went and he won it all back. And that is hundreds and hundreds of years ago and the only thing that anybody knows is the cakes."
SUBJECT = "King Alfred burns the cakes, hiding from the Vikings in the Athelney marshes, cowherd's wife scolds him, hearth"
ORIGIN = {
    "maker": "a king with nowhere to be a king",
    "today": "she does not know who he is",
    "needs": "somebody to turn the cakes over",
}
FIRE, HER, HOUSE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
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
    for i in range(60):                                                      # they were on the flat stone by the fire
        a = i * W.GOLDEN; r = 440 + 62 * ((i * 0.7549) % 1); t = (i * 0.5698) % 1
        b = P(math.cos(a) * r, -430 + 60 * t, math.sin(a) * r)
        for m in range(5):
            p = b + UP * (62 * m) + P(math.cos(a), 0, math.sin(a)) * (20 * math.sin(m + i) + 30)
            if np.linalg.norm(p) > 455: fill(w, p, P(math.cos(a), 0, math.sin(a)), UP + 0.4 * P(-math.sin(a), 0, math.cos(a)) * math.sin(m * 1.3 + i), (46 - 8 * m, 15, 64), W.BLUE if m == 4 else FIRE, "there was a fire", 446, 1130)
    for i in range(10):
        a = math.tau * i / 10; d = P(math.cos(a), 0, math.sin(a))
        rod(d * 560 - UP * 560, d * 150 - UP * 500 + UP * 40, 58, HOUSE, "there was a fire", 80)
    st = P(0, -640, -560)
    for i in range(-7, 8):
        for k in range(-3, 4):
            p = st + P(62 * i, 0, 58 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP, X, (55, 14, 59), W.BLUE if (i + k) % 6 == 0 else HOUSE, "they were on the flat stone", 446, 1130)
    for n in range(11):                                                      # you have to watch the cakes
        c = st + P(-390 + 78 * n * 1.0, 44, -96 if n % 2 else 40); bad = 2 <= n <= 8
        for m in range(3):
            r = (52, 60, 44)[m]
            for i in range(10):
                a = math.tau * i / 10; v = P(math.cos(a), 0, math.sin(a))
                fill(w, c + v * (r - 18) + UP * 24 * m, v + UP * 0.8 * (m == 2), UP if m < 2 else v, (math.tau * r / 10 * 0.8, 15, 24 if m < 2 else 40), (W.BLUE if i % 3 == 0 else HER) if not bad else (FIRE if (i + m) % 3 else W.BLUE), "you have to watch the cakes", 446, 1130)
        if n in (2, 8):                                                              # and there was a smell
            pts = [c + P(60 * (n - 5) / 3 * j ** 0.7 + 20 * math.sin(n + 0.9 * j) * j * 0.6, 100 + 105 * j, -30 - 12 * j) for j in range(6 + n % 3)]
            pts = [p for p in pts if np.linalg.norm(p) > 500]
            if len(pts) > 2: tube(w, pts, [13 + 5 * j for j in range(len(pts))], W.BLUE, "there was a smell", 5, 52, lambda t, g: HOUSE if g == 0 else W.BLUE)
    c = P(-560, -800, -330); f = W.unit(P(0.75, 0, -0.55)); k = 2.5            # he was mending his bow
    sit(w, c, f, HOUSE, k, ((0.75, 0.55), (0.65, 0.35)), "he was a king but he was hiding")
    for i in range(6): fill(w, c + UP * k * 40 + P(0, -60 - 0 * i, 0) + P(math.cos(i), 0, math.sin(i)) * 60, UP, X, (70, 70, 70), W.BLUE if i % 2 else HER, "he was a king but he was hiding", 446, 1130)
    s = np.cross(UP, f)
    for i in range(-9, 10):
        t = i / 9; p = c + UP * k * 86 + f * (k * 74 - 70 * t * t) + (UP * 0.9 + s * 0.35) * 250 * t
        if 470 < np.linalg.norm(p) < 1112: fill(w, p, s, UP * 0.9 + s * 0.35 - f * 0.5 * t, (24, 24, 32), W.BLUE if i % 3 == 0 else FIRE, "he was mending his bow", 446, 1130)
    for n, (dx, dy, k2) in enumerate(((-60, 200, 0.24), (0, 290, 0.36))):          # he was thinking
        ball(c + UP * k * 150 + P(dx * 0.5, dy * 0.8, -20), 34 + 14 * n, W.BLUE, "he was thinking about all the boats", 16, 13)
    for (x, y, z, k2) in ((-560, 420, -330, 1.0), (-80, 690, -300, 1.25), (470, 800, -160, 0.95)):         # with the dragons on the front
        b = P(x, y, z)
        for i in range(-6, 7):
            t = i / 6; w0 = 74 * k2 * math.sqrt(max(0.06, 1 - t * t)); up = 74 * k2 * abs(t) ** 2.4
            for g in (-1, 1):
                for m in range(2): 
                    p = b + X * 44 * k2 * i + Z * g * (w0 - 20 * m) * 0.8 + UP * (up + 34 - 34 * m) * k2
                    if 500 < np.linalg.norm(p) < 1112: fill(w, p, Z * g - UP * 0.3 * m, X + UP * 0.9 * t * abs(t), (33 * k2, 14, 43 * k2), W.BLUE if m == 0 and i % 2 else HER, "he was thinking about all the boats", 446, 1130)
            if abs(i) < 5 and i % 2 == 0:
                p = b + P(44 * k2 * i, 64 * k2, -84 * k2)
                fill(w, p, Z, UP, (38 * k2, 14, 38 * k2), FIRE if i % 4 else W.BLUE, "he was thinking about all the boats", 446, 1130)
        for m in range(4):
            for j in range(-2, 3):
                p = b + P(40 * k2 * j, (120 + 42 * m) * k2, 10 - 6 * abs(j))
                if 500 < np.linalg.norm(p) < 1112: fill(w, p, Z, UP, (38 * k2, 14, 40 * k2), FIRE if j % 2 else W.BLUE, "he was thinking about all the boats", 446, 1130)
        nk = [b + P(-250, 80, 0) * k2, b + P(-300, 150, 0) * k2, b + P(-290, 220, 0) * k2, b + P(-350, 236, 0) * k2]
        tube(w, nk, [30 * k2, 26 * k2, 26 * k2, 16], HER, "they had dragons on the front", 7, 34, lambda t, g: W.BLUE if g == 0 else HER)
    c = P(570, -850, -330); f = W.unit(P(-0.75, 0, -0.4)); s = np.cross(UP, f); k = 3.0     # and she came in and she shouted at him
    man(w, c, UP, f, HER, k, ((0.35, 1.5), (0.95, 0.85)), 0.2, hat=W.BLUE, part="she came in and she shouted at him")
    for m in range(6):
        r = (40 + 9 * m) * k * 0.62
        for i in range(14):
            a = math.tau * (i + 0.5 * (m % 2)) / 14; v = f * math.cos(a) + s * math.sin(a)
            p = c + UP * (112 - 21 * m) * k + v * r
            if 455 < np.linalg.norm(p) < 1112: fill(w, p, v, UP, (math.tau * r / 14 * 0.92, 15, 60), W.BLUE if m == 5 or (abs(i - 0) < 2 and m) else HER, "she came in and she shouted at him", 446, 1130)
    for i in range(3):                                                       # you are happy enough to eat them
        d = W.unit(f * 0.9 + UP * (0.5 - 0.45 * i))
        for j in range(2): 
            p = c + UP * k * 178 + f * 90 + d * (60 + 74 * j)
            if 470 < np.linalg.norm(p) < 1112: fill(w, p, np.cross(d, s), d, (20, 16, 58), FIRE, "she came in and she shouted at him", 446, 1130)
    for i in range(130):                                                     # and it was all wet there, it was all reeds and mud
        a = math.pi * (0.02 + 0.96 * ((i * 0.7549) % 1)); r = 700 + 230 * ((i * 0.5698) % 1); b = P(math.cos(a) * r, -640, math.sin(a) * r)
        q = np.linalg.norm(b)
        if q > 1060: b *= 1060 / q
        L = 3 + i % 4
        for m in range(L):
            p = b + UP * 74 * m + X * 5 * m * m * math.sin(i)
            if np.linalg.norm(p) < 1112: fill(w, p, P(math.cos(i), 0, math.sin(i)), UP + X * 0.12 * m * math.sin(i), (16 + 14 * (m == L - 1), 16 + 10 * (m == L - 1), 72), HER if m == L - 1 else HOUSE if i % 3 else W.BLUE, "it was all reeds and mud", 446, 1130)
    for i in range(-15, 16):
        for kk in range(-15, 16):
            p = P(62 * i, -880 + 16 * math.sin(i * 0.8) * math.cos(kk * 0.7), 62 * kk)
            if np.linalg.norm(p) < 1112 and (i * 3 + kk) % 8: fill(w, p, UP, X, (58, 18, 58), W.BLUE if kk > 5 and (i + kk) % 2 else HER if kk > 5 else HOUSE if (i + kk) % 5 else W.BLUE, "it was all reeds and mud", 446, 1130)
    cr = P(-820, -640, -470)                                                 # and he did not say that he was the king
    for i in range(12):
        a = math.tau * i / 12; fill(w, cr + P(math.cos(a) * 62, 0, math.sin(a) * 62), P(math.cos(a), 0, math.sin(a)), UP, (30, 14, 74 if i % 2 else 44), FIRE if i % 2 else W.BLUE, "he did not say that he was the king", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he did not say that he was the king", "he was mending his bow", "he was a king but he was hiding", "you have to watch the cakes", "she came in and she shouted at him", "limb", "they had dragons on the front", "he was thinking about all the boats", "there was a fire", "they were on the flat stone", "there was a smell", "it was all reeds and mud")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "cakes": eye([60, -330, -1310], [0, -600, -400], 80),
    "him": eye([-1000, -260, -780], [-300, -420, -200], 90),
    "boats": eye([760, 780, -800], [-60, 420, -100], 98),
}
PARTS = {"nucleus": "Bestseat", "membrane": "Dragonsiege", "cytoplasm": ("Herebe", "even"), "sky": "Longgrass"}
FLORA = [
    {"species": "Cocoa", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Banana", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Papyrus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Uca", "Charge", 4), ("HorseshoeCrab", "Mass", 4), ("Delphinapterus", "Time", 2), ("Platypus", "Mass", 1), ("Chimaera", "Space", 4))]
HIVES = []
