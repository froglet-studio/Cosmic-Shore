"""Pass me that. No, the other one. Quick, somebody is coming.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hetookallofthescrewsoutandputthembackbeforebreakfast"
SEED = 3965
NAME = "He Went for a Walk Round the Zoo and Looked at the Others"
DESCRIPTION = "It is an orangutan and he has gone out. And when he was a baby he undid all of the bolts on his cot, every night, and then he did them back up again before they came. And when he was big he climbed over the wall, and he had a walk round, and he looked at all of the other animals. And he was not cross. He only threw stones at one, he did not like him. And they made the wall higher. And he did it again. And so they had people dressed up as visitors, to see how he did it, and he knew, he could tell by their shoes. And they got some rock climbers in to find all of the places where you could put your fingers. And then his lady friends started doing it. And he had T shirts, and a song. And they said that he was the hairy Houdini."
SUBJECT = "Ken Allen the Bornean orangutan, San Diego Zoo escapes 1985, hairy Houdini, unbolted his crib, keepers undercover as tourists"
ORIGIN = {
    "maker": "an orangutan, he is only having a look round",
    "today": "is that a keeper, he has got keeper's shoes on",
    "needs": "a banana and a screwdriver",
}
WALL, VISITOR, APE = W.TEAMS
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
    # that is the wall, it is so that he does not get out, and the core is his house, he is not in it
    FY = -790; PW = "they made the wall higher and it did not matter"
    def top(a): return 40 - 330 * max(0, -math.sin(a)) ** 1.6
    for m in range(13):
        y = FY + 40 + 80 * m
        for n in range(44):
            a = math.tau * (n + 0.5 * (m % 2)) / 44; R = 640 + 26 * math.sin(a * 7 + m * 0.9) + 16 * math.sin(a * 13 - m); q = P(math.cos(a) * R, y, math.sin(a) * R)
            if y > top(a) or np.linalg.norm(q) < 470 or np.linalg.norm(q) > 1100: continue
            fill(w, q, W.unit(P(math.cos(a) + 0.25 * math.sin(n * 2.3 + m), 0.2 * math.sin(n * 1.7 + m * 2), math.sin(a) + 0.25 * math.cos(n * 3.1))), UP, (math.tau * R / 44 * 0.93, 15, 76), W.BLUE if y > top(a) - 80 or (n * 3 + m * 5) % 16 == 0 else WALL, PW, 446, 1130)
    # there he is, he is over the top, and his arms are ever so long
    c = P(-470, 90, -430); PA = "he climbed over the top and he had a look round"; f = W.unit(P(-0.35, 0, -1)); s_ = P(-f[2], 0, f[0])
    ball(c, P(170, 190, 150), APE, PA, 48, 14, lambda q: W.BLUE if q[0] * f[0] + q[2] * f[2] > 0.88 else APE); h = c + UP * 262 + f * 30; ball(h, P(108, 116, 104), APE, PA, 40, 14)
    [fill(w, h + f * 92 + (s_ * math.cos(b) + UP * math.sin(b)) * P(118, 104, 118), W.unit(f + (s_ * math.cos(b) + UP * math.sin(b)) * 0.3), s_ * math.cos(b) + UP * math.sin(b), (62, 17, 50), WALL if n % 2 else W.BLUE, PA, 446, 1130) for n in range(12) for b in [math.tau * n / 12] if not 0.6 < math.sin(b) < 2]
    ball(h + f * 100 - UP * 34, P(56, 42, 34), W.BLUE, PA, 26, 13); [ball(h + f * 104 + s_ * e * 34 + UP * 26, P(17, 19, 16), VISITOR, PA, 15, 13) for e in (-1, 1)]; [fill(w, h + f * 134 + s_ * g * 28 - UP * (44 - 7 * abs(g)), f, W.unit(s_ - UP * 0.3 * -g), (13, 14, 25), VISITOR, PA, 446, 1130) for g in (-1, 0, 1)]
    tube(w, [c - s_ * 130 + UP * 120, c - s_ * 240 + UP * 10 + f * 60, c - s_ * 250 - UP * 190 + f * 90, c - s_ * 210 - UP * 360 + f * 90], [66, 54, 46, 50], APE, PA, 9, 50, lambda t, k: W.BLUE if t > 0.88 else APE); tube(w, [c + s_ * 130 + UP * 120, c + s_ * 260 + UP * 190 + f * 70, c + s_ * 330 + UP * 350 + f * 80], [66, 52, 44], APE, PA, 9, 50, lambda t, k: W.BLUE if t > 0.88 else APE)
    for e in (-1, 1): tube(w, [c - UP * 130 + s_ * e * 90 + f * 40, c - UP * 190 + s_ * e * 130 + f * 160, c - UP * 320 + s_ * e * 110 + f * 170], [66, 56, 44], APE, PA, 9, 50, lambda t, k: W.BLUE if t > 0.85 else APE)
    for i in range(22): a = math.tau * i / 22; q = c + P(math.cos(a) * 170, -40 - 30 * (i % 3), math.sin(a) * 150); fill(w, q - UP * 40, W.unit(P(math.cos(a), 0.3, math.sin(a))), UP, (34, 12, 88), APE if i % 4 else W.BLUE, PA, 446, 1130)
    # those are the screws, he has got them all out, and he knows where they go back
    for i in range(11):
        a = math.radians(-52 + 21 * i); q = P(math.cos(a) * 760, 330 + 150 * math.sin(i * 1.3), math.sin(a) * 700); ax = W.unit(P(math.sin(i * 1.7), 1.2, math.cos(i * 2.3))); u, v = W.tangent_pair(ax)
        [fill(w, q + ax * 78 + (u * math.cos(b) + v * math.sin(b)) * 34, ax, u * math.cos(b) + v * math.sin(b), (40, 24, 60), W.BLUE if n % 3 == 0 else VISITOR, "he undid all of the bolts and he did them back up", 446, 1130) for n in range(6) for b in [math.tau * n / 6]]; [fill(w, q + ax * (46 - 15 * g) + (u * math.cos(g * 1.05) + v * math.sin(g * 1.05)) * 17, W.unit(u * math.cos(g * 1.05) + v * math.sin(g * 1.05)), W.unit(ax * 0.3 + np.cross(ax, u * math.cos(g * 1.05) + v * math.sin(g * 1.05))), (15, 17, 38), W.BLUE if g % 4 == 0 else (APE if i % 2 else VISITOR), "he undid all of the bolts and he did them back up", 446, 1130) for g in range(11)]
    # they are keepers, they are pretending, and look at their shoes
    for i in range(6):
        x = (-60, 130, 330, 530, -330, 690)[i]; z = (-800, -760, -740, -640, -800, -480)[i]; c2 = P(x, FY + 40, z); f2 = W.unit(P(-0.5 - 0.3 * (i % 2), 0, 0.5)); C = (VISITOR, WALL)[i % 2]; s2 = P(-f2[2], 0, f2[0])
        if np.linalg.norm(c2) > 1090: c2 = c2 * 1085 / np.linalg.norm(c2)
        man(w, c2, UP, f2, C, 1.35, ((1.0, 1.7) if i % 2 else (0.9, 2.5), (0.9, 1.6)), 0.1, part="they were pretending that they were not keepers"); q = c2 + UP * 264; hd(q, 43, f2, W.BLUE, APE, "they were pretending that they were not keepers", i % 3 == 0); [fill(w, q + UP * (38 + 20 * m), UP, X, ((112, 64)[m], 18, (112, 64)[m]), APE if i % 2 else C, "they were pretending that they were not keepers", 446, 1130) for m in range(2)]; [fill(w, c2 + s2 * e * 34 + f2 * 24 - UP * 8, UP, f2, (44, 34, 84), APE, "he could tell because of their shoes", 446, 1130) for e in (-1, 1)]
    # and those are the rock climbers, they are feeling for places to put your fingers
    for (i, (deg, y)) in enumerate(((-28, -360), (-48, -560), (-8, -230))):
        a = math.radians(deg); d = P(math.cos(a), 0, math.sin(a)); T = P(-math.sin(a), 0, math.cos(a)); c2 = d * 720 + UP * y; man(w, c2, UP, -d, (VISITOR, APE, VISITOR)[i], 1.2, ((0.7, 2.9), (0.8, 2.5)), 0.7, part="they got some climbers in to find where he put his fingers"); hd(c2 + UP * 235, 38, -d, W.BLUE, (VISITOR, APE, VISITOR)[i], "they got some climbers in to find where he put his fingers", False); rod(c2 + UP * 140 - d * 0 + T * 30, d * 706 + UP * (60 + 10 * i) + T * 30, 14, APE if i % 2 == 0 else VISITOR, "they got some climbers in to find where he put his fingers", 48, 3)
    for i in range(17): a = math.radians(-150 + 118 * ((i * 0.618) % 1)); y = -640 + 420 * ((i * 0.7549) % 1); (disc(P(math.cos(a) * 704, y, math.sin(a) * 704), P(math.cos(a), 0, math.sin(a)), 30, VISITOR, "they got some climbers in to find where he put his fingers", 28, 14, lambda t: W.BLUE if t < 0.5 else VISITOR) if y < top(a) - 60 else None)
    # there are his friends, they are doing it as well now
    for (deg, y) in ((40, 190), (100, 200), (160, 190)):
        a = math.radians(deg); d = P(math.cos(a), 0, math.sin(a)); T = P(-math.sin(a), 0, math.cos(a)); o = d * 650 + UP * (top(a) + 130); ball(o, P(104, 116, 104), APE, "and then his lady friends did it as well", 42, 14); ball(o + UP * 158, P(68, 72, 68), W.BLUE, "and then his lady friends did it as well", 32, 13); [tube(w, [o + T * e * 80 + UP * 60, o + T * e * 170 - UP * 20 + d * 40, o + T * e * 160 - UP * 170 + d * 70], [40, 34, 32], APE, "and then his lady friends did it as well", 7, 46, lambda t, k: W.BLUE if t > 0.85 else APE) for e in (-1, 1)]
    for r in range(11): R = 50 + 90 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, W.unit(P(0.1 * math.sin(n * 2.1), 1, 0.1 * math.cos(n * 1.7 + r))), P(-math.sin(a), 0, math.cos(a)), (84, 11, math.tau * R / k * 0.9), W.BLUE if (n * 2 + r) % 9 == 0 else VISITOR if R < 600 or (n + r) % 2 else WALL, "it was a zoo and it was sunny", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY + 8 * math.sin(n * 2.7 + r), math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he undid all of the bolts and he did them back up", "he could tell because of their shoes", "they were pretending that they were not keepers", "they got some climbers in to find where he put his fingers")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "wall": eye([200, 400, -1950], [0, -80, 0], 72),
    "him": eye([-750, 350, -1700], [-440, 130, -430], 46),
    "shoes": eye([250, -300, -1950], [230, -640, -720], 40),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Climbers", "cytoplasm": ("Key", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Clubmoss", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.43},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Protoceratops", "Time", 2), ("Tiger", "Space", 2), ("Pachycephalosaurus", "Mass", 2), ("Pterosaur", "Space", 2), ("Ankylosaur", "Charge", 2))]
HIVES = []
