"""Break the frame. Go on. He will not mind, he is only paint.
"""
import math

import numpy as np

import floors
import land
import room
import things as T
import world as W

KEY = "dinnerwasonthetableandthesoldiersatealloofit"
SEED = 4010
NAME = "She Would Not Go Without Him and They Broke the Frame"
DESCRIPTION = "It is a dining room and it is all laid for forty people, and there is a lady, and she is looking up at a very big picture, and there is smoke. And the soldiers were coming, you could hear them. And her husband had gone to see. And everybody said, come on, now, get in the carriage. And she said, I am not going without George. And George was a painting, he was as tall as a door, and he was screwed to the wall. And they could not undo it. And so they got an axe. And they took him out, and two men from New York put him in a cart. And she took the red curtains as well, and the spoons. And she went. And the soldiers came in, and the dinner was still hot. And they sat down and they ate all of it, and they had the wine, and they said that it was very good. And then they set fire to the house. And George is back on the wall."
SUBJECT = "Dolley Madison saving the Lansdowne portrait of George Washington, burning of Washington August 1814, British officers eat the dinner"
ORIGIN = {
    "maker": "a cook, his soup has gone cold",
    "today": "leave the spoons, no, take the spoons, take HIM",
    "needs": "a longer ladder, and somebody to hold his feet",
}
FRAME, SOLDIER, LADY = W.TEAMS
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
    # that is the picture, it is as big as a door, and the core is his face, he is the first president
    PP = "it was a picture of George and he was as big as he was"; FY = -800; Zp = 470
    for m in range(16):
        y = -560 + 86 * m
        for i in range(11):
            x = (i - 5) * 86; q = P(x, y, Zp)
            if np.linalg.norm(q) > 1080 or np.linalg.norm(q) < 500: continue
            body = (x / (330 - 0.02 * abs(y + 200))) ** 2 + ((y + 420) / 420) ** 2 < 1; hair = (x / 330) ** 2 + ((y - 90) / 480) ** 2 < 1; fill(w, q, -Z, UP, (81, 13, 81), W.BLUE if hair and y > -200 else SOLDIER if body else LADY if (i + m) % 7 else FRAME, PP, 446, 1130)
    for m in range(17):
        y = -600 + 84 * m
        for e in (-1, 1): q = P(e * 520, y, Zp - 40); fill(w, q, W.unit(P(0.35 * e, 0, -1)), UP, (88, 34, 78), W.BLUE if m % 4 == 0 else FRAME, PP, 446, 1130) if np.linalg.norm(q) < 1085 else None; q = P(e * 588, y, Zp - 30); fill(w, q, X * e, W.unit(UP + Z * 0.5 * (1 if m % 2 else -1)), (30, 26, 72), FRAME, PP, 446, 1130) if np.linalg.norm(q) < 1085 else None
    for i in range(13): x = (i - 6) * 84; [fill(w, q, W.unit(P(0, 0.35 * np.sign(y), -1)), X, (84, 34, 79), W.BLUE if i % 4 == 0 else FRAME, PP, 446, 1130) for y in (-640, 800) for q in [P(x, y, Zp - 40)] if np.linalg.norm(q) < 1085]
    PF = "that is George and he does not say a word"
    for e in (-1, 1): ball(P(e * 130, 80, -486), P(44, 24, 22), W.BLUE, PF, 18, 13); ball(P(e * 128, 78, -508), P(17, 17, 12), SOLDIER, PF, 12, 11); [fill(w, P(e * (90 + 46 * g), 132 - 8 * g, -492 + 8 * g), W.unit(P(0, 0.2, -1)), X, (15, 18, 42), FRAME, PF, 446, 1130) for g in range(3)]; [fill(w, P(e * (470 + 26 * math.sin(math.pi * g / 3)), 120 - 88 * g, -110), W.unit(P(0.7 * e, 0, -0.7)), X, (74, 36, 90), W.BLUE if g % 2 else FRAME, PF, 446, 1130) for g in range(4)]
    [fill(w, P(0, 40 - 50 * g, -506 - 8 * g), -Z, UP, (30 + 9 * g, 26, 46), FRAME, PF, 446, 1130) for g in range(3)]; [fill(w, P((g - 2) * 48, -186, -494 + 5 * abs(g - 2)), -Z, X, (18, 24, 44), LADY, PF, 446, 1130) for g in range(5)]
    # that is Dolley, she is the lady, and she has got her best hat on, and she will not go without him
    PD = "her name was Dolley and she said not without George"; c = P(480, FY + 10, -560)
    for m in range(8): R = 200 - 19 * m; k = max(8, round(math.tau * R / 62)); [fill(w, c + UP * (36 + 54 * m) + P(math.cos(b), 0, math.sin(b)) * R, W.unit(P(math.cos(b), 0.35, math.sin(b))), W.unit(P(-0.35 * math.cos(b), 1, -0.35 * math.sin(b))), (math.tau * R / k * 0.9, 13, 52), W.BLUE if (n + 2 * m) % 7 == 0 else FRAME if m == 1 else LADY, PD, 446, 1130) for n in range(k) for b in [math.tau * (n + 0.5 * (m % 2)) / k]]
    f = W.unit(P(-0.75, 0, -0.5)); s = P(-f[2], 0, f[0]); tube(w, [c + UP * 450, c + UP * 550], [54, 60], LADY, PD, 9, 52, th=13); hd(c + UP * 640, 60, f, W.BLUE, SOLDIER, PD, True); [fill(w, c + UP * 706 + P(math.cos(b) * 74, 14 * math.sin(3 * b), math.sin(b) * 74), W.unit(P(math.cos(b), 1.2, math.sin(b))), P(-math.sin(b), 0, math.cos(b)), (52, 14, 40), FRAME if n % 2 else W.BLUE, PD, 446, 1130) for n in range(11) for b in [math.tau * n / 11]]; [tube(w, [c + UP * 744, c + UP * 810 + s * e * 20, c + UP * 850 + s * e * 70], [20, 16, 12], FRAME, PD, 5, 36, th=11) for e in (-1, 1)]; tube(w, [c + UP * 540 + s * 56, c + UP * 560 + s * 110 + f * 90, c + UP * 640 + s * 90 + f * 200], [22, 19, 15], LADY, PD, 6, 48, th=12); tube(w, [c + UP * 540 - s * 56, c + UP * 470 - s * 150, c + UP * 430 - s * 60], [22, 19, 15], LADY, PD, 6, 48, th=12)
    # and that is the ladder, and he is up it, and he has got the axe, they had to break the frame
    PL = "he went up the ladder and he had to break it with an axe"; a_, b_ = P(-560, FY + 20, -300), P(-560, 520, 330); u = W.unit(b_ - a_); L = np.linalg.norm(b_ - a_)
    for e in (-1, 1): [fill(w, a_ + u * (44 + 88 * m) + X * e * 74, X * e, u, (28, 28, 83), SOLDIER if m % 4 else W.BLUE, PL, 446, 1130) for m in range(int(L // 88)) if np.linalg.norm(a_ + u * (44 + 88 * m)) > 510]
    [fill(w, a_ + u * (88 * m + 60), u, X, (26, 20, 126), W.BLUE if m % 4 == 0 else SOLDIER, PL, 446, 1130) for m in range(int(L // 88)) if np.linalg.norm(a_ + u * (88 * m + 60)) > 510]
    c = a_ + u * 640 + P(-60, 30, -90); f = W.unit(P(0.3, 0, 1)); man(w, c, UP, f, LADY, 1.35, ((0.7, 1.7), (0.6, 2.1)), 0.3, part=PL); hd(c + UP * 264, 40, W.unit(f + P(0.5, 0, 0)), W.BLUE, SOLDIER, PL, False)
    # and those are the soldiers, they are coming, they have got red coats and they have got torches, and they are ever so rude
    PS = "those are the soldiers and they were going to eat her dinner"
    for i in range(9): a = math.radians(186 + 13.5 * i); c = P(math.cos(a) * 850, FY + 6, math.sin(a) * 815); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); (man(w, c, UP, f, SOLDIER, 1.4, ((0.9, 1.7), (0.1, 0.1)), 0.35, part=PS), hd(c + UP * 274, 38, f, W.BLUE, LADY, PS, False), [fill(w, c + UP * (330 + 40 * m), f, UP, (64, 58, 36), W.BLUE if m == 0 else SOLDIER, PS, 446, 1130) for m in range(2)]) if np.linalg.norm(c - P(480, FY, -560)) > 270 else None
    PG = "and it was all on fire and you could see it for miles"
    for i in range(54):
        b = math.radians(15 + 150 * ((i * 0.7549) % 1)); R = 900 - 60 * ((i * 0.5698) % 1); h = 130 + 260 * ((i * 0.318) % 1); base = P(math.cos(b) * R, FY + 60, math.sin(b) * R * 0.96); [fill(w, q, P(-math.cos(b), 0, -math.sin(b)), W.unit(P(0.3 * math.sin(i + m), 1, 0)), (70 - 15 * m, 13, h / 4), W.BLUE if m == 0 else FRAME if m < 3 else SOLDIER, PG, 446, 1130) for m in range(4) for q in [base + UP * h * m / 3.8 + X * 14 * math.sin(i + 1.4 * m)] if np.linalg.norm(q) < 1085]
    floors.lay(w, "harlequin", FY - 6, "she left the dinner on the table and it was still hot", SOLDIER, LADY)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "her name was Dolley and she said not without George", "he went up the ladder and he had to break it with an axe", "those are the soldiers and they were going to eat her dinner")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "george": eye([-100, 100, -1950], [0, 60, 0], 84),
    "dolley": eye([-100, -100, -1950], [400, -430, -500], 48),
    "ladder": eye([-900, 150, -1700], [-520, -60, 0], 56),
}
PARTS = {"nucleus": "Candles", "membrane": "Bunting", "cytoplasm": ("Ash", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pineapple", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Babirusa", "Charge", 4), ("Gazelle", "Space", 4), ("Gallus", "Mass", 4), ("Paddlefish", "Time", 4), ("Solifuge", "Mass", 4))]
HIVES = []
