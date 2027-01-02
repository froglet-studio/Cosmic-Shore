"""It is a bird and you have to wind it up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itonlyknewtheone"
SEED = 3185
NAME = "It Went Whirr and Then It Stopped"
DESCRIPTION = "There was a little grey one and it lived in the wood by the sea. And everybody who went to see the king said that the palace was nice and the garden was nice but the bird was the best. And he had never even heard of it. He read about it in a book. And they found it because the girl from the kitchen knew. And it sang, and he cried, and he gave it a gold slipper to wear round its neck and it said, no thank you, I saw you cry. And then a parcel came. And it was another one, but it had got diamonds on, and rubies, and you wound it up and its tail went up and down. And it did the same song thirty-three times, and it was never tired, and it was much nicer to look at. And nobody saw the real one go out of the window. And one night it went whizz. Something went in it, and all of the wheels went round, and it stopped. And then he was ill. And there was somebody sitting on his chest, and he had got his crown on already. And he said, sing, sing, and it could not, because there was not anybody to wind it. And then there was one, on the branch, outside. And I have got a keyboard with a button for a demo."
SUBJECT = "The Emperor's Nightingale, Hans Christian Andersen, jewelled clockwork bird, Death sitting on the emperor's chest"
ORIGIN = {
    "maker": "a parcel, and it had got a ribbon on",
    "today": "one of its wheels has come off",
    "needs": "somebody to wind it, or the other one",
}
BIRD, KING, JEWEL = W.TEAMS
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
    A = P(520, 540, 500)                                                     # it had got diamonds on
    ax = W.unit(P(0.30, 0.95, -0.05))
    for i, q in enumerate(W.fibonacci(560)):
        if q[2] < -0.30 and (q[0] / 0.70) ** 2 + ((q[1] - 0.05) / 0.72) ** 2 < 1:
            continue
        ring = round(q[1] * 6)
        fill(w, q * A * (1 + 0.03 * (i % 2)), q / A, UP - q * q[1] + X * 0.01, (58, 14, 72), W.BLUE if i % 11 == 0 else JEWEL if i % 17 == 0 else BIRD, "you had to wind it up", 446, 1130)
    for i in range(40):
        a = math.tau * i / 40
        x, y = 0.73 * math.cos(a), 0.05 + 0.75 * math.sin(a)
        z = -math.sqrt(max(0.02, 1 - x * x - y * y))
        fill(w, P(x, y, z) * A * 1.05, P(x, y, z), P(-math.sin(a), math.cos(a), 0), (58, 44, 58) if i % 5 == 0 else (30, 32, 60), JEWEL if i % 5 == 0 else W.BLUE, "it had got diamonds on, and rubies", 446, 1130)
    hd = P(150, 760, -130)
    tube(w, [P(60, 500, -40), P(110, 640, -80), hd], [290, 210, 180], BIRD, "you had to wind it up", 16, 54, lambda t, g: JEWEL if 0.9 < t < 1.1 and g % 2 else W.BLUE if 0.9 < t < 1.1 else BIRD)
    ball(hd, (190, 175, 185), BIRD, "you had to wind it up", 48, 15, lambda q: W.BLUE if q[1] > 0.9 else BIRD)
    f = W.unit(P(0.72, 0.42, -0.55)); s = W.unit(np.cross(UP, f)); u = np.cross(f, s)
    for g in (0.30, -0.22):                                                  # and it only knew the one
        d = W.unit(f + u * g)
        for i in range(5):
            q = hd + d * (190 + 38 * i)
            if np.linalg.norm(q) < 1112:
                fill(w, q, u, d, (76 - 15 * i, 30 - 3 * i, 37), JEWEL, "it only knew the one", 446, 1130)
    e0 = hd + P(0, 40, -178)
    for i in range(12):
        a = math.tau * i / 12
        fill(w, e0 + P(math.cos(a) * 50, math.sin(a) * 50, 0), -Z, P(-math.sin(a), math.cos(a), 0), (22, 26, 25), W.BLUE, "it only knew the one", 446, 1130)
    for i in range(7):
        g = i * W.GOLDEN; r = 13 * math.sqrt(i)
        fill(w, e0 + P(r * math.cos(g), r * math.sin(g), -8), -Z, UP, (24, 30, 24), JEWEL, "it only knew the one", 446, 1130)
    for i in range(3):
        for k in range(4 + i):
            q = hd + P(-60 - 34 * k, 172 + 36 * k - 26 * i, 20 * (i - 1))
            if np.linalg.norm(q) < 1112:
                fill(w, q, P(0.6, 1, 0), P(-1, 0.8, 0), (30, 15, 44), W.BLUE if k == 3 + i else KING, "it only knew the one", 446, 1130)
    for i in range(7):                                                       # its tail went up and down
        a = math.pi * (0.80 + 0.40 * i / 6)
        d = P(math.cos(a), -math.sin(a) * 0.9, 0)
        for k in range(8):
            q = P(-430, -60, 60) + d * (90 + 62 * k) + Z * 22 * (i % 2)
            if 540 < np.linalg.norm(q) < 1112:
                fill(w, q, P(0, 0, -1) + 0.1 * d, d, (60, 13, 58), JEWEL if k == 7 else W.BLUE if k % 4 == 2 else BIRD, "its tail went up and down", 446, 1130)
    for r in range(3):
        for i in range(7):
            q0 = P(500, 260 - 80 * r, 60 - 60 * i + 110)
            for k in range(3 + r):
                q = q0 + P(40 + 26 * k, -40 - 54 * k, 0)
                if 530 < np.linalg.norm(q):
                    fill(w, q, P(1, 0.5, 0), P(0.4, -1, 0), (54, 13, 52), W.BLUE if k == 2 + r else KING if r == 0 else BIRD, "its tail went up and down", 446, 1130)
    ky = P(-590, 420, -330); n = W.unit(P(-0.72, 0.5, -0.42)); a1, b1 = W.tangent_pair(n)          # there was not anybody to wind it
    rod(ky - n * 60, ky + n * 170, 46, JEWEL, "there was not anybody to wind it", 46)
    for e in (-1, 1):
        for i in range(18):
            a = math.tau * i / 18
            q = ky + n * 200 + a1 * e * 122 + (a1 * math.cos(a) + b1 * math.sin(a)) * 96
            if np.linalg.norm(q) < 1112:
                fill(w, q, a1 * math.cos(a) + b1 * math.sin(a), n, (31, 30, 44), W.BLUE if i % 6 == 0 else JEWEL, "there was not anybody to wind it", 446, 1130)
    for e in (-1, 1):
        tube(w, [P(110 * e, -520, -40), P(120 * e, -680, -60)], [40, 34], JEWEL, "it had got diamonds on, and rubies", 8, 44, lambda t, g: JEWEL)
    def gear(c, n, R, dm):                                                   # something went in it
        n = W.unit(n); a1, b1 = W.tangent_pair(n); k = round(math.tau * R / 46)
        for i in range(k):
            a = math.tau * i / k; v = a1 * math.cos(a) + b1 * math.sin(a)
            fill(w, c + v * R, v, np.cross(n, v), (34, 24, 42), dm, "one night it went whizz", 446, 1130)
            if i % 2:
                fill(w, c + v * (R + 34), v, n, (34, 38, 24), W.BLUE, "one night it went whizz", 446, 1130)
        for i in range(4):
            v = a1 * math.cos(math.pi * i / 4) + b1 * math.sin(math.pi * i / 4)
            for e in (-1, 1):
                fill(w, c + v * e * R * 0.52, n, v, (22, 20, R * 0.72), W.BLUE, "one night it went whizz", 446, 1130)
    gear(P(560, -330, -560), P(-0.5, 0.2, -1), 118, KING); gear(P(-520, -420, -560), P(0.4, 0.5, -1), 92, JEWEL); gear(P(330, -560, -700), P(0.1, 0.9, -0.6), 74, KING)
    for i in range(34):
        t = i / 33; a = 10 * t
        q = P(620 - 110 * t, -150 + 330 * t, -560) + P(math.cos(a), math.sin(a), 0) * (120 - 86 * t)
        fill(w, q, P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (24, 13, 36), W.BLUE if i % 3 == 0 else KING, "one night it went whizz", 446, 1130)
    for i in range(-10, 11):                                                 # he was ill
        for k in range(-4, 5):
            x, z = 66 * i, -430 + 62 * k
            y = -770 + 62 * math.exp(-((z + 430) / 120) ** 2) * (1 if i < 5 else 0.1) + 14 * math.sin(i * 1.3 + k)
            q = P(x, y, z)
            if np.linalg.norm(q) < 1112:
                fill(w, q, UP + P(0, 0, (z + 430) / 260), X, (62, 18, 58), W.BLUE if (i + k) % 4 == 0 else KING, "and then he was ill", 446, 1130)
    for i in range(-10, 11):
        for e in (-1, 1):
            for m in range(3):
                q = P(66 * i, -808 - 48 * m, -430 + 285 * e)
                if np.linalg.norm(q) < 1112:
                    fill(w, q, Z * e, X, (44, 24, 62), W.BLUE if m == 0 else JEWEL if (i + m) % 3 else KING, "and then he was ill", 446, 1130)
    h = P(520, -680, -480)
    ball(h, (72, 62, 66), KING, "and then he was ill", 30, 14)
    for i in range(9):
        a = math.tau * i / 9
        fill(w, h + P(74 + 22 * (i % 2), 62 * math.cos(a), 62 * math.sin(a)), P(0, math.cos(a), math.sin(a)), X, (30, 15, 34 + 22 * (i % 2)), JEWEL, "he had got his crown on already", 446, 1130)
    dp = P(60, -690, -470)                                                   # there was somebody sitting on his chest
    hs = sit(w, dp, P(0.8, 0, -0.6), KING, 1.75, ((0.8, 0.4), (0.7, 0.8)), "there was somebody sitting on his chest")
    ff = W.unit(P(0.8, 0, -0.6)); sd = np.cross(UP, ff)
    for m in range(5):
        for i in range(-3, 4):
            fill(w, hs - ff * (30 + 14 * m) + sd * i * (20 + 8 * m) + UP * (54 - 66 * m), -ff + sd * 0.25 * i, UP, (24 + 8 * m, 14, 62), W.BLUE if m == 4 else KING, "there was somebody sitting on his chest", 446, 1130)
    for i in range(11):
        a = -0.5 + 2.3 * i / 10
        fill(w, hs + ff * 30 + sd * 90 + UP * 130 + (UP * math.sin(a) + ff * math.cos(a)) * 130, sd, UP * math.cos(a) - ff * math.sin(a), (40 - 2.6 * i, 14, 32), W.BLUE, "there was somebody sitting on his chest", 446, 1130)
    rod(hs + ff * 60 + sd * 90 - UP * 220, hs + ff * 60 + sd * 90 + UP * 100, 16, JEWEL, "there was somebody sitting on his chest", 42)
    br = [P(-1010, -160, -330), P(-860, -190, -430), P(-700, -240, -520), P(-600, -200, -600)]     # and then there was one on the branch
    tube(w, br, [36, 30, 24, 16], JEWEL, "there was one on the branch outside", 7, 44, lambda t, g: W.BLUE if g % 3 == 0 else JEWEL)
    for i in range(14):
        q = br[0] + (br[3] - br[0]) * ((i + 0.5) / 14) + P(0, 40 * (-1) ** i - 40, 30 * math.sin(2 * i))
        fill(w, q, P(math.sin(i), 1, math.cos(i)), P(1, 0.4 * math.sin(i), 0), (30, 13, 52), BIRD if i % 3 else W.BLUE, "there was one on the branch outside", 446, 1130)
    c = P(-720, -130, -500)
    ball(c, (62, 52, 50), BIRD, "there was one on the branch outside", 24, 13, lambda q: W.BLUE if q[2] < -0.2 and q[1] < 0.2 else BIRD)
    ball(c + P(56, 58, -14), 36, BIRD, "there was one on the branch outside", 20, 13)
    fill(w, c + P(100, 74, -26), UP, P(1, 0.5, -0.2), (16, 16, 36), JEWEL, "there was one on the branch outside", 446, 1130)
    for i in range(4):
        fill(w, c + P(-66 - 30 * i, 8 + 12 * i, 10), P(-0.3, 1, 0), P(-1, 0.4, 0), (26, 13, 32), W.BLUE if i % 2 else BIRD, "there was one on the branch outside", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "there was one on the branch outside", "he had got his crown on already", "it had got diamonds on, and rubies", "there was not anybody to wind it", "there was somebody sitting on his chest", "limb", "it only knew the one", "one night it went whizz", "its tail went up and down", "you had to wind it up", "and then he was ill")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bed": eye([240, -420, -1290], [160, -640, -400], 86),
    "real": eye([-860, 60, -1090], [-560, -100, -300], 84),
    "key": eye([-1000, 680, -560], [-200, 200, -100], 96),
}
PARTS = {"nucleus": "MusicBox", "membrane": "Airship", "cytoplasm": ("Note", "even"), "sky": "Moonrise"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "QuakingGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cicada", "Charge", 3), ("Hornet", "Time", 4), ("Butterfly", "Space", 3), ("Macroglossum", "Mass", 4), ("Colugo", "Time", 4))]
HIVES = []
