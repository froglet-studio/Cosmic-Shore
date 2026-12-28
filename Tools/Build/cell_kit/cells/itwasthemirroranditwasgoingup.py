"""The barber has not noticed that it is a tune.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasthemirroranditwasgoingup"
SEED = 3879
NAME = "The Mirror Went Up and Down and It Did a Little Squeak"
DESCRIPTION = "It is a mirror and it is in a barber's shop. And the barber was his dad. And he was called Ctesibius, and he thought that it would be nice if it went up and down, so he put it on a string, and there was a lead ball on the other end of it, and it was in a pipe so that you could not see. And when the ball went down the pipe it pushed all of the air out. And it went eep. And everybody else would have oiled it. And he thought about that for a very long time, and then he got a lot of pipes, and he put a big tank of water under them to push the air. And that was the first organ there ever was. And it was so loud that they had it for the gladiators. And his wife learned to play it, and she was called Thais."
SUBJECT = "Ctesibius of Alexandria, barber's son, adjustable counterweighted mirror squeak leads to the hydraulis, first pipe organ, Thais, third century BC"
ORIGIN = {
    "maker": "a barber, whose boy keeps putting things on strings",
    "today": "sit still, it is only the mirror",
    "needs": "a comb, and some pipes, quite a lot of pipes",
}
PIPES, SHOP, MIRROR = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it is a mirror and it goes up and down, and it goes eep
    for m in range(3): R = 462 + 54 * m; k = round(math.tau * R / 74); [fill(w, P(math.cos(b) * R, math.sin(b) * R, -140 - 30 * (m == 1)), W.unit(P(math.cos(b) * (m - 1) * 0.8, math.sin(b) * (m - 1) * 0.8, -1)), P(-math.sin(b), math.cos(b), 0), (50, 16, math.tau * R / k * 0.9), W.BLUE if m == 1 and n % 2 else MIRROR, "it was his mirror and it went up and down", 446, 1130) for n in range(k) for b in [math.tau * n / k]]
    for n in range(24): b = math.tau * n / 24; c = P(math.cos(b) * 612, math.sin(b) * 612, -140); ball(c, P(26, 26, 20), W.BLUE if n % 3 == 0 else MIRROR, "it was his mirror and it went up and down", 17, 10)
    [fill(w, P(0, 660 + 44 * i, -140), -Z, UP, (13, 13, 39), W.BLUE if i % 2 else MIRROR, "there was a string", 446, 1130) for i in range(7)]
    for g in range(2): c = P((0, 620)[g], 990 - 40 * g, -140); [fill(w, c + P(math.cos(b), math.sin(b), 0) * 46, P(math.cos(b), math.sin(b), 0), P(-math.sin(b), math.cos(b), 0), (30, 13, math.tau * 46 / 10 * 0.88), SHOP, "there was a string", 446, 1130) for n in range(10) for b in [math.tau * n / 10] if np.linalg.norm(c + P(math.cos(b), math.sin(b), 0) * 46) < 1100]
    [fill(w, q, -Z, W.unit(P(1, -0.06, 0)), (13, 13, 50), W.BLUE if i % 2 else MIRROR, "there was a string", 446, 1130) for i in range(9) for q in [P(66 + 62 * i, 1020 - 4 * i, -140)] if np.linalg.norm(q) < 1100]
    # the ball goes down the pipe and it pushes all of the air out
    c = P(690, 0, -140)
    for r in range(17): y = 620 - 78 * r; [fill(w, c + P(math.cos(b) * 78, y, math.sin(b) * 78), P(math.cos(b), 0, math.sin(b)), UP, (46, 7, 71), W.BLUE if (r + n) % 6 == 0 else PIPES, "there was a lead ball in the pipe", 446, 1130) for n in range(9) for b in [math.tau * n / 9] if not (math.sin(b) < -0.5 and -2 < r - 5 < 4) and np.linalg.norm(c + P(0, y, 0)) < 1080]
    ball(c + UP * 160, P(56, 56, 56), MIRROR, "there was a lead ball in the pipe", 26, 11); rod(c + UP * 220, c + UP * 780, 13, W.BLUE, "there was a string", 60)
    for i in range(5): R = 60 + 42 * i; [fill(w, P(690, -690, -140) + P(math.cos(b) * R * 0.5 - 90 - 20 * i, math.sin(b) * R, -40), -Z, W.unit(P(-math.sin(b) * 0.5, math.cos(b), 0)), (13, 13, 36), W.BLUE if i % 2 else MIRROR, "it went eep", 446, 1130) for b in [math.radians(130 + 20 * n) for n in range(6)] if np.linalg.norm(P(690, -690, -140) + P(math.cos(b) * R * 0.5 - 90 - 20 * i, math.sin(b) * R, -40)) < 1090]
    # and then he got a lot of pipes, that is the first one there ever was
    for i in range(15):
        a = math.radians(158 - 9.8 * i) ; R = 760; H = 460 + 560 * math.sin(math.pi * (i + 0.5) / 15) ** 1.4; cx = P(math.cos(a) * R, -560, math.sin(a) * R)
        for r in range(int(H / 80)): [fill(w, cx + P(math.cos(b) * 58, 80 * r, math.sin(b) * 58), P(math.cos(b), 0, math.sin(b)), UP, (40, 6, 73), W.BLUE if r == int(H / 80) - 1 or (r == 1 and n % 2) else PIPES, "it was the first organ there ever was", 446, 1130) for n in range(8) for b in [math.tau * n / 8] if np.linalg.norm(cx + P(0, 80 * r, 0)) < 1070]
    # there is a man in the chair and he has only come for a trim
    FY = -826
    for r in range(8):
        for i in range(15): x, z = -700 + 100 * i, -640 + 100 * r; q = P(x, FY, z); (fill(w, q, UP, X, (93, 12, 93), W.BLUE if (i + r) % 2 else SHOP, "it was in a barber's shop", 446, 1130) if np.linalg.norm(q) < 1115 else None)
    c = P(-60, FY + 90, -560); f = W.unit(P(0.25, 0, -1)); s_ = W.unit(np.cross(UP, f)); [fill(w, c + f * (-52 + 52 * i) + s_ * (j_ - 0.5) * 62 - UP * 8, UP, f, (58, 20, 48), W.BLUE if i == 1 else SHOP, "he had only come for a trim", 446, 1130) for i in range(3) for j_ in range(2)]; [rod(c + f * a_ * 56 + s_ * b_ * 50 - UP * 20, c + f * a_ * 60 + s_ * b_ * 54 - UP * 80, 17, SHOP, "he had only come for a trim", 36) for a_ in (-1, 1) for b_ in (-1, 1)]
    sit(w, c + UP * 8, f, MIRROR, 1.45, ((0.3, 0.3), (0.3, 0.3)), "he had only come for a trim"); hd(c + UP * 186, 42, f, W.BLUE, SHOP, "he had only come for a trim", False); [fill(w, c + UP * (128 - 30 * m) + (f * math.cos(b) + s_ * math.sin(b)) * (56 + 17 * m), W.unit(f * math.cos(b) + s_ * math.sin(b) + UP * 0.6), W.unit(UP - (f * math.cos(b) + s_ * math.sin(b)) * 0.6), (math.tau * (56 + 17 * m) / 11 * 0.88, 9, 33), W.BLUE if n % 2 else MIRROR, "he had only come for a trim", 446, 1130) for m in range(3) for n in range(11) for b in [math.tau * n / 11]]
    c = P(-270, FY + 8, -520); f = W.unit(P(0.9, 0, -0.35)); man(w, c, UP, f, SHOP, 1.5, ((1.25, 1.9), (1.2, 1.6)), 0.1, part="the barber was his dad"); hd(c + UP * 294, 43, f, W.BLUE, SHOP, "the barber was his dad", False); q = c + UP * 262 + f * 142; rod(q, q + f * 60 + UP * 8, 17, W.BLUE, "the barber was his dad", 30)
    c = P(330, FY + 8, -600); f = W.unit(P(0.55, 0, 0.6)); man(w, c, UP, f, PIPES, 1.15, ((0.7, 2.5), (0.4, 1.8)), 0.1, part="he thought about it for a very long time"); hd(c + UP * 226, 35, f, W.BLUE, SHOP, "he thought about it for a very long time", False)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he had only come for a trim", "the barber was his dad", "he thought about it for a very long time", "there was a lead ball in the pipe", "it went eep")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "mirror": eye([0, 150, -1950], [0, 20, 0], 66),
    "chair": eye([-250, -400, -1700], [-20, -660, -500], 42),
    "pipe": eye([1100, 250, -1400], [420, 60, 0], 56),
}
PARTS = {"nucleus": "Bells", "membrane": "Fishbones", "cytoplasm": ("Note", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Frond", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fuchsia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Argusianus", "Charge", 4), ("Pteridophora", "Mass", 4), ("PeacockSpider", "Time", 4), ("Cassida", "Mass", 3), ("ViolinBeetle", "Space", 4))]
HIVES = []
