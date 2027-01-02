"""He is flying and it is a bit too hot.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hisdadsaidnottoohigh"
SEED = 3263
NAME = "Not Too High and Not Too Low"
DESCRIPTION = "His dad had made a maze for a king, and it was so good that nobody could get out, and then the king shut them both in a tower so that they could not tell anybody. And the king had got all of the boats. But he had not got the sky. So his dad saved up all of the feathers that came in at the window, little ones and then bigger ones, and he sewed the big ones and he stuck the small ones on with wax. And he made two pairs. And he said, not too low, because the sea will get in the feathers, and not too high. Just stay behind me. And he checked the straps twice. And a man who was ploughing looked up, and a man who was fishing, and they thought that they were gods. And it was brilliant. You would have done it as well. He went up, and he went up, and it was lovely and warm. And there was something dripping. And his dad looked round to see if he was still there. And there were just some feathers, on the water."
SUBJECT = "Icarus and Daedalus, Greek myth from Ovid: the boy with great feathered wax wings stretched across the face of the sun, the wax melting and feathers falling to the sea, his father flying below, the ploughman and the fisherman looking up, the tower and labyrinth of Crete"
ORIGIN = {
    "maker": "his dad, out of what came in at the window",
    "today": "there are a few left on the water",
    "needs": "a bit of cloud",
}
WING, SEA, SUN = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    for i in range(26):                                                      # it was lovely and warm
        a = math.tau * (i + 0.5) / 26; v = P(math.cos(a), math.sin(a), 0); L = 6 if i % 2 else 3
        for m in range(L): fill(w, v * (478 + 58 * m) + Z * (130 + 14 * m), -Z, v + P(-v[1], v[0], 0) * 0.35 * math.sin(m * 1.3) * (i % 2), (66 - 8 * m, 24, 54), W.BLUE if m == L - 1 else SUN, "it was lovely and warm", 446, 1130)
    for q in W.fibonacci(240):
        if q[2] > 0.1: fill(w, q * P(470, 470, 470), q, W.tangent_pair(q)[0], (66, 20, 66), W.BLUE if q[2] > 0.93 else SUN, "it was lovely and warm", 446, 1130)
    for e in (-1, 1):                                                        # and he made two pairs
        pts = [P(e * 70, -520, -330), P(e * 330, -500, -330), P(e * 590, -300, -300), P(e * 700, 40, -240), P(e * 640, 400, -160), P(e * 470, 640, -80)]
        C = []
        for j in range(len(pts) - 1):
            for u in range(9):
                t = u / 9; p0, p1, p2, p3 = pts[max(0, j - 1)], pts[j], pts[j + 1], pts[min(len(pts) - 1, j + 2)]; C.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
        for i in range(len(C) - 1):
            t = i / (len(C) - 2); c = C[i]; d = W.unit(C[i + 1] - c); o = W.unit(P(c[0], c[1], 0)); o = W.unit(o - d * (o @ d) + d * (-0.1 + 0.62 * t)); L = 90 + 330 * math.sin(math.pi * min(1, 0.12 + 0.80 * t)) ** 0.8
            fill(w, c, -Z, d, (62, 44, np.linalg.norm(C[i + 1] - c) * 0.94), W.BLUE if i % 6 == 0 else WING, "he sewed the big ones and he stuck the small ones on with wax", 446, 1130)
            for m in range(2): fill(w, c + o * (56 + 50 * m) - Z * (16 - 13 * m), -Z + o * 0.2, o, (44, 15, 50), W.BLUE if (i + m) % 2 else WING, "he sewed the big ones and he stuck the small ones on with wax", 446, 1130)
            gone = t > 0.62 and (i * 7 + (e > 0) * 3) % 5 < (3 if t > 0.8 else 2)
            if i % 2 == 0 and not gone:
                k = max(1, round(L / 56))
                for m in range(k): r = c + o * (146 + 56 * m) + Z * 9 * m; fill(w, r, -Z + P(-o[1], o[0], 0) * 0.2, o + P(0, -0.05 * m, 0), (62 - 34 * (m / k) ** 2, 16, 53), W.BLUE if m == k - 1 else SEA if m == k - 2 else WING, "he sewed the big ones and he stuck the small ones on with wax", 446, 1130) if np.linalg.norm(r) < 1104 else None
        for n in range(9):                                                   # there was something dripping
            c = C[24 + 2 * n if 24 + 2 * n < len(C) else -1] + P(0, -60, -50); L = 2 + (n * 5) % 4; [fill(w, c - UP * 44 * m, -Z, UP, (22 if m == L - 1 else 13, 22 if m == L - 1 else 13, 40), SUN if m < L - 1 else W.BLUE, "there was something dripping", 446, 1130) for m in range(L)]
    b = P(0, -640, -350)                                                     # he is flying and it is a bit too hot
    for m in range(6):
        r = (66, 80, 82, 70, 76, 92)[m]
        for i in range(10): a = math.tau * (i + 0.5 * (m % 2)) / 10; v = P(math.cos(a), 0, math.sin(a) * 0.7); fill(w, b + v * r + UP * (100 - 42 * m), v, UP, (math.tau * r / 10 * 0.95, 18, 41), W.BLUE if m == 3 or (i + m) % 5 == 0 else SEA, "he is flying", 446, 1130)
    ball(b + P(0, 212, -6), (52, 62, 52), W.BLUE, "he is flying", 28, 14); [fill(w, b + P(math.cos(a) * 60, 250 + math.sin(a) * 34, 10), P(math.cos(a), math.sin(a), 0), P(-math.sin(a), math.cos(a), 0), (74, 20, 34), SUN, "he is flying", 446, 1130) for a in [math.pi * j / 7 for j in range(8)]]
    for g in (-1, 1): fill(w, b + P(19 * g, 220, -62), -Z, X, (14, 14, 17), SEA, "he is flying", 446, 1130); T.limb(w, [b + P(40 * g, -130, 0), b + P(60 * g, -230, 40), b + P(48 * g + 20, -330, 110)], 30, W.BLUE, 42); T.limb(w, [b + P(66 * g, 96, 0), b + P(180 * g, 130, 0), b + P(300 * g, 150, 20)], 28, W.BLUE, 42)
    for i in range(34):                                                      # and there were just some feathers
        a = 2.4 * i; t = (i * 0.618) % 1; c = P(math.cos(a) * (560 + 160 * ((i * 0.7549) % 1)), 380 - 1180 * t, -330 + 300 * math.sin(a)); d = W.unit(P(math.sin(3 * i), -0.4, math.cos(2 * i))); [fill(w, c + d * 36 * m, np.cross(d, UP), d + UP * 0.12 * m, (26 - 6 * abs(m - 1), 12, 35), W.BLUE if m == 2 else WING if i % 3 else SEA, "there were just some feathers", 446, 1130) for m in range(3)]
    fa = P(-600, -560, -430); f = W.unit(P(0.75, 0.06, -0.45)); s = np.cross(UP, f)      # his dad looked round
    ball(fa, (44, 40, 60), SUN, "his dad looked round to see if he was still there", 26, 13); ball(fa + f * 100 + UP * 22, 34, W.BLUE, "his dad looked round to see if he was still there", 20, 13); [rod(fa - f * 60 + s * 18 * g, fa - f * 190 + s * 24 * g, 22, SUN, "his dad looked round to see if he was still there", 42) for g in (-1, 1)]
    for g in (-1, 1):
        for i in range(8): p = fa + s * g * (52 + 30 * i) + UP * (34 * math.sin(0.4 * i)) + f * 10; [fill(w, p - f * (44 * m), UP - s * g * 0.2, f - s * g * 0.12 * i, (28, 14, 42), W.BLUE if m == 3 - (i > 5) else WING if i % 2 else SUN, "his dad looked round to see if he was still there", 446, 1130) for m in range(4 - (i > 5))]
    for i in range(-15, 16):                                                 # the sea will get in the feathers
        for k in range(-15, 16):
            x, z = 66 * i, 66 * k; hy = 26 * math.sin(0.9 * i + 0.5 * k) + 16 * math.sin(1.4 * k); p = P(x, -930 + hy, z)
            if np.linalg.norm(p) < 1112: fill(w, p, UP - X * 0.34 * math.cos(0.9 * i + 0.5 * k), X, (62, 18, 62), W.BLUE if hy > 27 else SEA, "the sea will get in the feathers", 446, 1130)
    is_ = P(620, -840, 330)                                                  # he had made a maze for a king
    for r in range(4):
        n = 6 + 6 * r
        for i in range(n):
            if (i * 5 + r) % n == 0: continue
            a = math.tau * i / n; v = P(math.cos(a), 0, math.sin(a)); [fill(w, is_ + v * (46 + 52 * r) + UP * (34 + 40 * m), v, UP, (math.tau * (46 + 52 * r) / n * 0.95, 16, 38), W.BLUE if m else WING if r % 2 else SUN, "his dad had made a maze for a king", 446, 1130) for m in range(2)]
    tw = P(720, -780, -60); [[fill(w, tw + P(math.cos(b), 0, math.sin(b)) * (66 if m < 6 else 84) + UP * 52 * m, P(math.cos(b), 0, math.sin(b)), UP, (48 if m < 6 else 60, 20, 49), W.BLUE if m == 6 else SEA if (m, j) in ((4, 5), (4, 4)) else SUN, "the king shut them both in a tower", 446, 1130) for j, b in enumerate([math.tau * j / 8 for j in range(8)])] for m in range(7)]
    bt = P(150, -860, -640); [fill(w, bt + X * 40 * i + UP * 2.6 * i * i + Z * g * (42 - 3 * i * i), Z * g - UP * 0.4, X, (40, 15, 38), W.BLUE if i % 3 == 0 else SUN, "a man who was fishing looked up", 446, 1130) for i in range(-3, 4) for g in (-1, 1)]; sit(w, bt + UP * 16, W.unit(P(-0.4, 0, 0.6)), WING, 0.95, ((0.9, 1.1), (0.8, 1.0)), "a man who was fishing looked up"); rod(bt + P(-40, 120, 0), bt + P(-230, 200, -40), 13, W.BLUE, "a man who was fishing looked up", 40)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he is flying", "there was something dripping", "his dad looked round to see if he was still there", "a man who was fishing looked up", "limb", "he sewed the big ones and he stuck the small ones on with wax", "it was lovely and warm", "there were just some feathers", "the king shut them both in a tower", "his dad had made a maze for a king", "the sea will get in the feathers")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "dad": eye([-880, -420, -1020], [-260, -440, -200], 82),
    "wing": eye([940, 300, -900], [280, 60, -100], 88),
    "sea": eye([420, -620, -1120], [160, -600, -100], 84),
}
PARTS = {"nucleus": "Hangingten", "membrane": "Skyislands", "cytoplasm": ("Feather", "streams"), "sky": "Sunburst"}
FLORA = [
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Charge", 4), ("SandDollar", "Space", 4), ("Pelican", "Mass", 2), ("FeatherStar", "Time", 4), ("Albatross", "Mass", 1))]
HIVES = []
