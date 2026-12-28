"""Shh. No, do not shh, she has got to wake them up.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "sheblewapeaatitanditwastwopenceaweek"
SEED = 3954
NAME = "She Had a Pea in a Pipe and She Got the Whole Street Up"
DESCRIPTION = "It is a street and it is still dark and there is a lady with a long pipe. And they had not got an alarm clock, they cost too much. And they had to be at work at six o'clock, or they would be locked out. And so she came round, and she blew a dried pea at your window. And it went tick. And she did not go away until you had come to the window. And there was a man too and he had a long stick with a wire on the end. And they wrote the time on the wall in chalk, by your door. And it was twopence a week. And the best thing is, who got her up. And nobody knows. And some people say that she just did not go to bed until she had done it, and then she did."
SUBJECT = "Knocker-up, Mary Smith of Brenton Street, East End of London, pea shooter at the bedroom windows, 1930s, chalk times"
ORIGIN = {
    "maker": "a lady, it is five o'clock",
    "today": "are you up, I am not going until you are up",
    "needs": "a dried pea, they do not taste of anything",
}
BRICK, SHAWL, LAMP = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it is the front of a house, and there is a round window right in the middle, and the core is them being asleep
    PW = "it was all houses and they were all asleep"; FY = -760
    def dark(x, y): return abs(x) in range(0) or any(abs(x - wx) < 74 and abs(y - wy) < 104 for (wx, wy) in WIN)
    WIN = [(-640, 330), (640, 330), (-640, -110), (640, -110), (-300, 640), (300, 640), (-430, -560), (430, -560)]
    for m in range(19):
        for i in range(23):
            x, y = (i - 11 + 0.5 * (m % 2)) * 92, FY + 40 + 92 * m; z = 250 - 0.00028 * x * x * 0; q = P(x, y, z)
            if math.hypot(x, y) < 452 or np.linalg.norm(q) < 480 or np.linalg.norm(q) > 1100 or dark(x, y): continue
            fill(w, q, -Z, X, (86, 21, 86), W.BLUE if (3 * i + 5 * m) % 17 == 0 else SHAWL if m % 6 == 5 else BRICK, PW, 446, 1130)
    for n in range(30): b = math.tau * n / 30; fill(w, P(math.cos(b) * 452, math.sin(b) * 452, 190), W.unit(P(math.cos(b) * 0.3, math.sin(b) * 0.3, -1)), P(math.cos(b), math.sin(b), 0), (86, 62, 92), W.BLUE if n % 3 == 0 else LAMP, "she did not go away until you had come to the window", 446, 1130)
    for (wx, wy) in WIN:
        for e in (-1, 1):
            for g in (-1, 0, 1): fill(w, P(wx + e * 88, wy + g * 74, 215), -Z, UP, (26, 40, 70), W.BLUE, "she did not go away until you had come to the window", 446, 1130)
            fill(w, P(wx, wy + e * 118, 215), -Z, X, (30, 40, 200), LAMP, "she did not go away until you had come to the window", 446, 1130)
        fill(w, P(wx, wy, 265), -Z, UP, (18, 15, 200), LAMP, "she did not go away until you had come to the window", 446, 1130)
    # somebody has got up, he has got his hat on still, the night one
    for k_ in (0, 3, 6): wx, wy = WIN[k_]; h = P(wx, wy - 34, 170); hd(h, 50, -Z, W.BLUE, SHAWL, "he had come to the window in his night cap", False); [fill(w, h + P(-10 * m * m * 0.7, 56 + 34 * m, 0), W.unit(P(0.5 * m, 1, -0.4)), X, (74 - 17 * m, 24, 74 - 17 * m), LAMP if m % 2 else SHAWL, "he had come to the window in his night cap", 446, 1130) for m in range(4)]
    # that is her, and she has got a pipe, it is as long as the street, nearly
    c = P(-470, FY + 20, -640); f = W.unit(P(0.75, 0, 0.3)); PH = "she had got a pea and she blew it at your window"
    man(w, c, UP, f, SHAWL, 2.1, ((1.0, 2.15), (1.0, 2.0)), 0.1, part=PH); h = c + UP * 412; hd(h, 62, f, W.BLUE, BRICK, PH, True)
    [fill(w, c + UP * (30 + 52 * m) + P(math.cos(b), 0, math.sin(b)) * (140 - 15 * m), W.unit(P(math.cos(b), 0.35, math.sin(b))), UP, (math.tau * (140 - 15 * m) / 12 * 0.88, 13, 48), W.BLUE if (n + m) % 6 == 0 else SHAWL if m % 3 else LAMP, PH, 446, 1130) for m in range(5) for n in range(12) for b in [math.tau * n / 12]]
    [fill(w, h + UP * (50 + 27 * m), UP, X, (150 - 56 * m, 22, 150 - 56 * m), BRICK, PH, 446, 1130) for m in range(2)]
    a_ = h + f * 74; d_ = W.unit(P(0.62, 0.66, 0.0)); rod(a_, a_ + d_ * 430, 25, LAMP, "it was a long pipe and it was only for peas", 52, 4)
    e_ = a_ + d_ * 430
    for i in range(9): t = (i + 1) / 9; q = e_ + P(330 * t, 460 * t - 330 * t * t, 0) + P(0, 0, 60 * t); ball(q, P(25, 25, 25), BRICK if i % 2 else W.BLUE, "and the pea went tick", 22, 13)
    # that is chalk, it is what time you want
    for (cx, cy, hh) in ((-620, -350, 5), (620, -350, 4), (60, -620, 6)):
        for n in range(14): b = math.tau * n / 14; fill(w, P(cx + math.cos(b) * 72, cy + math.sin(b) * 72, 205), -Z, P(-math.sin(b), math.cos(b), 0), (15, 17, 29), W.BLUE if n % 2 else LAMP, "they wrote the time on the wall in chalk", 446, 1130)
        for (an, L) in ((math.pi / 2, 54), (math.pi / 2 - math.tau * hh / 12, 36)): fill(w, P(cx + math.cos(an) * L / 2, cy + math.sin(an) * L / 2, 200), -Z, P(math.cos(an), math.sin(an), 0), (15, 15, L), LAMP, "they wrote the time on the wall in chalk", 446, 1130)
    # there is the lamp, and there is a man who does it with a stick, and there are the ones who are off to work
    for (lx, lz) in ((720, -330), (-830, -210)): c = P(lx, FY, lz); rod(c, c + UP * 640, 34, SHAWL, "it was still dark and the lamp was on", 62, 5); [fill(w, c + UP * (690 + 62 * g) + P(math.cos(b), 0, math.sin(b)) * (62 + 14 * g), W.unit(P(math.cos(b), -0.2, math.sin(b))), UP, (56, 13, 58), W.BLUE if (n + g) % 3 == 0 else LAMP, "it was still dark and the lamp was on", 446, 1130) for g in range(2) for n in range(7) for b in [math.tau * n / 7]]; fill(w, c + UP * 800, UP, X, (120, 27, 120), SHAWL, "it was still dark and the lamp was on", 446, 1130)
    c = P(330, FY + 16, -520); f = W.unit(P(-0.2, 0, 1)); man(w, c, UP, f, BRICK, 1.6, ((0.9, 2.5), (0.8, 2.3)), 0.2, part="and there was a man and he had a stick with a wire on"); hd(c + UP * 313, 48, f, W.BLUE, SHAWL, "and there was a man and he had a stick with a wire on", False); rod(c + P(20, 300, 60), c + P(110, 760, 340), 20, LAMP, "and there was a man and he had a stick with a wire on", 56, 3)
    for i in range(6): a = math.radians(-22 + 46 * i / 5 * 1.0) - 0.2; c = P(560 + 62 * i - 120, FY + 16, -700 + 120 * i); f = W.unit(P(0.5, 0, 0.7)); man(w, c, UP, f, (SHAWL, BRICK)[i % 2], 1.1, ((0.2, 0.4), (0.4, 0.4)), 0.6, part="they had to be there at six o'clock or they were locked out"); hd(c + UP * 216, 36, f, W.BLUE, LAMP, "they had to be there at six o'clock or they were locked out", False)
    # and it is all cobbles
    for i in range(24):
        for j_ in range(12):
            q = P((i - 11.5 + 0.5 * (j_ % 2)) * 82, FY - 8 + 9 * math.sin(i * 2.3 + j_ * 1.7), -860 + 88 * j_)
            if np.linalg.norm(q) < 1105: fill(w, q, W.unit(P(0.12 * math.sin(i * 3 + j_), 1, 0.12 * math.cos(i + 2 * j_))), Z, (74, 21, 80), W.BLUE if (2 * i + 3 * j_) % 11 == 0 else LAMP if j_ in (8, 9) else SHAWL if (i + j_) % 3 else LAMP, "it was all cobbles and you could hear her boots", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "she had got a pea and she blew it at your window", "it was a long pipe and it was only for peas", "he had come to the window in his night cap", "and the pea went tick")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "street": eye([150, 150, -1950], [0, -60, 0], 70),
    "her": eye([200, -200, -1850], [-380, -330, -600], 44),
    "round": eye([1150, 500, -1300], [-100, -150, 0], 60),
}
PARTS = {"nucleus": "Candles", "membrane": "Gaslights", "cytoplasm": ("Pip", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fox", "Time", 2), ("Silverfish", "Mass", 4), ("Tipula", "Space", 4), ("SugarGlider", "Space", 3), ("WeaverBird", "Charge", 4))]
HIVES = []
