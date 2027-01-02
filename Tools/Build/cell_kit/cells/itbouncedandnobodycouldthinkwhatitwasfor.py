"""He does not stick to anything, and he has got the newspaper on him.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itbouncedandnobodycouldthinkwhatitwasfor"
SEED = 3811
NAME = "They Sent Some to Everybody and They Said It Was Lovely"
DESCRIPTION = "There was a war on, and there was not any rubber, because it was all in the wrong place. And a man was trying to make some, in a glass tube, and he put in a drop of something that you put on boils. And it went pink, and it went like dough. And he threw it on the floor, and it came back. And everybody in the laboratory stopped work. And you could pull it, slowly, and it went right across the room. And if you pulled it fast it broke, with a snap. And if you hit it with a hammer it went in bits like a plate. And if you left it on the desk it went flat and it ran down in the drawer. And you could press it on the funny page, and it came off with the picture on it, and then you could pull his nose. And it was wonderful. And it was not any use at all. And they sent a lump of it to all the cleverest men in the country, and they said, what is it for? And they all wrote back. And they said, we do not know, but could we have some more. And it was at a party, for years, it was only at parties. And there was a man there, and he was out of work, and he owed twelve thousand dollars. And he said, I know what it is for. And it was nearly Easter, so he put it in an egg. And some men took it round the moon with them, to hold the spanners down. And they got it out, and they looked at it. And one of them had got it in his hair."
SUBJECT = "James Wright's bouncing putty made at General Electric in 1943, which Peter Hodgson sold in plastic eggs as Silly Putty."
ORIGIN = {
    "maker": "a man in a laboratory, and a man who owed twelve thousand dollars",
    "today": "it has gone down in the drawer",
    "needs": "an egg, and somebody to be bored",
}
PINK_, LAB, EGGS = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # you could pull it slowly and it went right across the room, and the core is in the middle of it
    def goo(t, k): return W.BLUE if (k * 3 + int(t * 40)) % 13 == 0 else PINK_
    for s_, tw in ((1, 0.0), (-1, 0.5)):
        pts = []; rad = []
        for i in range(25):
            u = -1 + 2 * i / 24; sw = 560 * math.cos(u * math.pi / 2) ** 0.8; a = math.pi * (0.5 if s_ > 0 else 1.5) ; pts.append(P(960 * u * (1 - 0.0 * abs(u)), 90 + 40 * math.sin(4 * u) + s_ * sw * 0.98, -120 * math.cos(u * 3))); rad.append(66 + 66 * abs(u) ** 2)
        tube(w, pts, rad, PINK_, "it went right across the room", 14, 62, goo, th=11)
    # one of them has got it on each end
    for e, C_ in ((-1, LAB), (1, EGGS)):
        b = P(930 * e, -400, -260); b = P(900 * e, -420, -220); g = W.unit(P(-e, 0, -0.55)); s_ = np.cross(UP, g); man(w, b, UP, g, C_, 1.9, ((1.2, 2.3), (1.2, 2.3)), 0.9, part="and everybody in the laboratory stopped work"); h = b + UP * 372; h = h if np.linalg.norm(h) < 1060 else h; hd(h, 58, g, W.BLUE, LAB if e > 0 else EGGS, "and everybody in the laboratory stopped work"); [disc(h + g * 60 + s_ * 24 * q + UP * 10, g, 19, W.BLUE if q > 0 else C_, "and everybody in the laboratory stopped work", 13, 9) for q in (-1, 1)]
        for r in range(3): R = 44 + 78 * r; k = max(3, round(math.tau * R / 80)); [fill(w, b + P(math.cos(a) * R, -20, math.sin(a) * R), UP, P(-math.sin(a), 0, math.cos(a)), (74, 14, math.tau * R / k * 0.92), W.BLUE if (n + r) % 4 == 0 else C_, "and everybody in the laboratory stopped work", 446, 1130) for n in range(k) for a in [math.tau * n / k]]
    # and on the bench there is one that has gone flat, and it is running down in the drawer
    for i in range(-6, 7):
        for j_ in range(3): fill(w, P(104 * i, -600, -420 - 90 * j_), UP, X, (98, 20, 84), W.BLUE if (i + 2 * j_) % 6 == 0 else LAB, "if you left it on the desk it went flat", 446, 1130)
        fill(w, P(104 * i, -650, -645), -Z, X, (98, 13, 70), LAB if i % 2 else W.BLUE, "if you left it on the desk it went flat", 446, 1130)
        fill(w, P(104 * i, -735, -(645 if i not in (1, 2) else 690)), -Z, X, (98, 13, 84), EGGS if i in (1, 2) else LAB, "if you left it on the desk it went flat", 446, 1130) if abs(i) < 6 else None
    for r in range(4): R = 26 + 44 * r; k = max(4, round(math.tau * R / 48)); [fill(w, P(156 + math.cos(a) * R * 1.1, -576 + 22 * math.cos(r / 4 * math.pi / 2), -510 + math.sin(a) * R * 0.8), W.unit(UP + 0.2 * r * P(math.cos(a), 0, math.sin(a))), P(-math.sin(a), 0, math.cos(a)), (42, 14, math.tau * R / k * 0.86), W.BLUE if (n * 3 + r) % 11 == 0 else PINK_, "it ran down in the drawer", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k]]
    for x in (110, 156, 204): [fill(w, P(x + 6 * math.sin(i), -596 - 34 * i, -668 - 6 * min(i, 4)), -Z, UP, (40 - 2 * i, 15, 32), PINK_, "it ran down in the drawer", 446, 1130) for i in range(3 + x % 3)]
    # and there were some eggs, and they were in boxes, because it was nearly Easter
    for i in range(6):
        for j_ in range(2):
            c = P(-560 + 108 * i - 0, -540, -480 - 110 * j_)
            if i > 4: continue
            for m in range(6):
                ph = math.pi * (m + 0.5) / 6; k = max(4, round(11 * math.sin(ph))); [fill(w, c + P(math.cos(a) * math.sin(ph) * 40, math.cos(ph) * 55 + 12, math.sin(a) * math.sin(ph) * 40), W.unit(P(math.cos(a) * math.sin(ph), math.cos(ph) * 0.7, math.sin(a) * math.sin(ph))), P(-math.sin(a), 0, math.cos(a)), (27, 8, math.tau * 40 * math.sin(ph) / k * 0.86), W.BLUE if m == 3 else (EGGS, PINK_, EGGS)[(i + j_) % 3], "he put it in an egg", 446, 1130) for n in range(k) for a in [math.tau * n / k]]
    # and they pressed it on the funny page, and it came off with the picture on it
    c = P(480, -575, -470); [fill(w, c + P(44 * i, 0, 44 * j_), UP, X, (41, 11, 41), W.BLUE, "you could press it on the funny page", 446, 1130) for i in range(-2, 3) for j_ in range(-1, 2)]; ball(c + P(0, 16, 0), P(40, 9, 34), PINK_, "you could press it on the funny page", 15, 8); [fill(w, c + P(12 * e, 30, 8), UP, X, (9, 9, 14), LAB, "you could press it on the funny page", 446, 1130) for e in (-1, 1)]; [fill(w, c + P(-20 + 10 * i, 30, -14 - 4 * (2 - abs(i - 2))), UP, X, (10, 9, 9), LAB, "you could press it on the funny page", 446, 1130) for i in range(5)]
    # and it was at the back, there is a wall with all the letters they got
    for r in range(8):
        for n in range(30):
            a = math.radians(12 + 156 * n / 29); o = P(math.cos(a), 0, math.sin(a)); q = o * 900 + UP * (-560 + 118 * r); L = math.radians(156 / 29) * 900
            if np.linalg.norm(q) > 1090 or (n * 5 + r * 3) % 4 == 0: continue
            fill(w, q, -o, UP, (L * 0.86, 9, 96), W.BLUE if (n + r) % 5 == 0 else LAB if (n + r) % 2 else EGGS, "they all wrote back and they said could we have some more", 446, 1130)
    # some men took it round the moon, and it is up there, in bits, like a plate
    mo = P(-420, 830, -120); ball(mo, 120, EGGS, "some men took it round the moon with them", 40, 11, lambda q: W.BLUE if (q[0] * 5 + q[1] * 9) % 4 < 0.6 else EGGS); [fill(w, P(300 + 90 * math.cos(i * 2.4) * (i % 5) / 2, 800 + 70 * math.sin(i * 2.4) * (i % 5) / 2, -160 + 14 * i), W.unit(P(math.sin(i), math.cos(2 * i), -1)), W.unit(P(1, 0, math.sin(i))), (52, 13, 40), PINK_, "if you hit it with a hammer it went in bits like a plate", 446, 1130) for i in range(14)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it ran down in the drawer", "he put it in an egg", "and everybody in the laboratory stopped work", "you could press it on the funny page")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bench": eye([0, -200, -1650], [0, -580, -480], 52),
    "man": eye([-700, 0, -1650], [-860, -180, -220], 46),
    "moon": eye([-50, 750, -1700], [-80, 780, -100], 52),
}
PARTS = {"nucleus": "Flasks", "membrane": "Pendulums", "cytoplasm": ("Drop", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Artichoke", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Cocoa", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("BarnOwl", "Time", 4), ("Tomopteris", "Charge", 4), ("Flittermouse", "Space", 3), ("Bathypterois", "Mass", 4), ("Casuarius", "Charge", 2))]
HIVES = []
