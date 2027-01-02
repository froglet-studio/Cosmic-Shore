"""It is a pie and there is somebody in it, and he has got a sword.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hecameoutofthepieandhebowedtothequeen"
SEED = 3753
NAME = "They Cut the Pie and a Very Small Knight Got Out"
DESCRIPTION = "There was a dinner, and the king was there and he was only just married, and the queen was fifteen, and she did not know anybody. And they brought in a pie. And it was cold, and it was as big as a bath. And the duke said, would you like to cut it, ma'am. And the crust went up by itself. And there was a hand. And there was a little man, and he was eighteen inches high, and he was seven, and he had a suit of armour on, and it was real. And he stood up on the table, and he walked along between the plates, and he had a little sword, and he bowed. And she said, can I keep him. And he had a horse after that, and they made him a captain. And he went to France to get a doctor, and pirates got him. And he had an argument with a turkey, and somebody wrote a poem about it, and he did not like it. And there was a war. And he went all over with the queen, and he carried her letters. And a man was rude to him, and they had a duel on horses, and the other man brought a water squirt. And he brought a pistol. And he got pirates again. And when they let him go he had grown. He was three foot nine. And he said that it was because of all the worry."
SUBJECT = "Jeffrey Hudson, court dwarf of Queen Henrietta Maria, who was served to her in a cold pie in 1626."
ORIGIN = {
    "maker": "a duke, for the queen, who was fifteen and did not know anybody",
    "today": "the crust has just gone up by itself",
    "needs": "somebody to be an argument with, there is a turkey",
}
CLOTH, KNIGHT, PIE = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # they brought in a pie, and it was as big as a bath, and the core is in it
    for m in range(6):
        y = -430 + 62 * m; R = 560 + 26 * m; k = round(math.tau * R / 88)
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; o = P(math.cos(a), 0, math.sin(a)); fill(w, o * R + UP * y, W.unit(o - UP * 0.35), P(-math.sin(a), 0, math.cos(a)), (57, 8, math.tau * R / k * 0.92), W.BLUE if m == 3 and n % 2 else KNIGHT if m == 1 else PIE, "it was as big as a bath", 446, 1130)
    for n in range(54): a = math.tau * n / 54; o = P(math.cos(a), 0, math.sin(a)); [fill(w, o * (720 + 40 * i) + UP * (-66 + 24 * (n % 2) - 8 * i), W.unit(UP + o * 0.3 + P(-math.sin(a), 0, math.cos(a)) * 0.4 * (1 if n % 2 else -1)), o, (76, 9, 38), W.BLUE if (n + i) % 6 == 0 else KNIGHT if i == 1 else PIE, "it was as big as a bath", 446, 1130) for i in (-1, 0, 1)]
    # the crust went up by itself
    hinge = P(0, -20, 640); ax = X; th_ = math.radians(62); fw = P(0, math.sin(th_), -math.cos(th_)); nn = P(0, math.cos(th_), math.sin(th_)); cc = hinge + fw * 500
    for r in range(9):
        R = 58 * r; k = max(1, round(math.tau * R / 64))
        for n in range(k):
            v = math.tau * (n + 0.5 * (r % 2)) / k; o = X * math.cos(v) + fw * math.sin(v); q = cc + o * R + nn * (90 * (1 - (R / 500) ** 2)); q = q * min(1, 1085 / np.linalg.norm(q)); slot = r in (3, 4) and n % (k // 4 or 1) == 0
            fill(w, q, W.unit(nn + o * R / 700), X * -math.sin(v) + fw * math.cos(v), (53, 8, 59), CLOTH if slot else W.BLUE if r == 7 and n % 3 == 0 else PIE, "the crust went up by itself", 446, 1130)
    for n in range(5): v = math.radians(-60 + 30 * n); [fill(w, cc - nn * 26 + (X * math.sin(v) + fw * math.cos(v)) * (60 + 46 * m), -nn, X * math.sin(v) + fw * math.cos(v), (40 - 7 * m, 13, 43), KNIGHT, "the crust went up by itself", 446, 1130) for m in range(3)]
    # and there was a little man, and he had a suit of armour on, and he bowed
    c = P(210, -520, -680); g = W.unit(P(-0.45, 0, -1)); s_ = np.cross(UP, g); man(w, c, UP, g, KNIGHT, 1.95, ((1.4, 2.4), (0.4, 0.7)), 0.0, part="a suit of armour on and it was real"); h = c + UP * 384
    for m in range(5): R = (70, 78, 78, 66, 40)[m]; [fill(w, h + UP * (-62 + 34 * m) + (g * math.cos(v) + s_ * math.sin(v)) * R, W.unit(g * math.cos(v) + s_ * math.sin(v) + UP * (0.0 if m < 3 else 0.7)), UP, (math.tau * R / 11 * 0.92, 12, 32), W.BLUE if m == 2 and abs(math.atan2(math.sin(v), math.cos(v))) < 1.0 else KNIGHT, "a suit of armour on and it was real", 446, 1130) for v in np.linspace(0, math.tau, 11, endpoint=False)]
    for m in range(6): fill(w, h + UP * (112 + 21 * m) - g * (3 * m * m), W.unit(g + UP * 0.2 * m), UP, (46 - 3 * m, 12, 40), CLOTH if m % 2 else W.BLUE, "a suit of armour on and it was real", 446, 1130)
    for e in (-1, 1): [fill(w, c + UP * 276 + s_ * (74 + 20 * m) * e - UP * 10 * m, W.unit(s_ * e + UP * 0.8), g, (32, 13, 66), W.BLUE if m else KNIGHT, "a suit of armour on and it was real", 446, 1130) for m in range(3)]
    sw = c + UP * 440 + g * 120 + s_ * 80; dr = W.unit(UP + g * 0.25 + s_ * 0.45); rod(sw - dr * 40, sw + dr * 10, 22, PIE, "he had a little sword", 26); fill(w, sw + dr * 18, g, W.unit(np.cross(g, dr)), (15, 16, 96), PIE, "he had a little sword", 446, 1130); [fill(w, sw + dr * (52 + 48 * m), g, dr, (25 - 3 * m, 10, 45), W.BLUE, "he had a little sword", 446, 1130) for m in range(5)]
    # she said, can I keep him, and he walked along between the plates
    for r in range(4):
        R = 690 + 92 * r; k = round(math.tau * R / 104); [fill(w, P(math.cos(a) * R, -560 - (90 if r == 3 else 0) * 0.5, math.sin(a) * R), UP if r < 3 else P(math.cos(a), 0.3, math.sin(a)), P(-math.sin(a), 0, math.cos(a)), (88, 11, math.tau * R / k * 0.92), W.BLUE if (n + r) % 3 == 0 else CLOTH, "he walked along between the plates", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 580) < 1115]
    for n, a0 in enumerate((-140, -40, 5, 60, 120, 175)): a = math.radians(a0); q = P(math.cos(a) * 860, -540, math.sin(a) * 860); disc(q, UP, 90, KNIGHT if n % 2 else PIE, "he walked along between the plates", 32, 11, lambda t: W.BLUE if t < 0.55 else KNIGHT if n % 2 else PIE); [rod(q + P(-math.sin(a), 0, math.cos(a)) * 124 * e + UP * 4 - P(math.cos(a), 0, math.sin(a)) * 60, q + P(-math.sin(a), 0, math.cos(a)) * 124 * e + UP * 4 + P(math.cos(a), 0, math.sin(a)) * 60, 13, W.BLUE, "he walked along between the plates", 36) for e in (-1, 1)]
    b = P(-600, -560, -470); g2 = W.unit(P(0.75, 0, -0.55)); u2 = np.cross(UP, g2); man(w, b, UP, g2, CLOTH, 1.75, ((1.3, 2.3), (1.3, 2.3)), 0.0, part="she said can I keep him"); hh = b + UP * 343; hd(hh, 60, W.unit(g2 - UP * 0.1), W.BLUE, PIE, "she said can I keep him", long=1); [fill(w, hh + UP * 70 + (g2 * math.cos(v) + u2 * math.sin(v)) * 48, g2 * math.cos(v) + u2 * math.sin(v), UP, (22, 12, 40 + 26 * (n % 2)), PIE, "she said can I keep him", 446, 1130) for n, v in enumerate(np.linspace(0, math.tau, 12, endpoint=False))]; [fill(w, hh - UP * 66 + (g2 * math.cos(v) + u2 * math.sin(v)) * 92, W.unit(UP + (g2 * math.cos(v) + u2 * math.sin(v)) * 0.4), g2 * math.cos(v) + u2 * math.sin(v), (32, 11, 62), W.BLUE, "she said can I keep him", 446, 1130) for v in np.linspace(0, math.tau, 14, endpoint=False)]
    # and he had an argument with a turkey
    c = P(690, -470, -420); f = W.unit(P(-0.8, 0, -0.5)); u2 = np.cross(UP, f); ball(c, P(96, 88, 96), KNIGHT, "he had an argument with a turkey", 34, 12); tube(w, [c + f * 70 + UP * 40, c + f * 116 + UP * 120, c + f * 108 + UP * 190], [34, 22, 24], CLOTH, "he had an argument with a turkey", 8, 30); hh = c + f * 116 + UP * 214; ball(hh, 34, CLOTH, "he had an argument with a turkey", 19, 9); fill(w, hh + f * 46, W.unit(UP + f * 0.3), f, (18, 12, 40), PIE, "he had an argument with a turkey", 446, 1130)
    for r in range(3): [fill(w, c - f * (70 + 12 * r) + (u2 * math.sin(v) + UP * math.cos(v)) * (112 + 52 * r), f, u2 * math.sin(v) + UP * math.cos(v), (34 + 9 * r, 11, 48), (KNIGHT, PIE, W.BLUE)[r], "he had an argument with a turkey", 446, 1130) for v in np.linspace(-1.45, 1.45, 13)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "a suit of armour on and it was real", "he had a little sword", "the crust went up by itself", "she said can I keep him")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "knight": eye([-100, 0, -1850], [180, -330, -680], 44),
    "queen": eye([200, -150, -1650], [-520, -340, -480], 52),
    "turkey": eye([350, -50, -1550], [650, -420, -430], 46),
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Tracery", "cytoplasm": ("Fork", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Lemon", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pitaya", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macrotermes", "Time", 4), ("Panda", "Charge", 2), ("Babirusa", "Mass", 4), ("Raphus", "Space", 4), ("Pipa", "Space", 4))]
HIVES = []
