"""It is a big round palace and somebody has knocked.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "somebodyknockedatthedoor"
SEED = 3256
NAME = "He Had Got the Whole Thing and Then He Lost It"
DESCRIPTION = "He was not very well and he had taken something for it and he fell asleep in a chair. And he had been reading about a king who built a palace. And in his dream it was all there, all of it, and it had got words, two or three hundred lines. There was a dome and the sun was on it, and underneath it was caves and they were made of ice. And there was a river, and it came up out of the ground like a fountain and threw rocks about, and then it went along for five miles, in and out, and then down into the dark, to a sea with no sun on it. And there were gardens and walls and towers going all the way round. And there was a girl with a dulcimer. And he woke up and he had got all of it in his head, and he got his pen and he started writing it down as fast as he could. And somebody knocked at the door. It was a man from Porlock, and it was about some business. And it took an hour. And he went back and sat down and it was gone."
SUBJECT = "Kubla Khan by Coleridge: Xanadu's stately pleasure dome with caves of ice beneath, the sacred river Alph bursting out as a fountain and running down to a sunless sea, the damsel with a dulcimer, and the person from Porlock knocking at the door"
ORIGIN = {
    "maker": "a king who never saw it, and a man in a chair",
    "today": "it is only fifty four lines now",
    "needs": "somebody to pretend that they are out",
}
SEA, SUN, ICE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    for m in range(13):                                                      # there was a dome and the sun was on it
        th = 0.05 + 1.42 * m / 12; y = 640 * math.sin(th) + 30; r = 610 * math.cos(th) ** 0.82; n = max(6, round(math.tau * r / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (m % 2)) / n; v = P(math.cos(a), 0, math.sin(a))
            if m < 7 and abs(math.atan2(v[0], -v[2])) < 0.92 - 0.10 * m: continue
            rib = round(a / (math.tau / 16)) * math.tau / 16; fill(w, v * r + UP * y, v * math.cos(th) + UP * math.sin(th), UP * math.cos(th) - v * math.sin(th), (math.tau * r / n * 0.96, 20, 74), W.BLUE if abs(a - rib) * r < 34 or m == 0 else SUN, "there was a dome and the sun was on it", 446, 1130)
    for m in range(6): r = (56, 74, 60, 34, 20, 13)[m]; [fill(w, P(math.cos(math.tau * i / 9) * r, 700 + 50 * m, math.sin(math.tau * i / 9) * r), P(math.cos(math.tau * i / 9), 0, math.sin(math.tau * i / 9)), UP, (math.tau * r / 9 * 0.95, 14, 47), W.BLUE if m % 2 else SUN, "there was a dome and the sun was on it", 446, 1130) for i in range(9)]
    for i in range(18):                                                      # it is a big round palace
        a = math.tau * (i + 0.5) / 18; v = P(math.cos(a), 0, math.sin(a)); fr = abs(math.atan2(v[0], -v[2])) < 0.5
        if fr: continue
        for m in range(6): fill(w, v * 590 + UP * (10 - 54 * m), v, UP, (40 if m not in (0, 5) else 66, 40 if m not in (0, 5) else 60, 51), W.BLUE if m in (0, 5) else SUN if i % 2 else ICE, "it is a big round palace", 446, 1130)
    for m in range(5):
        r = 480 + 62 * m; n = round(math.tau * r / 70)
        for i in range(n): a = math.tau * i / n; v = P(math.cos(a), 0, math.sin(a)); fill(w, v * r + UP * (-318 - 5 * m), UP, v, (math.tau * r / n * 0.94, 24, 58), W.BLUE if (i + m) % 5 == 0 else SUN if (i // 2 + m) % 2 else ICE, "it is a big round palace", 446, 1130)
    for i in range(150):                                                     # underneath it was caves and they were made of ice
        a = i * W.GOLDEN; r = 300 + 440 * ((i * 0.7549) % 1); L = 2 + int(5 * ((i * 0.5698) % 1) * (1.15 - r / 900)); v = P(math.cos(a), 0, math.sin(a)); wd = 46
        for m in range(L + 1): fill(w, v * r + UP * (-385 - 62 * m), v, UP, (wd * (1 - m / (L + 1.4)), wd * (1 - m / (L + 1.4)) * 0.8, 58), W.BLUE if (i + m) % 5 == 0 else ICE, "underneath it was caves and they were made of ice", 446, 1130)
    for i in range(90):
        a = i * W.GOLDEN; r = 330 + 330 * ((i * 0.7549) % 1); L = 1 + int(3.4 * ((i * 0.5698) % 1)); v = P(math.cos(a), 0, math.sin(a))
        for m in range(L + 1): fill(w, v * r + UP * (-862 + 56 * m), v, UP, (50 * (1 - m / (L + 1.5)), 40 * (1 - m / (L + 1.5)), 53), W.BLUE if i % 6 == 0 else ICE, "underneath it was caves and they were made of ice", 446, 1130)
    path = [P(-640, -290, -470), P(-250, -330, -760), P(180, -350, -700), P(560, -390, -640), P(860, -450, -240), P(900, -530, 200), P(620, -600, 640), P(100, -670, 820), P(-480, -740, 640), P(-660, -800, 160), P(-460, -860, -360), P(-60, -900, -500)]
    prev = None                                                              # and there was a river and it went along for five miles
    for j in range(len(path) - 1):
        for u in range(6):
            t = u / 6; p0, p1, p2, p3 = path[max(0, j - 1)], path[j], path[j + 1], path[min(len(path) - 1, j + 2)]
            p = 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3); d = W.unit(0.5 * ((p2 - p0) + 2 * (2 * p0 - 5 * p1 + 4 * p2 - p3) * t + 3 * (3 * p1 - p0 - 3 * p2 + p3) * t * t)); s = W.unit(np.cross(UP, d)); wd = 1 + 0.05 * j
            for k in range(-2, 3): fill(w, p + s * 48 * k * wd + UP * (9 * math.sin(1.3 * (j * 6 + u) + k)), UP + s * 0.12 * k, d, (46 * wd, 20, 70), W.BLUE if (j * 6 + u + 2 * k) % 7 == 0 or abs(k) == 2 and u % 2 else SEA, "there was a river and it went along for five miles", 446, 1130)
    for i in range(44):                                                      # it came up out of the ground like a fountain and threw rocks about
        a = i * W.GOLDEN; t = (i % 11) / 10; c = P(-650, -290, -470); o = P(math.cos(a), 0, math.sin(a)); r = 16 + 150 * t * t; fill(w, c + o * r + UP * (30 + 520 * t - 170 * t * t * t), o + UP * 0.4, UP * (1.1 - t) + o * t, (32, 15, 58), W.BLUE if i % 5 == 0 else SEA, "it came up out of the ground like a fountain", 446, 1130)
    for i in range(12): a = 2.4 * i; fill(w, P(-650 + math.cos(a) * (130 + 9 * i), 60 + 200 * math.sin(i * 1.7), -470 + math.sin(a) * 120), P(math.cos(a), 0.6, 0.3), UP, (52, 40, 46), ICE if i % 3 else SUN, "it threw rocks about", 446, 1130)
    for i in range(-14, 15):                                                 # down to a sea with no sun on it
        for k in range(-14, 15):
            p = P(68 * i, -965 + 14 * math.sin(i * 0.8 + k * 0.5), 68 * k)
            if np.linalg.norm(p) < 1112: fill(w, p, UP + X * 0.16 * math.cos(i * 0.8 + k * 0.5), X, (64, 18, 64), W.BLUE if (i * 2 + k * 3) % 11 == 0 else SEA, "down to a sea with no sun on it", 446, 1130)
    for n in range(9):                                                       # and walls and towers going all the way round
        a = -math.pi / 2 + math.tau * (n + 0.5) / 9; v = P(math.cos(a), 0, math.sin(a)); c = v * 900
        for m in range(5):
            for i in range(8): b = math.tau * i / 8; q = P(math.cos(b), 0, math.sin(b)); fill(w, c + q * 62 + UP * (-290 + 58 * m), q, UP, (46, 18, 54), W.BLUE if m == 4 else SUN if (m + n) % 2 else SEA, "there were walls and towers going all the way round", 446, 1130)
        for m in range(3): [fill(w, c + P(math.cos(math.tau * i / 8), 0, math.sin(math.tau * i / 8)) * (62 - 22 * m) + UP * (14 + 40 * m), P(math.cos(math.tau * i / 8), 0.7, math.sin(math.tau * i / 8)), UP - P(math.cos(math.tau * i / 8), 0, math.sin(math.tau * i / 8)) * 0.6, (48 - 15 * m, 13, 46), W.BLUE if m == 2 else SUN, "there were walls and towers going all the way round", 446, 1130) for i in range(8)]
        if n not in (4,) :
            for u in range(1, 9): b = a + math.tau / 9 * u / 9; q = P(math.cos(b), 0, math.sin(b)); [fill(w, q * 900 + UP * (-300 + 56 * m), q, UP, (64, 22, 52), W.BLUE if m == 1 and u % 2 else SEA if m else SUN, "there were walls and towers going all the way round", 446, 1130) for m in range(2)] if abs(q[0]) > 0.55 or q[2] > 0 else None
    dr = P(330, -330, -790); f = W.unit(P(-0.25, 0, -1)); s = np.cross(UP, f)      # and somebody knocked at the door
    for i in range(-2, 3):
        for m in range(8): fill(w, dr + s * 47 * i + UP * (30 + 52 * m), f, UP, (45, 26, 50), W.BLUE if (i, m) == (1, 3) else SEA if abs(i) == 2 or m == 7 else SUN, "somebody knocked at the door", 446, 1130)
    mn = dr + f * 150 + s * 20; man(w, mn, UP, -f, ICE, 1.35, ((0.4, 1.5), (0.4, 0.4)), 0.05, hat=SEA, part="it was a man from Porlock"); [fill(w, mn + s * 48 * i + f * 48 * k - UP * 14, UP, f, (45, 20, 45), SEA if (i + k) % 2 else W.BLUE, "it was a man from Porlock", 446, 1130) for i in (-1, 0, 1) for k in (-3, -2, -1, 0, 1)]
    gl = P(-250, -290, -640); sit(w, gl, W.unit(P(0.2, 0, -1)), SUN, 1.35, ((0.6, 0.9), (0.7, 0.9)), "there was a girl with a dulcimer")
    for i in range(-3, 4): fill(w, gl + P(34 * i, 70, -120), UP - Z * 0.4, Z, (31, 24, 100 - 7 * abs(i)), W.BLUE if i % 2 else ICE, "there was a girl with a dulcimer", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it was a man from Porlock", "somebody knocked at the door", "there was a girl with a dulcimer", "it threw rocks about", "it came up out of the ground like a fountain", "limb", "there was a river and it went along for five miles", "there was a dome and the sun was on it", "it is a big round palace", "underneath it was caves and they were made of ice", "there were walls and towers going all the way round", "down to a sea with no sun on it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "door": eye([700, -40, -1180], [220, -160, -300], 80),
    "caves": eye([-560, -700, -960], [0, -560, 0], 92),
    "above": eye([-620, 700, -760], [0, 0, 0], 94),
}
PARTS = {"nucleus": "Vault", "membrane": "Tracery", "cytoplasm": ("Snowflake", "even"), "sky": "Icecave"}
FLORA = [
    {"species": "DevilsClaw", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "AngelTrumpet", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Saguaro", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Vulture", "Time", 2), ("Fox", "Time", 2), ("Wolf", "Mass", 2), ("Hedgehog", "Charge", 3), ("Myrmeleon", "Space", 4))]
HIVES = []
