"""It is a letter and they have not looked in it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasabouthimtheysaid"
SEED = 3428
NAME = "They Said It Is Not Our Business to Open It"
DESCRIPTION = "There were two of them and nobody could tell which was which, not even the queen. And they had been at school with him. And the king sent for them, and he said, your friend is not himself, find out what it is. So they asked him. And he said, can you play this, and it was a whistle, and they said no. And he said, well then, do not try to play me. And then they were on a ship, all three of them, going to England. And they had got a letter for the king there, and it had a big seal on it, and they were looking after it. And it was a rough night and he could not sleep, and he got up in the dark and he put his hand in their bag. And he read it. And it said, when he gets there, cut his head off, do not even stop to sharpen it. So he sat down, and he did another one, in his best writing. And he had his dad's ring, so he could do the seal. And he put it back. And then in the morning there were some pirates, and he got on their ship, and they went off with him. And the two of them went on to England. And they had still got the letter."
SUBJECT = "Rosencrantz and Guildenstern carry the sealed commission to England, Hamlet by Shakespeare: Hamlet rewrites the letter at sea with his father's signet ring, the recorder, the pirates."
ORIGIN = {
    "maker": "his uncle, and he had put a kiss on the end",
    "today": "the two of them are still looking after it",
    "needs": "opening",
}
SEA, PAPER, SEAL = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    tp = lambda x: -470 + 0.72 * abs(x)                                         # they have not looked in it
    for x in range(-10, 11):
        for y in range(-9, 6):
            p = P(x * 76, y * 76 - 30, -430 - 30 * math.cos(x * 0.15)); 
            if p[1] + 38 < tp(p[0]) and p[1] > -720: fill(w, p, -Z, UP, (73, 14, 73), SEAL if p[1] + 130 > tp(p[0]) and (x + y) % 2 == 0 else W.BLUE if (x * 5 + y * 3) % 17 == 0 else PAPER, "they had got a letter", 446, 1130)
        for y in range(-9, 5): p = P(x * 76, y * 76 - 30, 450); fill(w, p, -Z, UP, (73, 14, 73), W.BLUE if (x + y) % 9 == 0 else SEA, "they had got a letter", 446, 1130)
        for y in range(5, 14):
            p = P(x * 76, y * 76 - 30, 450 + 26 * (y - 5)); fill(w, p, P(0, 0.3, -1), UP, (73, 13, 73), W.BLUE if abs(abs(p[0]) - (1010 - p[1]) * 1.15) < 70 else SEAL if (x + y) % 6 == 0 else PAPER, "it is not our business to open it", 446, 1130) if abs(p[0]) < (1010 - p[1]) * 1.15 + 40 and np.linalg.norm(p) < 1095 else None
    for g in (-1, 1): [fill(w, P(g * 800, y * 76 - 30, -380 + 80 * z), X * g, UP, (77, 14, 73), W.BLUE if y == 3 else SEAL, "they had got a letter", 446, 1130) for y in range(-9, 4) for z in range(11) if np.linalg.norm(P(g * 800, y * 76 - 30, -380 + 80 * z)) < 1090]
    for x in range(-10, 11): [fill(w, P(x * 76, -740, -380 + 80 * z), UP, X, (77, 14, 73), SEAL, "they had got a letter", 446, 1130) for z in range(11) if np.linalg.norm(P(x * 76, -740, -380 + 80 * z)) < 1095]
    for x in range(-5, 6):                                                    # in his best writing
        for m in range(12): y = -420 + 92 * m; z = 400 - (0.0010 * max(0, y - 380) ** 2); fill(w, P(x * 70, y, z), P(0, 0.002 * max(0, y - 380), -1), UP, (67, 11, 38), W.BLUE, "in his best writing", 446, 1130); fill(w, P(x * 70, y + 46, z - 8), P(0, 0.002 * max(0, y - 380), -1), X, (13 + 6 * math.sin(x * 3 + m), 13, 62 - 20 * abs(math.sin(x * 1.9 + m * 2.3))), SEA if m % 4 else SEAL, "in his best writing", 446, 1130) if abs(x) < 5 else None
    sc = P(0, -560, -500); disc(sc, -Z, 176, SEAL, "it had a big seal on it", 44, 30, lambda t: W.BLUE if 0.55 < t < 0.8 else SEAL); [ball(sc + P(math.cos(a) * 196, math.sin(a) * 190, 0), 30, SEAL, "it had a big seal on it", 18, 13) for a in [math.tau * z / 18 for z in range(18)]]; [fill(w, sc + P(x, y, -30), -Z, P(-y, x, 0) if x or y else UP, (30, 22, 46), W.BLUE, "he had his dad's ring", 446, 1130) for x, y in ((0, 0), (40, 34), (-40, 34), (0, -48))]
    for g in (-1, 1):                                                         # nobody could tell which was which
        tw = P(g * 440, -930, -560); man(w, tw, UP, W.unit(P(-0.25 * g, 0, -1)), SEA, 2.0, ((1.3, 1.5), (1.3, 1.5)), 0.2, hat=SEAL, part="nobody could tell which was which"); [fill(w, tw + UP * 296 + P(math.cos(a) * 70, 0, math.sin(a) * 70), UP + P(0, 0, 0.3 * math.sin(4 * a)), P(math.cos(a), 0, math.sin(a)), (30, 11, 44), W.BLUE, "nobody could tell which was which", 446, 1130) for a in [math.tau * z / 13 for z in range(13)]]; [fill(w, tw + UP * 386 + P(g * (20 + 34 * m), 16 + 30 * m, 20), Z, P(g, 0.8 - 0.3 * m, 0), (26, 11, 44), W.BLUE, "nobody could tell which was which", 446, 1130) for m in range(3)]
    ql = P(820, -560, -330); pq = [ql + P(-0.0, 0, 0), ql + P(10, 300, 40), ql + P(-20, 640, 90), ql + P(-110, 960, 130)]; pq = [P(760, -420, -420), P(790, -120, -330), P(770, 220, -250), P(680, 540, -190), P(540, 800, -150)]; tube(w, pq, [12, 16, 16, 13, 8], W.BLUE, "he did another one", 6, 46, lambda t, k: SEA if t < 0.06 else W.BLUE)
    for m in range(22): t = 0.26 + 0.72 * m / 21; j = min(3, int(t * 4)); u = t * 4 - j; c = pq[j] * (1 - u) + pq[j + 1] * u; d = W.unit(pq[j + 1] - pq[j]); o = W.unit(np.cross(d, P(0.3, 0, -1))); L = 120 * math.sin(math.pi * min(1, (t - 0.22) / 0.80)) ** 0.5; [fill(w, c + o * g * (20 + L * 0.5), P(0.3, 0, -1), W.unit(o * g + d * 0.6), (34, 10, L), SEAL if m % 7 == 3 else SEA if g > 0 else PAPER, "he did another one", 446, 1130) for g in (-1, 1)]
    hm = P(-760, -300, -330); man(w, P(-700, -520, -480), UP, W.unit(P(1, 0, -0.1)), SEAL, 1.5, ((1.3, 1.5), (0.9, 0.7)), 0.6, hat=None, part="he got up in the dark"); cn = P(-590, -300, -500); rod(cn, cn + UP * 70, 21, W.BLUE, "he got up in the dark", 34); [fill(w, cn + UP * (92 + 28 * m), Z, UP, (24 - 10 * m, 17, 28), SEAL, "he got up in the dark", 446, 1130) for m in range(2)]; [fill(w, P(-700 + 60 * x, -548, -480 + 60 * z), UP, X, (57, 26, 57), W.BLUE if x == z else SEA, "he got up in the dark", 446, 1130) for x in (-1, 0, 1) for z in (-1, 0, 1)]
    sh = P(620, 330, 760) * 0.98                                              # in the morning there were some pirates
    for h in range(4): [fill(w, P(-300, -880, 700) * 0 + P(-860 + 0 * x, 0, 0) * 0 + P(x * 72 - 640, 160 + 56 * h + 90 * abs(x / 4.5) ** 3, 640 + g * 90 * (1 - (x / 4.6) ** 2)), P(0, -0.3, g), X, (53, 16, 70), W.BLUE if h == 3 else SEAL if h == 1 else SEA, "there were some pirates", 446, 1130) for x in range(-4, 5) for g in (-1, 1) if np.linalg.norm(P(x * 72 - 640, 160 + 56 * h, 640)) < 1095]
    [fill(w, P(-640 + 58 * x, 460 + 58 * y, 600), P(0.15 * x, 0, -1), UP, (55, 12, 55), W.BLUE if (x, y) in ((0, 1), (-1, 2), (1, 2), (-1, 0), (1, 0)) else SEA, "there were some pirates", 446, 1130) for x in range(-3, 4) for y in range(-1, 5) if np.linalg.norm(P(-640 + 58 * x, 460 + 58 * y, 600)) < 1095]
    for x in range(-13, 14):
        for z in range(-12, 13):
            h_ = math.sin(x * 0.8 - z * 0.5) + 0.5 * math.sin(z * 1.2 + x * 0.4); p = P(x * 84, -960 + 36 * h_, z * 84)
            if np.linalg.norm(p) < 1120: fill(w, p, UP + P(-0.3 * math.cos(x * 0.8 - z * 0.5), 0, 0.2 * math.cos(x * 0.8 - z * 0.5)), X, (81, 17, 81), W.BLUE if h_ > 1.05 else SEA, "it was a rough night", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it had a big seal on it", "he had his dad's ring", "nobody could tell which was which", "he got up in the dark", "he did another one", "in his best writing", "it is not our business to open it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "seal": eye([-120, -480, -1640], [0, -460, 0], 66),
    "quill": eye([980, 420, -1160], [160, 40, 0], 82),
    "flap": eye([-320, 1080, -760], [0, 60, 0], 84),
}
PARTS = {"nucleus": "Shears", "membrane": "Firstclasspost", "cytoplasm": ("Quill", "streams"), "sky": "Rushes"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.7},
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 4), ("Crab", "Mass", 3))]
HIVES = []
